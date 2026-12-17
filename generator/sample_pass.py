"""Measure a sample package's subpanel layout: ducts, DIN rails, how full each rail is, and the
terminal strips down each vertical rail in order. Feeds standards/samples.md.

    python generator/sample_pass.py "<package>.pdf" <points per inch> [sheet number]

Points per inch is the drawing scale on the SUB sheet: a known dimension (the subpanel width
dimension, a rail-length label) over its drawn length, or a DIN rail's drawn width / 1.40.
The sheet defaults to the one whose drawing name ends -SUB.
"""
import re
import sys

import fitz

RAIL_MAX = 1.6          # in: anything narrower that runs long is a DIN rail; wider is a duct
STRIP = re.compile(r"R0/?S\d+|DIST|TS[ :]|RELAY|(^| )(DI|DO|AI|AO)$")


def sub_page(path, number=None):
    src = fitz.open(path)
    if number is None:
        def name(p):                       # the title block's drawing name is the page's last
            found = re.findall(r"TAS-W\d+-[A-Z0-9_]+-([A-Z0-9]+)", p.get_text().translate({0x2010: 45, 0xAD: 45}))
            return found[-1] if found else ""
        number = next(i + 1 for i, p in enumerate(src) if name(p) == "SUB")
    doc = fitz.open()
    doc.insert_pdf(src, from_page=number - 1, to_page=number - 1)
    page = doc[0]
    page.remove_rotation()
    return doc, page, number


def runs(page, k):
    """Ducts and rails: long rectangles of three or more segments, in inches."""
    found = []
    for d in page.get_drawings():
        r = d["rect"]
        if len(d["items"]) < 3 or r.y1 > 700 or max(r.width, r.height) / k < 6 or min(r.width, r.height) < 8:
            continue
        r = fitz.Rect(r.x0 / k, r.y0 / k, r.x1 / k, r.y1 / k)
        if not any(abs(r.x0 - f.x0) < .05 and abs(r.y0 - f.y0) < .05 and abs(r.x1 - f.x1) < .05
                   and abs(r.y1 - f.y1) < .05 for f in found):
            found.append(r)
    return sorted(found, key=lambda r: (r.y0, r.x0))


def blocks(page, k, rail, horizontal, gap=0.15):
    """Stretches of a rail covered by parts: line work that reaches past the rail's edges.
    Balloons (closed curves) are not parts."""
    a0, a1 = (rail.x0, rail.x1) if horizontal else (rail.y0, rail.y1)
    c0, c1 = (rail.y0, rail.y1) if horizontal else (rail.x0, rail.x1)
    iv = []
    for d in page.get_drawings():
        r = d["rect"]
        if r.y1 > 700 or (all(i[0] == "c" for i in d["items"]) and abs(r.width - r.height) < 2):
            continue
        lo, hi, clo, chi = ((r.x0, r.x1, r.y0, r.y1) if horizontal else (r.y0, r.y1, r.x0, r.x1))
        lo, hi, clo, chi = lo / k, hi / k, clo / k, chi / k
        if hi - lo > 8 or hi - lo < 0.02 or lo < a0 - .1 or hi > a1 + .1:
            continue
        if c0 - 1.5 <= (clo + chi) / 2 <= c1 + 1.5 and (clo < c0 - .2 or chi > c1 + .2):
            iv.append((lo, hi))
    out = []
    for lo, hi in sorted(iv):
        if out and lo <= out[-1][1] + gap:
            out[-1][1] = max(out[-1][1], hi)
        else:
            out.append([lo, hi])
    return [(round(a - a0, 1), round(b - a0, 1)) for a, b in out]


def main(path, k, number=None):
    k = float(k)
    doc, page, number = sub_page(path, int(number) if number else None)
    lines = []
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            t = " ".join(s["text"] for s in ln["spans"]).strip()
            x0, y0, x1, y1 = ln["bbox"]
            lines.append((t, (x0 + x1) / 2 / k, (y0 + y1) / 2 / k))
    rs = runs(page, k)
    left, top = min(r.x0 for r in rs), min(r.y0 for r in rs)
    print(f"sheet {number}, {k} pt/in; positions from the top-left duct corner")
    for r in rs:
        horizontal = r.width > r.height
        width, length = min(r.width, r.height), max(r.width, r.height)
        where = f"x {r.x0 - left:4.1f}-{r.x1 - left:4.1f}  y {r.y0 - top:4.1f}-{r.y1 - top:4.1f}"
        if width >= RAIL_MAX:
            print(f"  {'H' if horizontal else 'V'} duct {width:.2f} x {length:.1f}  {where}")
            continue
        bl = [b for b in blocks(page, k, r, horizontal) if b[1] - b[0] > 0.05]
        used = sum(b - a for a, b in bl)
        end = bl[-1][1] if bl else 0
        print(f"  {'H' if horizontal else 'V'} RAIL {length:.1f}  {where}  parts {used:.1f} in "
              f"({100 * used / length:.0f}%), free after last part {length - end:.1f} in")
        print(f"      blocks {bl}")
        if not horizontal:
            labels = sorted((round(y - r.y0, 1), t) for t, x, y in lines
                            if r.x0 - 1.6 <= x <= r.x1 + 1.6 and r.y0 <= y <= r.y1 and STRIP.search(t)
                            and not re.match(r"FU-", t))
            print(f"      strips {labels}")
        else:
            names = [t for t, x, y in sorted(lines, key=lambda l: l[1])
                     if r.x0 <= x <= r.x1 and r.y0 - 3 <= y <= r.y1 + 3 and re.search(r"[A-Z]{2}", t)]
            print(f"      along it {' | '.join(dict.fromkeys(names))[:160]}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
