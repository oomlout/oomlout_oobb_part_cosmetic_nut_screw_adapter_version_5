"""Generate the project, print-set and taxonomy pages from the active records."""

import json
import os
import re
import shutil
import sys
from pathlib import Path
from filecmp import cmp

import yaml

from working_oomp_populate import PROJECT_ID, PROJECT_TITLE, assembly_steps, example_steps, get_mountings, get_usage

NOTICE = "AI-generated CAD images and instructions. Errors possible."
README_START = "<!-- oomp:readme:start -->"
README_END = "<!-- oomp:readme:end -->"
sys.path.insert(0, str(Path(__file__).resolve().parent / "components/print_profiles"))
from print_project_readmes import render_part_print_summary


def viewer_url(mounting):
    return f"https://oomlout.github.io/{PROJECT_ID}/output/basic_set_{mounting}/assembly/assembly_instructions.html"


def assembly_files(folder, kit):
    url = f"https://oomlout.github.io/{PROJECT_ID}/output/{kit.name}/assembly/assembly_instructions.html"
    base = link(folder, kit / "assembly")
    return (f"[Open guide]({url}) · [Offline assembly guide (HTML)]({base}assembly_instructions.html) · "
            f"[Full assembly guide (PDF)]({base}assembly_instructions.pdf) · [Parts CSV]({base}parts.csv)")


def link(folder, target):
    path = Path(os.path.relpath(target, folder)).as_posix()
    return path + "/" if target.is_dir() else path


def combined_print_links(**kwargs):
    root = kwargs["root"]
    part_ids = kwargs["part_ids"]
    label = kwargs["label"]
    index = root / "output" / "main" / "plates.yaml"
    if not index.is_file():
        return []
    lines = []
    for project in yaml.safe_load(index.read_bytes())["files"]:
        local_plates = [plate["plate"] for plate in project["plates"] if plate["part_id"] in part_ids]
        if local_plates:
            numbers = ", ".join(str(plate) for plate in local_plates)
            path = link(root, index.parent / project["file"])
            lines.extend([f"[{label}]({path}) · Plates {numbers}", ""])
    return lines


def write_page(path, lines):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def write_generated_readme(path, lines):
    prior = path.read_text(encoding="utf-8") if path.is_file() else ""
    block = "\n".join([README_START, *lines, README_END])
    if README_START in prior or README_END in prior:
        if prior.count(README_START) != 1 or prior.count(README_END) != 1 or prior.index(README_END) < prior.index(README_START):
            raise ValueError(f"Check generated README markers in {path}")
        text = prior.split(README_START, 1)[0] + block + prior.split(README_END, 1)[1]
    else:
        prefix = prior.rstrip() + "\n\n" if prior else ""
        text = prefix + block + "\n"
    if prior != text:
        path.write_text(text, encoding="utf-8", newline="\n")


