"""PLC rack layout and subpanel layout, drawn from the workbook and the footprint Library.

The rack sheet is drawn here from the Rack rows. The subpanel sheet follows the panel's layout
plan (layout_plan.py); this module draws its parts: blocks on horizontal rails (end clamps,
markers, parts), terminal strips on vertical rails, balloons with BOM item numbers.
"""
import json
import math

import fitz
from fitz import Point as P

import balloons as clear
import footprints as fp
import library
import names

RACK_NO = 0                              # set per package: the number of the rack the sheets draw (R0/S1)
RACK_SLOTS = []                          # set per SUB sheet: the slot of each rack part along the rail
PLUGINS = []                             # set per SUB sheet: [(slot, catalog)] of the plug-ins, listed under the rack


def on_rail(cat):
    """A rack part that takes rail: drawn (footprint) or sized (Width and Height), and not a
    plug-in (a Micro800 2080 plug-in sits inside the controller)."""
    if library.get(cat, "Mounting").upper() == "PLUGIN":
        return False
    return bool(library.footprint(cat) or (library.number(cat, "Width (in)") and library.number(cat, "Height (in)")))


def is_head(cat):
    return library.get(cat, "Kind") in ("CONTROLLER", "ADAPTER")


def head_label(cat, rack=None, slot=0):
    """The label of the rack's controller or adapter: RIO for an adapter, R0/S0 for a controller (5069 or
    Micro800), its own slot where it is not the first part (a Nexicon application manager, slots 1 and 2)."""
    return "RIO" if library.get(cat, "Kind") == "ADAPTER" else names.label(RACK_NO if rack is None else rack, slot)


class RackRun(list):
    """One rack's rail parts in slot order, as the parts of a row group: rack its number, slots the slot of each,
    plugins [(slot, catalog)] of the parts inside its controller, chassis the backplane its modules hang on
    (library.chassis) or None."""
    rack, slots, plugins, chassis = 0, (), (), None


def _fp(cat):
    """The part's drawing, or a box of its library Width x Height when it has none."""
    if library.footprint(cat):
        return fp.load(library.footprint(cat))
    tas = library.tas_drawing(cat)
    if tas:     # DRW-038: never a box when TAS's CAD library has the part's drawing or its family's (Matt 2026-11-18)
        raise KeyError(f"{cat}: drawn as a box, but TAS's CAD library has its drawing {tas} (ACADE footprint lookup): "
                       "download it into Library/<MAKER>/ and set the Parts row's Footprint (REFERENCE, Footprints)")
    w, h = library.number(cat, "Width (in)"), library.number(cat, "Height (in)")
    if not (w and h):
        raise KeyError(f"{cat}: no footprint and no Width/Height in the part library")
    # a part that stands across the rail (a terminal, a breaker on edge or in a strip) has its origin on the rail's
    # centre, as its drawings do; any other has it on the rail at its left edge
    across = library.placed_as(cat, "ROW", "EDGE") or library.placed_as(cat, "COLUMN", "STRIP")
    return fp.box(w, h, across)


def _pitch(cat):
    """Rail length one part takes: the library's Pitch, else its drawing width."""
    return library.number(cat, "Pitch (in)") or _fp(cat).width


PENDING = None      # while the SUB sheet is drawn its balloons wait here, then take clear space (place_balloons)
PARTS = []          # [(BOM item, outline, in the rack)] of every part the SUB sheet draws on a rail: a balloon's nearest part is its own
LABELS = []         # [(text, text box, carrier box)] of the marker names the SUB sheet writes: each must fit its carrier
RESERVED = []       # [(x0, y0, x1, y1)] of text the SUB sheet writes outside the parts (duct names, rail lengths): balloons keep off it
STRIPS = []         # [{"names", "clamps", "markers"}] of every terminal strip block the SUB sheet draws: the strip details match it
SEARCH, STEPS = clear.SEARCH, clear.STEPS      # how far a balloon may move from where it was asked for; offsets from there, nearest first


BALLOON_R = 6.5     # pt: the SUB sheet shrinks it with the scale (layout_plan.draw), so balloons fit beside strips at 1/8"


def union(a, b):
    """The box around two boxes (x0, y0, x1, y1); either may be None."""
    if a is None or b is None:
        return a or b
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))


def balloon(sh, x, y, item, r=None, size=None, inside_ok=False, outside=False, box=None, axis="any", alt=None, host=None):
    """A numbered circle at (x, y). On the SUB sheet it is queued and placed by place_balloons once the
    sheet is drawn. inside_ok: it labels a duct and may sit in it; outside: it labels the backplane and
    sits beside it; box: the outline of the part it labels on the sheet, (x0, y0, x1, y1), which the
    balloon must sit level with, "beside" it (parts down a column) or "above" it (parts along a rail)
    (DRW-022). alt: (x, y, box) where to ask instead when the part has no clear place near it (a rack's controller
    in a dense row: the balloon goes at the rack's end with a leader, as the TAS sheets do). host: the BOM item the part
    rides on (a plug-in card's controller): the balloon may be level with it as well as with the part."""
    if item is None or MUTE:
        return
    r = r or BALLOON_R
    size = size or 6.0 * r / 6.5
    if PENDING is not None:
        PENDING.append((x, y, item, r, size, inside_ok, outside, box, axis, alt, host))
        return
    _balloon(sh, x, y, item, r, size)


def _balloon(sh, x, y, item, r, size):
    sh.circle(P(x, y), r)
    sh.text(str(item), x, y - 0.72 * size * 0.5 - 0.6, size=size, align="c")


