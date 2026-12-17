"""24VDC terminal strip details (TSDC): each terminal block of the layout drawn large, strip by
strip, with the fuse, tag and label on every terminal, as the TAS sheets do it.

Stacks follow the layout plan: the 120VAC group on the top rail, the 24VDC distribution strip,
then each block down the terminal columns (strips of a kind butted, a marker between). Fuse tags,
relay tags and labels come from the same rules as the wiring sheets, so the two agree.
"""
import re

import fitz
from fitz import Point as P

import footprints as fp
import library
import names
import panel_layouts
import power
import symbols as sym

PITCH = 9.75                          # row height at full size (the samples)
COLS = [0, 4.4, 20.7, 26.1, 42.5, 71.4, 96.6, 121.8, 146.9]
WIDTH = COLS[-1]
BOTTOM, TOP_ROOM = 650.0, 40.0
TS_TEXT = 5.43                       # the strip tag lines under a stack (TS:R0S1): TAS JED Pond RIO's TSDC prints them 5.43 pt
TITLES = {"MB": "MODBUS POWER, A, B, GND", "DI": "DISCRETE INPUTS", "DO": "DISCRETE OUTPUTS", "AI": "ANALOG INPUTS", "AO": "ANALOG OUTPUTS",
          "24VDC DIST": "24VDC DISTRIBUTION", "120VAC": "120VAC DISTRIBUTION"}
GROUP = {"DI": 4, "DO": 5, "AI": 6, "AO": 7}
PASS_THROUGH = "3214360"             # Modbus A, B, GND, one per device (DRW-020)
PT_IN = PITCH / 0.244                # sheet pt per real inch at scale 1: a UT 4 terminal (6.2 mm) is one row
UT6 = 8.2 / 6.2                      # a UT 6 terminal (3044131) is 8.2 mm: that much taller than a row
LEAD = 30.0                          # extra room left of a stack that carries a breaker (it is wider than the strip)
STACK_CX = 65.5                      # where the clamps, marker and breaker centre across a stack (at full size)


