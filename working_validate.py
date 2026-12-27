"""Check printed pieces, kits, manuals, print projects and catalogue links."""

import base64
import csv
import json
import os
from hashlib import sha256
from io import BytesIO
from itertools import combinations
from math import dist, sqrt
from pathlib import Path
import re
from zipfile import ZipFile
import xml.etree.ElementTree as ET

import fitz
import numpy as np
import trimesh
import yaml
from PIL import Image

from working_printed_pieces import describe

from components.print_profiles.p1s_print_kit import validate_editable_copies
from working_basic_set import select_records
from working_oomp_populate import PROJECT_ID, PROJECT_TITLE


def check_print_projects(**kwargs):
    root = kwargs["root"]
    expected = kwargs["expected"]
    sliced = kwargs.get("require_slices", False)
    indexes = [root / "output/main/plates.yaml"]
    indexes.extend(root / "parts" / identity / "plates.yaml" for identity in expected)
    for path in indexes:
        data = yaml.safe_load(path.read_bytes())
        listed = []
        checks = {entry["file"]: entry for entry in data.get("slice_validation", [])}
        for volume in data["files"]:
            file = volume["file"]
            digest = sha256((path.parent / file).read_bytes()).hexdigest()
            if digest != volume["sha256"]:
                raise ValueError(f"Stale print project in {path}")
            if sliced or checks:
                check = checks[file]
                if check["sha256"] != digest or len(check["plates"]) != len(volume["plates"]):
                    raise ValueError(f"Stale slice checks in {path}")
                for result in check["plates"]:
                    if result["warnings"] or not result["gcode_bytes"] or result["objects"] != 1:
                        raise ValueError(f"Unverified plate in {path}")
            for plate in volume["plates"]:
                identity = plate["part_id"]
                listed.append(identity)
                mesh = root / "parts" / identity / "3dpr.stl"
                if plate["source_sha256"] != [sha256(mesh.read_bytes()).hexdigest()] or plate["printed_pieces"] != 1:
                    raise ValueError(f"Stale print mesh in {path}")
        ids = expected if path == indexes[0] else {path.parent.name}
        if sorted(listed) != sorted(ids):
            raise ValueError(f"Inconsistent catalogue in {path}")


def check_book(**kwargs):
    folder = kwargs["folder"]
    doc = kwargs["doc"]
    manifest = json.loads((folder / "assembly_manifest.json").read_bytes())
    with (folder / "parts.csv").open(encoding="utf-8", newline="") as stream:
        inventory = list(csv.DictReader(stream))
    for item in inventory:
        item["quantity"] = int(item["quantity"])
    if inventory != manifest["inventory"] or len(inventory) != (9 if folder.parent.name == "driven_caps" else 6):
        raise ValueError(f"Inconsistent assembly list in {folder}")
    ids = sorted(item["id"] for item in inventory)
    if sorted(item for step in manifest["introduced_by_step"] for item in step) != ids:
        raise ValueError(f"Incorrect item quantities in {folder}")
    viewer = (folder / "assembly_instructions.html").read_text(encoding="utf-8")
    payload = json.loads(re.search(r'application/json">(.+?)</script>', viewer).group(1))
    if payload["slides"] != manifest["pages"] or payload["start"] != "page-01":
        raise ValueError(f"Viewer page data differs from the assembly manifest in {folder}")
    if [entry["name"] for entry in payload["downloads"]] != ["assembly_instructions.pdf", "parts.csv"]:
        raise ValueError(f"Missing offline downloads in {folder}")
    for entry in payload["downloads"]:
        if base64.b64decode(entry["base64"]) != (folder / entry["name"]).read_bytes():
            raise ValueError(f"Stale offline download in {folder}")
    for page, slide in zip(doc, payload["slides"], strict=True):
        if [item["url"] for item in slide["links"]] != [item["uri"] for item in page.get_links()]:
            raise ValueError(f"Stale reader links in {folder}")
        with Image.open(BytesIO(base64.b64decode(payload["images"][slide["image"]].split(",")[1]))) as picture:
            picture.verify()
    for index in (2, 3):
        page = doc[index]
        urls = {link.get("uri") for link in page.get_links()}
        for item in inventory:
            if item["source"] not in urls or item["md5_6_alpha"] not in page.get_text():
                raise ValueError(f"Missing part link in {folder}, page {index + 1}")