def start_balloons():
    global PENDING
    PENDING = []
    PARTS.clear()
    LABELS.clear()
    LEADERS.clear()
    RESERVED.clear()
    STRIPS.clear()


MUTE = False      # set while a group named by a callout is drawn: its parts are recorded but carry no balloon (DRW-036)


def note(items, cat, box, rack=False):
    """Record a drawn part's outline against its own BOM item (the balloon queue's idea of "its own part"). rack:
    the part is a module of the rack, whose modules butt and whose bus connectors overlap (qc.part_overlap)."""
    if box is not None and PENDING is not None and items.get(cat) is not None:
        PARTS.append((items[cat], box, rack))


def place_balloons(sh, bounds):
    """Draw the queued balloons on clear space: each starts where it was asked for and moves the least
    that clears every line on the sheet (ducts, part outlines, the backplane edge, rails, the balloons
    already placed), keeps it inside bounds = (x0, y0, x1, y1), the backplane, and sits level with its
    own part: beside, above or below the part it labels, not beside the next one (clear.own_part;
    DRW-022). Where a part has no such clear place (a terminal between a wide breaker and a duct) the
    balloon takes the nearest clear place with a leader line to its part. Returns the balloons that
    found neither within SEARCH: those are drawn where asked. The balloons, leaders and part boxes go
    into the package (balloon-map.json) for qc.balloon_level."""
    global PENDING
    queue, PENDING = PENDING, None
    sh.flush()
    ink = clear.Ink(sh.page)
    for i, box in enumerate(RESERVED):              # text is not line work: a balloon would sit on it
        ink.add_rect(*box, -1000 - i, True)
    stuck, n, placed = [], 0, []
    parts = [(i, b) for i, b, _ in PARTS]

    def window(q):          # the span a balloon may sit level with: the smallest parts choose first, a wide part can use a leader
        box, axis = q[7], q[8]
        return (box[2] - box[0] if axis == "above" else box[3] - box[1]) if box and not q[5] else 1e9
    for x, y, item, r, size, inside_ok, outside, box, axis, alt, host in sorted(queue, key=window):
        bx0, by0, bx1, by1 = bounds
        edge = box[2] if outside and box else bx1       # outside: off the part's own edge (the plate), not the bounds a
        lo_x, hi_x = (edge + r + 1, edge + SEARCH) if outside else (bx0 + r + 1, bx1 - r - 1)    # pinned board widens
        lo_y, hi_y = by0 + r + 1, by1 - r - 1

        def find(x, y, box):
            """The place for a balloon asked for at (x, y) for the part in box: (spot, leader)."""
            seen = {}

            def free(dx, dy):
                cx, cy = x + dx, y + dy
                if not (lo_x <= cx <= hi_x and lo_y <= cy <= hi_y):
                    return None
                if (dx, dy) not in seen:
                    seen[(dx, dy)] = not ink.hits(cx, cy, r, margin=0.6, inside_ok=inside_ok)
                return (cx, cy) if seen[(dx, dy)] else None

            for dx, dy in STEPS:
                if box is not None and not clear.level(x + dx, y + dy, r, box, inside_ok, 0.25, axis):
                    continue                              # (cheap test first: most places are not level with the part)
                at_ = free(dx, dy)
                if at_ and (box is None or clear.own_part(*at_, r, item, box, parts, inside_ok, axis, host)):
                    return at_, None
            if box:                                       # no level place: the nearest with a leader to the part's ink
                lone = clear.lone_place(ink, x, y, r, item, box, parts, (lo_x - r - 1, lo_y - r - 1, hi_x + r + 1, hi_y + r + 1),
                                        inside_ok, host=host)       # first a place level with no other BOM item's part (DRW-022)
                if lone:
                    return lone[:2], lone[2]
                ink_of = clear.part_ink(ink, box)
                for dx, dy in STEPS:                      # then any
                    if not r + 1.0 < clear.gap(x + dx, y + dy, box) <= 2 * clear.max_gap(r):
                        continue
                    at_ = free(dx, dy)
                    end = at_ and clear.leader(ink, *at_, r, ink_of)
                    if end:
                        return at_, end
            return None, None

        spot, leader = find(x, y, box)
        if spot is None and alt:
            box = tuple(alt[2])
            b0 = box
            for k in range(7):                        # at the rack's end, then further along the bare rail: a flange standing
                cx = alt[0] + k * r                   # past the rack's outline is part of the rack, so the leader may end on it
                box = (b0[0], b0[1], max(b0[2], cx - r - 1.5), b0[3])
                spot, leader = find(cx, alt[1], box)
                if spot:
                    break
        if spot is None:                              # neither: the nearest clear place at all, reported as stuck
            stuck.append(item)
            spot = next(((x + dx, y + dy) for dx, dy in STEPS
                         if lo_x <= x + dx <= hi_x and lo_y <= y + dy <= hi_y
                         and not ink.hits(x + dx, y + dy, r, margin=0.6, inside_ok=inside_ok)), (x, y))
        _balloon(sh, *spot, item, r, size)
        n -= 1
        ink.add_circle(spot[0], spot[1], r, n)
        if leader:
            sh.line(P(*leader[0]), P(*leader[1]))
            ink.add_seg(*leader[0], *leader[1], n)
        placed.append({"item": item, "x": round(spot[0], 2), "y": round(spot[1], 2), "ask": [round(x, 2), round(y, 2)], "r": r, "inside_ok": inside_ok, "axis": axis, "host": host,
                       "box": [round(v, 2) for v in box] if box else None,
                       "leader": [round(v, 2) for v in leader[1]] if leader else None})
    sh.flush()
    _remember(sh.page, placed, PARTS, LABELS)
    remember(sh.page, strips=list(STRIPS), bounds=[round(v, 2) for v in bounds],
             reserved=[[round(v, 2) for v in r_] for r_ in RESERVED])      # bounds and text: qc asks again where a leader balloon could sit
    return stuck


