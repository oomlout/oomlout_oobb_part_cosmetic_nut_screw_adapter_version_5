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


def build_plates(**kwargs):
    root = Path(kwargs.get("root", ROOT))
    sources = sorted((root / "parts_source").glob("*/working.yaml"))
    # Append new families so their plates stay together and existing plates keep their order.
    sources.sort(key=lambda path: yaml.safe_load(path.read_bytes())["oobb_details"].get("catalogue_order", 0))
    for source_metadata in sources:
        identity = source_metadata.parent.name
        source = root / "parts" / identity / "3dpr.stl"
        record = yaml.safe_load(source_metadata.read_bytes())
        piece, = record["oobb_details"]["printed_pieces"]
        name = piece["name"]
        yield SummaryPlate(
            part_id=identity,
            name=name,
            pieces=[(name, trimesh.load_mesh(source))],
            source_stls=[source.relative_to(root).as_posix()],
            notes="Print one copy in the production orientation.",
            filaments=[piece["slot"]],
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
