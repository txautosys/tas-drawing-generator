"""Vendor footprints (DXF from the local Library) drawn onto sheets at a scale.

A footprint is the drawing's line work as polylines in inches, measured from the drawing's own
origin (on the CAD team's drawings that is the DIN-rail centreline for rail parts). AutoCAD
Electrical extras are dropped: attribute definitions, the WD_M marker block, wipeouts, points
and text. The CAD team's "Clearance" layer (the space a part needs around it, as on the Micro850)
is not drawn: it is kept as the footprint's clearance box.
"""
import hashlib
import os
import pickle
from functools import lru_cache

import ezdxf
from ezdxf import disassemble
import fitz
from fitz import Point as P

import settings

LIBRARY = settings.FOOTPRINTS
SKIP_TYPES = {"ATTDEF", "ATTRIB", "WIPEOUT", "POINT", "TEXT", "MTEXT", "DIMENSION", "HATCH"}
SKIP_BLOCKS = {"WD_M"}
PT_PER_IN = 72.0


CLEARANCE_LAYERS = {"CLEARANCE"}
# a subpanel's mounting brackets and hardware (Hoffman's free-standing panels): TAS's SUB sheets draw the panel alone
SKIP_LAYERS = {"PANEL ACCESSORIES"}
LATCH = 0.25        # in: an origin this near an outline edge is that edge (latches, tabs and bus lips stick out past it)


