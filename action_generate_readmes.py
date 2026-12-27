"""Refresh the project and part documentation using the existing build."""

from pathlib import Path

import yaml

import working_navigation


def main(**kwargs):
    root = Path(kwargs.get("root", Path(__file__).resolve().parent))
    ddict_records = []
    for path in sorted((root / "parts_source").glob("*/working.yaml")):
        ddict_records.append(yaml.safe_load(path.read_bytes()))
    if not ddict_records:
        raise FileNotFoundError(f"Populate the project before refreshing documentation in {root}.")
    working_navigation.main(root=root, records=ddict_records, copy_stls=False)


if __name__ == "__main__":
    main()
    import working_showcase
    working_showcase.main()