def write_part_readme(**kwargs):
    root = kwargs["root"]
    folder = kwargs["folder"]
    canonical = kwargs["canonical"]
    record = kwargs["record"]
    lines = kwargs["lines"]
    piece, = json.loads((canonical / "pieces.json").read_bytes())
    child = canonical / piece["folder"]
    slot = lines.index("## Parts") + 2
    code = piece["links"]["a"].rsplit("/", 1)[1]
    lines[slot:slot] = [
        f'[<img src="{link(folder, child / "3dpr.png")}" alt="{piece["name"]}" width="126">]({link(folder, child)})',
        "",
        f"**[{piece['name']}]({link(folder, child)})** · Plate {piece['plate']} · "
        f"[STL]({link(folder, child / '3dpr.stl')}) · [SCAD]({link(folder, child / '3dpr.scad')}) · "
        f"[{code}]({link(folder, child)})",
        "",
    ]
    if folder != canonical:
        if not (folder / "3dpr.stl").is_file():
            # Documentation-only checkouts keep the STL in the canonical folder.
            target = link(folder, canonical / "3dpr.stl")
            lines = [line.replace("](3dpr.stl)", f"]({target})") for line in lines]
        write_page(folder / "README.md", lines)
        return
    identity = record["oomp_id"]
    source = root / "config" / "part_details" / identity / "working.yaml"
    generated = root / "parts_source" / identity / "working.yaml"
    lines[1:1] = ["", "[AI notes and source definition](README_AI.md)"]
    write_generated_readme(folder / "README.md", lines)
    tech = [
        f"# {record['title']} · AI notes",
        "",
        f"Part ID `{identity}`",
        "",
        f"[Printed piece](part_1/) · [Piece index](pieces.json) · Alpha `{record['md5_6_alpha']}` · "
        f"BIP39 `{record['bip_39_4_word_underscore'].replace('_', ' ')}`",
        "",
        f"[Part overview](README.md) · [Project workflow]({link(folder, root / 'README_AI.md')})",
        "",
        f"Edit the [source definition]({link(folder, source)}). Rebuild with `python action_make_all.py` from the project root.",
        "",
        f"[Populated record]({link(folder, generated)}) · [Generated record](working.yaml) · [Print project and slice checks](plates.yaml)",
    ]
    details = record["oobb_details"]
    if details["oobb_type"] == "adapter" and details["fastener_type"] == "nut":
        tech.extend([
            "", "## Print checks", "",
            f"Keep `overhang: true` and the pocket on the bed. Check for two {details['bridge_layer']:g} mm "
            "bridge layers between the hex seat and the bore. The outside wall must stay closed.",
        ])
    if "references" in record:
        evidence = record["references"]
        tech.extend(["", "## Fit evidence", ""])
        if "hardware" in evidence:
            tech.extend([
                evidence["geometry"],
                "",
                f"[OOMP model parameters]({hardware_link(evidence['hardware'])}/three_d_model/parameters.json)",
            ])
        else:
            tech.extend([
                f"The design uses a {evidence['head_diameter_max_mm']:g} mm maximum head diameter. {evidence['geometry']}",
                "",
                f"[Screwfix example]({evidence['retailer']}) · [Tite-Fix dimensions]({evidence['manufacturer']})",
            ])
    write_generated_readme(folder / "README_AI.md", tech)


def hardware_link(identity):
    repository = (
        "oomp_hardware_screw_version_5"
        if identity.startswith(("hardware_screw_", "hardware_computer_screw_"))
        else "oomp_hardware_bolt_version_5"
    )
    return f"https://github.com/oomlout/{repository}/tree/main/parts/{identity}"


def taxonomy_label(segment):
    labels = {
        "oobb": "OOBB",
        "m3": "M3",
        "m3_5": "M3.5",
        "m5": "M5",
        "m6": "M6",
        "m7": "M7",
        "m10": "M10",
        "12_mm_adapter": "12 mm adapter",
        "m6_bolt": "M6 bolt",
        "to_flat": "To flat",
        "to_m6": "To M6",
        "nut": "Hex nut",
        "screw_wood": "Wood screw",
        "self_tapping_countersunk": "Countersunk self-tapping screw",
    }
    dimension = re.fullmatch(r"(\d+(?:_\d+)?)_mm_(diameter|depth)", segment)
    if dimension:
        return dimension[1].replace("_", ".") + " mm " + dimension[2]
    return labels.get(segment, segment.replace("_", " ").capitalize())


