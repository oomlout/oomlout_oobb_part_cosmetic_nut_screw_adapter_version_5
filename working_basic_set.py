"""Pack the catalogue STLs into the editable, single-plate Bambu Studio project.

source_file/default.3mf is a copy of three_d_printing_base/default.3mf.
Template SHA-256: 2dbe41cec9ed16e34dbe2c74a136f2b2d7bc7ec4a4ba0353d2cfd04c581c8d9e.
"""

from io import BytesIO
from hashlib import sha256

import json
import yaml
from pathlib import Path
from math import ceil
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from PIL import Image, ImageDraw
import trimesh

from components.print_profiles.p1s_print_kit import add_printable_copy
from working_oomp_populate import PROJECT_TITLE


CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
ET.register_namespace("", CORE)


def select_records(**kwargs):
    mounting = kwargs["mounting"]
    key = "mini_set_order" if kwargs.get("mini", False) else "basic_set_order"
    records = [record for record in kwargs["records"] if record["taxonomy_9"] == mounting and key in record]
    if not records or len({r[key] for r in records}) != len(records):
        raise ValueError(f"Expected unique {key} values for {mounting}")
    return sorted(records, key=lambda record: record[key])


def make_mesh(**kwargs):
    mesh = kwargs["mesh"]

    geometry = ET.Element(f"{{{CORE}}}mesh")
    vertices = ET.SubElement(geometry, f"{{{CORE}}}vertices")
    for x, y, z in mesh.vertices:
        ET.SubElement(vertices, f"{{{CORE}}}vertex", x=f"{x:.9g}", y=f"{y:.9g}", z=f"{z:.9g}")
    triangles = ET.SubElement(geometry, f"{{{CORE}}}triangles")
    for a, b, c in mesh.faces:
        ET.SubElement(triangles, f"{{{CORE}}}triangle", v1=str(a), v2=str(b), v3=str(c))
    return geometry


def write_member(archive, filename, data):
    # Use fixed ZIP timestamps so rebuilding an unchanged kit keeps its slice check.
    archive.writestr(ZipInfo(filename), data, compress_type=ZIP_DEFLATED)