MAP = "balloon-map.json"


def remember(page, **entries):
    """Add entries (strips, labels...) to a sheet's record in the package's embedded map (qc reads them)."""
    doc = page.parent
    got = json.loads(doc.embfile_get(MAP)) if MAP in doc.embfile_names() else {}
    got.setdefault(str(page.number), {}).update(entries)
    if MAP in doc.embfile_names():
        doc.embfile_del(MAP)
    doc.embfile_add(MAP, json.dumps(got).encode())


def terminals(cats):
    """Whether any of the catalogs is a terminal block or relay: a strip, as against a device on a rail."""
    return any(library.get(c, "Kind") in ("TERMINAL", "RELAY") for c in cats)


def _remember(page, placed, parts, labels):
    """Add this sheet's balloons, parts (item, outline, "rack" for a rack module) and marker names (text box, carrier
    box) to the package's embedded balloon map, by page number."""
    doc = page.parent
    got = json.loads(doc.embfile_get(MAP)) if MAP in doc.embfile_names() else {}
    got.setdefault(str(page.number), {}).update({"balloons": placed,
                             "parts": [[i, [round(v, 2) for v in b]] + (["rack"] if rk else []) for i, b, rk in parts],
                             "labels": [[t, [round(v, 2) for v in tb], [round(v, 2) for v in cb]] for t, tb, cb in labels]})
    data = json.dumps(got).encode()
    if MAP in doc.embfile_names():
        doc.embfile_del(MAP)                    # (embfile_upd takes no bytes in PyMuPDF 1.27)
    doc.embfile_add(MAP, data)


# ---------------------------------------------------------------- PLC rack layout
SHARE = 12.0     # in: racks no longer than this share one RACK sheet, side by side (DRW-035)


def rack_length(rack_rows):
    """A rack's drawn length in inches: its rail parts at their pitch, or its backplane when that is longer."""
    rows = [(s, c) for s, c in sorted(rack_rows) if on_rail(c)]
    widths = [_pitch(c) for _, c in rows]
    last = _fp(rows[-1][1])
    total = sum(widths) + last.x1 - last.left - widths[-1]      # the drawing beyond the last pitch (a latch)
    on = next((i for i, (_, c) in enumerate(rows) if library.chassis(c)), None)
    if on is not None:                                          # as long as its backplane: an empty slot shows it bare
        total = max(total, sum(widths[:on]) + _fp(library.chassis(rows[on][1])).width)
    return total


def rack(sh, rack_rows, items, number=None, place=None):
    """rack_rows: [(slot, catalog)] of one rack, including the adapter in slot 0. items: catalog -> BOM item.
    number: the rack's, for its slot labels (the package's first rack when not given). place: (centre x, width) of
    its share of the sheet in points when several racks are on one sheet; the whole sheet when not given."""
    number = RACK_NO if number is None else number
    rows = [(s, c) for s, c in sorted(rack_rows) if on_rail(c)]
    widths = [_pitch(c) for _, c in rows]
    total_in = rack_length(rack_rows)
    on = next((i for i, (_, c) in enumerate(rows) if library.chassis(c)), None)     # the first module on a backplane
    back = library.chassis(rows[on][1]) if on is not None else None
    centre, room = place or (612.0, 900.0)
    scale = min(1.2, room / (total_in * 72), 430 / (6.0 * 72))
    k = 72 * scale
    ts = 10 * min(1.0, scale / 1.0)                     # text and balloons shrink with a long rack
    x = x_start = centre - total_in * k / 2
    rail_y = 400.0
    BELOW[0], BELOW_Y[0] = 0, max(rail_y - _fp(c).y0 * k for _, c in rows)
    plugins = [(s, c) for s, c in sorted(rack_rows) if library.get(c, "Mounting").upper() == "PLUGIN"]
    if place is None or place[0] < 612.0 - 1:           # the sheet's first rack starts its record of leaders
        LEADERS.clear()
    for i, ((slot, cat), w) in enumerate(zip(rows, widths)):
        f = _fp(cat)
        if back and i == on:
            _fp(back).draw(sh, x, rail_y, scale, anchor="left")
            balloon(sh, x + (_fp(back).width - 0.4) * k, rail_y - _fp(back).y0 * k + 2.4 * ts, items.get(back), r=1.2 * ts, size=ts)
        f.draw(sh, x, rail_y, scale, anchor="left")     # by its outline: drawings put the origin at either edge or the middle
        cx = x + w * k / 2
        top = rail_y - f.y1 * k
        rtb = next((c for _, c, _ in library.requires(cat) if library.get(c, "Kind") == "RTB"), None)
        balloon(sh, cx, top - 6 * ts, items.get(rtb), r=1.2 * ts, size=ts)
        balloon(sh, cx, top - 3.4 * ts, items.get(cat), r=1.2 * ts, size=ts)
        _module_text(sh, cat, head_label(cat, number, slot) if is_head(cat) else names.label(number, slot), x, rail_y, k, ts)
        if is_head(cat):
            for pslot, pcat in plugins:                 # a balloon over each plug-in's bay in the controller, as the cards' (DRW-019)
                bx0, _, bx1, _ = _bay(cat, pslot)
                balloon(sh, x + ((bx0 + bx1) / 2 - f.left) * k, top - 3.4 * ts, items.get(pcat), r=1.2 * ts, size=ts)
        x += w * k
    rack_notes(sh, x_start, BELOW_Y[0] + 1.0 * ts, ts, plugins, number)


