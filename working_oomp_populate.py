"""Load the authoritative part definitions and the shared assembly wording."""

import re
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parent
SOURCE = Path("config/part_details")
PROJECT_ID = "oomlout_oobb_part_cosmetic_nut_screw_adapter_version_5"
PROJECT_TITLE = "OOBB cosmetic nut and screw adapters (Version 5)"
TAXONOMY = tuple(f"taxonomy_{level}" for level in range(1, 10))


def main(**kwargs):
    root = Path(kwargs.get("root", ROOT))
    definitions = []
    for path in sorted((root / SOURCE).glob("*/working.yaml")):
        definition = yaml.safe_load(path.read_text(encoding="utf-8-sig"))
        if not isinstance(definition, dict):
            raise ValueError(f"{path} must contain one part definition")
        tokens = [definition.get(key) for key in TAXONOMY]
        if any(not isinstance(token, str) or not re.fullmatch(r"[a-z0-9]+(?:_[a-z0-9]+)*", token) for token in tokens):
            raise ValueError(f"Invalid taxonomy in {path}")
        if "_".join(tokens) != path.parent.name:
            raise ValueError(f"Taxonomy does not match the part directory in {path}")
        definitions.append(definition)
    if not definitions:
        raise FileNotFoundError(f"No part definitions in {root / SOURCE}")
    definitions.sort(key=lambda definition: (definition["mounting"], definition.get("basic_set_order", 0)))
    return definitions


def get_usage(**kwargs):
    records = kwargs.get("records")
    if records is None:
        records = main(**kwargs)
    examples = {}
    for record in sorted(records, key=lambda item: item.get("basic_set_order", 0)):
        if "usage" in record:
            details = record.get("oobb_details", record)
            key = (details["size"], details["fastener_type"])
            if key in examples:
                raise ValueError(f"Duplicate usage definition for {key}")
            examples[key] = record["usage"]
    return examples


if __name__ == "__main__":
    from working_oomp import main as populate_records

    records = populate_records(options=main())
    print(f"Populated {len(records)} part definitions.")


def assembly_steps(**kwargs):
    details = kwargs["details"]
    example = kwargs["example"]
    steps = []
    steps.append("Choose the adapter and cap for the same fastener. Check the screw length against the plate, adapter and available thread or backing.")
    if details["fastener_type"] == "confirmat":
        steps.append("Use a plate with clearance for the 7 mm thread. Both mountings centre by hand and have no sleeve.")
    elif details["sleeve_depth"]:
        steps.append(f"Insert the {details['sleeve_diameter']:g} mm locating sleeve into the clearance hole until the flange touches the plate.")
    elif details["mounting"] == "to_m6":
        if details["fastener_type"] == "nut":
            steps.append("Centre the adapter over the M6 clearance hole. On this nut seat the 6.5 mm through-bore leaves a flat underside.")
        else:
            steps.append(f"Centre the flat adapter over the M6 clearance hole. Its {2 * details['bore_radius']:g} mm bore leaves too little wall for a locating sleeve.")
    else:
        steps.append("Centre the flat underside of the adapter over the hole, with the fastener pocket facing out.")
    steps.append(example["seat"])
    steps.append("Check that the fastener clears the underside of the cap roof. Press the cap over the flange with its open end toward the plate.")
    return steps


def get_mountings(**kwargs):
    mountings = {}
    mountings["to_flat"] = {
        "title": "To flat",
        "description": "A flat underside bears directly on the mounting surface. Centre the adapter by hand before tightening the fastener.",
        "locate": "Centre the adapter over the clearance hole with the conical seat facing up.",
    }
    mountings["to_m6"] = {
        "title": "To M6",
        "description": "A 5.75 mm locating sleeve enters an M6 clearance hole on the M3 countersunk, M3 nut and M3.5 wood screw adapters. The larger fastener adapters have flat undersides and centre by hand.",
        "locate": "Lower the 3 mm sleeve into the M6 clearance hole until the flange rests on the plate.",
    }
    return mountings


def example_steps(**kwargs):
    mounting = kwargs["mounting"]
    steps = []
    steps.append(("Seat the backing nut", "Seat an M3 nut in a To flat M3 nut adapter. Hold the flat underside against the back of the plate, with the nut pocket facing out."))
    steps.append(("Locate the adapter", get_mountings()[mounting]["locate"]))
    steps.append(("Seat the screw", "Pass the M3 × 10 mm countersunk screw through the front adapter and plate. Thread it into the captured nut and tighten until the head is recessed."))
    steps.append(("Fit the cap", "Press the open end of the matching cap over the flange until its rim meets the plate."))
    return steps
