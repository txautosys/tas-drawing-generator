"""Electrical rules check on a finished drawing package, read from the PDF the way a checker reads
the drawings, so carried sheets are checked as well as generated ones.

    python generator/erc.py "<project workbook>.xlsx" [PANEL ...]

Errors (the package is not ready):
  REF    a "to"/"from" reference points at a sheet that is not in the package, or the sheet and
         line it points at do not point back (to 400001 on 2000 needs from 200019 on 4000 line 01)
  WIRE   a wire numbered on its own line does not carry that sheet and line, or one number is
         drawn on two sheets, or the bus under a "from NNN" at the top of a sheet is labelled with a number
         that sheet NNN does not carry
  FUSE   a fuse tag appears twice, or a terminal strip detail sheet (TS...) lists fuses that the
         wiring sheets do not draw, misses ones they do, or rates one differently
  POWER  an I/O card has no 24V circuit of its own, or two cards share one
  TAG    a relay tag is used on two wiring sheets
  GAUGE  one wire number drawn with two gauges (a carried wire keeps the gauge it has where it starts, DRW-008)
  NET    a vertical bus whose net reaches no off-sheet arrow and no terminal at both ends: a floating net, as the
         AO commons and AO- returns were when nothing tied them (DRW-027)
  PART   a BOM part not placed in the layout plan (so not drawn and not powered), placed but not
         on the BOM, or not in the part library (layout_plan.bom_agrees)
Warnings:
  WIRE   a wire labelled away from its own line (two are expected on 1000: the supply outputs)
  TEXT   a carried sheet whose text cannot be read (its references go unchecked)
  TAG    a point's tag is not on the Devices tab for its panel
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

import fitz
import openpyxl

sys.path.insert(0, str(Path(__file__).parent))
import project  # noqa: E402

HYPHENS = {0x2010: 45, 0x2011: 45, 0xAD: 45}
REF = re.compile(r"\b(to|from)\s+(\d{6})\b")
WIRE = re.compile(r"^(\d{6})([A-Z]?)$")


def line_of(y):
    return round((y - 28.9) / 14.4)


GAUGE = re.compile(r"^\d+AWG:[A-Z/]+$")
TOL = 0.6                  # pt: an end that touches a line, a symbol or a dot


def _near_seg(p, a, b, tol=TOL):
    """True when point p lies within tol of the segment a-b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = dx * dx + dy * dy
    t = 0.0 if n == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / n))
    return (p[0] - a[0] - t * dx) ** 2 + (p[1] - a[1] - t * dy) ** 2 <= tol * tol