class Footprint:
    def __init__(self, lines, clearance=None, hidden=()):
        self.lines = lines                       # list of polylines, each a list of (x, y) inches
        self.clearance = clearance               # (x0, y0, x1, y1) inches the part needs, or None
        self.hidden = frozenset(hidden)          # indexes into lines drawn in a HIDDEN linetype (hardware behind the face)
        xs = [x for pl in lines for x, _ in pl]
        ys = [y for pl in lines for _, y in pl]
        self.x0, self.x1, self.y0, self.y1 = min(xs), max(xs), min(ys), max(ys)

    @property
    def width(self):
        return self.x1 - self.x0

    @property
    def height(self):
        return self.y1 - self.y0

    @property
    def left(self):
        """x where the part starts along a horizontal rail: the origin when the CAD team put it at the
        left edge (the body's edge, a latch beyond it: the pitches in Parts are measured from it),
        else the outline's left edge (an origin at the centre, the right edge or outside the part)."""
        return 0.0 if abs(self.x0) <= LATCH else self.x0

    @property
    def rail(self):
        """y of the part's rail line in the drawing: the origin (the CAD team's convention: the origin of
        a rail part is the rail's centreline) when it lies in the middle half of the outline, else the
        outline's middle, for a drawing whose origin is at an edge or outside (a chassis at its top-left
        slot)."""
        return 0.0 if self.y0 + self.height / 4 <= 0 <= self.y1 - self.height / 4 else (self.y0 + self.y1) / 2

    @property
    def top(self):
        """y where the part starts down a vertical rail: the origin when it is at the top edge
        (a terminal hangs from its origin), else the outline's top edge."""
        return 0.0 if abs(self.y1) <= LATCH else self.y1

    def body(self, w, h, tol=0.5, share=0.9):
        """(x0, y0, x1, y1) of the body of a w x h part (an enclosure's front view), or None. The
        outline of an enclosure drawing takes in lifting eyes, stands, feet and flanges, so it cannot
        place the enclosure: the body is the box the long straight lines of the drawing span (the
        lines at least `share` of w along x or of h along y). None when that box is not w x h
        within tol, as when the drawing has no such lines. A side view's door stands proud of the body: the box is
        then the pair of long lines w (or h) apart."""
        xs, ys, x_runs, y_runs = [], [], [], []
        for pl in self.lines:
            for (ax, ay), (bx, by) in zip(pl, pl[1:]):
                if abs(ax - bx) < 1e-4 and abs(ay - by) >= share * h:
                    xs.append(ax)
                    y_runs.append((min(ay, by), max(ay, by)))
                if abs(ay - by) < 1e-4 and abs(ax - bx) >= share * w:
                    ys.append(ay)
                    x_runs.append((min(ax, bx), max(ax, bx)))
        if not xs or not ys:
            return None

        def span(vals, size):
            """(lo, hi) of the box edges: the outermost lines when they are `size` apart, else (a door
            standing proud of the body in a side view) the pair of long lines nearest `size` apart."""
            lo, hi = min(vals), max(vals)
            if abs(hi - lo - size) <= tol:
                return lo, hi
            pairs = [(abs(b - a - size), a, b) for a in vals for b in vals if b > a]
            best = min(pairs, default=None)
            return best[1:] if best and best[0] <= tol else None

        sx, sy = span(xs, w), span(ys, h)
        # An edge broken into short lines (a Saginaw floor-stand enclosure's foot, where the stands meet it) leaves one
        # long line on that side: the body's long sides, w or h long, then give its extent (Leonardo LMCP1, 2026-11-14).
        sx = sx or next(((a, b) for a, b in x_runs if abs(b - a - w) <= tol), None)
        sy = sy or next(((a, b) for a, b in y_runs if abs(b - a - h) <= tol), None)
        return (sx[0], sy[0], sx[1], sy[1]) if sx and sy else None

    def draw(self, sh, x, y, scale, anchor="origin", wipe=False, dashed=False, hidden_dashed=False, skip_hidden=False):
        """Draw with the footprint's origin (anchor="origin"), its top-left corner ("topleft") or
        its centre ("center") at sheet point (x, y). scale = drawing inches per real inch.
        Drawings put their origin where the CAD team liked (a left edge, a centre, a right edge, a
        mounting slot, outside the outline): every use places a part by its outline, so none relies
        on where the origin is. A rail part keeps its origin on its rail (the CAD team's convention:
        the origin is the rail's centreline) and is placed by its outline along the rail: "left" puts
        the part's start along a horizontal rail (left, see there) at x, its rail line (rail) at height y;
        "top" puts its start down a vertical rail (top) at y, the origin at x.
        wipe masks what is behind the part (a DIN rail), as AutoCAD wipeouts do; dashed draws
        hidden line work (a part behind the door). hidden_dashed draws the lines the maker's drawing
        has in a HIDDEN linetype dashed (an enclosure's studs, hinges and print pocket behind the closed
        door: the views are the closed door, as TAS draws them, DRW-007). skip_hidden leaves those lines out: the view with
        the door open, where what is on the back of the door is not there to see. Returns the part's outline on the sheet,
        (x0, y0, x1, y1): the balloon queue labels a part by it (DRW-022)."""
        k = PT_PER_IN * scale
        if anchor == "topleft":
            ox, oy = x - self.x0 * k, y + self.y1 * k
        elif anchor == "center":
            ox, oy = x - (self.x0 + self.x1) / 2 * k, y + (self.y0 + self.y1) / 2 * k
        elif anchor == "left":
            ox, oy = x - self.left * k, y + self.rail * k
        elif anchor == "top":
            ox, oy = x, y + self.top * k
        else:
            ox, oy = x, y
        shape = sh.shape
        if wipe:
            shape.draw_rect(fitz.Rect(ox + self.x0 * k, oy - self.y1 * k, ox + self.x1 * k, oy - self.y0 * k))
            shape.finish(color=None, fill=(1, 1, 1), width=0)
        for hidden in ((False,) if skip_hidden and self.hidden else (False, True) if hidden_dashed and self.hidden else (None,)):
            for i, pl in enumerate(self.lines):
                if hidden is not None and (i in self.hidden) != hidden:
                    continue
                pts = [P(ox + u * k, oy - v * k) for u, v in pl]
                for a, b in zip(pts, pts[1:]):
                    shape.draw_line(a, b)
            shape.finish(color=(0, 0, 0), width=0.3, closePath=False,
                         dashes="[2 1.5] 0" if dashed or hidden else None)
        return (ox + self.x0 * k, oy - self.y1 * k, ox + self.x1 * k, oy - self.y0 * k)


def box(width, height, across=False):
    """A part with no drawing in the library: its outline, origin on the rail at its left edge; or, for a part that
    stands across the rail (across), on the rail at the middle of its width, as a terminal's drawing has it."""
    x = -width / 2 if across else 0
    return Footprint([[(x, -height / 2), (x + width, -height / 2), (x + width, height / 2), (x, height / 2),
                       (x, -height / 2)]])


def _is_hidden(e, layers):
    """Whether the entity is drawn in a hidden linetype (HIDDEN, HIDDEN2, HIDDENX2 ...): its own, or its layer's
    when it takes the layer's (BYLAYER, or none)."""
    lt = (e.dxf.get("linetype") or "BYLAYER").upper()
    if lt in ("BYLAYER", "BYBLOCK"):
        layer = layers.get(e.dxf.get("layer", "0"))
        lt = (layer.dxf.linetype if layer is not None else "").upper()
    return lt.startswith("HIDDEN")