def stacks(plan, modules):
    """[(title, ts, [strip])], strip = (marker, rows, kind, extra); a row = list of cell texts. extra:
    {"breaker": (tag, catalog)} drawn under the marker (CB1 on the 120VAC stack, CB2 on the 24VDC stack), and
    {"lead": rows} the terminals fed by it (the 24VDC 0V incoming terminal, "1"), closed by a clamp before the
    rest of the strip (SUB sheet, LAY-003), {"parts": [(catalog, rows)]} the part each run of rows is, one balloon
    each (DRW-025). A column block is one stack, as the SUB sheet builds it: its strips butt between two clamps,
    a marker over each (a Modbus strip alternates per device, its fuse then its A, B, GND: one strip, LAY-017).
    ts: the stack's strip tag, or a list of them when the block's strips each carry one."""
    running = {k: 0 for k in GROUP}
    first, mb = {}, 0
    for m in modules:                            # in slot order (workbook.load sorts them)
        first[names.key(m)] = running[m["kind"]]
        running[m["kind"]] += m["points"]
    by_card = {names.key(m): m for m in modules}
    cb1 = next((c for row in plan.rows for b in row for _, cats in b["groups"] for c in cats
                if library.get(c, "Kind") == "BREAKER"), None)
    cb2 = next((brk for col in plan.columns for block in col for name, _, brk in block
                if name.upper() == "24VDC DIST" and brk), None)
    ac = next((cats for row in plan.rows for b in row for label, cats in b["groups"]
               if cb1 and cb1 in cats), [])
    terms = [c for c in ac if library.get(c, "Kind") == "TERMINAL"]       # L, N, then the ground terminal (UT 6-PE)
    ac_parts = [(terms[0], 2), (terms[2], 1)] if len(terms) == 3 else []     # L and N, then GND: a balloon each run
    out = [("120VAC", "TS:120VAC DIST", [("INCOMING 120VAC", [["L"], ["N"], ["GND"]], "120VAC",
                                          dict({"breaker": ("CB1", cb1)} if cb1 else {}, parts=ac_parts))])]
    n = power.positions_needed(modules, len(power.plan_devices(plan)))
    dist = next((parts for col in plan.columns for block in col for name, parts, _ in block
                 if name.upper() == "24VDC DIST"), [])
    out.append(("24VDC DIST", "TS:24V DIST",
                [("24VDC DIST", [["5A", f"FU{power.GROUP + i}", str(i)] for i in range(n)], "24VDC DIST",
                  dict({"breaker": ("CB2", cb2), "lead": [["1"]]} if cb2 else {},
                       parts=[(c, k) for c, k in dist if c != "3044131"] if cb2 else dist))]))
    for col in plan.columns:
        for block in col:
            strips, kinds, mbs = [], [], []
            for name, parts, breaker in block:
                if name.upper() == "24VDC DIST":
                    continue
                card = names.STRIP.fullmatch(name.upper())
                if not card:                     # a Modbus strip (DRW-020); other devices on the rail are not listed
                    cats = [c for c, k in parts for _ in range(k)]
                    if power.FUSED_TERMINAL in cats and PASS_THROUGH in cats:      # LAY-017: per device its fuse, then A, B, GND
                        n = cats.count(power.FUSED_TERMINAL)
                        rows = [r for i in range(n) for r in
                                (("MBPWR", [power.MODBUS_RATING, f"FU{power.MODBUS_SHEET + mb + i}", f"MB{mb + i + 1}"]),
                                 ("MBSIG", [f"MB{mb + i + 1}"]))]
                        strips.append((name, rows, "MB", {"parts": [(power.FUSED_TERMINAL, 1), (PASS_THROUGH, 1)]}))
                        mbs.append(f"TS:{name}")
                        mb += n
                    elif power.FUSED_TERMINAL in cats:        # fused: a fuse and its rating per device, FU8000 up
                        n = cats.count(power.FUSED_TERMINAL)
                        rows = [[power.MODBUS_RATING, f"FU{power.MODBUS_SHEET + mb + i}", f"MB{i + 1}"] for i in range(n)]
                        strips.append((name, rows, "MBPWR", {"parts": [(power.FUSED_TERMINAL, n)]}))
                        mbs.append(f"TS:{name}")
                        mb += n
                    elif PASS_THROUGH in cats:      # pass-through: A, B, GND per device
                        n = cats.count(PASS_THROUGH)
                        strips.append((name, [[f"MB{i + 1}"] for i in range(n)], "MBSIG", {"parts": [(PASS_THROUGH, n)]}))
                        mbs.append(f"TS:{name}")
                    continue
                rack, slot, kind = int(card.group(1)), int(card.group(2)), card.group(3)
                m, base = by_card[(rack, slot, kind)], first[(rack, slot, kind)]
                pts = {p["Channel"]: p for p in m["channels"].values()}
                if kind == "DO":
                    rows = [["CR", f"CR{base + ch}"] for ch in range(m["points"])]
                    rows += [["DO", f"DO{ch}"] for ch in range(m["points"])]
                else:
                    rating = "1A" if kind == "DI" else "1/4A"
                    rows = [[pts.get(ch, {}).get("Fuse") or rating, f"FU{GROUP[kind] * 1000 + base + ch}",
                             f"{kind}{ch}"] for ch in range(m["points"])]
                strips.append((name, rows, kind, {"parts": list(parts)}))
                kinds.append((rack, slot, kind))
            if mbs:                              # Modbus strips: one stack, each strip's own tag under it
                out.append(("MB", mbs, strips))
            elif strips:
                k = kinds[0][2]
                cards = [(r, s) for r, s, _ in kinds]
                ts = f"TS:{names.card(*cards[0])}" + (f"-{names.card(*cards[-1])}" if len(cards) > 1 else "")
                if any((m["rack"], m["slot"]) in cards and m["kind"] != k for m in modules):    # one slot, two strips (Micro800 on-board
                    ts += k                                                         # DI and DO): the tag names the kind (Arkema TS:R0S0DI)
                out.append((k, ts, strips))
    return out


def card_tags(plan, modules):
    """{(slot, kind): strip tag} of every card the strip details draw, TS:R0S1, TS:R0S1-R0S5 for butted strips of one kind,
    TS:R0S0DI where one slot has two strips: the tag the wiring sheets print above that card's fuses and terminals
    (DRW-023)."""
    out = {}
    for kind, ts, strips in stacks(plan, modules):
        if isinstance(ts, str):
            for marker, *_ in strips:
                m = names.STRIP.fullmatch(marker.upper())
                if m:
                    out[(int(m.group(1)), int(m.group(2)), m.group(3))] = ts
    return out