def main(**kwargs):
    root = Path(kwargs.get("root", Path(__file__).resolve().parent))
    records = kwargs["records"]
    mounting = kwargs["mounting"]
    mini = kwargs.get("mini", False)
    records = select_records(records=records, mounting=mounting, mini=mini)
    filament = kwargs.get("mini_filament") if mini else None
    file = "working_mini.3mf" if mini else "working.3mf"
    copies = kwargs.get("basic_set_copies", 5)
    gap = kwargs.get("mini_gap", 5) if mini else kwargs.get("basic_set_gap", 4)
    bed_center = kwargs.get("mini_bed_center", 128) if mini else kwargs.get("basic_set_bed_center", 142)
    plate_name = ("Mini set - " if mini else "Basic set - ") + mounting.replace("_", " ")
    template = root / "source_file" / "default.3mf"
    destination = root / "output" / f"basic_set_{mounting}" / file

    objects = []
    sources = []
    diameter = max(record["oobb_details"]["diameter"] for record in records)
    pitch = diameter + gap
    per_row = 1 if mini else min(len(records), 2)
    columns = per_row * copies
    rows = ceil(len(records) / per_row)
    if copies < 1 or gap <= 0 or (max(columns, rows) - 1) * pitch + diameter > 200:
        raise ValueError("The basic set must fit in the central 200 mm square of the P1S plate.")

    destination.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(template) as source, TemporaryDirectory(dir=destination.parent) as temporary:
        colours = json.loads(source.read("Metadata/project_settings.config"))["filament_colour"]
        settings = ET.fromstring(source.read("Metadata/model_settings.config"))
        plate = settings.find("plate")
        plate.find("metadata[@key='plater_name']").set("value", plate_name)
        for entry in list(plate):
            if entry.get("key") in ("thumbnail_no_light_file", "top_file", "pick_file"):
                plate.remove(entry)

        model = ET.fromstring(source.read("3D/3dmodel.model"))
        model.attrib.pop("requiredextensions", None)
        for entry in model.findall(f"{{{CORE}}}metadata"):
            if entry.get("name") == "Title":
                entry.text = f"{PROJECT_TITLE} - {mounting.replace('_', ' ')}"
            elif entry.get("name") not in ("Application", "BambuStudio:3mfVersion", "Thumbnail_Middle", "Thumbnail_Small"):
                model.remove(entry)
        resources = model.find(f"{{{CORE}}}resources")
        build = model.find(f"{{{CORE}}}build")
        preview = Image.new("RGB", (768, 768), "#eeeeea")
        draw = ImageDraw.Draw(preview)

        for row, record in enumerate(records):
            details = record["oobb_details"]
            piece, = details["printed_pieces"]
            slot = piece["slot"] if filament is None else filament
            size = details["size"].upper().replace("_", ".")
            fastener = details["fastener_type"].replace("screw_wood", "wood screw").replace("_", " ")
            name = f"{size} {fastener} {details['oobb_type']}"
            source_path = root / "parts" / record["oomp_id"] / "3dpr.stl"
            sources.append(source_path.relative_to(root).as_posix())
            mesh = trimesh.load_mesh(source_path)
            if not mesh.is_volume or mesh.body_count != 1:
                raise ValueError(f"Invalid production mesh for {name}")
            if abs(mesh.bounds[0, 2]) > 0.001 or max(abs(mesh.bounds[:, :2].flatten())) > diameter / 2 + 0.001:
                raise ValueError(f"{name} is outside its planned print envelope")
            geometry = make_mesh(mesh=mesh)
            top_faces = mesh.triangles[mesh.face_normals[:, 2] > 0.001]

            for copy_index in range(copies):
                column = copy_index + (row % per_row) * copies
                x = bed_center + (column - (columns - 1) / 2) * pitch
                y = bed_center + ((rows - 1) / 2 - row // per_row) * pitch
                transform = f"1 0 0 0 1 0 0 0 1 {x:g} {y:g} 0"
                object_name = f"{name} ({copy_index + 1} of {copies})"
                objects.append({
                    "name": object_name,
                    "filament": slot,
                })
                add_printable_copy(
                    serial=row * copies + copy_index + 1,
                    name=object_name,
                    mesh=geometry,
                    resources=resources,
                    build=build,
                    settings=settings,
                    plate=plate,
                    transform=transform,
                    filament=slot,
                )
                for triangle in top_faces:
                    points = [(round(3 * (x + vx)), round(3 * (256 - y - vy))) for vx, vy, _ in triangle]
                    draw.polygon(points, fill=colours[slot - 1][:7])

        archive = Path(temporary) / destination.name
        with ZipFile(archive, "w", ZIP_DEFLATED) as output:
            for filename in ("[Content_Types].xml", "_rels/.rels", "Metadata/project_settings.config",
                             "Metadata/slice_info.config", "Metadata/filament_sequence.json"):
                write_member(output, filename, source.read(filename))
            write_member(output, "3D/3dmodel.model", ET.tostring(model, encoding="utf-8", xml_declaration=True))
            write_member(output, "Metadata/model_settings.config", ET.tostring(settings, encoding="utf-8", xml_declaration=True))
            for filename, size in (("plate_1.png", 512), ("plate_1_small.png", 128)):
                image = BytesIO()
                preview.resize((size, size), Image.Resampling.LANCZOS).save(image, "PNG")
                write_member(output, f"Metadata/{filename}", image.getvalue())
        archive.replace(destination)

    plates = []
    plates.append({
        "plate": 1,
        "name": plate_name,
        "source_stls": sources,
        "source_sha256": [sha256((root / path).read_bytes()).hexdigest() for path in sources],
        "printed_pieces": len(objects),
        "objects": objects,
    })
    return {
        "file": destination.name,
        "sha256": sha256(destination.read_bytes()).hexdigest(),
        "plates": plates,
    }


def publish(**kwargs):
    root = Path(kwargs.get("root", Path(__file__).resolve().parent))
    indexes = []
    for mounting in ("to_flat", "to_m6"):
        volumes = []
        volumes.append(main(mounting=mounting, **kwargs))
        if mounting == "to_m6":
            volumes.append(main(mounting=mounting, mini=True, **kwargs))
        path = root / "output" / f"basic_set_{mounting}" / "plates.yaml"
        data = {
            "project": PROJECT_TITLE,
            "mounting": mounting,
            "source_paths_relative_to": "repository root",
            "files": volumes,
        }
        prior = yaml.safe_load(path.read_bytes()) if path.is_file() else {}
        if prior.get("files") == volumes and prior.get("slice_validation"):
            data["slice_validation"] = prior["slice_validation"]
        path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8", newline="\n")
        indexes.append(path)
    return indexes
