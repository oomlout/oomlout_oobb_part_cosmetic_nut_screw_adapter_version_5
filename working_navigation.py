"""Generate the project, print-set and taxonomy pages from the active records."""

import os
import re
import shutil
import sys
from pathlib import Path
from filecmp import cmp

from working_oomp_populate import PROJECT_ID, PROJECT_TITLE, assembly_steps, example_steps, get_mountings, get_usage

NOTICE = "AI-generated CAD images and instructions. Errors possible."
sys.path.insert(0, str(Path(__file__).resolve().parent / "components/print_profiles"))
from print_project_readmes import render_part_print_summary


def viewer_url(mounting):
    return f"https://oomlout.github.io/{PROJECT_ID}/output/basic_set_{mounting}/assembly/assembly_instructions.html"


def link(folder, target):
    path = Path(os.path.relpath(target, folder)).as_posix()
    return path + "/" if target.is_dir() else path


def write_page(path, lines):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def hardware_link(identity):
    repository = (
        "oomp_hardware_screw_version_5"
        if identity.startswith("hardware_screw_")
        else "oomp_hardware_bolt_version_5"
    )
    return f"https://github.com/oomlout/{repository}/tree/main/parts/{identity}"


def taxonomy_label(segment):
    labels = {
        "oobb": "OOBB",
        "m3": "M3",
        "m3_5": "M3.5",
        "m6": "M6",
        "m10": "M10",
        "12_mm_adapter": "12 mm adapter",
        "m6_bolt": "M6 bolt",
        "to_flat": "To flat",
        "to_m6": "To M6",
        "nut": "Hex nut",
        "screw_wood": "Wood screw",
    }
    dimension = re.fullmatch(r"(\d+(?:_\d+)?)_mm_(diameter|depth)", segment)
    if dimension:
        return dimension[1].replace("_", ".") + " mm " + dimension[2]
    return labels.get(segment, segment.replace("_", " ").capitalize())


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
        "![Exploded hex driver, M6 hex-head bolt, insert, fluted cap and adapter on an OOBB plate](exploded.png)",
        "",
        "Print caps and drivers with their large openings on the bed. Print the insert with the M6 head pocket down. "
        "Its stepped rectangular bridge closes the hex pocket in two layers before the circular bolt bore. Use the supplied 0.20 mm print profile.",
        "",
        NOTICE + " Physical fit has not been tested.",
        "",
        f"[Project catalogue]({link(folder, root)})",
    ])
    write_page(folder / "README.md", lines)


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
    write_page(folder / "README.md", lines)


def main(**kwargs):
    root = Path(kwargs.get("root", Path(__file__).parent))
    records = kwargs["records"]
    navigation = root / "navigation_oobb"
    examples = get_usage()
    mountings = get_mountings()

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
            lines = [
                f"# {title}",
                "",
                f"![Opposite faces of the printed part]({ref(canonical / 'studio.png')})",
                "",
                f"Outside diameter **{d['diameter']:g} mm** · overall height **{d['depth']:g} mm**.",
                "",
                f"[Print this {kind}](3dpr.stl) · [Matching {mate['taxonomy_4']}]({ref(root / 'parts' / mate['oomp_id'])}) · [40-piece print set]({ref(kit / 'working.3mf')})",
                "",
                "## Parts",
                "",
                render_part_print_summary(canonical, folder, root),
                "",
                "## Assembly",
                "",
            ]
            steps = assembly_steps(details=adapter["oobb_details"], example=example)
            lines.extend(f"{i}. {step}" for i, step in enumerate(steps, 1))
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
            write_page(folder / "README.md", lines)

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
        "A plain 14 mm cap covers the fastener and follows the width of a single OOBB strip.",
        "",
        f"Project repository: [{PROJECT_ID}](https://github.com/oomlout/{PROJECT_ID}).",
        "",
        "Adapted from [Oomlout’s original hardware screw and nut adapters](https://github.com/oomlout/oomlout_oobb_hardware_screw_nut_adapter).",
        "",
        "This is an entirely AI-generated coding project. The source is largely unreadable by humans. "
        "Usable generated files are included so others can use their own AI tools to modify and regenerate the design.",
        "",
        NOTICE + " Physical fit has not been tested.",
        "",
        "## Choose a print set",
        "",
        "Each editable Bambu Studio project contains five of each of the four adapters and five matching caps per style. "
        "Both use the default P1S 0.4 mm profile and black filament in slot 1. The illustrations use colour to distinguish the parts.",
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
            f"![Covered joint, seated screw and M6 nut on a teal 3 × 3 OOBB plate](assembled.png)",
            "",
            "![Exploded screw and bolt assemblies](exploded.png)",
            "",
            "Left: M3 countersunk screw with a second black adapter holding the M3 nut behind the plate. Right: M6 nut seated in its adapter, with the bolt entering from below.",
            "",
            "[Open the 40-piece P1S project](working.3mf) · [Assembly booklet (PDF)](assembly/assembly_instructions.pdf) · "
            f"[Open assembly viewer]({viewer_url(mounting)})",
            "",
            "The plate contains five adapters and five caps for each row below. To recolour one piece in Bambu Studio, open **Prepare → Objects**, select its numbered copy and choose a slot in the filament column. "
            "Diameters are 12 mm for the flange and 14 mm for the cap. "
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
        backing_note = ("Use one from this set." if mounting == "to_flat" else
                        "Print this extra flat adapter for the back. Two opposed locating sleeves would meet inside the 3 mm plate.")
        lines.extend([f"[Flat M3 nut adapter STL]({link(kit, backing_folder / '3dpr.stl')}). {backing_note}", ""])
        for n, (heading, action) in enumerate(example_steps(mounting=mounting), 1):
            lines.extend([f"**{n}. {heading}.** {action}", "", f"![{heading}](assembly/step_{n}.png)", ""])
        lines.extend(["## Other fasteners", ""])
        for (size, fastener), example in examples.items():
            if fastener != "countersunk":
                r = pairs[mounting, size, fastener]["adapter"]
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
                if "bolt_head_seat" in example:
                    lines.extend([
                        "#### Capturing the bolt head", "", example["bolt_head_seat"], "",
                        f"![M6 hex-head bolt exploded and seated]({link(kit, target/'bolt_head.png')})", "",
                    ])
        lines.extend(
            [
                "## Print and fit",
                "",
                "Print the supplied orientations. The cap prints closed face down. Where an adapter has a sleeve, the flange prints against the bed and the sleeve points up.",
                "",
                "The cap cavity tapers from 12.15 mm at the mouth to 11.85 mm below the roof. Try one pair with your filament before printing the whole plate. "
                "The M6 nut pocket leaves about 0.09 mm of plastic at its six corners. Inspect these points after printing.",
                "",
                NOTICE + " Physical fit has not been tested.",
                "",
                f"[Project catalogue]({link(kit,root)})",
            ]
        )
        write_page(kit / "README.md", lines)

    if driven:
        driven_catalogue(root=root, parts=driven)
    root_lines.extend([
        "",
        "## 3D Print",
        "",
        "[Print summary](output/main/README.md) · [Combined 3MF files](output/main/)",
        "",
    ])
    if driven:
        root_lines.extend([
            "### Driven caps",
            "",
            "These 30 mm caps press onto the same 12 mm adapters. Each has a matching 50 mm driver.",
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
    write_page(root / "README.md", root_lines)