def default_tag(modules, module):
    """The strip tag of a card when there are no strip details to read it from: TS:R0S<slot>, with the kind added where
    the slot has two strips (the Micro800's on-board DI and DO)."""
    two = any(names.key(m)[:2] == names.key(module)[:2] and m["kind"] != module["kind"] for m in modules)
    return f"TS:{names.card(module['rack'], module['slot'])}" + (module["kind"] if two else "")


def sheets_needed(plan, modules):
    return len(_pages(stacks(plan, modules)))


def _row_h(kind, s):
    """Row height: a UT 6 terminal (the 120VAC rows) is taller than a UT 4."""
    return PITCH * s * (UT6 if kind == "120VAC" else 1.0)


def _breaker_h(cat, s):
    """Height a breaker takes down the stack: its pole width, turned onto the vertical rail."""
    return fp.load(library.footprint(cat)).width * PT_IN * s


def _height(strips, s):
    """Height of a stack: end clamps, then per strip its marker, breaker, lead terminals, rows and the clamp
    that closes the lead."""
    total = 2 * 15.0 * s
    for _, rows, k, extra in strips:
        total += 15.7 * s + sum(_row_h(k, s) for _ in rows)
        if extra.get("breaker"):
            total += _breaker_h(extra["breaker"][1], s)
        if extra.get("lead"):
            total += len(extra["lead"]) * _row_h("120VAC", s) + 15.0 * s
    return total


def _scale(st):
    """Scale of the sheet: the tallest stack fits above the title block, at most full size."""
    tall = max(_height(strips, 1.0) + 18.0 for _, _, strips in st)
    return min(1.0, (BOTTOM - TOP_ROOM - 30) / tall)


def _pages(st):
    s = _scale(st)
    pages, page, x = [], [], 40.0
    for stack in st:
        lead = LEAD * s if any(e.get("breaker") for _, _, _, e in stack[2]) else 0.0
        w = max(WIDTH * s + 30, 125) + (lead + 10 if lead else 0.0)
        if page and x + w > 1200:
            pages.append(page)
            page, x = [], 40.0
        page.append((x + lead, stack))
        x += w
    if page:
        pages.append(page)
    return pages


def draw(sh, plan, modules, items, index=0):
    st = stacks(plan, modules)
    s = _scale(st)
    drawn = [_stack(sh, x, s, kind, ts, strips, items) for x, (kind, ts, strips) in _pages(st)[index]]
    panel_layouts.remember(sh.page, strips=drawn)       # qc.tsdc_strips compares them with the SUB sheet's blocks


def _stack(sh, x, s, kind, ts, strips, items):
    y = BOTTOM - _height(strips, s)
    cx0 = x + STACK_CX * s
    bx = x + 103.8 * s + 9.0                     # beside the end clamps and markers, whose width is narrower than the rows
    clamps, markers, kinds, balloons = 1, 0, ["0800886", "0803122"], ["0800886"]
    _clamp(sh, x, y, s)
    sym_balloon(sh, bx, y + 7.5 * s, items.get("0800886"))      # each kind of part in a stack is ballooned (DRW-025)
    y += 15.0 * s
    for n, (marker, rows, k, extra) in enumerate(strips):
        _marker(sh, x, y, s, marker)
        markers += 1
        if n == 0:
            sym_balloon(sh, bx, y + 7.85 * s, items.get("0803122"))
            balloons.append("0803122")
        y += 15.7 * s
        if extra.get("breaker"):
            tag, cat = extra["breaker"]
            h = _breaker_h(cat, s)
            right = _breaker(sh, cx0, y, s, cat, tag, _rating(cat))
            sym_balloon(sh, right + 11.0, y + h / 2, items.get(cat))
            kinds.append(cat)
            balloons.append(cat)
            y += h
        if extra.get("lead"):                   # the terminals the breaker feeds, then a clamp (LAY-003)
            for row in extra["lead"]:
                _lead(sh, x, y, s, row[0])
                sym_balloon(sh, x + WIDTH * s + 10, y + _row_h("120VAC", s) / 2, items.get("3044131"))
                kinds.append("3044131")
                balloons.append("3044131")
                y += _row_h("120VAC", s)
            _clamp(sh, x, y, s)
            clamps += 1
            y += 15.0 * s
        runs = list(extra.get("parts") or [(PART_OF[k], len(rows))])     # the part each run of rows is: a balloon each
        at, ri = y, 0
        for cat, count in runs:
            h = sum(_row_h(k, s) for _ in range(count))
            sym_balloon(sh, x + WIDTH * s + 10, at + min(6.0, h / 2), items.get(cat))
            kinds.append(cat)
            balloons.append(cat)
            at += h
        for row in rows:
            rk, row = row if k == "MB" else (k, row)      # an alternating Modbus strip names each row's kind
            _row(sh, x, y, s, rk, row)
            y += _row_h(rk, s)
    _clamp(sh, x, y, s)
    clamps += 1
    cx = x + WIDTH * s / 2
    size = 10.86 * min(1, s + 0.2)
    half = max(55.0, sh.width(TITLES[kind], size) / 2 + 3.0)
    sh.text(TITLES[kind], cx, BOTTOM + 7.4, size=size, align="c")
    sh.line(P(cx - half, BOTTOM + 19.5), P(cx + half, BOTTOM + 19.5))
    for i, t in enumerate([ts] if isinstance(ts, str) else ts):      # a stack of strips with a tag each lists them
        sh.text(t, x, BOTTOM + 25.0 + 6.4 * i, size=TS_TEXT)
    return {"names": [m for m, *_ in strips], "clamps": clamps, "markers": markers, "kinds": sorted(set(kinds)),
            "ballooned": sorted({c for c in balloons if items.get(c) is not None})}


