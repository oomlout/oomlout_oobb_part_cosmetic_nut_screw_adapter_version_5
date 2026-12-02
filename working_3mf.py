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


def build_plates():
    for source_metadata in sorted((ROOT / "parts_source").glob("*/working.yaml")):
        identity = source_metadata.parent.name
        source = ROOT / "parts" / identity / "3dpr.stl"
        name = identity.removeprefix("oobb_part_cosmetic_").replace("_", " ").title()
        yield SummaryPlate(
            identity, name, [(name, trimesh.load_mesh(source))],
            [source.relative_to(ROOT).as_posix()], "Print one copy in the production orientation.",
        )


def main(**kwargs):
    kwargs.setdefault("filter", "")
    kwargs.setdefault("slice_profiles", False)
    kwargs.setdefault("publish_readme", True)
    plates = [plate for plate in build_plates() if kwargs["filter"] in plate.part_id]
    indexes = publish_print_projects(
        plates=plates, repo_root=ROOT, title=TITLE,
        template=ROOT / "source_file/print_profiles/default.3mf",
        full_catalogue=not kwargs["filter"],
    )
    if kwargs["slice_profiles"]:
        slice_print_projects(indexes)
    if kwargs["publish_readme"]:
        import working_navigation

        records = [yaml.safe_load(path.read_bytes()) for path in sorted((ROOT / "parts_source").glob("*/working.yaml"))]
        working_navigation.main(root=ROOT, records=records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--filter", default="")
    parser.add_argument("--slice", action="store_true", dest="slice_profiles")
    main(**vars(parser.parse_args()))
