"""One-time: build the blank TAS 17x11 frame and the CAD font from a sample sheet.

    python generator/make_frame.py "Samples/<package>.pdf" <page> [<font package>.pdf]

Writes generator/assets/frame_17x11.pdf (border, title block grid, TAS logo,
fixed title block text) and generator/assets/simplex_iv50.ttf. Everything a job
changes (customer, sheet title, revisions, logo) is left off and drawn per sheet.
Also writes generator/assets/sheets/{CVR,TOC,SYM,TAS}.pdf: those sheets of the sample with
the rotation baked in; the build lifts only their fixed parts.
"""
import sys
from pathlib import Path

import fitz

import settings

ASSETS = Path(__file__).parent / "assets"

# Title block text that is the same on every TAS sheet.
FIXED_TEXT = {
    "PROPRIETARY NOTICE", "(469) 697-5708", "2725 114TH ST,", "GRAND PRAIRIE, TX 75050",
    "DATE", "ENGINEER", "APPROVED BY", "DESCRIPTION", "SCALE", "DRAWING NAME", "SHEET No.",
    "T  A  S  JOB NUMBER:", "TEXAS AUTOMATION SYSTEMS", "REV", "DRAWING NOTES", "CUSTOMER No.", "OF",
    "TEXAS AUTOMATION SYSTEMS, LLC CLAIMS", "PROPRIETARY RIGHTS OF THE MATERIAL",
    "DISCLOSED HEREIN. NEITHER THIS", "DRAWING NOR ANY REPRODUCTION",
    "THEREOF, MAY BE USED TO MANUFACTURE", "SYSTEMS SHOWN HEREON, OR",
    "REPRODUCED WITHOUT THE EXPRESS", "PERMISSION FROM  TEXAS AUTOMATION",
    "SYSTEMS - IN WRITING. TEXAS", "AUTOMATION SYSTEMS RETAINS THE",
    "RIGHT TO DENY REQUESTS FOR ORIGINAL", "FILE FORMATS TO COMPETING ENTITIES.",
}
TITLE_BLOCK_TOP = 690  # display points; everything below is title block


def redraw(shape, path, m):
    for item in path["items"]:
        kind = item[0]
        if kind == "l":
            shape.draw_line(item[1] * m, item[2] * m)
        elif kind == "c":
            shape.draw_bezier(item[1] * m, item[2] * m, item[3] * m, item[4] * m)
        elif kind == "re":
            shape.draw_quad(item[1].quad * m)
        elif kind == "qu":
            shape.draw_quad(item[1] * m)
    shape.finish(
        fill=path.get("fill"), color=path.get("color"), width=path.get("width") or 0,
        even_odd=path.get("even_odd", False), closePath=path.get("closePath", False),
        lineCap=max(path.get("lineCap") or (0,)),  # no lineJoin: PyMuPDF 1.27.2 writes it unformatted
        fill_opacity=path.get("fill_opacity") or 1, stroke_opacity=path.get("stroke_opacity") or 1,
    )


def main(sample, page_no, font_pdf=None):
    src = fitz.open(sample)
    page = src[page_no - 1]
    m = page.rotation_matrix
    out = fitz.open()
    new = out.new_page(width=page.rect.width, height=page.rect.height)  # page.rect is already as displayed
    shape = new.new_shape()
    for path in page.get_drawings():
        r = path["rect"] * m
        border = r.width > 1000 and r.height > 700
        if r.y0 >= TITLE_BLOCK_TOP or border:
            redraw(shape, path, m)
    shape.commit()

    new.insert_font(fontname="tah", fontfile=settings.TITLE_FONT)
    for t in page.get_texttrace():
        s = "".join(chr(c[0]) for c in t["chars"])
        o = fitz.Point(t["chars"][0][2]) * m
        if s in FIXED_TEXT and o.y > TITLE_BLOCK_TOP:
            new.insert_text(o, s, fontname="tah", fontsize=t["size"])
    out.save(ASSETS / "frame_17x11.pdf", garbage=4, deflate=True)

    # CAD lettering: the most complete Simplex subset across the given PDFs.
    best = b""
    for f in [sample] + ([font_pdf] if font_pdf else []):
        d = fitz.open(f)
        for i in range(len(d)):
            for x in d.get_page_fonts(i):
                if "Simplex" in x[3]:
                    buf = d.extract_font(x[0])[3]
                    if len(buf) > len(best):
                        best = buf
    (ASSETS / "simplex_iv50.ttf").write_bytes(best)

    sheets = ASSETS / "sheets"
    sheets.mkdir(exist_ok=True)
    for code, page_no in (("CVR", 1), ("TOC", 2), ("SYM", 3), ("TAS", 4)):
        baked(src, page_no - 1).save(sheets / f"{code}.pdf", garbage=4, deflate=True)
    print("frame, font and fixed sheets written to", ASSETS)


def baked(doc, index):
    """One page of doc as its own document, rotation baked into the content."""
    out = fitz.open()
    out.insert_pdf(doc, from_page=index, to_page=index)
    out[0].remove_rotation()
    return out


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else None)