PART_OF = {"DI": "3214366", "AI": "3214321", "AO": "3214321", "24VDC DIST": "3214366", "DO": "2966171",
           "120VAC": "3044131", "MBPWR": "3214366", "MBSIG": PASS_THROUGH}      # a strip's part when the plan gives none


def _rating(cat):
    """A breaker's rating, read from its description (TMC 81C 20A ... 20A)."""
    found = re.findall(r"(\d+(?:\.\d+)?)A", library.get(cat, "Description"))
    return f"{found[-1]}A" if found else ""


def _breaker(sh, cx, y, s, cat, tag, rating):
    """The breaker's drawing turned onto the strip (its pole width down the rail), centred on cx, its top at y,
    with its tag and rating at the right of the body as TAS draws CB1 and CB2. Returns the x of its right end."""
    f = fp.load(library.footprint(cat))
    k = PT_IN * s
    ox = cx - (f.y0 + f.y1) / 2 * k
    sh.shape.draw_rect(fitz.Rect(ox + f.y0 * k, y, ox + f.y1 * k, y + f.width * k))
    sh.shape.finish(color=None, fill=(1, 1, 1), width=0)
    for pl in f.lines:
        pts = [P(ox + v * k, y + (u - f.x0) * k) for u, v in pl]
        for a, b in zip(pts, pts[1:]):
            sh.shape.draw_line(a, b)
    sh.shape.finish(color=(0, 0, 0), width=0.45 * max(s, 0.6), closePath=False)
    sh.flush()
    tx = ox + (f.y0 + 0.64 * (f.y1 - f.y0)) * k
    size = 6.0 * max(s, 0.6)
    sh.text(tag, tx, y + f.width * k / 2 - size * 1.05, size=size, align="c")
    sh.text(rating, tx, y + f.width * k / 2 + size * 0.05, size=size, align="c")
    return ox + f.y1 * k


def _lead(sh, x, y, s, label):
    """A UT 6 terminal under the breaker: the 24VDC 0V incoming terminal, "1" on sheet 2000."""
    h = _row_h("120VAC", s)
    x0, x1 = x + 28.2 * s, x + 102.7 * s
    sh.rect(x0, y, x1, y + h)
    sh.rect(x0 + 24 * s, y + 1.6 * s, x0 + 50 * s, y + h - 1.6 * s)
    dot = 2.6 * s
    for cx in (x0 + 12 * s, x0 + 62 * s):
        sh.circle(P(cx, y + h / 2), dot)
        sh.line(P(cx + dot * 0.7, y + h / 2 - dot * 0.7), P(cx - dot * 0.7, y + h / 2 + dot * 0.7))
    sh.line(P(x0 + 50 * s, y), P(x0 + 50 * s, y + h))
    t = 4.86 * s
    sh.text(label, x1 - 6 * s, y + h / 2 - t / 2, size=t, align="c")


def sym_balloon(sh, x, y, item):
    if item is None:
        return
    sh.circle(P(x, y), 5.4)
    sh.text(str(item), x, y - 2.0, size=5.43, align="c")


