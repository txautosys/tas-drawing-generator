"""One 17x11 sheet: the TAS frame, the title block, line references, and drawing primitives.

Coordinates are PDF points on the sheet as displayed: x right, y down, 1224 x 792.
Text is placed by the top of its box, which is how the sample sheets were measured.
"""
import math
from pathlib import Path

import fitz

import settings

ASSETS = Path(__file__).parent / "assets"
CAD_FONT = (ASSETS / "simplex_iv50.ttf").read_bytes()
TITLE_FONT = settings.TITLE_FONT
_cad = fitz.Font(fontbuffer=CAD_FONT)
_title = fitz.Font(fontfile=TITLE_FONT)
CAD_ASCENT = 0.761   # measured: top of text box to baseline, as a fraction of size
LINE_WIDTH = 0.72
OBLIQUE = math.tan(math.radians(15))

# Line references: 45 rungs, 0.2" apart.
def Y(line):
    return 28.9 + 14.4 * line


class Sheet:
    def __init__(self, doc):
        frame = fitz.open(ASSETS / "frame_17x11.pdf")
        self.page = doc.new_page(width=1224, height=792)
        # fonts before the frame: inserted after, "tah" resolves to the frame's copy and garbles
        self.page.insert_font(fontname="cad", fontbuffer=CAD_FONT)
        self.page.insert_font(fontname="tah", fontfile=TITLE_FONT)
        self.page.show_pdf_page(self.page.rect, frame, 0)
        self.shape = self.page.new_shape()

    # ---- primitives -------------------------------------------------------
    def line(self, *pts, dashed=False):
        for a, b in zip(pts, pts[1:]):
            self.shape.draw_line(a, b)
        self.shape.finish(color=(0, 0, 0), width=LINE_WIDTH, lineCap=1, closePath=False,
                          dashes="[4.5 2.25] 0" if dashed else None)

    def circle(self, c, r, fill=False):
        self.shape.draw_circle(c, r)
        self.shape.finish(color=(0, 0, 0), width=LINE_WIDTH, fill=(0, 0, 0) if fill else None)

    def rect(self, x0, y0, x1, y1):
        self.shape.draw_rect(fitz.Rect(x0, y0, x1, y1))
        self.shape.finish(color=(0, 0, 0), width=LINE_WIDTH)

    def bezier(self, p0, p1, p2, p3):
        self.shape.draw_bezier(p0, p1, p2, p3)
        self.shape.finish(color=(0, 0, 0), width=LINE_WIDTH, closePath=False)

    def text(self, s, x, top, size=4.86, align="l", angle=0.0, font="cad"):
        """Place text by the top-left (align l), top-centre (c) or top-right (r) of its box.

        angle rotates about the start of the baseline, degrees, positive = counter-clockwise.
        """
        s = str(s)
        f = _cad if font == "cad" else _title
        if font == "cad" and any(not _cad.has_glyph(ord(ch)) for ch in s if ch != " "):
            font, f = "tah", _title  # glyph missing from the CAD subset
        w = f.text_length(s, fontsize=size)
        x0 = x - (w / 2 if align == "c" else w if align == "r" else 0)
        base = fitz.Point(x0, top + CAD_ASCENT * size)
        morph = None
        if angle:
            morph = (base, fitz.Matrix(angle))  # y runs down: positive turns counter-clockwise on the sheet
        self.page.insert_text(base, s, fontname=font, fontsize=size, morph=morph)

    def width(self, s, size=4.86):
        return _cad.text_length(str(s), fontsize=size)

    def text_centred(self, s, cx, cy, size, angle):
        """Text centred on (cx, cy) and turned by angle, as for a rating inside a tilted symbol."""
        w = _cad.text_length(s, fontsize=size)
        h = 0.72 * size                      # cap height of the CAD font
        a = math.radians(angle)
        u = fitz.Point(math.cos(a), -math.sin(a))   # along the text, y running down
        n = fitz.Point(-math.sin(a), -math.cos(a))  # towards the top of the letters
        base = fitz.Point(cx, cy) - u * (w / 2) - n * (h / 2)
        self.page.insert_text(base, s, fontname="cad", fontsize=size, morph=(base, fitz.Matrix(angle)))

    def vtext(self, s, x0, ymid, size=4.61):
        """Text reading bottom to top, its box starting at x0 and centred on ymid."""
        w = _cad.text_length(s, fontsize=size)
        base = fitz.Point(x0 + CAD_ASCENT * size, ymid + w / 2)
        self.page.insert_text(base, s, fontname="cad", fontsize=size, rotate=90)

    def title_text(self, s, x, baseline, size, align="l", italic=False):
        w = _title.text_length(s, fontsize=size)
        x0 = x - (w / 2 if align == "c" else w if align == "r" else 0)
        o = fitz.Point(x0, baseline)
        morph = (o, fitz.Matrix(1, 0, OBLIQUE, 1, 0, 0)) if italic else None    # leans right
        self.page.insert_text(o, s, fontname="tah", fontsize=size, morph=morph)

    # ---- frame content ------------------------------------------------------
    def line_refs(self, sheet_no):
        for n in range(1, 46):
            self.text(f"{sheet_no}{n:02d}", 43.3, Y(n) - 1.9, align="r")

    def title_block(self, job, revisions, sheet_title, drawing_name, sheet_index, sheet_total):
        t = self.title_text
        t(job["Customer"], 1071.3, 713.0, 8.91, "c", italic=True)
        t(job["Facility"], 1071.3, 724.0, 8.91, "c", italic=True)
        t(job["Panel"], 1071.3, 737.5, 8.91, "c", italic=True)
        t(sheet_title, 1071.3, 748.4, 8.91, "c", italic=True)
        t(drawing_name, 1036.6, 770.9, 8.91, italic=True)
        t(str(sheet_index), 1002.8, 770.9, 8.91, "r", italic=True)       # the frame prints OF at 1006.6 to 1016.3: a gap each side
        t(str(sheet_total), 1018.8, 770.9, 8.91, italic=True)
        t(job["Status"], 126.5, 772.3, 8.91, "c", italic=True)
        t(job["Job Number"], 341.8, 771.3, 6.19, "c")
        if job.get("Customer No"):
            t(job["Customer No"], 893.0, 771.1, 6.19, "c")
        for i, rev in enumerate(revisions[:6]):
            b = 717.8 + 9.0 * i
            t(rev["Rev"], 486.6, b, 6.19, "c")
            t(rev["Date"], 521.7, b, 6.19, "c")
            t(rev["Engineer"], 564.9, b, 6.19, "c")
            t(rev["Description"], 590.1, b, 6.19)
            t(rev["Approved"], 786.0, b, 6.19, "c")
        if job.get("Logo"):
            self.page.insert_image(fitz.Rect(810.6, 706.4, 934.8, 759.7), filename=str(job["Logo"]),
                                   keep_proportion=True)

    def flush(self):
        """Put the line work drawn so far on the page, so text written next lands on top of it
        (text goes straight to the page; line work waits for the shape to be committed)."""
        self.shape.commit()
        self.shape = self.page.new_shape()

    def finish(self):
        self.shape.commit()
