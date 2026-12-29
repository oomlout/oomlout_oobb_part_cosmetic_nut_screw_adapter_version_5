"""Materialize the populated options as OOMP records for downstream stages."""

from pathlib import Path

import yaml
from oomp_labels import digest_for, printed_codes
from working_oomp_populate import TAXONOMY


def main(**kwargs):
    root = Path(kwargs.get("root", Path(__file__).parent))
    options = kwargs["options"]

    metadata_keys = ("title", "usage", "references", "basic_set_order", "mini_set_order", "print_adapter_id")
    ddict_records = []
    for option in options:
        taxonomy = {key: option[key] for key in TAXONOMY}
        metadata = {key: option[key] for key in metadata_keys if key in option}
        details = {
            key: value
            for key, value in option.items()
            if key not in taxonomy and key not in metadata and key != "oobb_details"
        }
        details.update(option.get("oobb_details", {}))
        if details["oobb_type"] == "adapter" and details["fastener_type"] == "nut":
            if details.get("overhang") is not True or details.get("bridge_layer", 0) <= 0:
                raise ValueError(f"Nut pocket requires overhang and a positive bridge layer in {option['title']}")
        record = {
            **taxonomy,
            "oomp_id": "_".join(taxonomy.values()),
            **metadata,
            "oobb_details": details,
        }
        record["id"] = record["oomp_id"]
        record["md5"] = digest_for(record["id"])
        record["md5_6"] = record["md5"][:6]
        record["md5_6_alpha"], record["bip_39_4_word_underscore"] = printed_codes(record)
        for piece in details["printed_pieces"]:
            piece.setdefault("name", record["title"])
        for directory in ("parts_source", "parts"):
            folder = root / directory / record["oomp_id"]
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "working.yaml").write_text(
                yaml.safe_dump(record, sort_keys=False), encoding="utf-8", newline="\n"
            )
        ddict_records.append(record)
    return ddict_records