def _bay(controller, slot):
    """The bay of plug-in slot `slot` in the controller's drawing, inches (library.plugin_bays; slot 1 is the first)."""
    bays = library.plugin_bays(controller)
    if slot > len(bays):
        raise ValueError(f"{controller}: no plug-in bay for slot {slot} in Library/Parts.xlsx (Plug-in bays (in): the first "
                         "bay's x0 y0 x1 y1 on its drawing, then the pitch)")
    return bays[slot - 1]


def plugin_lines(plugins, rack=None):
    """Micro800 plug-ins sit in the controller's face, not on the rail: listed under the rack, a run
    of slots with one catalog on one line ("R0/S1 to R0/S5  PLUG-IN  2080-IF4"), on every sheet that
    draws the rack (DRW-005). plugins: [(slot, catalog)]."""
    out, run = [], []
    for s, c in sorted(plugins):
        if run and run[-1][1] == c and run[-1][0] == s - 1:
            run.append((s, c))
        else:
            run = [(s, c)]
            out.append(run)
    rack = RACK_NO if rack is None else rack
    return [names.label(rack, r[0][0]) + (f" to {names.label(rack, r[-1][0])}" if len(r) > 1 else "")
            + f"  PLUG-IN  {r[0][1]}" for r in out]


BELOW = [0]                 # labels written under the rack so far on this sheet (Parts Label BELOW)
BELOW_Y = [0.0]             # sheet y of the rack's lowest point: the labels and the plug-in list hang from it
LEADERS = []                # [{"end", "box"}] of the label leaders drawn on this sheet: each ends on its module's ink (qc.leader_ends)


def rack_notes(sh, x0, y0, ts, plugins, rack=None):
    """Under the rack, after the labels of parts whose face has no room (BELOW): the plug-in list."""
    for i, line in enumerate(plugin_lines(plugins, rack)):
        sh.text(line, x0, y0 + 1.4 * ts * (BELOW[0] + i), size=ts)


def _module_text(sh, cat, label, x, rail_y, k, ts):
    """A rack module's slot label above it and its maker and catalog on its face (RACK and SUB)."""
    f = _fp(cat)
    if library.get(cat, "Label").upper() == "BELOW":    # the face is busy (terminal block, slots): the label goes under
        _label_below(sh, cat, label, x, rail_y, k, ts)
        return
    if library.get(cat, "Kind") == "END CAP":           # no slot of its own: its catalog only
        sh.vtext(cat, x + 0.1 * k, rail_y - (f.y1 + f.y0) / 2 * k, size=ts)
        return
    cx, top = x + _pitch(cat) * k / 2, rail_y - f.y1 * k - 1.6 * ts
    sh.text(label, cx, top, size=ts, align="c")
    w = sh.width(label, ts)
    RESERVED.append((cx - w / 2, top - 0.05 * ts, cx + w / 2, top + ts))     # a balloon sat on R0/S0 (AESI 2026-11-18)
    if not is_head(cat):
        mid = rail_y - (f.y1 + f.y0) / 2 * k
        sh.vtext(library.get(cat, "Mfg"), x + 0.16 * k, mid, size=ts)
        sh.vtext(cat, x + 0.34 * k, mid, size=ts)
    elif (at := library.get(cat, "Label").upper().split())[:1] == ["TURNED"]:    # Label "TURNED x y": turned, x in from its
        mid = rail_y - float(at[2]) * k                 # left edge and y up from the rail (the adapter's blank upper face)
        sh.vtext(library.get(cat, "Mfg"), x + float(at[1]) * k, mid, size=ts)
        sh.vtext(cat, x + (float(at[1]) + 0.18) * k, mid, size=ts)
    else:                                               # across the face, as the samples: centred, or on Label "ACROSS x"
        cx = x + (float(at[1]) if at[:1] == ["ACROSS"] else _pitch(cat) / 2) * k
        _controller_label(sh, cat, cx, x, rail_y, k, ts)


def _controller_label(sh, cat, cx, x, rail_y, k, ts):
    """The controller's make and catalog, two lines centred on cx across its face; where the drawing has line
    work there (the Micro800's plug-in covers), the nearest clear place on the face, across or turned (the
    adapter's label is turned the same way)."""
    f = _fp(cat)
    lines = (library.get(cat, "Mfg"), cat)
    w = max(sh.width(t, ts) for t in lines)
    top = rail_y - 0.75 * k
    spot = _clear_label(f, x, rail_y, k, ts, w, cx, top)
    if spot is None or spot[0] == "across":
        _, cx, top = spot or ("across", cx, top)
        sh.text(lines[0], cx, top, size=ts, align="c")
        sh.text(lines[1], cx, top + 1.3 * ts, size=ts, align="c")
    else:
        _, x0, ymid = spot
        sh.vtext(lines[0], x0, ymid, size=ts)
        sh.vtext(lines[1], x0 + 1.3 * ts, ymid, size=ts)


