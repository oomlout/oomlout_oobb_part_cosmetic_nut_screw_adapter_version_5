"""Build the two assembly books and their offline page viewers from the same CAD."""

import base64
import csv
import hashlib
import json
from io import BytesIO
from pathlib import Path
import xml.etree.ElementTree as ET

import fitz
import yaml
from components.assembly_book_pages import page_plan
from oomp_labels import printed_codes
from working_printed_pieces import book_part
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfgen.canvas import Canvas

from working_oomp_populate import PROJECT_ID, PROJECT_TITLE, example_steps, get_mountings, get_usage
from working_navigation import hardware_link, write_page


def source_catalogue(**kwargs):
    root = kwargs["root"]
    source = root / "source_file"
    files = sorted(source.glob("*/parts/*/three_d_model/model_full.glb"))
    files.extend(source.glob("*/parts/*/3dpr_solidcraft.stl"))
    lines = [
        "# Source models",
        "",
        "The illustrations use the full-detail GLBs from the OOMP screw and bolt catalogues, including the modelled threads and drive recesses. "
        "The mounting plate is the production 3 × 3 × 3 mm-depth OOBB plate. The wood-screw view includes an illustrative timber block.",
        "",
        "| Catalogue record | Retained source | SHA-256 |",
        "| --- | --- | --- |",
    ]
    for file in files:
        path = file.relative_to(source)
        repo, _, identity = path.parts[:3]
        url = f"https://github.com/oomlout/{repo}/tree/main/parts/{identity}"
        lines.append(
            f"| [{identity}]({url}) | [{file.name}]({path.as_posix()}) | `{hashlib.sha256(file.read_bytes()).hexdigest()}` |"
        )
    for filename, provenance in [
        ("default.3mf", "three_d_printing_base/default.3mf"),
        (
            "assembly_page_viewer.html",
            "Adapted from oomlout_oobb_version_5/presentation/templates/assembly_page_viewer.html",
        ),
        (
            "oomlout-LOGO-unshaded-vector.svg",
            "oomlout_media/logos/logo_vector_unshaded/oomlout-LOGO-unshaded-vector.svg",
        ),
    ]:
        lines.append(
            f"| {provenance} | [{filename}]({filename}) | `{hashlib.sha256((source/filename).read_bytes()).hexdigest()}` |"
        )
    lines.extend([
        "",
        "[Catalogue labels](hardware_labels.yaml) retain the original hardware IDs, MD5 values and first four BIP39 words. "
        "Screw-Tite catalogue IDs end in uppercase FY. Their published folder names use lowercase fy.",
    ])
    write_page(source / "README.md", lines)


def inventory_item(**kwargs):
    label = kwargs["label"]
    identity = kwargs["identity"]
    external = kwargs.get("external")
    folder = kwargs.get("folder")
    project = kwargs.get("project", f"https://github.com/oomlout/{PROJECT_ID}")
    if folder:
        row, = json.loads((folder / "pieces.json").read_bytes())
        item = book_part(row, project)
        identity = item["id"]
        links = item["links"]
        url = item["identity_source"]
    else:
        alpha, phrase = printed_codes(external)
        links = {
            "a": f"https://oom.lt/a/{alpha}",
            "bip": f"https://oom.lt/bip/{phrase}",
            "md5": "https://oom.lt/md5/" + external["md5"][:6],
            "oomp": f"https://oom.lt/oomp/{identity}",
        }
        url = external["url"]
    return {
        "name": label,
        "quantity": 1,
        "id": identity,
        "md5_6_alpha": links["a"].rsplit("/", 1)[1],
        "source": url,
        "alpha_url": links["a"],
        "bip39_url": links["bip"],
        "md5_url": links["md5"],
        "oomp_url": links["oomp"],
    }


