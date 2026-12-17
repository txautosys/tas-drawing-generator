"""Balloon clearance (DRW-022): where a balloon may sit on a drawn sheet, and the check that it does.

A balloon is a numbered circle. It must overlap no line work of the sheet (ducts, part outlines,
the backplane edge, other balloons), and must not sit inside a part's outline or a duct (it may sit on a DIN rail). The
SUB sheet draws its balloons last, on the ink already on the page (panel_layouts.place_balloons uses
Ink.hits), and qc.py checks any package with the same test, so the two cannot disagree. A balloon also sits level
with its own part (level, own_part): the SUB sheet knows each balloon's part outline and the generator embeds them in
the package for qc.balloon_level.
"""
import math
from collections import defaultdict

import fitz

CELL = 24.0
HUGE = 100_000.0           # pt2: a rect this big is the backplane or the frame: its edge counts, its inside does not


def _flat(p0, p1, p2, p3, n=8):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        out.append((a * p0.x + b * p1.x + c * p2.x + d * p3.x, a * p0.y + b * p1.y + c * p2.y + d * p3.y))
    return out


class Ink:
    """The line work of a page: segments and rectangles, indexed on a grid, each tagged with the
    drawing path it came from (so a balloon can skip its own circle)."""

    def __init__(self, page=None):
        self.segs, self.rects = [], []          # rects: (x0, y0, x1, y1, path, filled)
        self.ducts = []                         # rects holding a WIREWAY label: the inside of a duct is not clear either
        self.grid = defaultdict(list)
        self.circles = []                       # (cx, cy, r, path) of every circle-shaped path
        self.thin = set()                       # paths drawn in a part's hairline (0.3 pt): the ink of a part, not a rail, duct or balloon
        if page is not None:
            for i, d in enumerate(page.get_drawings()):
                items = d["items"]
                r = d["rect"]
                if d.get("color") is not None and d.get("width") is not None and d["width"] < 0.5:
                    self.thin.add(i)
                if items and all(it[0] == "c" for it in items) and abs(r.width - r.height) < 1.0 and r.width > 1.0:
                    self.circles.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2, r.width / 2, i))
                for it in items:
                    if it[0] == "l":
                        self.add_seg(it[1].x, it[1].y, it[2].x, it[2].y, i)
                    elif it[0] == "c":
                        pts = _flat(*it[1:5])
                        for a, b in zip(pts, pts[1:]):
                            self.add_seg(a[0], a[1], b[0], b[1], i)
                    elif it[0] == "re":
                        q = it[1]
                        self.add_rect(q.x0, q.y0, q.x1, q.y1, i, d.get("fill") is not None)
                    elif it[0] == "qu":
                        q = it[1].rect
                        self.add_rect(q.x0, q.y0, q.x1, q.y1, i, d.get("fill") is not None)
            for x0, y0, x1, y1, t, *_ in page.get_text("words"):
                if t == "WIREWAY" or t.startswith("WIREWAY"):
                    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                    for r in self.rects:
                        if not r[5] and (r[2] - r[0]) * (r[3] - r[1]) < HUGE and r[0] <= cx <= r[2] and r[1] <= cy <= r[3]:
                            self.ducts.append(r[:4] + (r[4],))
                            break

    def add_seg(self, x0, y0, x1, y1, path):
        k = len(self.segs)
        self.segs.append((x0, y0, x1, y1, path))
        for cx in range(int(min(x0, x1) // CELL), int(max(x0, x1) // CELL) + 1):
            for cy in range(int(min(y0, y1) // CELL), int(max(y0, y1) // CELL) + 1):
                self.grid[(cx, cy)].append(k)

    def add_rect(self, x0, y0, x1, y1, path, filled=False):
        x0, x1, y0, y1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
        self.rects.append((x0, y0, x1, y1, path, filled))
        for sx0, sy0, sx1, sy1 in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
            self.add_seg(sx0, sy0, sx1, sy1, path)

    def add_circle(self, cx, cy, r, path):
        for k in range(24):
            a0, a1 = 2 * math.pi * k / 24, 2 * math.pi * (k + 1) / 24
            self.add_seg(cx + r * math.cos(a0), cy + r * math.sin(a0), cx + r * math.cos(a1), cy + r * math.sin(a1), path)
        self.circles.append((cx, cy, r, path))

    def hits(self, cx, cy, r, skip=None, margin=0.0, inside_ok=False):
        """What a circle at (cx, cy) of radius r overlaps: the first thing found, or None. skip: path
        index of the balloon's own circle (or a set of them: the circle and its leader). inside_ok: the circle may sit inside a duct (the duct's own
        balloon): the inside of a rect is then not a hit, its edge still is."""
        R = r + margin
        for gx in range(int((cx - R) // CELL), int((cx + R) // CELL) + 1):
            for gy in range(int((cy - R) // CELL), int((cy + R) // CELL) + 1):
                for k in self.grid.get((gx, gy), ()):
                    x0, y0, x1, y1, path = self.segs[k]
                    if path == skip or (isinstance(skip, (set, frozenset)) and path in skip):
                        continue
                    dx, dy = x1 - x0, y1 - y0
                    L2 = dx * dx + dy * dy
                    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((cx - x0) * dx + (cy - y0) * dy) / L2))
                    if math.hypot(cx - (x0 + t * dx), cy - (y0 + t * dy)) < R:
                        return ("line", x0, y0, x1, y1)
        for x0, y0, x1, y1, path, filled in self.rects:         # inside a part (a filled outline: the wipe)
            if filled and not (path == skip or (isinstance(skip, (set, frozenset)) and path in skip)) and (x1 - x0) * (y1 - y0) < HUGE and x0 <= cx <= x1 and y0 <= cy <= y1:
                return ("inside", x0, y0, x1, y1)
        if not inside_ok:                                       # or inside a duct, but a duct's own balloon
            for x0, y0, x1, y1, path in self.ducts:
                if x0 <= cx <= x1 and y0 <= cy <= y1:
                    return ("inside", x0, y0, x1, y1)
        return None


def _seg_in_box(x0, y0, x1, y1, bx0, by0, bx1, by1):
    """Whether the segment (x0, y0)-(x1, y1) touches the box (Liang-Barsky)."""
    t0, t1 = 0.0, 1.0
    dx, dy = x1 - x0, y1 - y0
    for p, q in ((-dx, x0 - bx0), (dx, bx1 - x0), (-dy, y0 - by0), (dy, by1 - y0)):
        if p == 0:
            if q < 0:
                return False
        else:
            t = q / p
            if p < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
            if t0 > t1:
                return False
    return True


def box_hits(ink, x0, y0, x1, y1, pad=0.0, fills=False):
    """The first line of the page (a segment, a rectangle's edge, a circle's chord) that touches the box (x0, y0, x1, y1)
    grown by pad, or None: where a piece of text may sit. fills: a part's white wipe or outline round the box counts too."""
    x0, y0, x1, y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
    seen = set()
    for gx in range(int(x0 // CELL), int(x1 // CELL) + 1):
        for gy in range(int(y0 // CELL), int(y1 // CELL) + 1):
            for k in ink.grid.get((gx, gy), ()):
                if k not in seen:
                    seen.add(k)
                    sx0, sy0, sx1, sy1, _ = ink.segs[k]
                    if _seg_in_box(sx0, sy0, sx1, sy1, x0, y0, x1, y1):
                        return ("line", sx0, sy0, sx1, sy1)
    if fills:
        for rx0, ry0, rx1, ry1, _, filled in ink.rects:
            if filled and (rx1 - rx0) * (ry1 - ry0) < HUGE and rx0 < x1 and rx1 > x0 and ry0 < y1 and ry1 > y0:
                return ("inside", rx0, ry0, rx1, ry1)
    return None


def part_ink(ink, box, pad=0.5):
    """[(x0, y0, x1, y1)] segments of the part drawn in box = (x0, y0, x1, y1) on the sheet: the part's own
    hairline strokes (not the rail behind it, a duct's or another part's lines, which are not its ink). A leader
    must end on one of these (DRW-022), not on the box round them."""
    bx0, by0, bx1, by1 = box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad
    return [s[:4] for s in ink.segs if s[4] in ink.thin
            and bx0 <= s[0] <= bx1 and bx0 <= s[2] <= bx1 and by0 <= s[1] <= by1 and by0 <= s[3] <= by1]


def nearest_on(segs, cx, cy):
    """[(distance, x, y)] of the closest point on each segment to (cx, cy), nearest first."""
    out = []
    for x0, y0, x1, y1 in segs:
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((cx - x0) * dx + (cy - y0) * dy) / L2))
        px, py = x0 + t * dx, y0 + t * dy
        out.append((math.hypot(cx - px, cy - py), px, py))
    return sorted(out)


def max_gap(r):
    """pt: a balloon further than this from its part (edge to centre) no longer reads as its part's."""
    return 4.0 * r + 4.0


def level(cx, cy, r, box, inside_ok=False, slack=0.0, axis="any"):
    """Whether a balloon centred at (cx, cy) sits level with a part, box = (x0, y0, x1, y1) on the sheet
    (DRW-022): beside it with its centre between the part's top and bottom, or above or below it with
    its centre between the part's sides, within max_gap(r). axis "beside" or "above" allows one of the two
    (parts stacked down a column are labelled from the side, parts along a rail from above). A duct's own
    balloon may sit in it. slack shrinks the box (a balloon on the line between two parts is level with
    neither)."""
    x0, y0, x1, y1 = box[0] + slack, box[1] + slack, box[2] - slack, box[3] - slack
    if x0 <= cx <= x1 and y0 <= cy <= y1:
        return inside_ok
    beside = (cx < x0 or cx > x1) and y0 <= cy <= y1 and max(x0 - cx, cx - x1) <= max_gap(r)
    above = (cy < y0 or cy > y1) and x0 <= cx <= x1 and max(y0 - cy, cy - y1) <= max_gap(r)
    return (beside and axis != "above") or (above and axis != "beside")


def own_part(cx, cy, r, item, box, parts, inside_ok=False, axis="any", host=None):
    """DRW-022: a balloon labels its own part when it sits level with the part (level) and with no part of
    another BOM item. parts: [(item, box)] of every part drawn on the sheet (a duct's balloon is level
    with its duct only: ducts are not in parts). host: the item the part rides on (a plug-in card rides on its
    controller, which the balloon over the card is level with too)."""
    if not level(cx, cy, r, box, inside_ok, 0.25, axis):       # inside the part's span, not on its edge
        return False
    if inside_ok:
        return True
    return not any(i not in (item, host) and level(cx, cy, r, b, False, 0.3) for i, b in parts)


def gap(cx, cy, box):
    """Distance from a point to a box (0 inside)."""
    x0, y0, x1, y1 = box
    return math.hypot(max(x0 - cx, 0.0, cx - x1), max(y0 - cy, 0.0, cy - y1))


def balloons(page, ink=None):
    """[(number, cx, cy, r, path)] of the numbered circles of a page (a digit text in a circle of
    radius 2.5 to 15 pt, as qc.balloons reads them)."""
    ink = ink or Ink(page)
    out = []
    for x0, y0, x1, y1, t, *_ in page.get_text("words"):
        if t.isdigit() and y0 < 700:
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            for x, y, r, path in ink.circles:
                if abs(cx - x) < r and abs(cy - y) < r and 2.5 < r < 15:
                    out.append((int(t), x, y, r, path))
                    break
    return out


SEARCH = 90.0       # pt: how far a balloon may move from where it was asked for
STEPS = sorted(((dx, dy) for dx in range(-90, 91, 1) for dy in range(-90, 91, 1)
                if (dx * dx + dy * dy <= 45 * 45) or (dx % 3 == 0 and dy % 3 == 0 and dx * dx + dy * dy <= 90 * 90)),
               key=lambda d: d[0] * d[0] + d[1] * d[1])      # offsets from where a balloon was asked for, nearest first


def level_with_other(cx, cy, r, item, parts, host=None):
    """Whether a balloon at (cx, cy) is level with a part of another BOM item: its centre within the part's span, edge
    to edge (no slack: a centre a hair outside the span still reads across to the part, DRW-022). parts: [(item, box)]."""
    return any(i not in (item, host) and level(cx, cy, r, b, False, 0.0) for i, b in parts)


def leader(ink, cx, cy, r, segs, skip=None):
    """A leader from a balloon at (cx, cy) to the nearest point of its part's own drawn lines (segs, part_ink), not its
    bounding box, if it crosses no line work on the way: ((x, y) at the balloon's edge, (x, y) on the part's line), else
    None. A leader ends on ink (DRW-022: qc.balloon_level checks it). skip: the paths of the balloon's own circle and
    leader, when the balloon is already drawn (qc)."""
    for d, tx, ty in nearest_on(segs, cx, cy)[:6]:
        if d <= r + 1.0 or d > 2 * max_gap(r):
            continue
        ux, uy = (tx - cx) / d, (ty - cy) / d
        sx, sy = cx + ux * r, cy + uy * r
        steps = int((d - r) / 0.5)                # sampled finer than a line is wide, so no line is stepped over
        crossed = False
        for k in range(1, steps):
            px, py = sx + ux * 0.5 * k, sy + uy * 0.5 * k
            if math.hypot(tx - px, ty - py) < 1.5:
                break
            if ink.hits(px, py, 0.3, skip=skip):
                crossed = True
                break
        if not crossed:
            return (sx, sy), (tx, ty)
    return None


def lone_place(ink, x, y, r, item, box, parts, bounds, inside_ok=False, skip=None, host=None):
    """The nearest place to (x, y) for a leader balloon of `item` (its part in box) that is clear of line work, inside
    bounds = (x0, y0, x1, y1), level with no other item's part (level_with_other), not level with its own part
    (it takes a leader) and has a leader to the part's ink: (cx, cy, leader) or None. The one search the SUB sheet
    places leader balloons with (its first choice, DRW-022) and qc.balloon_level asks again of a finished sheet."""
    bx0, by0, bx1, by1 = bounds
    ink_of = part_ink(ink, box)
    for dx, dy in STEPS:
        cx, cy = x + dx, y + dy
        if not (bx0 + r + 1 <= cx <= bx1 - r - 1 and by0 + r + 1 <= cy <= by1 - r - 1):
            continue
        if not r + 1.0 < gap(cx, cy, box) <= 2 * max_gap(r) or level_with_other(cx, cy, r, item, parts, host):
            continue
        if ink.hits(cx, cy, r, skip=skip, margin=0.6, inside_ok=inside_ok):
            continue
        end = leader(ink, cx, cy, r, ink_of, skip)
        if end:
            return cx, cy, end
    return None