def _clear_label(f, x, rail_y, k, ts, w, cx, top):
    """Where a two-line label of width w fits on a part's face without touching its line work: ("across", cx, top)
    for text across, ("turned", x0, ymid) for two lines reading upward, the nearest to (cx, top) on the face,
    across preferred; the default itself when it is clear; None when the face has no room."""
    cell = max(0.5, ts * 0.25)
    hit = set()
    for pl in f.lines:
        pts = [(x + (u - f.left) * k, rail_y + f.rail * k - v * k) for u, v in pl]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(bx - ax, by - ay) / (cell * 0.5)))
            for i in range(n + 1):
                hit.add((int((ax + (bx - ax) * i / n) // cell), int((ay + (by - ay) * i / n) // cell)))

    pad = 0.6 * ts                                      # room round the label: it must not crowd the line work

    def clear_box(x0, y0, x1, y1):
        x0, y0, x1, y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
        return not any((i, j) in hit for i in range(int(x0 // cell), int(x1 // cell) + 1)
                       for j in range(int(y0 // cell), int(y1 // cell) + 1))

    h = 2.1 * ts
    if clear_box(cx - w / 2, top, cx + w / 2, top + h):
        return ("across", cx, top)
    fx0, fx1 = x + (f.x0 - f.left) * k, x + (f.x1 - f.left) * k
    fy0, fy1 = rail_y + f.rail * k - f.y1 * k, rail_y + f.rail * k - f.y0 * k
    fy0, fy1 = fy0 + 0.25 * (fy1 - fy0), fy1 - 0.25 * (fy1 - fy0)       # the middle of the face, between the terminal strips
    best = None
    for kind, bw, bh in (("across", w, h), ("turned", 2.1 * ts, w)):
        x0 = fx0
        while x0 + bw <= fx1:
            y0 = fy0
            while y0 + bh <= fy1:
                if clear_box(x0, y0, x0 + bw, y0 + bh):
                    spot = ("across", x0 + bw / 2, y0) if kind == "across" else ("turned", x0, y0 + bh / 2)
                    d = math.hypot(x0 + bw / 2 - cx, y0 + bh / 2 - (top + h / 2))
                    if best is None or d < best[0]:
                        best = (d, spot)
                y0 += cell
            x0 += cell
        if best:
            return best[1]
    return None


def _ink_foot(f, x, rail_y, k, lo, hi, near):
    """(x, y) on the sheet of the lowest drawn line of a module near sheet x = near, within the rail span lo to hi: a
    leader down from the module starts there, ON its ink (DRW-022), not at the box round it (the OF4's lowest
    lines are its feet, 0.2 in below the lines at its middle). "Lowest" allows 0.08 in (a foot is not a point);
    the nearest such place to `near` wins."""
    lines = [[(x + (u - f.left) * k, rail_y + f.rail * k - v * k) for u, v in pl] for pl in f.lines]
    edge = lambda a, b, px: min(a[0], b[0]) <= px <= max(a[0], b[0]) and abs(a[0] - b[0]) > 1e-9
    low, n = [], max(1, int((hi - lo) / 0.25))
    for i in range(n + 1):
        px = lo + (hi - lo) * i / n
        ys = [a[1] + (b[1] - a[1]) * (px - a[0]) / (b[0] - a[0]) for pl in lines for a, b in zip(pl, pl[1:]) if edge(a, b, px)]
        if ys:
            low.append((px, max(ys)))
    bottom = max(y for _, y in low)
    return min((abs(px - near), px, y) for px, y in low if y >= bottom - 0.08 * k)[1:]


def _label_below(sh, cat, label, x, rail_y, k, ts):
    """A module whose face is full (2085-OF4: terminal block; 2085-ECR: slots): slot above as usual, make and
    catalog on one line under the rack, a leader down from the module's lowest drawn line, one line lower for
    each such part (the leader ends ON the module's ink: qc.leader_ends)."""
    f = _fp(cat)
    end = library.get(cat, "Kind") == "END CAP"
    if not end:
        sh.text(label, x + _pitch(cat) * k / 2, rail_y - f.y1 * k - 1.6 * ts, size=ts, align="c")
    y = BELOW_Y[0] + 1.0 * ts + 1.4 * ts * BELOW[0] + 0.4 * ts
    right = x + _pitch(cat) * k
    px, foot = _ink_foot(f, x, rail_y, k, x, right, (x + right) / 2)
    sh.line(P(px, foot), P(px, y - 1.6))
    box = (x + (f.x0 - f.left) * k, rail_y + f.rail * k - f.y1 * k, x + (f.x1 - f.left) * k, rail_y + f.rail * k - f.y0 * k)
    LEADERS.append({"end": [round(px, 2), round(foot, 2)], "box": [round(v, 2) for v in box]})
    remember(sh.page, leaders=list(LEADERS))
    sh.text(f"{library.get(cat, 'Mfg')} {cat}", right, y, size=ts, align="r")
    BELOW[0] += 1


# ---------------------------------------------------------------- subpanel parts
# The subpanel sheet itself is drawn from the panel's layout plan (layout_plan.py); these draw its
# blocks and strips. Scale is set per sheet.
SCALE = 0.25                     # 1/4" = 1"
K = 72 * SCALE                   # points per panel inch


def set_scale(scale):
    global SCALE, K
    SCALE, K = scale, 72 * scale


# Horizontal rows follow standards/layout.md LAY-002 to LAY-006 (clamps, markers, order, spare).
RACK_GAP = 1.0                          # rail left between the power block and the rack
RAIL_END = 0.3                          # rail beyond the first and last part on a horizontal rail


def on_edge(cat):
    """Terminals, clamps and markers stand on edge on a horizontal rail (Parts Placement ROW EDGE)."""
    return library.placed_as(cat, "ROW", "EDGE")


def _block(sh, at, rail_v, u, groups, items, labels=None, clamps=True):
    """Draw one block from rail position u (panel inches); return where it ends.
    With sh=None only measure it. clamps=False: no end clamp at either end, the devices latched to the rail as on a
    compact board (LAY-048)."""
    clamp, marker = _fp("0800886"), _fp("0803122")
    run = next((cats for _, cats in groups if isinstance(cats, RackRun)), None)
    rack = list(run) if run is not None else [c for _, cats in groups for c in cats
                                              if is_head(c) or library.get(c, "Kind") in ("DI", "DO", "AI", "AO", "END CAP")]
    rack_no, slots, plugins = (run.rack, run.slots, run.plugins) if run is not None else (RACK_NO, RACK_SLOTS, PLUGINS)
    chassis = [None]                       # where on the rail the rack's backplane starts: the modules hang on it
    slot = [0]
    placed_rack = [0]                      # rack modules put so far (slot counts only while drawing)
    low = [None, 0.0]                      # where the rack starts (x) and its lowest point (y), for the notes under it
    if sh and rack:
        BELOW[0] = 0
        BELOW_Y[0] = at(0, rail_v)[1] - min(_fp(c).y0 for c in rack if on_rail(c)) * K

    drawn = [None]                         # outline of the part put last (the balloon is level with it)

    def put(cat, u):
        f = _fp(cat)
        if on_edge(cat):
            if sh:
                drawn[0] = _draw_rotated(sh, f, *at(u, rail_v))
                note(items, cat, drawn[0])
            return f.height
        # A part is placed by its outline: a drawing whose latch or lip sticks out left of its start (the
        # controller's x0 = -0.142 against pitches measured from the origin) is shifted right by that lip, so the
        # clamp before it butts against the outline and does not run under it; later rack modules butt at their
        # pitch, their bus connectors overlapping as the modules do.
        lip = 0.0 if (cat in rack and placed_rack[0]) else f.left - f.x0
        if cat in rack:
            placed_rack[0] += 1
            if run is not None and run.chassis and chassis[0] is None and library.chassis(cat):
                chassis[0] = u + lip             # the backplane, drawn first: a slot left empty shows it bare
                if sh:
                    _fp(run.chassis).draw(sh, *at(u + lip, rail_v), SCALE, anchor="left", wipe=True)
        if sh:
            drawn[0] = f.draw(sh, *at(u + lip, rail_v), SCALE, anchor="left", wipe=True)
            note(items, cat, drawn[0], rack=cat in rack)               # each part under its own item; the rack takes one balloon
            if cat in rack:     # labelled as the RACK sheet; the rack runs in slot order from 0
                sh.flush()      # text over the part's wipe
                n = slots[slot[0]] if slot[0] < len(slots) else slot[0]
                _module_text(sh, cat, head_label(cat, rack_no, n if run is not None else 0) if is_head(cat) else names.label(rack_no, n),
                             *at(u + lip, rail_v), K, 0.139 * K)
                slot[0] += 1
                x, y = at(u + lip, rail_v)
                low[0] = x if low[0] is None else low[0]
                low[1] = max(low[1], y - f.y0 * K)
        if cat in rack:
            step = lip + _pitch(cat) + (f.x1 - f.left - _pitch(cat) if cat == rack[-1] else 0)
            if chassis[0] is not None and placed_rack[0] == len(rack):      # the rack is as long as its backplane
                step = max(step, chassis[0] + _fp(run.chassis).width - u)
            return step
        return f.width

    if clamps:
        u += put("0800886", u)
    for g, (label, cats) in enumerate(groups):
        if g and on_edge(groups[g - 1][1][-1]):
            u += put("0800886", u)
        if label:
            lu = u
            u += put("0803122", u)
            if sh:
                labels.append((label, *at(lu + marker.height / 2, rail_v), drawn[0]))
        if sh and label and terminals(cats):      # a strip of terminals: the clamps that close it and its marker
            STRIPS.append({"names": [label], "markers": 1,
                           "clamps": (1 if g == 0 else 0) + (1 if g + 1 < len(groups) and on_edge(cats[-1]) else 0)
                                     + (1 if g == len(groups) - 1 else 0)})
        runs = []
        for cat in cats:
            if runs and runs[-1][0] == cat:
                runs[-1][2] = u
            else:
                runs.append([cat, u, u, None])
            u += put(cat, u)
            runs[-1][2] = u
            runs[-1][3] = union(runs[-1][3], drawn[0])
        if sh and getattr(cats, "stack", 1) > 1 and drawn[0]:     # LAY-020 on a row: "QTY n STACKED" beside the stack
            x0, y0, x1, y1 = drawn[0]
            for i, word in enumerate((f"QTY {cats.bought}", "STACKED")):
                sh.text(word, x1 + 0.2 * K, y0 + (1.0 + 0.3 * i) * K, size=5.43, align="l")
        if sh:              # the rack's one balloon only for the group that is the rack, not for a group joined to it
            _balloons(sh, at, rail_v, runs, rack if any(c in rack for c in cats) else [], items, plugins)
    if sh and rack and plugins and low[0] is not None:           # DRW-005: the plug-ins are listed under the rack
        rack_notes(sh, low[0], BELOW_Y[0] + 1.0 * 0.139 * K, 0.139 * K, plugins, rack_no)
    return u + put("0800886", u) if clamps else u


def _balloons(sh, at, rail_v, runs, rack, items, plugins=()):
    terminal_runs = 0
    for i, (cat, u0, u1, box) in enumerate(runs):
        if rack:
            if i == len(runs) - 1:
                head = next((r for r in runs if r[0] == rack[0]), runs[0])     # one for the rack, over its controller or adapter
                x0, y0, x1, _ = head[3]
                whole = None
                for run in runs:
                    whole = union(whole, run[3])
                balloon(sh, x0 + 0.62 * (x1 - x0), y0 - BALLOON_R - 5.5, items.get(rack[0]), box=head[3], axis="above",
                        alt=(whole[2] + BALLOON_R + 1.5, y0 + BALLOON_R + 1.5, whole))      # a dense row: at the rack's end, a leader to the rack
                f = _fp(rack[0])
                for slot, cat in plugins:                       # a balloon over each plug-in's bay in the controller (DRW-019, DRW-022)
                    bx0, by0, bx1, by1 = _bay(rack[0], slot)
                    ox, oy = x0 - f.x0 * K, head[3][3] + f.y0 * K
                    bay = (ox + bx0 * K, oy - by1 * K, ox + bx1 * K, oy - by0 * K)
                    balloon(sh, (bay[0] + bay[2]) / 2, y0 - 12.0, items.get(cat), box=bay, axis="above", host=items.get(rack[0]))
            continue
        f = _fp(cat)
        if on_edge(cat):
            lift = terminal_runs if terminal_runs < 3 else terminal_runs % 2      # a long row of runs: two levels, not a climb
            balloon(sh, *at((u0 + u1) / 2, rail_v - 2.0 - 0.9 * lift), items.get(cat), box=box, axis="above")
            terminal_runs += 1
        else:
            balloon(sh, *at((u0 + u1) / 2, rail_v - (f.y1 - f.rail) - 0.5), items.get(cat), box=box, axis="above")


def _draw_rotated(sh, f, x, y):
    """A terminal standing on a horizontal rail: rotated 90 degrees, origin on the rail. Placed by its
    outline along the rail: it takes the rail from x to x + its height, whichever side of x the
    drawing put its origin."""
    shape = sh.shape
    x += f.y1 * K           # the outline's edge, not top's latch rule: a maker drawing spanning 0..h (Phoenix PT 2,5)
                            # otherwise drew one terminal to the left, over the clamp before it (AESI 2026-11-17)
    box = (x - f.y1 * K, y - f.x1 * K, x - f.y0 * K, y - f.x0 * K)
    shape.draw_rect(fitz.Rect(*box))
    shape.finish(color=None, fill=(1, 1, 1), width=0)
    for pl in f.lines:
        pts = [P(x - v * K, y - u * K) for u, v in pl]
        for a, b in zip(pts, pts[1:]):
            shape.draw_line(a, b)
    shape.finish(color=(0, 0, 0), width=0.3, closePath=False)
    return box


def centred(cat):
    """A device in a column is centred on it, not run down the rail like a terminal (Parts Placement
    COLUMN CENTRED, LAY-020)."""
    return library.placed_as(cat, "COLUMN", "CENTRED")


def side_by_side(cat, n):
    """Two or more of one device in a column stack side by side across it, taking one device's
    length of the column (LAY-020, Matt 2026-11-10: "you stack hubs"); terminals run down the rail."""
    return n > 1 and centred(cat)


class Run(list):
    """The parts of a strip, [(catalog, count)], and the rail each turned device is given (0: its own width)."""
    pitch = 0.0
    stack = 1           # devices stacked in depth on one footprint (Align STACK n: CommFront hubs, up to 3 high)


def shown(run, n):
    """How many of a run's n devices are drawn: one footprint a stack (Run.stack, Align STACK n)."""
    return -(-n // getattr(run, "stack", 1))


def turned(cat):
    """A rail device that sits on a vertical rail turned a quarter, its width down the rail (Parts Placement
    COLUMN TURNED): a breaker heading a strip, motor protectors and contactors in a column (LAY-026)."""
    return library.placed_as(cat, "COLUMN", "TURNED")


def across(cat, n):
    """How wide the part's run is across a column."""
    if turned(cat):
        return _fp(cat).height
    return _fp(cat).width * (n if side_by_side(cat, n) else 1)


def _strip_block(sh, at, rail_u, v, strips, items, labels=None):
    """Draw a block of terminal strips down a vertical rail from v; return where it ends. The
    strips butt together, a marker naming each, with end clamps only at the block's ends (LAY-015).
    A strip that starts with a breaker (CB2) is marker, breaker, the terminals it feeds, then a clamp
    before the rest of the strip, as TAS draws the 24VDC DIST block (LAY-003, LAY-004: HOFL and JED
    Pond RIO). strips: [(name, [(catalog, count)], breaker)]. With sh=None only measure it. Marker names
    go in labels as (name, x, y), drawn by the caller after the wipes are flushed."""
    clamp, marker = _fp("0800886"), _fp("0803122")
    clamps = 2                                 # the block's two ends; a breaker's run adds one (below)
    if sh:
        note(items, "0800886", clamp.draw(sh, *at(rail_u, v), SCALE, anchor="top", wipe=True))
    v += clamp.height
    for label, parts, breaker in strips:
        if sh:
            mbox = marker.draw(sh, *at(rail_u, v), SCALE, anchor="top", wipe=True)
            note(items, "0803122", mbox)
            if labels is not None:
                labels.append((label, *at(rail_u, v + marker.height / 2), mbox))     # the marker's centre
        v += marker.height
        if breaker:
            f = _fp(breaker)
            if sh:
                box = _draw_turned(sh, f, *at(rail_u, v))         # breaker turned to sit on the vertical rail
                note(items, breaker, box)
                balloon(sh, *at(rail_u + 2.6, v + f.width / 2), items.get(breaker), box=box, axis="beside")
            v += f.width
        first = v
        ballooned = set()                               # one balloon a catalog a strip: an alternating Modbus strip (3214366, 3214360 per device)
        for g, (cat, n) in enumerate(parts):
            f = _fp(cat)
            box = None
            if turned(cat):                             # a run of rail devices, each turned onto the rail
                step = max(f.width, getattr(parts, "pitch", 0.0))       # each in the middle of its pitch
                for _ in range(n):
                    if sh:
                        one = _draw_turned(sh, f, *at(rail_u, v + (step - f.width) / 2))
                        box = union(box, one)
                        note(items, cat, one)
                    v += step
                if sh:
                    balloon(sh, *at(rail_u + f.y1 + 0.6, first + f.width / 2), items.get(cat), box=box, axis="beside")
                first = v
                continue
            if centred(cat):                            # a device: centred on the column, several side by side (LAY-020)
                stack = getattr(parts, "stack", 1)      # stacked in depth: one footprint for up to `stack` of them
                shown = -(-n // stack)       # see shown()
                k_n = shown if side_by_side(cat, shown) else 1
                u0 = rail_u - k_n * f.width / 2         # placed by its outline: drawings put their origin anywhere
                above, below = library.clearance(cat)    # room for the leads that leave it (antenna jack below, wired top blocks above)
                for _ in range(shown // k_n):
                    v += above
                    if sh:
                        for k in range(k_n):
                            box = union(box, f.draw(sh, *at(u0 + k * f.width, v), SCALE, anchor="topleft", wipe=True))
                            note(items, cat, box)
                    v += f.height + below
                if stack > 1 and sh:                    # as the RENA CTB SUB sheet: "QTY 3 STACKED", beside the part
                    for i, word in enumerate((f"QTY {n}", "STACKED")):     # two short lines: a column is narrow
                        sh.text(word, *at(u0 + k_n * f.width + 0.2, first + 1.0 + 0.3 * i), size=5.43, align="l")
                if sh:
                    balloon(sh, *at(u0 + k_n * f.width + 0.6, first + 0.4), items.get(cat), box=box, axis="beside")
                first = v
                continue
            for _ in range(n):
                if sh:
                    one = f.draw(sh, *at(rail_u, v), SCALE, anchor="top", wipe=True)     # origin on the rail, starting at v
                    box = union(box, one)
                    note(items, cat, one)
                v += f.height
            if sh and cat not in ballooned:
                balloon(sh, *at(rail_u + f.x1 + 0.6, first + 0.4), items.get(cat), box=box, axis="beside")
                ballooned.add(cat)
            first = v
            if breaker and g == 0 and len(parts) > 1:   # a clamp closes the breaker's terminals before the strip (LAY-003)
                clamps += 1
                if sh:
                    note(items, "0800886", clamp.draw(sh, *at(rail_u, v), SCALE, anchor="top", wipe=True))
                v += clamp.height
                first = v
    if sh:
        box = clamp.draw(sh, *at(rail_u, v), SCALE, anchor="top", wipe=True)
        note(items, "0800886", box)
        balloon(sh, *at(rail_u - 2.6, v + clamp.height / 2), items.get("0800886"), box=box, axis="beside")
        if terminals([c for _, parts, _ in strips for c, _ in parts]):     # a block of strips, as against a device (hub, gateway)
            STRIPS.append({"names": [name for name, _, _ in strips], "markers": len(strips), "clamps": clamps})
    return v + clamp.height


def _draw_turned(sh, f, x, y):
    """A rail device (front view, origin on its rail) turned to sit on a vertical rail."""
    shape = sh.shape
    box = (x + f.y0 * K, y, x + f.y1 * K, y + f.width * K)
    shape.draw_rect(fitz.Rect(*box))
    shape.finish(color=None, fill=(1, 1, 1), width=0)
    for pl in f.lines:
        pts = [P(x + v * K, y + (u - f.x0) * K) for u, v in pl]
        for a, b in zip(pts, pts[1:]):
            shape.draw_line(a, b)
    shape.finish(color=(0, 0, 0), width=0.3, closePath=False)
    return box


def _frac(inches):
    whole = int(inches)
    six = round((inches - whole) * 16)
    if six == 16:
        whole, six = whole + 1, 0
    if six == 0:
        return f"{whole}"
    num, den = six, 16
    while num % 2 == 0:
        num, den = num // 2, den // 2
    return f"{whole} {num}/{den}"


def _dim_h(sh, x, y, length_in, text):
    x1 = x + length_in * K
    sh.line(P(x, y), P(x1, y))
    sh.line(P(x, y - 4), P(x, y + 4))
    sh.line(P(x1, y - 4), P(x1, y + 4))
    sh.text(text, (x + x1) / 2, y - 8, size=4.86, align="c")


def _dim_v(sh, x, y, length_in, text):
    y1 = y + length_in * K
    sh.line(P(x, y), P(x, y1))
    sh.line(P(x - 4, y), P(x + 4, y))
    sh.line(P(x - 4, y1), P(x + 4, y1))
    sh.text(text, x + 6, (y + y1) / 2 - 2.4, size=4.86)
