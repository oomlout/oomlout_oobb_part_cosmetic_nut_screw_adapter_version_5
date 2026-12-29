"""Lay out the Confirmat reference sheet using the production Blender views."""

from io import BytesIO
from pathlib import Path

import fitz
from reportlab.pdfgen.canvas import Canvas


def main(**kwargs):
    root = Path(kwargs.get("root", Path(__file__).resolve().parent))
    records = kwargs["records"]
    scale = kwargs.get("sheet_scale", 2)
    pair = {
        row["taxonomy_4"]: row
        for row in records
        if (row["taxonomy_5"], row["taxonomy_6"], row["taxonomy_9"]) == ("m7", "confirmat", "to_flat")
    }
    adapter = root / "parts" / pair["adapter"]["oomp_id"]
    cap = root / "parts" / pair["cap"]["oomp_id"]
    a = pair["adapter"]["oobb_details"]
    c = pair["cap"]["oobb_details"]
    spec = pair["adapter"]["references"]
    example = pair["adapter"]["usage"]
    output = root / "output/confirmat_m7/contact_sheet.png"
    output.parent.mkdir(exist_ok=True, parents=True)
    stream = BytesIO()
    sheet = Canvas(stream, pagesize=(960, 630), invariant=True)
    ink = "#17282C"
    teal = "#006D70"
    grey = "#405559"

    def label(x, y, text, size=11, colour=ink, bold=False):
        sheet.setFillColor(colour)
        sheet.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        sheet.drawString(x, y, text)

    def panel(file, x, y, number, heading, note, tall=False):
        sheet.saveState()
        height = 392 if tall else 169
        frame = sheet.beginPath()
        frame.rect(x, y + 49, 290, height)
        sheet.clipPath(frame, stroke=0)
        width = 326 if tall else 290
        sheet.drawImage(str(file), x + (290 - width) / 2, y + 49, width, height,
                        preserveAspectRatio=True, anchor="c")
        sheet.restoreState()
        label(x, y + 28, number, 12, teal, True)
        label(x + 23, y + 28, heading, 14, ink, True)
        label(x, y + 11, note, 11, grey)

    sheet.setFillColor("#FEC600")
    sheet.rect(27, 579, 7, 31, fill=1, stroke=0)
    label(45, 597, "OOBB    /    COSMETIC FASTENERS", 10, teal, True)
    label(43, 562, "M7 Confirmat adapter and cap", 29, ink, True)
    lengths = "  /  ".join(str(length) for length in spec["lengths_mm"])
    label(643, 591, "SCREW LENGTHS", 10, teal, True)
    label(642, 564, lengths + " mm", 20, ink, True)
    panel(adapter / "studio.png", 27, 316, "01", "Adapter",
          f"Ø{a['diameter']:g} × {a['body_depth']:g} mm    /    {spec['countersink_angle_deg']}° seat    /    Ø{2*a['bore_radius']:g} mm bore")
    panel(cap / "studio.png", 335, 316, "02", "Press-on cap",
          f"Ø{c['diameter']:g} × {c['depth']:g} mm    /    {c['wall_thickness']:g} mm wall and roof")
    panel(adapter / "seated.png", 27, 93, "03", "Screw seated",
          f"Ø{spec['head_diameter_mm']:g} mm head    /    4 mm hex key")
    panel(adapter / "capped.png", 335, 93, "04", "Cap fitted",
          "Press until the rim meets the plate.")
    panel(adapter / "installation.png", 643, 93, "05", "Assembly order",
          f"M7 × {example['screw_length']} mm screw on a 3 × 3 OOBB plate", tall=True)
    sheet.setFillColor(ink)
    sheet.rect(0, 0, 960, 76, stroke=0, fill=1)
    label(27, 45, "PLATE CLEARANCE", 11, "#FEC600", True)
    label(157, 44, f"Use a {2*a['bore_radius']:g} mm hole. Both To flat and To M6 use the same flat adapter without a sleeve.", 13, "#FFFFFF", True)
    label(157, 21, "Pre-drill the board joint separately. Check the fit with your screw before printing a full set.", 12, "#D1E6E6")
    sheet.showPage()
    sheet.save()
    with fitz.open(stream=stream.getvalue(), filetype="pdf") as document:
        document[0].get_pixmap(matrix=fitz.Matrix(scale, scale)).save(str(output))
    return output