def basic_cap_gallery(**kwargs):
    root = kwargs["root"]
    pairs = kwargs["pairs"]
    examples = kwargs["examples"]
    mountings = kwargs["mountings"]
    thumbnail_width = kwargs.get("thumbnail_width", 64)

    lines = [
        "### Basic caps",
        "",
        "Choose the fastener and mounting style. Select the black adapter or yellow cap to open its print files. "
        "Cap sizes show outside diameter × height.",
        "",
        "Open either part’s 3MF to print one matching pair. Both pieces use yellow PLA in slot 3 and can be "
        "recoloured separately in Bambu Studio. Download the STL for a single piece.",
        "",
        "| Fastener | " + " | ".join(spec["title"] for spec in mountings.values()) + " |",
        "| --- |" + " :---: |" * len(mountings),
    ]
    for (size, fastener), example in examples.items():
        label = "M6 hex nut or hex-head bolt" if "bolt_head_seat" in example else example["label"]
        if "retailer" in example:
            label += f"<br>[{example['screw_length']:g} mm long at Screwfix]({example['retailer']})"
        dimensions = {}
        for mounting in mountings:
            cap = pairs[mounting, size, fastener]["cap"]["oobb_details"]
            dimensions[mounting] = f"{cap['diameter']:g} × {cap['depth']:g} mm"
        shared_size = len(set(dimensions.values())) == 1
        if shared_size:
            label += f"<br>Cap {next(iter(dimensions.values()))}"
        columns = [label]
        for mounting in mountings:
            pair = pairs[mounting, size, fastener]
            previews = []
            downloads = []
            for kind in ("adapter", "cap"):
                part = pair[kind]
                folder = root / "parts" / part["oomp_id"]
                route = link(root, folder)
                preview = link(root, folder / "part_1" / "3dpr.png")
                previews.append(f'[<img src="{preview}" width="{thumbnail_width}" alt="{part["title"]}">]({route})')
                downloads.append(f"[{kind.capitalize()}]({route})")
            cell = " ".join(previews) + "<br>" + " · ".join(downloads)
            if not shared_size:
                cell += f"<br>Cap {dimensions[mounting]}"
            columns.append(cell)
        lines.append("| " + " | ".join(columns) + " |")
    lines.append("")
    return lines


def driven_catalogue(**kwargs):
    root = kwargs["root"]
    parts = kwargs["parts"]
    folder = root / "output" / "driven_caps"
    insert = parts[None, "driver_insert"]
    dimensions = parts["hex", "driver"]["oobb_details"]
    insert_details = insert["oobb_details"]
    cap_details = parts["hex", "cap"]["oobb_details"]
    lines = [
        "# Driven cosmetic caps",
        "",
        f"Press these {cap_details['diameter']:g} mm caps over a {cap_details['adapter_diameter']:g} mm adapter flange. "
        "The recess turns the cap by hand with its matching printed bit. Use the fastener’s own tool for tightening the joint.",
        "",
        assembly_files(folder, folder),
        "",
        "![Phillips button head, fluted hex socket head and septalobe button head](drive_profiles.png)",
        "",
        "| Drive | Head | Cap | Driver |",
        "| --- | --- | --- | --- |",
    ]
    for drive in ("phillips", "hex", "septalobe"):
        cap = parts[drive, "cap"]
        driver = parts[drive, "driver"]
        d = cap["oobb_details"]
        lines.append(
            f"| {d['drive_label']} | {taxonomy_label(d['head'])}, {d['depth']:g} mm high | "
            f"[Cap]({link(folder, root / 'parts' / cap['oomp_id'])}) | "
            f"[Driver]({link(folder, root / 'parts' / driver['oomp_id'])}) |"
        )
    lines.extend([
        "",
        f"The hex cap has a {cap_details['recess_flats']:g} mm recess across the flats and "
        f"{cap_details['edge_flutes']} fine axial flutes. The button heads have a rounded crown and a flat around the recess.",
        "",
        f"Each driver is {dimensions['depth']:g} mm tall, including the tip. Its hex body measures "
        f"{dimensions['diameter']:g} mm across the corners. The top socket is {dimensions['socket_flats']:g} mm across the flats "
        f"for the {insert_details['insert_flats']:g} mm DIN-style M10 head size. The "
        f"[shared M6 bolt insert]({link(folder, root / 'parts' / insert['oomp_id'])}) fits all three drivers.",
        "",
        "## Assembly",
        "",
        "1. Fit the adapter and tighten its fastener. Check the fastener clears the cap cavity.",
        "2. Press the cap over the adapter. Seat the matching bit in the recess. Turn it by hand while pressing or pulling on the cap.",
        "3. To add a stud, feed an M6 hex-head bolt through the insert from the pocket side. Push the loaded insert into the driver with the bolt head toward the socket floor and the threads facing out.",
        "",
        "Each driven cap 3MF includes the flat M3 countersunk adapter from the worked example. Both pieces use yellow PLA in slot 3. "
        "The matching drivers and bolt insert have separate print files.",
        "",
        "The [worked example](assembly/assembly_instructions.pdf) uses the hex pair on a flat M3 countersunk adapter. "
        "The 30 mm cap covers neighbouring grid holes. Check the clearance before pressing it into place. "
        "The larger 14 mm flange on the 6 mm wood-screw adapter takes its own cap.",
        "",
        "![Exploded hex driver, M6 hex-head bolt, insert, fluted cap and adapter on an OOBB plate](exploded.png)",
        "",
        "Print caps and drivers with their large openings on the bed. Print the insert with the M6 head pocket down. "
        "Its stepped rectangular bridge closes the hex pocket in two layers before the circular bolt bore. Use the supplied 0.20 mm print profile.",
        "",
        NOTICE + " Physical fit has not been tested.",
        "",
        f"[Project catalogue]({link(folder, root)})",
    ])
    write_generated_readme(folder / "README.md", lines)