def main(**kwargs):
    root = Path(kwargs.get("root", Path(__file__).resolve().parent))
    records = kwargs["records"]
    navigation = root / "navigation_oobb"
    expected_leaves = set()
    expected = {record["oomp_id"] for record in records}
    for directory in ("config/part_details", "parts", "parts_source"):
        if {f.parent.name for f in (root / directory).glob("*/working.yaml")} != expected:
            raise ValueError(f"Stale or missing definitions in {directory}")
    check_print_projects(root=root, expected=expected, require_slices=kwargs.get("require_slices", False))
    for record in records:
        folder = root / "parts" / record["oomp_id"]
        d = record["oobb_details"]
        for directory in ("parts", "parts_source"):
            path = root / directory / folder.name / "working.yaml"
            if yaml.safe_load(path.read_bytes()) != record:
                raise ValueError(f"Stale record in {path}")
        leaf = navigation.joinpath(*(record[f"taxonomy_{n}"] for n in range(1, 10)))
        expected_leaves.add(leaf)
        mesh = trimesh.load_mesh(folder / "3dpr.stl")
        if d["oobb_type"] == "adapter" and d["fastener_type"] == "nut":
            scad = (folder / "3dpr.scad").read_text()
            if d.get("overhang") is not True or scad.count("cube(") != 2:
                raise ValueError(f"Missing nut pocket bridges in {folder}")
            if mesh.euler_number != 0:
                raise ValueError(f"Nut adapter must have only its central through-hole in {folder}")
            # Section the actual print close to the bed, through both bridge layers and above them.
            def opening(z):
                cross = mesh.section([0, 0, 1], [0, 0, z])
                if cross is None or len(cross.discrete) != 2:
                    raise ValueError(f"Unexpected nut section at Z={z:g} in {folder}")
                return min((np.ptp(loop[:, :2], axis=0) for loop in cross.discrete), key=np.prod)

            if not np.allclose(opening(.05), np.array([2, sqrt(3)]) * d["seat_radius"], atol=.01):
                raise ValueError(f"Nut pocket must face the bed in {folder}")
            bridge = d["bridge_layer"]
            first, second, bore = [opening(d["seat_depth"] + n * bridge) for n in (.5, 1.5, 2.5)]
            if not (np.all(first > second) and np.all(second > bore)
                    and np.allclose(bore, 2 * d["bore_radius"], atol=.01)):
                raise ValueError(f"Check both closing rectangles above the nut pocket in {folder}")
            for layer in (1, 2):
                z = d["seat_depth"] + layer * d["bridge_layer"]
                if not np.any(np.isclose(mesh.vertices[:, 2], z)):
                    raise ValueError(f"Missing nut bridge at {z:g} mm in {folder}")
        piece, = describe(folder, d["printed_pieces"])
        child = folder / "part_1"
        if piece != yaml.safe_load((child / "piece.yaml").read_bytes()) or [piece] != json.loads((folder / "pieces.json").read_bytes()):
            raise ValueError(f"Stale piece identifiers in {folder}")
        for name in ("3dpr.stl", "3dpr.scad"):
            if (folder / name).read_bytes() != (child / name).read_bytes():
                raise ValueError(f"Inconsistent printed piece export in {child}")
        with Image.open(child / "3dpr.png") as image:
            if not image.getbbox():
                raise ValueError(f"Empty preview in {child}")
        width = d["diameter"]
        across_y = width * sqrt(3) / 2 if d["oobb_type"] in ("driver", "driver_insert") else width
        if (
            not mesh.is_volume
            or mesh.body_count != 1
            or not np.allclose(mesh.extents, [width, across_y, d["depth"]], atol=0.0001)
        ):
            raise ValueError(f"Incorrect dimensions or disconnected mesh in {folder}")
        if (leaf / "3dpr.stl").read_bytes() != (folder / "3dpr.stl").read_bytes() or (
            leaf / "oomp_id.txt"
        ).read_text().strip() != folder.name:
            raise ValueError(f"Navigation leaf does not match {folder}")
    if {f.parent for f in navigation.rglob("3dpr.stl")} != expected_leaves:
        raise ValueError("Unexpected printable leaf outside the current taxonomy")
    with ZipFile(root / "source_file/default.3mf") as template:
        settings = template.read("Metadata/project_settings.config")
    for mounting, mini in (("to_flat", False), ("to_m6", False), ("to_m6", True)):
        kit = root / "output" / f"basic_set_{mounting}"
        selected = select_records(records=records, mounting=mounting, mini=mini)
        file = "working_mini.3mf" if mini else "working.3mf"
        index = yaml.safe_load((kit / "plates.yaml").read_bytes())
        volume = next(v for v in index["files"] if v["file"] == file)
        digest = sha256((kit / file).read_bytes()).hexdigest()
        plate, = volume["plates"]
        if volume["sha256"] != digest or plate["source_sha256"] != [
            sha256((root / path).read_bytes()).hexdigest() for path in plate["source_stls"]
        ]:
            raise ValueError(f"Stale kit or production meshes in {kit / file}")
        if kwargs.get("require_slices", False) or index.get("slice_validation"):
            check = next(v for v in index["slice_validation"] if v["file"] == file)
            result, = check["plates"]
            if (check["sha256"] != digest or result["warnings"] or not result["gcode_bytes"]
                    or result["objects"] != plate["printed_pieces"]
                    or result["filament_slots"] != ([3] if mini else [1])):
                raise ValueError(f"Stale kit slice report for {kit / file}")
        with ZipFile(kit / file) as archive:
            if archive.testzip() or archive.read("Metadata/project_settings.config") != settings:
                raise ValueError(f"Damaged archive or unexpected printer profile in {kit}")
            model = ET.fromstring(archive.read("3D/3dmodel.model"))
            if model.findtext("{*}metadata[@name='Title']") != f"{PROJECT_TITLE} - {mounting.replace('_', ' ')}":
                raise ValueError(f"Incorrect project title in {kit}")
            items = model.findall(".//{*}build/{*}item")
            config = ET.fromstring(archive.read("Metadata/model_settings.config"))
            copies = kwargs.get("basic_set_copies", 5)
            meshes = validate_editable_copies(
                model=model,
                settings=config,
                count=len(selected) * copies,
                filament_count=len(json.loads(settings)["filament_colour"]),
            )
            if len(config.findall("plate")) != 1:
                raise ValueError(f"Incorrect plate count in {kit}")
            radii = {}
            for row, record in enumerate(selected):
                original = trimesh.load_mesh(root / "parts" / record["oomp_id"] / "3dpr.stl")
                for item in items[row * copies:(row + 1) * copies]:
                    object_id = item.get("objectid")
                    vertices = np.array([
                        [float(v.get(k)) for k in "xyz"] for v in meshes[object_id].findall(".//{*}vertex")
                    ])
                    if vertices.shape != original.vertices.shape or not np.allclose(vertices, original.vertices):
                        raise ValueError(f"Incorrect geometry for {record['oomp_id']} in {kit}")
                    radii[object_id] = record["oobb_details"]["diameter"] / 2
            placements = []
            for item in items:
                x, y, z = map(float, item.get("transform").split()[-3:])
                r = radii[item.get("objectid")]
                if z != 0 or not (28 + r <= x <= 256 - r and 28 + r <= y <= 256 - r):
                    raise ValueError(f"Invalid position in {kit}")
                placements.append((x, y, r))
            if any(dist(a[:2], b[:2]) <= a[2] + b[2] for a, b in combinations(placements, 2)):
                raise ValueError(f"Overlapping print instances in {kit}")
        if mini:
            continue
        with fitz.open(kit / "assembly/assembly_instructions.pdf") as doc:
            check_book(folder=kit / "assembly", doc=doc)
            if len(doc) != 12 or any(
                abs(page.rect.width - 841.89) > 1 or abs(page.rect.height - 595.28) > 1 for page in doc
            ):
                raise ValueError(f"Invalid landscape A4 book in {kit}")
            if PROJECT_ID not in doc[0].get_text() or "Parts" not in doc[2].get_text() or "Capture an M6 bolt head" not in doc[6].get_text():
                raise ValueError(f"Incorrect cover or missing bolt-head guide in {kit}")
    driven = root / "output/driven_caps/assembly"
    with fitz.open(driven / "assembly_instructions.pdf") as doc:
        check_book(folder=driven, doc=doc)
        if len(doc) != 8 or "Parts" not in doc[2].get_text():
            raise ValueError("Check the driven cap booklet order")
        choices = {item["uri"] for item in doc[1].get_links()}
        expected_choices = set()
        for record in records:
            if "drive" in record["oobb_details"]:
                expected_choices.add(f"https://github.com/oomlout/{PROJECT_ID}/tree/main/parts/{record['oomp_id']}/part_1")
        if len(expected_choices) != 6 or choices != expected_choices:
            raise ValueError("Missing cap or matching driver in the selection chart")
    landing = (root / "README.md").read_text(encoding="utf-8").split("<img", 1)[0]
    for record in records:
        d = record["oobb_details"]
        group = ("driven_caps" if "drive" in d or d["oobb_type"] == "driver_insert" else "basic_set_" + d["mounting"])
        project = root / "output" / group
        parent = root / "parts" / record["oomp_id"]
        for directory in (project, parent):
            top = (directory / "README.md").read_text(encoding="utf-8").split("![", 1)[0]
            for name in ("assembly_instructions.html", "assembly_instructions.pdf", "parts.csv"):
                path = project / "assembly" / name
                if (f"({path.relative_to(root).as_posix()})" not in landing or
                        f"({Path(os.path.relpath(path, directory)).as_posix()})" not in top):
                    raise ValueError(f"Missing guide link to {path} from {directory}")
    for page in (*root.rglob("README.md"), *root.rglob("README_AI.md")):
        text = page.read_text(encoding="utf-8")
        for href in re.findall(r"\]\(([^)]+)\)", text) + re.findall(r'<img src="([^"]+)"', text):
            path = href.partition("#")[0]
            if path and "://" not in path and not (page.parent / path).exists():
                raise FileNotFoundError(f"{page}: {href}")


if __name__ == "__main__":
    import working_oomp_populate

    root = Path(__file__).resolve().parent
    records = []
    for definition in working_oomp_populate.main(root=root):
        identity = "_".join(definition[key] for key in working_oomp_populate.TAXONOMY)
        records.append(yaml.safe_load((root / "parts_source" / identity / "working.yaml").read_bytes()))
    main(root=root, records=records, require_slices=True)
    print(f"Verified {len(records)} designs, their slice reports, three mounting projects and all three manuals.")
