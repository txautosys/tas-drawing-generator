"""Overlay generated sheets on the original package, sheet by sheet.

    python generator/compare.py <generated.pdf> <original package.pdf> [dpi]

Matches sheets by drawing name. Writes "<generated> overlay.pdf": the original in red,
the generated sheet in blue, black where they agree. Prints, per sheet, how much of each
drawing's ink the other covers (within 1 pt), drawing area only.
"""
import re
import sys
from pathlib import Path

import fitz
import numpy as np

DRAWING_AREA_BOTTOM = 700  # points; the title block starts below
NAME = re.compile(r"TAS-W\d+-[A-Z0-9_]+-\d{4}")
HYPHENS = str.maketrans({0x2010: "-", 0x2011: "-", 0xAD: "-"})  # inserted hyphens extract oddly


def ink(page, dpi):
    pix = page.get_pixmap(dpi=dpi, colorspace=fitz.csGRAY)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
    return a < 160


def grow(mask, r):
    out = mask.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out |= np.roll(np.roll(mask, dy, 0), dx, 1)
    return out


def names(doc):
    found = {}
    for i, p in enumerate(doc):
        m = NAME.findall(p.get_text().translate(HYPHENS))
        if m:
            found[m[-1]] = i
    return found


def main(gen_path, orig_path, dpi=100):
    gen, orig = fitz.open(gen_path), fitz.open(orig_path)
    orig_names = names(orig)
    out = fitz.open()
    tol = max(1, round(dpi / 72))
    print(f"{'sheet':28} original covered   generated covered")
    for name, gi in names(gen).items():
        oi = orig_names.get(name)
        if oi is None:
            print(f"{name:28} no matching sheet in the original")
            continue
        a, b = ink(orig[oi], dpi), ink(gen[gi], dpi)
        h, w = min(a.shape[0], b.shape[0]), min(a.shape[1], b.shape[1])
        a, b = a[:h, :w], b[:h, :w]
        area = int(DRAWING_AREA_BOTTOM * dpi / 72)   # score the drawing, not the title block
        aa, bb = a[:area], b[:area]
        a_cov = (aa & grow(bb, tol)).sum() / max(aa.sum(), 1)
        b_cov = (bb & grow(aa, tol)).sum() / max(bb.sum(), 1)
        print(f"{name:28} {a_cov:15.1%} {b_cov:19.1%}")
        img = np.full((h, w, 3), 255, np.uint8)
        img[a & ~b] = (220, 30, 30)
        img[b & ~a] = (30, 80, 230)
        img[a & b] = (0, 0, 0)
        pix = fitz.Pixmap(fitz.csRGB, w, h, img.tobytes(), False)
        page = out.new_page(width=1224, height=792)
        page.insert_image(page.rect, pixmap=pix)
        page.insert_text((30, 14), f"{name}   red = original only   blue = generated only   black = both",
                         fontsize=8, color=(0, 0, 0))
    if not len(out):
        print("no sheets matched")
        return 1
    dest = Path(gen_path).with_name(Path(gen_path).stem + " overlay.pdf")
    out.save(dest, garbage=4, deflate=True)
    print("overlay ->", dest)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 100))