def _clamp(sh, x, y, s):
    sh.rect(x + 27.0 * s, y, x + 103.8 * s, y + 15.0 * s)
    sh.rect(x + 49.8 * s, y + 1.6 * s, x + 59.3 * s, y + 13.4 * s)
    sh.rect(x + 71.6 * s, y + 1.6 * s, x + 81.2 * s, y + 13.4 * s)
    sym.screw(sh, x + 65.5 * s, y + 7.5 * s) if s > 0.6 else sh.circle(P(x + 65.5 * s, y + 7.5 * s), 3.4 * s)


def _marker(sh, x, y, s, label):
    sh.rect(x + 28.2 * s, y, x + 102.7 * s, y + 15.7 * s)
    sh.text(label, x + 65.4 * s, y + 4.5 * s, size=6.79 * s, align="c")


def _row(sh, x, y, s, kind, row):
    p = _row_h(kind, s)
    xs = [x + c * s for c in COLS]
    sh.line(P(xs[0], y), P(xs[-1], y))
    sh.line(P(xs[0], y + p), P(xs[-1], y + p))
    for c in xs:
        sh.line(P(c, y), P(c, y + p))
    mid, t = y + p / 2, 4.86 * s
    dot = 2.6 * s

    def screw(cx):
        sh.circle(P(cx, mid), dot)
        sh.line(P(cx + dot * 0.7, mid - dot * 0.7), P(cx - dot * 0.7, mid + dot * 0.7))

    if kind == "120VAC":
        screw(xs[1] + 8.1 * s)
        screw(xs[3] + 8.2 * s)
        sh.text(row[0], (xs[5] + xs[6]) / 2, mid - t / 2, size=t, align="c")
        return
    if kind == "DO" and row[0] == "CR":
        screw(xs[1] + 8.1 * s)
        screw(xs[3] + 8.2 * s)
        sh.circle(P(xs[4] + 4.0 * s, mid), 1.2 * s)
        sh.text(row[1], (xs[4] + xs[5]) / 2, mid - t / 2, size=t, align="c")      # inside the relay's cell, clear of its centre line
        screw(xs[6] + 6.0 * s)
        screw(xs[7] + 6.0 * s)
        return
    if kind == "DO":
        screw(xs[3] + 8.2 * s)
        sh.rect(xs[4] + 6 * s, mid - 3 * s, xs[4] + 12 * s, mid + 3 * s)
        sh.rect(xs[4] + 16 * s, mid - 3 * s, xs[4] + 22 * s, mid + 3 * s)
        screw(xs[6] + 3.0 * s)
        sh.text(row[1], xs[6] + 7.5 * s, mid - t / 2, size=t)
        return
    if kind == "MBSIG":                  # three layers: A, B, GND for device n (RENA CTB, XTO ETX 5 Skids)
        screw(xs[1] + 8.1 * s)
        screw(xs[3] + 8.2 * s)
        sh.text(row[0], (xs[4] + xs[5]) / 2, mid - t / 2, size=t, align="c")
        for col, name, dx in ((5, "A", 5.8), (6, "B", 5.8), (7, "GND", 7.0)):
            screw(xs[col] + 3.0 * s)
            sh.text(name, xs[col] + dx * s, mid - t / 2, size=t)
        return
    rating, fuse, label = row
    screw(xs[1] + 8.1 * s)
    screw(xs[3] + 8.2 * s)
    sh.text(rating, (xs[4] + xs[5]) / 2, mid - t / 2, size=t, align="c")
    screw(xs[5] + 3.0 * s)
    sh.text(fuse, xs[5] + 5.8 * s, mid - t / 2 + 0.2 * s, size=t * 0.9)   # FU8000 must stay inside its cell
    screw(xs[6] + 3.0 * s)
    sh.text(label, xs[6] + 8.9 * s, mid - t / 2, size=t)
    if kind in ("AI", "AO"):
        screw(xs[7] + 3.0 * s)
        sh.text("GND", xs[7] + 7.0 * s, mid - t / 2, size=t)
    if kind == "MBPWR":                  # the 0V tier beside the fuse (XTO ETX 5 Skids, RENA CTB)
        screw(xs[7] + 3.0 * s)
        sh.text("0V", xs[7] + 7.0 * s, mid - t / 2, size=t)