def book(**kwargs):
    root = kwargs["root"]
    records = kwargs["records"]
    mounting = kwargs["mounting"]
    title = get_mountings()[mounting]["title"]
    kit = root / "output" / ("basic_set_" + mounting)
    folder = kit / "assembly"
    pdf = folder / "assembly_instructions.pdf"
    width, height = landscape(A4)
    c = Canvas(str(pdf), pagesize=(width, height), invariant=True)
    c.setTitle(f"{PROJECT_TITLE} | {title}")
    c.setAuthor("Oomlout")
    examples = get_usage(records=records)
    selected = [r for r in records if r["taxonomy_9"] == mounting]
    folders = {
        (r["taxonomy_5"], r["taxonomy_6"], r["taxonomy_4"]): root / "parts" / r["oomp_id"] for r in selected
    }
    backing = next(
        root / "parts" / record["oomp_id"]
        for record in records
        if (record["taxonomy_9"], record["taxonomy_5"], record["taxonomy_6"], record["taxonomy_4"])
        == ("to_flat", "m3", "nut", "adapter")
    )
    source = root / "source_file"
    hardware = yaml.safe_load((source / "hardware_labels.yaml").read_bytes())
    inventory = []
    thumbnails = []

    def add_print(label, part):
        inventory.append(inventory_item(label=label, identity=part.name, folder=part))
        thumbnails.append(part / "part_1" / "3dpr.png")

    def add_external(label, identity, preview):
        inventory.append(inventory_item(label=label, identity=identity, external=hardware[identity]))
        thumbnails.append(source / "previews" / (preview + ".png"))

    for kind in ("adapter", "cap"):
        add_print("M3 countersunk " + kind, folders["m3", "countersunk", kind])
    add_print("To flat M3 nut adapter", backing)
    add_external("3 x 3 OOBB plate, 3 mm", "oobb_part_plate_basic_3_width_3_height_3_depth", "plate")
    screw_id = examples["m3", "countersunk"]["hardware"]
    add_external("M3 x 10 mm countersunk PZ", screw_id, screw_id)
    add_external("M3 hex nut", "hardware_nut_m3", "hardware_nut_m3")
    logo = ET.parse(source / "oomlout-LOGO-unshaded-vector.svg").getroot()
    path = logo.find(".//{*}path").get("d")
    symbol = "z".join(path.split("z", 3)[:3]) + "z"
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 17.5 10" width="175" height="100"><path fill="black" fill-rule="evenodd" d="{symbol}"/></svg>'
    with fitz.open(stream=svg.encode(), filetype="svg") as doc:
        badge = ImageReader(BytesIO(doc[0].get_pixmap(alpha=True).tobytes("png")))

    def image(file, x, y, w, h):
        c.drawImage(str(file), x, y, w, h, preserveAspectRatio=True, anchor="c", mask="auto")

    def type_line(text, x, y, font="Helvetica", size=13):
        c.setFont(font, size)
        c.drawString(x, y, text)

    def piece_label(row, x, y, size):
        code = row["md5_6_alpha"]
        type_line(code, x, y, "Courier-Bold", size)
        c.linkURL(row["source"], (x, y - 2, x + 0.65 * size * len(code), y + size))

    def paragraph(text, x, y, w, size=13, leading=18):
        for line in simpleSplit(text, "Helvetica", size, w):
            type_line(line, x, y, size=size)
            y -= leading
        return y

    def header(name, page):
        c.setLineWidth(1)
        c.line(28, height - 61, width - 28, height - 61)
        type_line(name, 30, height - 47, "Helvetica-Bold", 24)
        type_line(f"{title}  /  {page:02}", width - 120, height - 44, "Courier", 11)

    def cover_border():
        c.setLineWidth(3)
        c.rect(19, 19, width - 38, height - 38)
        c.drawImage(badge, 40, height - 77, 60, 35, mask="auto")

    cover_border()
    type_line(PROJECT_TITLE, 39, height - 135, "Helvetica-Bold", 30)
    type_line(f"{title} mounting   /   {len(examples)} fastener styles", 41, height - 168, size=20)
    image(kit / "assembled.png", 40, 84, width - 80, height - 270)
    type_line(PROJECT_ID, 40, 57, "Courier", 10)
    c.linkURL(f"https://github.com/oomlout/{PROJECT_ID}", (40, 55, 40 + len(PROJECT_ID) * 6, 67))
    type_line("Assembly booklet   /   editable P1S print set", 40, 39, size=10)
    c.showPage()

    header("Parts and preparation", 2)
    y = height - 101
    for heading, text in [
        ("Choose the mounting", get_mountings()[mounting]["description"]),
        (
            "Print the set",
            "Print caps closed face down, M3 and M6 nut adapters pocket down and locating sleeves up. " +
            ("Print one extra To flat M3 nut adapter for the back of the 3 mm plate. Opposed sleeves would meet inside the hole."
             if mounting == "to_m6" else "Use a flat M3 nut adapter from the set to hold the backing nut."),
        ),
        (
            "Check the joint",
            "Most flanges are 12 mm across and take a 14 mm cap. The 6 mm Screw-Tite flange is 14 mm across and takes a 16 mm cap. Try one pair and check that the cap clears the seated screw.",
        ),
        (
            "Read the illustrations",
            "Teal identifies the 3 × 3 plate, black the adapter and yellow the cap. The basic set uses black filament. Metal threads and drive recesses come from full-detail OOMP hardware models.",
        ),
    ]:
        type_line(heading, 32, y, "Helvetica-Bold", 17)
        y = paragraph(text, 32, y - 21, 393, size=11.5, leading=15) - 18
    image(kit / "exploded.png", 441, 93, width - 472, height - 167)
    paragraph("Left: M3 screw with nut and backing adapter. Right: M6 nut with hex-head bolt.", 449, 77, width - 490, 10, 12)
    paragraph(
        "AI-generated CAD images and instructions. Errors possible. Physical fit has not been tested.",
        32,
        48,
        width - 70,
        10,
    )
    c.showPage()

    header("M3 countersunk assembly", 4)
    steps = example_steps(mounting=mounting)
    additions = ((3, 2, 5), (0,), (4,), (1,))
    panel_w, panel_h = (width - 64) / 2, (height - 94) / 2
    for i, (heading, action) in enumerate(steps):
        x = 28 + (i % 2) * (panel_w + 8)
        y = 20 + (1 - i // 2) * (panel_h + 7)
        c.rect(x, y, panel_w, panel_h)
        type_line(str(i + 1), x + 11, y + panel_h - 25, "Helvetica-Bold", 20)
        type_line(heading, x + 37, y + panel_h - 23, "Helvetica-Bold", 14)
        image(folder / f"step_{i+1}.png", x + 7, y + 48, panel_w - 85, panel_h - 80)
        for j, index in enumerate(additions[i]):
            rail_x, rail_y = x + panel_w - 74, y + panel_h - 82 - j * 50
            image(thumbnails[index], rail_x, rail_y, 64, 39)
            piece_label(inventory[index], rail_x + 8, rail_y - 9, 9)
        paragraph(action, x + 10, y + 34, panel_w - 20, 10, 12)
    c.showPage()

    for page, category, choices in [
        (4, "Hex nut seats", [("m3", "nut"), ("m6", "nut")]),
        (6, "Countersunk seats", [("m3", "countersunk"), ("m3_5", "screw_wood"), ("m5", "self_tapping_countersunk")]),
    ]:
        header(category, page + 2)
        for i, key in enumerate(choices):
            example = examples[key]
            gutter = 22
            w = (width - 58 - (len(choices) - 1) * gutter) / len(choices)
            x = 29 + i * (w + gutter)
            label = "M5 × 10 mm fan screw" if key == ("m5", "self_tapping_countersunk") else example["label"]
            type_line(label, x, height - 94, "Helvetica-Bold", 18)
            image(folders[(*key, "adapter")] / "installation.png", x, 169, w, height - 286)
            y = paragraph(example["seat"], x, 146, w, 11 if len(choices) > 2 else 12, 14)
            if "fit_note" in example:
                paragraph("Check the fit with your actual screw.", x, y - 4, w, 10, 12)
            identity = example["hardware"]
            label = "OOMP  " + printed_codes(hardware[identity])[0]
            type_line(label, x, 43, "Courier-Bold", 11)
            c.linkURL(hardware[identity]["url"], (x, 39, x + 125, 56))
        c.showPage()
        if page == 4:
            example = examples["m6", "nut"]
            header("Capture an M6 bolt head", 7)
            image(folders["m6", "nut", "adapter"] / "bolt_head.png", 30, 43, 415, height - 123)
            type_line("Bolt head in the pocket", 467, height - 126, "Helvetica-Bold", 19)
            y = paragraph(example["bolt_head_seat"], 467, height - 157, 325)
            y = paragraph("The full-detail example uses an M6 × 12 mm hex-head bolt on a 3 mm plate. Its 4 mm head sits inside the 5 mm pocket.", 467, y - 21, 325)
            type_line("Full-detail M6 bolt model", 467, y - 22, "Helvetica", 11)
            c.linkURL(hardware_link(example["bolt_head_example"]), (467, y - 26, 590, y - 10))
            c.showPage()

    header("5. Completed assembly", 5)
    image(folder / "finished.png", 40, 75, width - 80, height - 160)
    paragraph(
        "The cap covers the screw head. The flat M3 nut adapter holds the nut on the reverse side.",
        32,
        42,
        width - 68,
        12,
    )
    c.showPage()

    header("Screw-Tite 2 wood screws", 9)
    for i, size in enumerate(("m5", "m6")):
        x = 29 + i * (width - 48) / 2
        w = (width - 74) / 2
        example = examples[size, "screw_wood"]
        type_line(example["label"], x, height - 94, "Helvetica-Bold", 18)
        image(folders[size, "screw_wood", "adapter"] / "installation.png", x, 163, w, height - 274)
        y = paragraph(example["seat"], x, 141, w, 11, 14)
        paragraph(example["fit_note"], x, y - 5, w, 10, 12)
        type_line("Screwfix example", x, 42, "Helvetica", 11)
        c.linkURL(example["retailer"], (x, 39, x + 105, 56))
    c.showPage()

    header("Parts", 3)
    for group, label in enumerate(("Printed parts and mounting plate", "Purchased hardware")):
        y = 294 if group == 0 else 47
        c.rect(29, y, width - 58, 220)
        type_line(label, 40, y + 194, "Helvetica-Bold", 15)
        indices = range(4) if group == 0 else range(4, len(inventory))
        for j, i in enumerate(indices):
            x = 40 + j * (width - 82) / len(indices)
            image(thumbnails[i], x, y + 50, (width - 112) / len(indices), 133)
            row = inventory[i]
            type_line(row["name"], x, y + 32, "Helvetica-Bold", 12)
            piece_label(row, x, y + 13, 11)
    c.showPage()
    c.setLineWidth(3)
    c.rect(19, 19, width - 38, height - 38)
    c.drawImage(badge, width / 2 - 60, height / 2 - 35, 120, 70, mask="auto")
    c.showPage()
    c.save()
    # Reorder the original reader pages and pad the final signature with useful
    # workshop sheets, retaining the specialised fastener reference pages.
    plan = page_plan(step_count=len(steps))
    # The four fastener reference pages fill one additional booklet signature.
    for i, title_page in enumerate(("Hex nut seats", "M6 bolt head", "Countersunk seats", "Screw-Tite 2 wood screws")):
        plan.insert(5 + i, {
            "kind": "details",
            "title": title_page,
        })
    with fitz.open(pdf) as original:
        reordered = fitz.open()
        for page_number in (0, 1, 8, 2, 6, 3, 4, 5, 7):
            reordered.insert_pdf(original, from_page=page_number, to_page=page_number)
        for spacer in plan:
            if spacer["kind"] != "spacer":
                continue
            title_page = spacer["title"]
            page = reordered.new_page(width=width, height=height)
            page.draw_rect(fitz.Rect(20, 20, width - 20, height - 20), color=(0, 0, 0), width=1.5)
            page.insert_text((38, 52), title_page, fontsize=18, fontname="hebo")
            page.insert_text((38, 72), "Date ____________________    Build revision ____________________", fontsize=9)
            if title_page == "Sketches":
                dots = page.new_shape()
                for x in range(42, int(width - 35), 14):
                    for y in range(95, int(height - 35), 14):
                        dots.draw_circle((x, y), .65)
                dots.finish(color=None, fill=(.7, .7, .7))
                dots.commit()
            else:
                for y in range(100, int(height - 35), 26):
                    page.draw_line((38, y), (width - 38, y), color=(.7, .7, .7), width=.4)
        reordered.insert_pdf(original, from_page=9, to_page=9)
        temporary = folder / "assembly_instructions.pending.pdf"
        reordered.save(temporary, garbage=4, deflate=True)
        reordered.close()
    temporary.replace(pdf)
    with (folder / "parts.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=inventory[0].keys())
        writer.writeheader()
        writer.writerows(inventory)

    images = {}
    slides = []
    labels = {
        "cover": "Cover",
        "details": "Preparation",
        "parts": "Parts",
        "instructions": "Steps 1-4",
        "summary": "Completed assembly",
        "back": "Back cover",
    }
    with fitz.open(pdf) as doc:
        for i, page in enumerate(doc):
            key = f"page-{i+1:02d}"
            pix = page.get_pixmap(matrix=fitz.Matrix(1.6, 1.6))
            images[key] = (
                "data:image/jpeg;base64," + base64.b64encode(pix.tobytes("jpeg", jpg_quality=89)).decode()
            )
            links = []
            for annotation in page.get_links():
                if annotation.get("uri"):
                    r = annotation["from"]
                    links.append(
                        {
                            "url": annotation["uri"],
                            "rect": [r.x0 / width, r.y0 / height, r.width / width, r.height / height],
                        }
                    )
            slides.append(
                {
                    "id": key,
                    "label": plan[i].get("title") or labels[plan[i]["kind"]],
                    "number": i + 1,
                    "image": key,
                    "kind": plan[i]["kind"],
                    "steps": [1, 2, 3, 4] if i == 3 else [],
                    "links": links,
                }
            )
    manifest = {
        "project": PROJECT_ID,
        "mounting": mounting,
        "parts_summary_page": 3,
        "inventory": inventory,
        "introduced_by_step": [[inventory[index]["id"] for index in group] for group in additions],
        "pages": slides,
    }
    (folder / "assembly_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
    )
    payload = {
        "slides": slides,
        "images": images,
        "start": "page-01",
        "layout": "a4-landscape-four-step",
        "paper_mm": [297, 210],
        "step_count": 4,
    }
    template = (source / "assembly_page_viewer.html").read_text(encoding="utf-8")
    html = template.replace("__TITLE__", f"{title} | {PROJECT_TITLE}").replace(
        "__PROJECT_URL__", f"https://github.com/oomlout/{PROJECT_ID}"
    )
    (folder / "assembly_instructions.html").write_text(
        html.replace("__DATA__", json.dumps(payload)), encoding="utf-8"
    )


def main(**kwargs):
    root = Path(kwargs.get("root", Path(__file__).resolve().parent))
    source_catalogue(root=root)
    for mounting in get_mountings():
        book(root=root, records=kwargs["records"], mounting=mounting)