def _entities(layout, clearance=False):
    """Drawable entities; with clearance=True only the Clearance layer's."""
    for e in layout:
        t = e.dxftype()
        if t in SKIP_TYPES or e.dxf.get("layer", "").upper() in SKIP_LAYERS:
            continue
        if (e.dxf.get("layer", "").upper() in CLEARANCE_LAYERS) != clearance and t != "INSERT":
            continue
        if t == "INSERT":
            if e.dxf.name.upper() in SKIP_BLOCKS:
                continue
            yield from _entities(e.virtual_entities(), clearance)
        else:
            yield e


MARK_LAYERS = {"ECAB_WORK"}      # ACADE's mounting-hole marks


def _stray_marks(lines, hidden, marks):
    """Drop the mounting-hole marks that lie outside the part: some library drawings carry them inches away
    from the body (100-C85EJ10_FNT, PB2-600-2N), which would make the part that much wider. Marks on or in the
    body stay, as do all of them when the drawing is nothing else."""
    body = [pl for i, pl in enumerate(lines) if i not in marks]
    if not marks or not body:
        return lines, hidden
    x0, x1 = min(x for pl in body for x, _ in pl), max(x for pl in body for x, _ in pl)
    y0, y1 = min(y for pl in body for _, y in pl), max(y for pl in body for _, y in pl)
    keep = [i for i, pl in enumerate(lines)
            if i not in marks or any(x0 <= x <= x1 and y0 <= y <= y1 for x, y in pl)]
    return [lines[i] for i in keep], {n for n, i in enumerate(keep) if i in hidden}


def _lost_origin(lines, clear):
    """A drawing whose origin is further from the part than the part is large has no origin to speak of (the
    UT 35 terminals 3044225 and 3044241 sit two feet from theirs): the part's centre is taken as its origin, so a
    rail part lands on its rail. Any nearer origin is the CAD team's and is kept."""
    if not lines:
        return lines, clear
    x0, x1 = min(x for pl in lines for x, _ in pl), max(x for pl in lines for x, _ in pl)
    y0, y1 = min(y for pl in lines for _, y in pl), max(y for pl in lines for _, y in pl)
    off = max(x0, -x1, y0, -y1, 0)                       # how far the origin lies outside the outline
    if off <= max(x1 - x0, y1 - y0):
        return lines, clear
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return ([[(x - cx, y - cy) for x, y in pl] for pl in lines], [[(x - cx, y - cy) for x, y in pl] for pl in clear])


CACHE_VERSION = 3     # raise when what load() makes of a drawing changes, so kept copies are read again


@lru_cache(maxsize=None)
def load(relpath):
    """The drawing as a Footprint. With settings.CACHE, what was read is kept there by the drawing's content,
    and a drawing already read is taken from it."""
    kept = None
    if settings.CACHE:
        digest = hashlib.sha256((LIBRARY / relpath).read_bytes()).hexdigest()[:32]
        kept = settings.CACHE / f"footprint-{CACHE_VERSION}-{digest}.pickle"
        if kept.exists():
            return Footprint(*pickle.loads(kept.read_bytes()))
    made = _read(relpath)
    if kept:
        settings.CACHE.mkdir(parents=True, exist_ok=True)
        scratch = kept.with_suffix(f".{os.getpid()}.tmp")          # written whole, then named: builds run side by side
        scratch.write_bytes(pickle.dumps((made.lines, made.clearance, sorted(made.hidden))))
        os.replace(scratch, kept)
    return made


def _read(relpath):
    doc = ezdxf.readfile(LIBRARY / relpath)

    def polylines(entities, hidden=None, marks=None):
        out = []
        for e in entities:
            for prim in disassemble.to_primitives([e]):
                if prim.path is None:
                    continue
                for sub in prim.path.sub_paths():
                    pts = [(v.x, v.y) for v in sub.flattening(0.005)]
                    if len(pts) > 1:
                        out.append(pts)
                        if hidden is not None and _is_hidden(e, doc.layers):
                            hidden.add(len(out) - 1)
                        if marks is not None and e.dxf.get("layer", "").upper() in MARK_LAYERS:
                            marks.add(len(out) - 1)
        return out

    hid, marks = set(), set()
    lines = polylines(_entities(doc.modelspace()), hid, marks)
    lines, hid = _stray_marks(lines, hid, marks)
    clear = polylines(_entities(doc.modelspace(), clearance=True))
    lines, clear = _lost_origin(lines, clear)
    box_ = None
    if clear:
        xs = [x for pl in clear for x, _ in pl]
        ys = [y for pl in clear for _, y in pl]
        box_ = (min(xs), min(ys), max(xs), max(ys))
    return Footprint(lines, box_, hid)
