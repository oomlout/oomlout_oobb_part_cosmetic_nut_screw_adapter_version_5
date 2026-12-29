"""Build the combined and per-design editable P1S projects."""
import argparse
from pathlib import Path
import sys

import trimesh
import yaml

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "components/print_profiles"))
from print_projects import publish_print_projects, slice_print_projects
from project_summary import SummaryPlate

TITLE = "OOBB cosmetic nut and screw adapters"


def print_groups(**kwargs):
    """Map each catalogue ID to the physical objects on its printer plate."""
    records = kwargs["records"]
    by_id = {record["oomp_id"]: record for record in records}
    basic = {}
    for record in records:
        if "basic_set_order" in record:
            details = record["oobb_details"]
            key = (details["size"], details["fastener_type"], details["mounting"])
            pair = basic.setdefault(key, {})
            role = details["oobb_type"]
            if role in pair:
                raise ValueError(f"Duplicate {role} for {key}")
            pair[role] = record

    groups = {}
    for key, pair in basic.items():
        if set(pair) != {"adapter", "cap"}:
            raise ValueError(f"Missing adapter or cap for {key}")
        adapter = pair["adapter"]
        cap = pair["cap"]
        a = adapter["oobb_details"]
        c = cap["oobb_details"]
        if (abs(c["diameter"] - 2 * c["wall_thickness"] - a["diameter"]) > 0.001
                or abs(c["depth"] - c["roof_thickness"] - a["body_depth"]) > 0.001):
            raise ValueError(f"Cap does not match the flange diameter or height for {key}")
        groups[adapter["oomp_id"]] = groups[cap["oomp_id"]] = (adapter, cap)

    for identity, record in by_id.items():
        if identity in groups:
            continue
        details = record["oobb_details"]
        if details["oobb_type"] == "cap" and "drive" in details:
            adapter = by_id[record["print_adapter_id"]]
            flange = adapter["oobb_details"]
            if (flange["oobb_type"] != "adapter" or flange["diameter"] != details["adapter_diameter"]
                    or flange["body_depth"] > details["cavity_depth"]):
                raise ValueError(f"Incompatible adapter for {identity}")
            groups[identity] = (adapter, record)
        elif details["oobb_type"] in ("driver", "driver_insert"):
            groups[identity] = (record,)
        else:
            raise ValueError(f"No print pairing for {identity}")
    return groups


def build_plates(**kwargs):
    root = Path(kwargs.get("root", ROOT))
    records = []
    for path in sorted((root / "parts_source").glob("*/working.yaml")):
        records.append(yaml.safe_load(path.read_bytes()))
    # Keep all existing plate numbers and direct download paths stable.
    records.sort(key=lambda record: record["oobb_details"].get("catalogue_order", 0))
    groups = print_groups(records=records)
    for record in records:
        identity = record["oomp_id"]
        group = groups[identity]
        pieces = []
        sources = []
        slots = []
        for member in group:
            piece, = member["oobb_details"]["printed_pieces"]
            source = root / "parts" / member["oomp_id"] / "3dpr.stl"
            pieces.append((piece["name"], trimesh.load_mesh(source)))
            sources.append(source.relative_to(root).as_posix())
            slots.append(piece["slot"])
        notes = "Print one copy in the production orientation."
        if len(group) == 2:
            notes = "One adapter and one cap, both in yellow PLA (slot 3)."
            if "print_adapter_id" in record:
                notes = f"Includes the {group[0]['title']}. Both pieces use yellow PLA (slot 3)."
        yield SummaryPlate(
            part_id=identity,
            name=record["title"],
            pieces=pieces,
            source_stls=sources,
            notes=notes,
            filaments=slots,
        )


def main(**kwargs):
    root = Path(kwargs.get("root", ROOT))
    kwargs.setdefault("filter", "")
    kwargs.setdefault("slice_profiles", False)
    kwargs.setdefault("publish_readme", True)
    plates = [plate for plate in build_plates(root=root) if kwargs["filter"] in plate.part_id]
    indexes = publish_print_projects(
        plates=plates, repo_root=root, title=TITLE,
        template=root / "source_file/print_profiles/default.3mf",
        full_catalogue=not kwargs["filter"],
    )
    if kwargs["slice_profiles"]:
        if not kwargs["filter"]:
            indexes = list(indexes)
            for mounting in ("to_flat", "to_m6"):
                indexes.append(root / "output" / f"basic_set_{mounting}" / "plates.yaml")
        slice_print_projects(indexes)
    if kwargs["publish_readme"]:
        import action_generate_readmes

        action_generate_readmes.main(root=root)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--filter", default="")
    parser.add_argument("--slice", action="store_true", dest="slice_profiles")
    main(**vars(parser.parse_args()))