def driven_part_page(**kwargs):
    root = kwargs["root"]
    folder = kwargs["folder"]
    canonical = kwargs["canonical"]
    record = kwargs["record"]
    parts = kwargs["parts"]
    d = record["oobb_details"]
    kind = d["oobb_type"]
    drive = d.get("drive")
    title = f"{d['drive_label']} {kind}" if drive else "M6 bolt insert for the 17 mm driver socket"
    lines = [
        f"# {title}",
        "",
        assembly_files(folder, root / "output/driven_caps"),
        "",
        f"![Both faces of the {kind.replace('_', ' ')}]({link(folder, canonical / 'studio.png')})",
        "",
        f"Overall height **{d['depth']:g} mm**.",
        "",
        "[Download STL](3dpr.stl) · "
        f"[OpenSCAD source]({link(folder, canonical / '3dpr.scad')}) · "
        f"[Driven cap guide]({link(folder, root / 'output' / 'driven_caps')})",
        "",
        "## Parts",
        "",
        render_part_print_summary(canonical, folder, root),
        "",
        "## Assembly",
        "",
    ]
    if kind == "cap":
        mate = root / "parts" / parts[drive, "driver"]["oomp_id"]
        lines.append(f"Press the cap over a {d['adapter_diameter']:g} mm adapter. Use the [matching driver]({link(folder, mate)}) to turn it by hand.")
    elif kind == "driver":
        mate = root / "parts" / parts[drive, "cap"]["oomp_id"]
        insert = root / "parts" / parts[None, "driver_insert"]["oomp_id"]
        lines.append(f"Seat the tip in the [matching cap]({link(folder, mate)}). Fit the [M6 bolt insert]({link(folder, insert)}) into the top socket when a stud is needed.")
    else:
        lines.append(f"Feed the M6 bolt through the head pocket and seat its flats. Slide the loaded {d['insert_flats']:g} mm insert into any of the three drivers, threads facing out.")
    lines.extend(["", NOTICE, "", f"OOMP ID `{record['oomp_id']}`"])
    write_part_readme(root=root, folder=folder, canonical=canonical, record=record, lines=lines)