def buses_of(page):
    """The vertical buses of a wiring sheet, each {x, lo, hi, held, top, bottom}: what its net holds ("screw", "term",
    "arrow") and whether an off-sheet arrow tips its top or bottom end. DRW-027 asks that a bus reaches a terminal at both
    ends: erc.check_package follows a bus from sheet to sheet and reports one whose whole run holds no module screw and
    no terminal, fuse or box and no arrow to another part of the drawing. Nets are built from the
    drawn lines: two lines are one net where an end of one touches the other, or a junction dot (a small filled circle)
    sits on both; a symbol (a screw circle, a fuse circle, a terminal's rectangle, an off-sheet arrow) joins the lines
    that end on it. A bus is a vertical line of 40 pt or more with a junction dot on it or an arrow at its end."""
    segs, dots, rings, boxes, arrows = [], [], [], [], []
    for d in page.get_drawings():
        items, r = d["items"], d["rect"]
        if r.y0 > 695 or not items:
            continue
        curves = [it for it in items if it[0] == "c"]
        if len(curves) >= 4 and len(curves) % 4 == 0 and len(curves) == len(items) and abs(r.width - r.height) < 1.0                 and r.width < 12:
            c = ((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2, r.width / 2)
            (dots if d.get("fill") is not None else rings).append(c)
            continue
        if len(curves) == 4:                                 # a screw drawn as one path: its circle and its slash
            xs = [q.x for it in curves for q in it[1:]]
            ys = [q.y for it in curves for q in it[1:]]
            if abs((max(xs) - min(xs)) - (max(ys) - min(ys))) < 1.0 and max(xs) - min(xs) < 12:
                rings.append(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, (max(xs) - min(xs)) / 2))
                items = [it for it in items if it[0] != "c"]
        for it in items:
            if it[0] == "l":
                segs.append(((it[1].x, it[1].y), (it[2].x, it[2].y)))
            elif it[0] in ("re", "qu"):
                box = it[1] if it[0] == "re" else it[1].rect       # the CAD packages draw a box as a quad
                if box.width < 300 and box.height < 300:
                    boxes.append(box)
            elif it[0] == "c":
                arrows += [(it[1].x, it[1].y), (it[4].x, it[4].y)]
    stacked = defaultdict(list)                              # the CAD packages draw a dot as several concentric rings
    for c in rings:
        stacked[(round(c[0] / 0.4), round(c[1] / 0.4))].append(c)
    for group in stacked.values():
        if len(group) >= 3:
            dots.append(max(group, key=lambda c: c[2]))
            rings = [c for c in rings if c not in group]
    n = len(segs)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i, j):
        parent[find(i)] = find(j)

    grid = defaultdict(list)                                 # 20 pt cells, so the lines near a point are found quickly
    for i, (a, b) in enumerate(segs):
        for gx in range(int(min(a[0], b[0]) // 20) - 1, int(max(a[0], b[0]) // 20) + 2):
            for gy in range(int(min(a[1], b[1]) // 20) - 1, int(max(a[1], b[1]) // 20) + 2):
                grid[(gx, gy)].append(i)

    def at(p, tol=TOL):
        return [i for i in grid.get((int(p[0] // 20), int(p[1] // 20)), []) if _near_seg(p, *segs[i], tol)]

    for i, (a, b) in enumerate(segs):                        # an end that touches another line
        for p in (a, b):
            for j in at(p):
                union(i, j)
    for cx, cy, rad in dots:                                 # a junction dot joins every line under it
        hit = at((cx, cy), rad + TOL)
        for j in hit[1:]:
            union(hit[0], j)
    for cx, cy, rad in rings:                                # a symbol joins the lines that end on it
        near = at((cx, cy), rad + TOL)
        for j in near[1:]:
            union(near[0], j)
    held = defaultdict(set)                                  # net -> what it holds
    for cx, cy, rad in rings:
        for j in at((cx, cy), rad + TOL)[:1]:
            held[find(j)].add("screw" if rad > 2.6 else "term")
    for r in boxes:                                          # a box holds the lines that end inside or on it
        near = {i for gx in range(int(r.x0 // 20) - 1, int(r.x1 // 20) + 2) for gy in range(int(r.y0 // 20) - 1, int(r.y1 // 20) + 2)
                for i in grid.get((gx, gy), [])}
        for i in near:
            if any(r.x0 - TOL <= p[0] <= r.x1 + TOL and r.y0 - TOL <= p[1] <= r.y1 + TOL for p in segs[i]):
                held[find(i)].add("term")
    for p in arrows:
        for j in at(p, 0.8):
            held[find(j)].add(("arrow", round(p[0], 1), round(p[1], 1)))
    out = {}
    for i, ((x0, y0), (x1, y1)) in enumerate(segs):
        if abs(x0 - x1) < 0.1 and abs(y0 - y1) >= 40:
            lo, hi = min(y0, y1), max(y0, y1)
            dotted = any(abs(cx - x0) < 0.8 and lo - 0.8 <= cy <= hi + 0.8 for cx, cy, _ in dots)
            top = any(abs(ax - x0) < 0.8 and abs(ay - lo) < 0.8 for ax, ay in arrows)
            bottom = any(abs(ax - x0) < 0.8 and abs(ay - hi) < 0.8 for ax, ay in arrows)
            if dotted or top or bottom:
                b = out.setdefault((find(i), round(x0)), {"x": x0, "lo": lo, "hi": hi, "held": held.get(find(i), set()),
                                             "top": False, "bottom": False, "tips": set()})
                if hi - lo > b["hi"] - b["lo"]:
                    b.update(x=x0, lo=lo, hi=hi)
                b["top"] |= top
                b["bottom"] |= bottom
                b["tips"] |= {(round(x0, 1), round(lo, 1))} if top else set()
                b["tips"] |= {(round(x0, 1), round(hi, 1))} if bottom else set()
    out = list(out.values())
    for b in out:                                            # an arrow on the net that is not a bus end: it comes from, or goes to,
        b["side"] = any(h[0] == "arrow" and not any(abs(h[1] - tx) < 0.8 and abs(h[2] - ty) < 0.8 for tx, ty in b["tips"])
                        for h in b["held"] if isinstance(h, tuple))                    # another sheet (a wire's own arrow)
        b["held"] = {h for h in b["held"] if isinstance(h, str)}
    return sorted(out, key=lambda b: (b["x"], b["lo"]))


class Sheet:
    def __init__(self, page, prefix):
        text = page.get_text().translate(HYPHENS)
        names = re.findall(re.escape(prefix) + r"-([A-Z0-9]+)", text)
        self.code = names[-1] if names else "?"
        self.refs, self.wires, self.bus_labels, self.fuses = [], [], [], []
        self.heads, self.bus_at = [], []            # "from" refs at the top of a sheet (value, x); vertical wire labels (text, x)
        self.tails = []                             # "to" refs at the foot of a sheet (value, x)
        self.gauges = []                            # (wire number, gauge) of each wire label
        self.buses = buses_of(page) if self.code[:1] in "467" and self.code.isdigit() else []     # the DI, AI and AO sheets: a module screw on one side, a field terminal on the other (a DO sheet ends in a relay coil)
        self.relays = set()
        self.readable = len(text.strip()) > 200
        for b in page.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                t = " ".join(s["text"] for s in ln["spans"]).translate(HYPHENS).strip()
                x0, y0, x1, y1 = ln["bbox"]
                if y0 > 700:
                    continue
                half = 45 if (self.code.startswith(("20", "10")) and x0 > 590) else 0     # two-column sheets (power_xfmr)
                line = line_of((y0 + y1) / 2) + half
                for kind, value in REF.findall(t):
                    self.refs.append((kind, value, line))
                    if kind == "from" and y0 < 45:
                        self.heads.append((value, (x0 + x1) / 2))
                    if kind == "to" and y0 > 660:
                        self.tails.append((value, (x0 + x1) / 2))
                m = WIRE.match(t)
                if m and not (x1 < 46 or 590 < x0 < 645):
                    (self.wires if ln["dir"][0] > 0.5 else self.bus_labels).append((t, line))
                    if ln["dir"][0] <= 0.5:
                        self.bus_at.append((t, (x0 + x1) / 2))
                for f in re.findall(r"\bFU\d{4}\b", t):
                    self.fuses.append(f)
        # each wire label's gauge: under a horizontal number, right of a vertical one (DRW-008: one wire, one gauge)
        nums, gauges = [], []
        for b in page.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                t = " ".join(sp["text"] for sp in ln["spans"]).translate(HYPHENS).strip()
                x0, y0, x1, y1 = ln["bbox"]
                if y0 > 700 or x1 < 46 or 590 < x0 < 645:
                    continue
                item = (t, (x0 + x1) / 2, (y0 + y1) / 2, ln["dir"][0] > 0.5)
                if WIRE.match(t):
                    nums.append(item)
                elif GAUGE.match(t):
                    gauges.append(item)
        for t, xc, yc, horizontal in nums:
            for g, gx, gy, gh in gauges:
                if gh == horizontal and ((horizontal and abs(gx - xc) < 4 and 3 < gy - yc < 9) or
                                         (not horizontal and abs(gy - yc) < 6 and 5 < gx - xc < 10)):
                    self.gauges.append((t, g))
                    break
        # each fuse's rating: inside the fuse body below its tag on a wiring sheet, in the same row
        # on a strip detail sheet
        words = [(w[0], w[1], w[4].translate(HYPHENS)) for w in page.get_text("words")]
        ratings = [w for w in words if re.fullmatch(r"\d+(?:/\d+)?A", w[2])]
        self.ratings = {}
        for x, y, t in words:
            if not re.fullmatch(r"FU\d{4}", t):
                continue
            if self.code.startswith("TS"):
                near = [r for r in ratings if abs(r[1] - y) < 3 and 0 < x - r[0] < 60]
            else:
                near = [r for r in ratings if 0 < r[1] - y < 22 and abs(r[0] - x) < 22]
            if near:
                self.ratings[t] = min(near, key=lambda r: abs(r[0] - x) + abs(r[1] - y))[2]


def floating_nets(numbered):
    """NET errors: the buses of the numbered sheets, joined from sheet to sheet where one ends in an arrow "to" the next
    sheet and the next begins with one "from" this (same x), whose whole run holds neither an arrow to another part of
    the drawing nor both a module screw and a terminal, fuse or box (DRW-027)."""
    nodes = {(c, i): b for c, s in numbered.items() for i, b in enumerate(s.buses)}
    parent = {k: k for k in nodes}

    def find(k):
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    def ref_at(refs, x):
        return next((v for v, rx in refs if abs(rx - x) < 14), None)

    outside = set()                                          # runs with an arrow to somewhere that is not the next or last sheet
    for (c, i), b in nodes.items():
        nxt, prev = str(int(c) + 1), str(int(c) - 1)
        if b["bottom"]:
            to = ref_at(numbered[c].tails, b["x"])
            if to and to[:4] == nxt:
                for (c2, j), b2 in nodes.items():
                    if c2 == nxt and b2["top"] and abs(b2["x"] - b["x"]) < 2:
                        parent[find((c2, j))] = find((c, i))
            else:
                outside.add((c, i))
        if b["top"]:
            frm = ref_at(numbered[c].heads, b["x"])
            if not (frm and frm[:4] == prev and prev in numbered):
                outside.add((c, i))
    runs = defaultdict(list)
    for k in nodes:
        runs[find(k)].append(k)
    out = []
    for root, members in runs.items():
        held = set().union(*(nodes[k]["held"] for k in members))
        if any(find(k) == find(m) for k in outside for m in members) or any(nodes[k]["side"] for k in members)                 or ("screw" in held and "term" in held):
            continue
        first = min(members)
        b = nodes[first]
        sheets = sorted({c for c, _ in members})
        out.append(f"NET   {first[0]}: the bus at x {b['x']:.0f} (lines {line_of(b['lo'])}-{line_of(b['hi'])}"
                   + (f", on to {', '.join(sheets[1:])}" if len(sheets) > 1 else "")
                   + ") reaches no terminal on both the module and the field side: a floating net")
    return sorted(out)


def check_package(pdf, prefix, cards):
    """cards: [(slot, kind, first sheet)] from the workbook. Returns (errors, warnings)."""
    doc = fitz.open(pdf)
    sheets = {}
    errors, warnings = [], []
    for i, page in enumerate(doc):
        if page.rotation:                       # AutoCAD plots are stored rotated: read them upright
            one = fitz.open()
            one.insert_pdf(doc, from_page=i, to_page=i)
            page = one[0]
            page.remove_rotation()
        s = Sheet(page, prefix)
        sheets[s.code] = s
    numbered = {c: s for c, s in sheets.items() if c.isdigit()}
    for c, s in numbered.items():
        if not s.readable:
            warnings.append(f"TEXT  sheet {c}: no readable text, references not checked")
    # references both ways
    for c, s in numbered.items():
        for kind, value, line in s.refs:
            target = numbered.get(value[:4])
            if not target:
                errors.append(f"REF   {c} line {line:02d}: {kind} {value}, no sheet {value[:4]} in the package")
                continue
            if not target.readable:
                continue
            tline = int(value[4:])
            if kind == "to":
                here = {w for w, wl in s.wires if abs(wl - line) <= 1}
                back = [v for k, v, ln in target.refs if k == "from" and abs(ln - tline) <= 1]
                ok = any(any(w.startswith(b) for w in here) or (b[:4] == c and abs(int(b[4:]) - line) <= 1)
                         for b in back)
                if not ok:
                    errors.append(f"REF   {c} line {line:02d}: to {value}, but {value[:4]} line {tline:02d} "
                                  f"does not come from here (it says {', '.join(back) or 'nothing'})")
            else:
                if not any(k == "to" and v[:4] == c and abs(int(v[4:]) - line) <= 1 for k, v, _ in target.refs):
                    errors.append(f"REF   {c} line {line:02d}: from {value}, but sheet {value[:4]} has no "
                                  f"reference to {c} line {line:02d}")
    # wire numbers: sheet and line, and one sheet each
    home = {}
    for c, s in numbered.items():
        for w, line in s.wires:
            if w[:4] == c:
                if abs(int(w[4:6]) - line) > 1:
                    warnings.append(f"WIRE  {c} line {line:02d}: wire {w} is labelled away from line {w[4:6]}")
                if w in home and home[w] != c:
                    errors.append(f"WIRE  {w} is numbered on sheets {home[w]} and {c}")
                home.setdefault(w, c)
            elif not any(k == "from" and w.startswith(v) and abs(ln - line) <= 1 for k, v, ln in s.refs):
                # a wire carried from another sheet keeps its number, beside a from reference
                errors.append(f"WIRE  {c} line {line:02d}: wire {w} belongs to sheet {w[:4]} and has no "
                              f"from reference here")
    # a bus continued from another sheet keeps its wire number: the label on the bus under a "from NNN" at the
    # top of the sheet is a wire of sheet NNN (DRW-008: 8000 labelled its buses 800006 where 2000 sent 200079)
    for c, s in numbered.items():
        for value, x in s.heads:
            source = numbered.get(value[:4])
            labels = [t for t, bx in s.bus_at if abs(bx - x) < 14]
            if source and source.readable and labels:
                known = {w for w, _ in source.wires} | {w for w, _ in source.bus_labels}
                if not any(t in known or t[:4] == value[:4] for t in labels):     # a wire of that sheet, drawn there or not
                    errors.append(f"WIRE  {c}: the bus from {value} is labelled {', '.join(labels)}, which is not a wire "
                                  f"of sheet {value[:4]}: a carried wire keeps its number")
    # a wire keeps its gauge wherever it is drawn: the carried 200079 of sheet 2000 is 18AWG:BLU on 8000 as well
    gauge_of = defaultdict(lambda: defaultdict(set))
    for c, s in numbered.items():
        for w, g in s.gauges:
            gauge_of[w][g].add(c)
    for w, found in sorted(gauge_of.items()):
        if len(found) > 1:
            errors.append(f"GAUGE wire {w} is " + " and ".join(f"{g} on {', '.join(sorted(cs))}" for g, cs in sorted(found.items()))
                          + ": a carried wire keeps its gauge")
    # a bus reaches a terminal at both ends: follow it from sheet to sheet (a floating net, DRW-027)
    errors += floating_nets(numbered)
    # fuse tags: drawn once on the wiring sheets; a strip detail sheet lists exactly those
    count = defaultdict(int)
    for s in numbered.values():
        for f in sorted(set(s.fuses)):      # in order: the report reads the same every run
            count[f] += 1
    errors += [f"FUSE  {f} appears on {n} wiring sheets" for f, n in count.items() if n > 1]
    drawn = set(count)
    details = [c for c in sheets if c.startswith("TS")]
    if details:
        listed = set().union(*(set(sheets[c].fuses) for c in details))
        name = "/".join(details)
        for f in sorted(listed - drawn):
            errors.append(f"FUSE  {name} lists {f}, which no wiring sheet draws")
        for f in sorted(drawn - listed):
            errors.append(f"FUSE  {name} does not list {f}, drawn on the wiring sheets")
        drawn_at = {f: r for s in numbered.values() for f, r in s.ratings.items()}
        listed_at = {f: r for c in details for f, r in sheets[c].ratings.items()}
        for f in sorted(set(drawn_at) & set(listed_at)):
            if drawn_at[f] != listed_at[f]:
                errors.append(f"FUSE  {f} is {drawn_at[f]} on the wiring sheets and {listed_at[f]} on {name}")
    # device tags: a relay belongs to one wiring sheet
    where = defaultdict(list)
    for c, s in numbered.items():
        for r in s.relays:
            where[r].append(c)
    errors += [f"TAG   {r} is on sheets {', '.join(cs)}" for r, cs in sorted(where.items()) if len(cs) > 1]

    # power: every card its own 24V circuit
    sources = defaultdict(list)
    for slot, kind, first in cards:
        s = numbered.get(str(first))
        src = [v for k, v, ln in (s.refs if s else []) if k == "from" and ln <= 1 and v.startswith(("20", "10"))]   # 10: power_xfmr
        if kind == "AO":
            continue
        if not src:
            errors.append(f"POWER slot {slot} ({kind}): sheet {first} has no 24V source")
            continue
        sources[src[0]].append(slot)
        sheet2000 = numbered.get(src[0][:4])
        if not sheet2000 or not any(k == "to" and v == f"{first}01" for k, v, _ in sheet2000.refs):
            errors.append(f"POWER slot {slot} ({kind}): source {src[0]} is not a 24V DIST circuit to sheet {first}")
    for src, slots in sources.items():
        if len(slots) > 1:
            errors.append(f"POWER slots {', '.join(map(str, slots))} share 24V circuit {src}")
    return errors, warnings


def check(xlsx, names=()):
    sys.path.insert(0, str(Path(__file__).parent))
    from workbook import load, package_path
    wb = openpyxl.load_workbook(xlsx, read_only=False)
    panels = project.panels(wb)
    todo = list(names) or [p for p, r in panels.items() if project.text(r["Drawing Prefix"])]
    worst = 0
    for panel in todo:
        job, revisions, modules, bom, rack_rows, plan, errs = load(xlsx, panel)
        prefix = job["Drawing Prefix"]
        pdf = package_path(xlsx, job)
        cards, sheet = [], {"DI": 4000, "DO": 5000, "AI": 6000, "AO": 7000}
        from layouts import LAYOUTS
        for m in modules:                       # a card takes as many sheets as its points need
            direct = m["kind"] == "DO" and m["channels"] and not any(p["Type"] == "DO-RELAY" for p in m["channels"].values())
            if not direct:                       # contacts wired out directly take no 24V circuit (power.plan)
                cards.append((m["slot"], m["kind"], sheet[m["kind"]]))
            sheet[m["kind"]] += -(-m["points"] // LAYOUTS[m["kind"]].per_sheet)
        errors, warnings = check_package(pdf, prefix, cards)
        if plan:                                 # the plan and the BOM agree, both ways
            import layout_plan
            errors += layout_plan.bom_agrees(plan, rack_rows, bom)
        devices = {project.text(r["Tag"]) for r in project.rows(wb["Devices"], panel)}
        for r in project.rows(wb["Points"], panel):
            tag = project.text(r["Tag"])
            if tag and tag not in devices and not project.text(r["Device"]):
                warnings.append(f"TAG   {panel} slot {r['Slot']} ch {r['Channel']}: {tag} is not on the Devices tab")
        status = "READY" if not errors else f"NOT READY, {len(errors)} errors"
        print(f"{panel} ({pdf.name}): ERC {status}" + (f", {len(warnings)} warnings" if warnings else ""))
        for e in errors + warnings:
            print("  -", e)
        worst = max(worst, 1 if errors else 0)
    return worst


if __name__ == "__main__":
    sys.exit(check(sys.argv[1], sys.argv[2:]))