def main(**kwargs):
    root = Path(kwargs.get("root", Path(__file__).parent))
    records = kwargs["records"]
    copy_stls = kwargs.get("copy_stls", True)
    navigation = root / "navigation_oobb"
    examples = get_usage(**kwargs)
    mountings = get_mountings()
    copies = kwargs.get("basic_set_copies", 5)
    kit_count = copies * 2 * len(examples)

    branches = {}
    pairs = {}
    driven = {}
    for record in records:
        d = record["oobb_details"]
        if "drive" in d or d["oobb_type"] == "driver_insert":
            driven[d.get("drive"), d["oobb_type"]] = record
            continue
        key = (d["mounting"], d["size"], d["fastener_type"])
        pairs.setdefault(key, {})[d["oobb_type"]] = record
    backing_folder = root / "parts" / pairs["to_flat", "m3", "nut"]["adapter"]["oomp_id"]
    for record in records:
        d = record["oobb_details"]
        mounting = d["mounting"]
        kind = d["oobb_type"]
        canonical = root / "parts" / record["oomp_id"]
        kit = root / "output" / f"basic_set_{mounting}"
        leaf = navigation
        for level in range(1, 10):
            segment = record[f"taxonomy_{level}"]
            branches.setdefault(leaf, set()).add(segment)
            leaf = leaf / segment
        leaf.mkdir(parents=True, exist_ok=True)
        if copy_stls:
            shutil.copyfile(canonical / "3dpr.stl", leaf / "3dpr.stl")
            if not cmp(canonical / "3dpr.stl", leaf / "3dpr.stl", shallow=False):
                raise OSError(f"Navigation STL differs for {record['oomp_id']}")
        write_page(leaf / "oomp_id.txt", [record["oomp_id"]])
        if driven.get((d.get("drive"), kind)) == record:
            for folder in (canonical, leaf):
                driven_part_page(root=root, folder=folder, canonical=canonical, record=record, parts=driven)
            continue
        example = examples[d["size"], d["fastener_type"]]
        pair = pairs[mounting, d["size"], d["fastener_type"]]
        adapter = pair["adapter"]
        mate = pair["cap" if kind == "adapter" else "adapter"]
        title = f"{example['label']} {kind} · {mountings[mounting]['title']}"
        for folder in (canonical, leaf):

            def ref(path):
                return link(folder, path)

            view = root / "parts" / adapter["oomp_id"] / "installation.png"
            downloads = (
                f"[Print this {kind}](3dpr.stl) · [Matching {mate['taxonomy_4']}]({ref(root / 'parts' / mate['oomp_id'])})"
                f" · [{kit_count}-piece print set]({ref(kit / 'working.3mf')})"
            )
            lines = [
                f"# {title}",
                "",
                assembly_files(folder, kit),
                "",
                f"![Opposite faces of the printed part]({ref(canonical / 'studio.png')})",
                "",
                f"Outside diameter **{d['diameter']:g} mm** · overall height **{d['depth']:g} mm**.",
                "",
                downloads,
                "",
                "## Parts",
                "",
                render_part_print_summary(canonical, folder, root),
                "",
            ]
            if d.get("overhang"):
                lines.extend(["Print with the nut pocket on the bed. Two bridge layers step the hex pocket down to the screw bore.", ""])
            lines.extend(["## Assembly", ""])
            steps = assembly_steps(details=adapter["oobb_details"], example=example)
            lines.extend(f"{i}. {step}" for i, step in enumerate(steps, 1))
            if d["fastener_type"] == "confirmat":
                lines.extend([
                    "",
                    "The 40, 50 and 70 mm OOMP M7 Confirmat screws share this 120° seat. The illustration uses the 50 mm screw.",
                    "",
                    f"[View the M7 contact sheet]({ref(root / 'output/confirmat_m7/contact_sheet.png')})",
                ])
            if "fit_note" in example:
                lines.extend(["", example["fit_note"]])
            if "retailer" in example:
                lines.extend(["", f"[Screwfix example]({example['retailer']}) · [Tite-Fix head dimensions]({example['manufacturer']})"])
            if d["fastener_type"] == "countersunk":
                lines.extend(["", f"[Print the flat M3 backing adapter]({ref(backing_folder / '3dpr.stl')})."])
            if "bolt_head_seat" in example:
                lines.extend([
                    "", "## Using an M6 hex-head bolt", "", example["bolt_head_seat"], "",
                    f"![M6 bolt head above and seated in the nut adapter]({ref(view.with_name('bolt_head.png'))})",
                ])
            lines.extend(
                [
                    "",
                    f"![Exploded installation with full-detail {example['label']} hardware]({ref(view)})",
                    "",
                    "The black flange rests on the teal plate. The yellow cap covers the exposed flange. "
                    "The same fastener takes the same cap in either mounting version.",
                    "",
                    f"[Hardware record]({hardware_link(example['hardware'])}) · [Set guide]({ref(kit)}) · [Canonical part]({ref(canonical)})",
                    "",
                    NOTICE + " Physical fit has not been tested.",
                    "",
                    f"OOMP ID `{record['oomp_id']}`",
                ]
            )
            write_part_readme(root=root, folder=folder, canonical=canonical, record=record, lines=lines)

    for branch, children in branches.items():
        crumbs = branch.relative_to(navigation).parts
        path_label = " / ".join(taxonomy_label(word) for word in crumbs)
        lines = [f"# {path_label or PROJECT_TITLE}", "", "Choose a category to see the available parts.", ""]
        if crumbs[-2:] == ("m6", "nut"):
            lines.extend(["This pocket accepts an M6 hex nut or an M6 hex-head bolt measuring 10 mm across the flats. The same cap covers either.", ""])
        for child in sorted(children):
            lines.append(f"- [{taxonomy_label(child)}]({child}/)")
        if crumbs:
            lines.extend(["", "[Up one category](../)"])
        lines.extend(["", f"[Project and print sets]({link(branch, root)})"])
        write_page(branch / "README.md", lines)

    root_lines = [
        "# " + PROJECT_TITLE,
        "",
        "These printable adapters seat a countersunk screw, wood screw or hex nut on an OOBB part. "
        "Most adapters take a 14 mm cap that follows the width of a single OOBB strip. The larger Screw-Tite head takes a 16 mm cap.",
        "",
        "Adapted from the [original hardware screw and nut adapters](https://github.com/oomlout/oomlout_oobb_hardware_screw_nut_adapter) by [Oomlout](https://github.com/oomlout).",
        "",
        "**To flat** · " + assembly_files(root, root / "output/basic_set_to_flat"),
        "",
        "**To M6** · " + assembly_files(root, root / "output/basic_set_to_m6"),
        "",
        "**Driven caps** · " + assembly_files(root, root / "output/driven_caps"),
        "",
        "[<img src=\"output/basic_set_to_m6/exploded.png\" width=\"410\" alt=\"Exploded screw and bolt installations on a 3 × 3 plate\">](output/basic_set_to_m6/)",
        "",
        "[Browse by part and size](navigation_oobb/) · [Print summary](output/main/) · [Hardware models](source_file/) · "
        "[AI notes and build workflow](README_AI.md) · [Part definitions](config/part_details/README.md)",
        "",
        "This is an entirely AI-generated coding project. The source is largely unreadable by humans. "
        "Usable generated files are included so others can use their own AI tools to modify and regenerate the design.",
        "",
        NOTICE + " Physical fit has not been tested.",
        "",
        "## Choose a print set",
        "",
        f"Each editable Bambu Studio project contains {copies} adapters and {copies} matching caps for each of the {len(examples)} fastener styles. "
        "Both use the default P1S 0.4 mm profile and yellow PLA in slot 3. The illustrations use colour to distinguish the parts.",
        "",
        "| Mounting | When to use it | Files |",
        "| --- | --- | --- |",
    ]
    for mounting, spec in mountings.items():
        kit = root / "output" / f"basic_set_{mounting}"
        route = link(root, kit)
        root_lines.append(
            f"| [![{spec['title']} installation]({route}assembled.png)]({route}) **[{spec['title']}]({route})** "
            f"| {spec['description']} | [P1S plate]({route}working.3mf) · [Illustrated guide]({route}#assembly) · "
            f"[Viewer]({viewer_url(mounting)}) · [PDF]({route}assembly/assembly_instructions.pdf) |"
        )
        lines = [
            f"# {spec['title']} · basic set",
            "",
            spec["description"],
            "",
            assembly_files(kit, kit),
            "",
            f"![Covered joint, seated screw and M6 nut on a teal 3 × 3 OOBB plate](assembled.png)",
            "",
            "![Exploded screw and bolt assemblies](exploded.png)",
            "",
            "Left: M3 countersunk screw with a second black adapter holding the M3 nut behind the plate. Right: M6 nut seated in its adapter, with the bolt entering from below.",
            "",
            f"[Open the {kit_count}-piece P1S project](working.3mf) · [Assembly booklet (PDF)](assembly/assembly_instructions.pdf) · "
            f"[Open assembly viewer]({viewer_url(mounting)})",
            "",
            f"The plate contains {copies} adapters and {copies} caps for each row below, all assigned to yellow PLA in slot 3. To recolour one piece in Bambu Studio, open **Prepare → Objects**, select its numbered copy and choose a slot in the filament column. "
            "Flanges are 12 mm across and caps are 14 mm across for most rows. The 6 mm Screw-Tite pair measures 14 mm and 16 mm. "
            "Adapter height includes any locating sleeve. Cap height includes the 1 mm roof.",
            "",
            "| Fastener | Adapter height | Cap height |",
            "| --- | ---: | ---: |",
        ]
        for (size, fastener), example in examples.items():
            pair = pairs[mounting, size, fastener]
            columns = []
            for kind in ("adapter", "cap"):
                r = pair[kind]
                columns.append(f"[{r['oobb_details']['depth']:g} mm]({link(kit,root/'parts'/r['oomp_id'])})")
            fastener_label = "M6 hex nut or hex-head bolt" if "bolt_head_seat" in example else example["label"]
            lines.append(f"| {fastener_label} | " + " | ".join(columns) + " |")
        lines.extend(
            [
                "",
                "## Assembly",
                "",
                "The worked example uses an M3 × 10 mm countersunk screw and a nut captured in a flat M3 nut adapter behind a 3 mm plate.",
                "",
            ]
        )
        if mounting == "to_m6":
            lines[lines.index("## Assembly"):lines.index("## Assembly")] = [
                "The [40-piece mini set](working_mini.3mf) uses yellow PLA in slot 3. It includes the M3 countersunk, M3 nut, M6 nut and M3.5 wood screw pairs.",
                "",
            ]
        backing_note = ("Use one from this set." if mounting == "to_flat" else
                        "Print this extra flat adapter for the back. Two opposed locating sleeves would meet inside the 3 mm plate.")
        lines.extend([f"[Flat M3 nut adapter STL]({link(kit, backing_folder / '3dpr.stl')}). {backing_note}", ""])
        front = pairs[mounting, "m3", "countersunk"]
        step_parts = {
            1: backing_folder,
            2: root / "parts" / front["adapter"]["oomp_id"],
            4: root / "parts" / front["cap"]["oomp_id"],
        }
        for n, (heading, action) in enumerate(example_steps(mounting=mounting), 1):
            if n in step_parts:
                part = step_parts[n]
                piece, = json.loads((part / "pieces.json").read_bytes())
                code = piece["links"]["a"].rsplit("/", 1)[1]
                action += f" [Piece {code}]({link(kit, part / piece['folder'])})"
            lines.extend([f"**{n}. {heading}.** {action}", "", f"[![{heading}](assembly/step_{n}.png)](assembly/step_{n}.png)", ""])
        lines.extend([
            "[Parts list](assembly/parts.csv) · [Assembly manifest](assembly/assembly_manifest.json) · [Plate contents and slice checks](plates.yaml)",
            "",
        ])
        lines.extend(["## Other fasteners", ""])
        for (size, fastener), example in examples.items():
            if fastener != "countersunk":
                pair = pairs[mounting, size, fastener]
                r = pair["adapter"]
                target = root / "parts" / r["oomp_id"]
                lines.extend(
                    [
                        f"### {example['label']}",
                        "",
                        example["seat"],
                        "",
                        f"[![{example['label']} installation]({link(kit,target/'installation.png')})]({link(kit,target)})",
                        "",
                    ]
                )
                if fastener == "confirmat":
                    lines.extend([example["fit_note"], "", "[M7 contact sheet](../confirmat_m7/contact_sheet.png)", ""])
                if "bolt_head_seat" in example:
                    lines.extend([
                        "#### Capturing the bolt head", "", example["bolt_head_seat"], "",
                        f"![M6 hex-head bolt exploded and seated]({link(kit, target/'bolt_head.png')})", "",
                    ])
        lines.extend(
            [
                "## Print and fit",
                "",
                "Print the supplied orientations. Print caps closed face down and M3 and M6 nut adapters pocket down. Locating sleeves point up.",
                "",
                "The 14 mm cap tapers from 12.15 mm at the mouth to 11.85 mm below the roof. The 16 mm cap for the 6 mm Screw-Tite tapers from 14.15 mm to 13.85 mm. Try one pair with your filament before printing the whole plate. "
                "The M6 nut pocket leaves about 0.09 mm of plastic at its six corners. Inspect these points after printing.",
                "",
                NOTICE + " Physical fit has not been tested.",
                "",
                f"[Project catalogue]({link(kit,root)})",
            ]
        )
        write_generated_readme(kit / "README.md", lines)

    if driven:
        driven_catalogue(root=root, parts=driven)
    root_lines.extend([
        "",
        "## 3D Print",
        "",
        "[Print summary](output/main/README.md) · [Combined 3MF files](output/main/)",
        "",
    ])
    root_lines.extend(basic_cap_gallery(
        root=root,
        pairs=pairs,
        examples=examples,
        mountings=mountings,
    ))
    if ("m7", "confirmat") in examples:
        root_lines.extend([
            "**M7 Confirmat** · [Contact sheet](output/confirmat_m7/contact_sheet.png) · "
            "The 40, 50 and 70 mm OOMP models share a 10 mm head. Both sets include the same flat pair. "
            "Use a 7.4 mm clearance hole in the plate, including for the To M6 set.",
            "",
        ])
    fan_screw = ("m5", "self_tapping_countersunk")
    if fan_screw in examples:
        root_lines.extend([
            "The M5 × 10 mm self-tapping PC fan screw uses a 12 mm adapter and a 14 mm cap.",
            "",
        ])
        fan_parts = set()
        for mounting in mountings:
            pair = pairs[(mounting,) + fan_screw]
            fan_parts.update(record["oomp_id"] for record in pair.values())
        root_lines.extend(combined_print_links(
            root=root, part_ids=fan_parts, label="Open the P1S project with fan-screw parts",
        ))
    screw_tite_parts = set()
    for size in ("m5", "m6"):
        for mounting in mountings:
            pair = pairs[mounting, size, "screw_wood"]
            screw_tite_parts.update(record["oomp_id"] for record in pair.values())
    if screw_tite_parts:
        root_lines.extend(combined_print_links(
            root=root, part_ids=screw_tite_parts, label="Open the P1S project with Screw-Tite parts",
        ))
    if driven:
        root_lines.extend([
            "### Driven caps",
            "",
            "Each driven cap 3MF includes a flat M3 countersunk adapter. Both pieces use yellow PLA in slot 3.",
            "",
            "These 30 mm caps fit adapters with a 12 mm flange. Use the dedicated 16 mm cap for the 6 mm Screw-Tite adapter. Each driven cap has a matching 50 mm driver.",
            "",
            "[![Phillips button head, fluted hex socket head and septalobe button head](output/driven_caps/drive_profiles.png)](output/driven_caps/)",
            "",
            "| Style | Cap | Matching driver |",
            "| --- | --- | --- |",
        ])
        for drive in ("phillips", "hex", "septalobe"):
            cap = driven[drive, "cap"]
            driver = driven[drive, "driver"]
            cap_folder = root / "parts" / cap["oomp_id"]
            driver_folder = root / "parts" / driver["oomp_id"]
            head = taxonomy_label(cap["oobb_details"]["head"]).lower()
            root_lines.append(
                f"| {cap['oobb_details']['drive_label']} {head} | "
                f"[Cap files]({link(root, cap_folder)}) | [Driver files]({link(root, driver_folder)}) |"
            )
        insert_folder = root / "parts" / driven[None, "driver_insert"]["oomp_id"]
        root_lines.extend([
            "",
            f"[Shared M6 bolt insert]({link(root, insert_folder)}) · [Illustrated driven cap guide](output/driven_caps/)",
            "",
        ])
    root_lines.extend([
        "## Assembly",
        "",
        "Choose a mounting style for its complete illustrated guide.",
        "",
        "| Mounting | Assembly viewer | Booklet |",
        "| --- | --- | --- |",
    ])
    for mounting, spec in mountings.items():
        kit = root / "output" / f"basic_set_{mounting}"
        root_lines.append(
            f"| [{spec['title']}]({link(root, kit)}) | "
            f"[Open viewer]({viewer_url(mounting)}) | "
            f"[PDF]({link(root, kit / 'assembly/assembly_instructions.pdf')}) |"
        )
    write_generated_readme(root / "README.md", root_lines)
