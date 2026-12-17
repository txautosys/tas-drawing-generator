"""24VDC power distribution sheets (the 2000 group), drawn from the rack, as the TAS sheets do it.

CB2 feeds the 24V DIST fused terminals (TS:24V DIST, FU2000 up): positions 0 and 1 power the
adapter or controller (MOD PWR, SA PWR), then one circuit per I/O card in slot order:
  DI  +24V to the card's first sheet, line 01
  DO  module power to its last sheet, line 36 (LA+), with its 0V to line 38 (LA-);
      +24V and 0V to its first sheet, line 01
  AI  +24V to its first sheet, line 01; 0V to its last sheet, line 40 (IN 7-)
  AO  none (powered from the backplane)
then one circuit per powered 24V device the plan places (Parts Power "24V FUSED": gateway, switch, isolator, HMI ...),
drawn on the power sheet itself: +24V to its + terminal, 0V back from its - terminal; and one circuit per
strip of fused terminals the plan places beside the cards (the Modbus power strip: RENA CTB sends a 24V DIST
circuit to its RS-485 sheets, 8000 up, where each device has its own fuse): +24V and 0V to sheet 8000, drawn by
draw_rs485 with the devices' RS-485 wiring.
The rest of the positions are spare. Positions come in strips of 16; keep at least two spare.
Each half sheet holds 8 positions at 5-line pitch (the first half of sheet 2000 holds the
controller block and 6). Wire numbers are sheet and line; a circuit's 0V takes its +24V number
with A. The card's sources (+24V, 0V, module power) are calculated here, never typed.
"""
import math
import re

from fitz import Point as P

import library
import names
import symbols as sym
from sheet import Y

GROUP = 2000
PER_STRIP, SPARE_MIN = 16, 2
SPARE_SHARE = 0.10          # of the 24 V positions in use: TAS always leaves 10 to 20% (LAY-045)
MODBUS_SHEET = 8000                         # the RS-485 group of the TAS samples (RENA CTB, Civitas University, Magnolia): 8000 up
FUSED_TERMINAL = "3214366"                  # 2-layer fused terminal: its own strip is fed from a DIST circuit (DRW-020)
MODBUS_RATING = "1/4A"                      # per-device fuse (RENA CTB FU8000-FU8008, Civitas University FU8000s)
PS_REF, PS_WIRE = "100014", "100012"       # where the 24VDC comes from on the 120VAC sheet (1000): the supply's output wires run
                                            # on line 12, so they are numbered 100012 and 100012A (DRW-008; the TAS sheet says 100010)
HEAD_CLEAR = 48.0                           # pt: a bus's vertical labels start below the "+24VDC" / "0V" label at its head
HALF = 590.4                                # right half offset
PLUS_X, ZERO_X = 72.1, 504.1
FUSE_X, BRANCH_X, TO_X = 102.6, 86.6, 202.0
TERM_X, ZERO_BRANCH_X, FROM_X = 460.9, 489.2, 375.3
PLUS_GAUGE, ZERO_GAUGE, BUS_GAUGE = "18AWG:BLU", "18AWG:WHT/BLU", ("12AWG:BLU", "12AWG:WHT/BLU")
RATING = "5A"
# Which parts have a fuse of their own on the DIST strip is the library's Power column ("24V FUSED"):
# every powered device (Matt 2026-11-10); a stack light, horn or pilot light is Power "DO", fed from its DO point


CARD_STRIP = names.STRIP


DEVICE_TAGS = {"HMI": "HMI"}               # a device with no name in the plan is tagged by its kind where TAS does: HMI on the
                                            # power sheets of Civitas and Cow Horn (the catalog number is on the box)


def device_tag(cat):
    return DEVICE_TAGS.get(library.get(cat, "Kind"), cat)


def devices(groups):
    """(name, catalog) of each fused 24V device, and (name, catalog, count) of each strip of fused
    terminals fed from a DIST circuit of its own (a Modbus power strip); groups = [(group name,
    [catalog])] from the plan's rows and columns."""
    out = [(name or device_tag(cat), cat) for name, cats in groups for cat in cats
           if library.get(cat, "Power") == library.FUSED]
    for name, cats in groups:
        if name and FUSED_TERMINAL in cats and name.upper() != "24VDC DIST" and not CARD_STRIP.fullmatch(name.upper()):
            out.append((name, FUSED_TERMINAL, cats.count(FUSED_TERMINAL)))
    return out


def plan_devices(plan):
    """The fused devices and fed strips the plan places: on its rows, at the foot of its columns, on the door."""
    if not plan:
        return []
    future = lambda name: str(name or "").strip().upper().startswith("FUTURE")     # space kept, not fed (LAY-043)
    groups = [(g, cats) for row in plan.rows for b in row for g, cats in b["groups"] if not future(g)]
    groups += [(name, [c for c, k in parts for _ in range(k)]) for col in plan.columns for block in col
               for name, parts, _ in block if not future(name)]
    groups += [(name, cats) for name, cats, _ in plan.door + plan.inner + plan.inside + plan.top]
    groups += [(name, [cat]) for _, name, cat, _ in plan.mounts]
    return devices(groups)


def positions_needed(modules, n_devices=0):
    used = 2 + sum(1 for m in modules if m["kind"] != "AO") + n_devices
    spare = max(SPARE_MIN, math.ceil(SPARE_SHARE * used))        # 10% spare at the least, then up to a whole strip (LAY-045)
    return PER_STRIP * math.ceil((used + spare) / PER_STRIP)


def _place(pos):
    """Sheet number, line (1-90) of fuse position pos."""
    sheet, i = divmod(pos, 16)
    if sheet == 0 and i < 2:
        return GROUP, (7, 9)[i]
    if i < 8:
        return GROUP + sheet, (17 + 5 * (i - 2)) if sheet == 0 else (7 + 5 * i)
    return GROUP + sheet, 52 + 5 * (i - 8)


def wire(sheet, line, suffix=""):
    return f"{sheet}{line:02d}{suffix}"


def plan(modules, io_sheets, devs=()):
    """Circuits per position, and each card's sources. io_sheets: slot -> (first, last) sheet numbers;
    devs: (name, catalog[, count]) of the fused devices and fed strips, from plan_devices."""
    n = positions_needed(modules, len(devs))
    circuits = {}
    pos = 2
    for m in modules:                            # in slot order (workbook.load sorts them)
        if m["kind"] == "AO":
            continue
        if m["kind"] == "DO" and m["channels"] and not any(p["Type"] == "DO-RELAY" for p in m["channels"].values()):
            continue                             # contacts wired out directly: their commons are fed from the field or L1
        sheet, line = _place(pos)
        first, last = io_sheets[names.key(m)]
        plus = wire(sheet, line + 2)
        c = {"slot": m["slot"], "kind": m["kind"], "plus": plus, "plus_to": f"{first}01"}
        commons = library.commons(m["catalog"], m["kind"])
        if m["kind"] == "DO" and commons:        # relay outputs: commons fed +24V from the top of
            c.update(power=wire(sheet, line), power_to=f"{first}01", power_zero_to=None, zero_to=f"{first}01")
            m["module_power"], m["zero_source"] = c["power"], plus     # the first sheet, no LA-
        elif m["kind"] == "DO":
            c.update(power=wire(sheet, line), power_to=f"{last}36", power_zero_to=f"{last}38", zero_to=f"{first}01")
            m["module_power"], m["zero_source"] = c["power"], plus
        elif m["kind"] == "DI" and commons:      # sinking inputs: the commons to 0V, from the top
            c["zero_to"] = f"{first}01"
        elif m["kind"] == "AI":
            c["zero_to"] = f"{last}40"
        m["plus_source"] = plus
        circuits[pos] = c
        pos += 1
    for name, cat, *count in devs:
        if count:                                # a strip of fused terminals: +24V and 0V to its sheet
            sheet, line = _place(pos)
            plus = wire(sheet, line + 2)
            circuits[pos] = {"kind": "STRIP", "name": name, "count": count[0], "plus": plus,
                             "plus_to": f"{MODBUS_SHEET}01", "zero_to": f"{MODBUS_SHEET}01"}
        else:
            circuits[pos] = {"kind": "DEVICE", "name": name, "catalog": cat}
        pos += 1
    return n, circuits


def sheets(n):
    return math.ceil(n / 16)


def draw(sh, index, n, circuits, head, cb2="20A"):
    """Sheet `index` (0, 1 ...) of the group. head: (title, catalog) of the adapter or controller."""
    sheet = GROUP + index
    last = index == sheets(n) - 1
    for half in (0, 1):
        dx = HALF * half
        first_line = 1 + 45 * half
        for k in range(45):
            sh.text(f"{sheet}{first_line + k:02d}", 43.3 + dx, Y(k + 1) - 1.9, align="r")
        top_ref = PS_REF if (index == 0 and half == 0) else (wire(sheet, 45) if half == 1 else wire(sheet - 1, 90))
        bottom_ref = wire(sheet, 46) if half == 0 else (None if last else wire(sheet + 1, 1))
        for x, label in ((PLUS_X + dx, "+24VDC"), (ZERO_X + dx, "0V")):
            sym.tilde(sh, x, 36.1)
            sh.text(f"from {top_ref}", x, 28.8, align="c")
            sh.text(label, x + 1.8, 39.6)
            if bottom_ref:
                sym.tilde(sh, x, 684.1)
                sh.text(label, x + 1.8, 676.8)
                sh.text(f"to {bottom_ref}", x, 687.6, align="c")
        if index == 0 and half == 0:
            _source(sh, cb2)
        else:
            sh.line(P(PLUS_X + dx, 36.1), P(PLUS_X + dx, 684.1 if bottom_ref else _end(n, sheet, half)))
            sh.line(P(ZERO_X + dx, 36.1), P(ZERO_X + dx, 684.1 if bottom_ref else _end(n, sheet, half)))
            _bus_labels(sh, dx, 58.0)
    for pos in range(16 * index, min(16 * (index + 1), n)):
        s, line = _place(pos)
        half = 1 if line > 45 else 0
        dx, y = HALF * half, Y(line - 45 * half)
        _position(sh, dx, y, pos, circuits.get(pos), s, line)
    if index == 0:
        _controller(sh, head)


def _end(n, sheet, half):
    last_pos = n - 1
    s, line = _place(last_pos)
    return Y(line - 45 * (1 if line > 45 else 0))


def _bus_label(sh, x, number, gauge, ymid):
    """A bus's wire number (left of it) and gauge (right), reading upward, centred on ymid but clear of the
    "+24VDC" / "0V" label at the bus head (DRW-024)."""
    ymid = sym.below_head(sh, ymid, HEAD_CLEAR, number, gauge)
    sh.vtext(number, x - 5.6, ymid)
    sh.vtext(gauge, x + 1.9, ymid)


def _bus_labels(sh, dx, ymid, plus_no=f"{GROUP}06A", zero_no=f"{GROUP}06"):
    """Wire numbers and gauges of the +24VDC and 0V buses of a half sheet. A bus carried from another sheet
    keeps the number it has there (sheet 8000: 200079, 200079A)."""
    _bus_label(sh, PLUS_X + dx, plus_no, BUS_GAUGE[0], ymid)
    _bus_label(sh, ZERO_X + dx, zero_no, BUS_GAUGE[1], ymid)


def _source(sh, cb2="20A"):
    """Top of sheet 2000: 24VDC in, CB2, the 0V incoming terminal, the distribution bus."""
    sh.line(P(PLUS_X, 36.1), P(PLUS_X, Y(4)))
    _bus_label(sh, PLUS_X, PS_WIRE, BUS_GAUGE[0], 60.0)
    sh.circle(P(PLUS_X, Y(4) + 1.75), 1.75)
    sh.circle(P(PLUS_X, Y(6) - 1.75), 1.75)
    sh.bezier(P(PLUS_X - 1.2, Y(4) + 3.0), P(62.5, Y(4) + 9.0), P(62.5, Y(6) - 9.0), P(PLUS_X - 1.2, Y(6) - 3.0))
    sh.text("CB2", 79.3, 95.4)
    sh.text(cb2, 79.3, 102.6)
    sh.line(P(PLUS_X, Y(6)), P(PLUS_X, 684.1))
    sh.line(P(ZERO_X, 36.1), P(ZERO_X, 93.7))
    _bus_label(sh, ZERO_X, f"{PS_WIRE}A", BUS_GAUGE[1], 62.0)
    sh.rect(ZERO_X - 3.6, 93.7, ZERO_X + 3.6, 108.1)
    sh.vtext("1", ZERO_X - 1.6, 100.9, size=4.48)
    sh.text("24VDC INCOMING", 511.3, 99.0)
    sh.line(P(ZERO_X, 108.1), P(ZERO_X, 684.1))
    _bus_labels(sh, 0, 380.0)


def _position(sh, dx, y, pos, c, sheet, line):
    """One fused position: fuse from the +24V bus, its 0V terminal on the 0V bus, and the wires."""
    sym.junction(sh, PLUS_X + dx, y)
    sh.line(P(PLUS_X + dx, y), P(FUSE_X + dx - 1.75, y))
    sym.fuse_terminal(sh, FUSE_X + dx, y, RATING, f"FU{GROUP + pos}", "TS:24V DIST", lean="up")
    sym.terminal(sh, TERM_X + dx, y, str(pos), "TS:24V DIST")
    sh.line(P(TERM_X + dx + 14.4, y), P(ZERO_X + dx, y))
    sym.junction(sh, ZERO_X + dx, y)
    if pos < 2 or not c:
        return
    if c["kind"] == "DEVICE":
        _device(sh, dx, y, c, wire(sheet, line))
        return
    y2 = Y(line + 2 - 45 * (1 if line > 45 else 0))
    # +24V side
    sym.junction(sh, BRANCH_X + dx, y)
    sh.line(P(BRANCH_X + dx, y), P(BRANCH_X + dx, y2), P(TO_X + dx, y2))
    _to(sh, dx, y2, c["plus"], PLUS_GAUGE, c["plus_to"], "+24VDC")
    if c["kind"] == "DO":
        sh.line(P(FUSE_X + dx + 25.2 + 1.75, y), P(TO_X + dx, y))
        _to(sh, dx, y, c["power"], PLUS_GAUGE, c["power_to"], "+24VDC")
    # 0V side
    if c.get("zero_to"):
        sym.junction(sh, ZERO_BRANCH_X + dx, y)
        sh.line(P(ZERO_BRANCH_X + dx, y), P(ZERO_BRANCH_X + dx, y2), P(FROM_X + dx, y2))
        _back(sh, dx, y2, c["plus"] + "A", c["zero_to"])
    if c["kind"] == "DO" and c.get("power_zero_to"):
        sh.line(P(FROM_X + dx, y), P(TERM_X + dx, y))
        _back(sh, dx, y, c["power"] + "A", c["power_zero_to"])


def _device(sh, dx, y, c, w):
    """A fused 24V device drawn beside its position: + from the fuse, - back to the 0V terminal."""
    x0, x1 = 259.3 + dx, 345.7 + dx
    sh.rect(x0, y - 7.2, x1, y + 36.0)
    sh.text(c["name"], (x0 + x1) / 2, y - 15.5, align="c")       # clear of the box edge (DRW-024), as the controller's label
    sh.text(library.get(c["catalog"], "Mfg") or "", (x0 + x1) / 2, y + 17.3, align="c")
    sh.text(c["catalog"], (x0 + x1) / 2, y + 27.9, align="c")
    sh.line(P(FUSE_X + dx + 25.2 + 1.75, y), P(x0 + 1.3, y))
    sym.wire_label(sh, 195.1 + dx, y, w, PLUS_GAUGE)
    sym.screw(sh, x0 + 3.6, y)
    sh.text("+", x0 + 7.2, y - 1.9)
    sh.text("24VDC", x0 + 3.6, y + 5.3)
    sym.screw(sh, x1 - 3.6, y)
    sh.text("-", x1 - 11.6, y - 1.9)
    sh.text("0V", x1 - 3.6, y + 5.3, align="r")
    sh.line(P(x1 - 1.4, y), P(TERM_X + dx, y))
    sym.wire_label(sh, 402.6 + dx, y, w + "A", ZERO_GAUGE)


def _to(sh, dx, y, number, gauge, ref, label):
    sym.wire_label(sh, 144.2 + dx, y, number, gauge)
    sym.htilde(sh, TO_X + dx, y)
    sh.text(f"to {ref}", TO_X + dx + 3.5, y - 2.3)
    sh.text(label, TO_X + dx + 3.5, y + 3.4)


def _back(sh, dx, y, number, ref):
    sym.wire_label(sh, (FROM_X + ZERO_BRANCH_X) / 2 + dx, y, number, ZERO_GAUGE)
    sym.htilde(sh, FROM_X + dx, y)
    sh.text(f"to {ref}", FROM_X + dx - 3.6, y - 2.3, align="r")
    sh.text("0V", FROM_X + dx - 3.6, y + 3.4, align="r")


def _controller(sh, head):
    """The adapter or controller's power from positions 0 and 1, one per 24V input the library lists for it
    (Terminals, Kind POWER: MOD PWR and SA PWR on a 5069, one 24VDC on a Micro800), and its ground."""
    title, catalog = head
    x0, x1, top, bottom = 259.3, 345.7, 118.9, 198.1
    sh.rect(x0, top, x1, bottom)
    sh.text(title, (x0 + x1) / 2, 109.8, align="c")
    sh.text(library.get(catalog, "Mfg"), (x0 + x1) / 2, 142.9, align="c")
    sh.text(catalog, (x0 + x1) / 2, 153.5, align="c")
    inputs = [(7 + 2 * pos, name, pos) for pos, name in enumerate(library.power_inputs(catalog))]
    for line, name, pos in inputs:
        y = Y(line)
        w = wire(GROUP, line)
        sh.line(P(FUSE_X + 25.2 + 1.75, y), P(x0 + 1.3, y))
        sym.wire_label(sh, 195.1, y, w, PLUS_GAUGE)
        sym.screw(sh, x0 + 3.6, y)
        sh.text("+", 266.5, y - 1.9)
        sh.text(name, 262.9, y + 5.3)
        sym.screw(sh, x1 - 3.6, y)
        sh.text("-", 334.1, y - 1.9)
        sh.text(name, 342.1, y + 5.3, align="r")
        sh.line(P(x1 - 1.4, y), P(TERM_X, y))
        sym.wire_label(sh, 402.6, y, w + "A", ZERO_GAUGE)
    y = Y(11)
    sym.screw(sh, x1 - 3.6, y)
    sh.text("GND", 342.1, y + 5.3, align="r")
    sh.line(P(x1 - 1.4, y), P(417.7, y))
    sym.wire_label(sh, 402.6, y, wire(GROUP, 11), PLUS_GAUGE)
    sh.line(P(417.7, y - 6.8), P(417.7, y + 6.7))
    sh.line(P(421.0, y - 4.5), P(421.0, y + 4.5))
    sh.line(P(424.4, y - 2.3), P(424.4, y + 2.2))
    sh.text("GND1", 428.5, 185.4)
    sh.text("EQUIPMENT", 428.5, 192.6)


PORTS = {"HUB-485-4": 4, "HUB-485-8": 8}      # RS-485 outputs of the hubs the library knows
PER_SHEET = 4                                 # devices on one RS485 sheet (RENA CTB 8000-8008, Civitas University 8000-8001)
RS485_TITLE = "RS485 WIRING DIAGRAM"          # RENA CTB and Magnolia SWD 8000; the TOC legend's 80xx are "RS 485 MODULES"
RS_PLUS_X, RS_ZERO_X, RS_ZERO_FEED_X = 402.3, 416.2, 451.5     # RENA CTB 8000 (px / 1.3): the 24V and 0V buses; 0V arrives further right
RS_JOGS = (369.2, 437.0)                      # where the two buses turn to their arrows at the foot of a sheet
HUB_BOX, HUB_IN_X, HUB_OUT_X = (229.2, 301.5), 237.0, 294.6
GW_BOX, GW_OUT_X = (80.0, 170.0), 162.8
RS_FUSE_X, RS_TERM_X, DEVICE_X = 461.0, 467.0, 855.0
A_JOG_X, B_JOG_X, B_WIRE_X = 800.0, 827.0, 431.0
RS_GAUGE = "18AWG:WHT"                        # RS485 pairs (3R RENA CTB: 18AWG WHT)
BLOCK = 8                                     # lines a device takes: fuse, 0V, S+, S-/A, B, GND (RENA CTB 8000: lines 7, 15, 23, 31)


def comms(plan):
    """((name, catalog) of the gateway, (name, catalog) of the RS-485 hub) the plan places, None for one it does not."""
    if not plan:
        return None, None
    groups = [(g, cats) for row in plan.rows for b in row for g, cats in b["groups"]]
    groups += [(name, [c for c, k in parts for _ in range(k)]) for col in plan.columns for block in col
               for name, parts, _ in block]
    found = {}
    for name, cats in groups:
        for cat in cats:
            kind = library.get(cat, "Kind")
            if kind in ("GATEWAY", "RS-485 ISOLATOR"):
                found.setdefault(kind, (name or device_tag(cat), cat))
    return found.get("GATEWAY"), found.get("RS-485 ISOLATOR")


def rs485_problems(circuit, gateway, hub):
    """What stops the RS485 sheets being drawn: a gateway or hub the plan does not hold, or one whose terminals the
    library has no names for (Library/Terminals.xlsx), or more devices than the hub has ports."""
    out = []
    if not gateway or not hub:
        out.append(f"the plan has a MODBUS strip but no {'gateway' if not gateway else 'RS-485 hub'}: the RS485 sheets "
                   f"need both (the gateway's RS-485 terminals go to the hub, the hub's ports to the devices)")
        return out
    if not library.terminal(gateway[1], "RS485 OUT", 0):
        out.append(f"{gateway[1]} has no RS-485 terminal names in Library/Terminals.xlsx (Kind RS485 OUT): add them from the maker's manual")
    if not library.terminal(hub[1], "RS485 IN", 0) or not library.terminal(hub[1], "RS485 PORT", 0):
        out.append(f"{hub[1]} has no terminal names in Library/Terminals.xlsx (Kind RS485 IN, RS485 PORT): add them from the maker's drawing")
    if circuit["count"] > PORTS.get(hub[1], 0):
        out.append(f"{circuit['count']} Modbus devices, but {hub[1]} has {PORTS.get(hub[1], 0)} RS-485 outputs")
    return out


def rs485_sheets(circuit):
    return math.ceil(circuit["count"] / PER_SHEET)


def _modbus_device(sh, x, y, tag):
    """A powered RS-485 field device: four open tabs P+, P-, S+, S- (power, then the pair), a circle to the right that each
    tab's edges meet, as the RENA CTB and Civitas sheets draw it; x = the tabs' left edge, y = the P+ rung."""
    cy, r = y + 21.6, 34.0
    cx = x + 14.0 + r
    for k, label in enumerate(("P +", "P -", "S +", "S -")):
        ty = y + 14.4 * k
        ends = [cx - math.sqrt(r * r - (ty + d - cy) ** 2) for d in (-3.6, 3.6)]
        sh.line(P(ends[0], ty - 3.6), P(x, ty - 3.6), P(x, ty + 3.6), P(ends[1], ty + 3.6))
        sh.text(label, x + 4.9, ty - 1.9)
    sh.circle(P(cx, cy), r)
    sh.text(tag, cx, cy - 2.4, align="c")


def draw_rs485(sh, index, total, circuit, gateway, hub, rating=MODBUS_RATING):
    """Sheet 8000 + index, one hub's RS-485 wiring, as RENA CTB 8000-8008 and Civitas University 8000-8001 draw it: the gateway's
    RS-485 terminals to the hub's input, the hub's ports to the devices' A and B terminals of the MODBUS strip, and the devices' power
    on the same sheet: the DIST circuit's +24VDC and 0V buses from sheet 2000 (a carried wire keeps its number and gauge,
    DRW-008), and for each device its fused MODBUS PWR terminal (FU8000 up, 1/4A) and 0V terminal (MB1 ...). Four devices to a sheet;
    the hub's box runs on to the next sheet with their ports. Device wiring beyond the strips is field wiring, dashed."""
    sheet = MODBUS_SHEET + index
    n, first = circuit["count"], PER_SHEET * index
    mine = list(range(first, min(n, first + PER_SHEET)))
    last = index == total - 1
    for k in range(45):
        sh.text(f"{sheet}{k + 1:02d}", 43.3, Y(k + 1) - 1.9, align="r")
    used = {}

    def wire(line):
        """Wire number of this sheet's line, then A, B ... for further wires on it (DRW-008)."""
        i = used.get(line, 0)
        used[line] = i + 1
        return f"{sheet}{line:02d}" + ("" if i == 0 else chr(ord("A") + i - 1))

    # the two buses, from sheet 2000 or the sheet before
    plus_no, zero_no = circuit["plus"], circuit["plus"] + "A"
    top = circuit["plus"] if index == 0 else f"{sheet - 1}45"
    last_tap = Y(7 + BLOCK * (len(mine) - 1))
    foot = Y(43)
    zero_path = [P(RS_ZERO_FEED_X, 36.1), P(RS_ZERO_FEED_X, Y(5)), P(RS_ZERO_X, Y(5))]
    for x, label in ((RS_PLUS_X, "+24VDC"), (RS_ZERO_FEED_X, "0V")):
        sym.tilde(sh, x, 36.1)
        sh.text(f"from {top}", x, 28.8, align="c")
        sh.text(label, x + 1.8, 39.6)
    if last:
        sh.line(P(RS_PLUS_X, 36.1), P(RS_PLUS_X, last_tap))
        sh.line(*zero_path, P(RS_ZERO_X, last_tap + 14.4))
    else:
        sh.line(P(RS_PLUS_X, 36.1), P(RS_PLUS_X, foot), P(RS_JOGS[0], foot), P(RS_JOGS[0], Y(45)))
        sh.line(*zero_path, P(RS_ZERO_X, foot), P(RS_JOGS[1], foot), P(RS_JOGS[1], Y(45)))
        for x, label in ((RS_JOGS[0], "+24VDC"), (RS_JOGS[1], "0V")):
            sym.tilde(sh, x, Y(45))
            sh.text(label, x + 1.8, Y(45) - 7.3)
            sh.text(f"to {sheet + 1}01", x, Y(45) + 3.6, align="c")
    for x, no, gauge in ((RS_PLUS_X, plus_no, PLUS_GAUGE), (RS_ZERO_FEED_X, zero_no, ZERO_GAUGE)):
        ymid = sym.below_head(sh, 72.2, HEAD_CLEAR, no, gauge)
        sh.vtext(no, x - 5.6, ymid)
        sh.vtext(gauge, x + 1.9, ymid)

    # the hub's box: input on the first sheet, one A and B pair per device
    x0, x1 = HUB_BOX
    cx = (x0 + x1) / 2
    hub_top = 126.7 if index == 0 else 79.3
    last_pin = Y(7 + BLOCK * (len(mine) - 1) + 6)
    hub_bottom = last_pin + 27.0 if last else Y(40)
    if index == 0:
        for i, s_ in enumerate((library.get(hub[1], "Mfg"), hub[1], hub[0])):
            sh.text(s_, cx, 96.0 + 9.0 * i, size=7.77, align="c")
    else:
        sh.text(hub[0], cx, 61.5, size=7.77, align="c")
    sh.line(P(x0, hub_top), P(x0, hub_bottom))
    sh.line(P(x1, hub_top), P(x1, hub_bottom))
    for y_, broken in ((hub_top, index > 0), (hub_bottom, not last)):
        if broken:
            sh.line(P(x0, y_), P(x0 + 18.0, y_), P(x0 + 21.6, y_ + 6.2), P(x0 + 28.8, y_ - 6.3), P(x0 + 32.4, y_), P(x1, y_))
        else:
            sh.line(P(x0, y_), P(x1, y_))
    if index == 0:                                       # the gateway's RS-485 pair into the hub's input
        gx0, gx1 = GW_BOX
        sh.rect(gx0, hub_top, gx1, Y(15))
        for i, s_ in enumerate((gateway[0], library.get(gateway[1], "Mfg"), gateway[1])):
            sh.text(s_, (gx0 + gx1) / 2, 96.0 + 9.0 * i, size=7.77, align="c")
        for ch, line in ((0, 10), (1, 13)):
            y = Y(line)
            gname, _ = library.terminal(gateway[1], "RS485 OUT", ch)
            hname, _ = library.terminal(hub[1], "RS485 IN", ch)
            sym.screw(sh, GW_OUT_X, y)
            sh.text(gname, GW_OUT_X - 5.0, y - 1.9, align="r")
            sym.screw(sh, HUB_IN_X, y)
            sh.text(hname, HUB_IN_X + 5.0, y - 1.9)
            sh.line(P(GW_OUT_X + 3.4, y), P(HUB_IN_X - 3.4, y))
            sym.wire_label(sh, (gx1 + x0) / 2, y, wire(line), RS_GAUGE)

    # one block per device: fuse, 0V terminal, A, B, GND terminals, the field device
    name = circuit["name"]
    for j, dev in enumerate(mine):
        top_line = 7 + BLOCK * j
        y, y0v, ya, yb, yg = (Y(top_line + d) for d in (0, 1, 3, 4, 5))
        tag = f"MB{dev + 1}"
        sym.junction(sh, RS_PLUS_X, y)
        sh.line(P(RS_PLUS_X, y), P(RS_FUSE_X - 1.75, y))
        sym.fuse_terminal(sh, RS_FUSE_X, y, rating, f"FU{MODBUS_SHEET + dev}", f"TS:{name}", lean="up")
        sh.line(P(RS_FUSE_X + sym.FUSE_SPAN + 1.75, y), P(DEVICE_X, y), dashed=True)
        sym.junction(sh, RS_ZERO_X, y0v)
        sh.line(P(RS_ZERO_X, y0v), P(RS_TERM_X, y0v))
        sym.terminal(sh, RS_TERM_X, y0v, tag)            # the 0V terminal is named as on TSDC2 (DRW-023)
        sh.line(P(RS_TERM_X + 14.4, y0v), P(DEVICE_X, y0v), dashed=True)
        sym.terminal(sh, RS_TERM_X, ya, "A", "TS:MODBUS")
        sym.terminal(sh, RS_TERM_X, yb, "B")
        sym.terminal(sh, RS_TERM_X, yg, "GND")
        sh.line(P(RS_TERM_X + 14.4, ya), P(A_JOG_X, ya), P(A_JOG_X, ya - 14.4), P(DEVICE_X, ya - 14.4), dashed=True)
        sh.line(P(RS_TERM_X + 14.4, yb), P(B_JOG_X, yb), P(B_JOG_X, yb - 14.4), P(DEVICE_X, yb - 14.4), dashed=True)
        # the hub's port: A straight across to the A terminal, B across and up two lines to the B terminal
        for ch, line, y_term in ((0, top_line + 3, ya), (1, top_line + 6, yb)):
            pin_y = Y(line)
            pname, _ = library.terminal(hub[1], "RS485 PORT", 2 * dev + ch)
            sym.screw(sh, HUB_OUT_X, pin_y)
            sh.text(pname, HUB_OUT_X - 5.0, pin_y - 1.9, align="r")
            if ch == 0:
                sh.line(P(HUB_OUT_X + 3.4, pin_y), P(RS_TERM_X, y_term))
            else:
                sh.line(P(HUB_OUT_X + 3.4, pin_y), P(B_WIRE_X, pin_y), P(B_WIRE_X, y_term), P(RS_TERM_X, y_term))
            sym.wire_label(sh, (x1 + RS_PLUS_X) / 2, pin_y, wire(line), RS_GAUGE)
        _modbus_device(sh, DEVICE_X, y, tag)


# ---------------------------------------------------------------- 120VAC sheet (1000)
AC_SHEET = 1000


def draw_120vac(sh, ps, cb1):
    """120VAC in through CB1 and the TS:120VAC DIST terminals to the 24VDC supply PWS1, whose
    outputs feed sheet 2000. ps = (maker, catalog, rating); cb1 = rating."""
    for half in (0, 1):
        for k in range(45):
            sh.text(f"{AC_SHEET}{45 * half + k + 1:02d}", 42.3 + HALF * half, Y(k + 1) - 1.9, align="r")   # 1 pt left of 2000, as TAS
    y7, y9 = 130.6, 159.4
    for x, top, bottom, label in ((71.1, 51.4, y7, "120VAC"), (503.1, 51.4, y7, "N"), (517.4, 55.9, y9, "GND")):
        sym.tilde(sh, x, top)
        sh.line(P(x, top), P(x, bottom), dashed=True)
        sh.text(label, x + 1.8, top + 3.5)
        sym.junction(sh, x, bottom)
    # line: CB1, terminal L, PWS1
    sh.line(P(71.1, y7), P(99.9, y7))
    sh.circle(P(101.65, y7), 1.75)
    sh.circle(P(126.95, y7), 1.75)
    sh.bezier(P(102.9, y7 - 1.6), P(108.0, y7 - 9.0), P(120.6, y7 - 9.0), P(125.7, y7 - 1.6))
    sh.text("CB1", 114.3, 116.1, align="c")
    sh.text(cb1, 114.3, 135.9, align="c")
    sh.line(P(128.7, y7), P(150.3, y7))
    sym.terminal(sh, 150.3, y7, "L", "TS:120VAC DIST")
    sh.line(P(164.7, y7), P(240.3, y7))
    sym.wire_label(sh, 201.4, y7, f"{AC_SHEET}07", "14AWG:BLK")
    # the supply
    maker, catalog, rating = ps
    sh.rect(236.7, 119.8, 323.1, 184.6)
    sh.text("DC POWER SUPPLY", 279.9, 103.5, align="c")
    sh.text("PWS1", 279.9, 110.7, align="c")
    sh.text("120VAC", 242.6, 135.9)
    sh.text(maker, 279.9, 143.1, align="c")
    sh.text(catalog, 279.9, 153.9, align="c")
    sh.text("N", 319.5, 135.9, align="r")
    sh.text("GND", 319.5, 164.7, align="r")
    sh.text("+24VDC", 239.6, 176.9)
    sh.text(rating, 279.9, 176.9, align="c")
    sh.text("0V", 297.9, 176.9)
    for cx, cy in ((242.0, y7), (317.3, y7), (317.3, y9), (265.5, 179.0), (294.3, 179.0)):
        sym.screw(sh, cx, cy)
    # neutral and ground
    sh.line(P(319.5, y7), P(459.9, y7))
    sym.wire_label(sh, 395.1, y7, f"{AC_SHEET}07A", "14AWG:WHT")
    sym.terminal(sh, 459.9, y7, "N", "TS:120VAC DIST")
    sh.line(P(474.3, y7), P(503.1, y7))
    sh.line(P(319.5, y9), P(459.9, y9))
    sym.wire_label(sh, 389.7, y9, f"{AC_SHEET}09", "14AWG:GRN")
    sym.terminal(sh, 459.9, y9, "GND", "TS:120VAC DIST")   # the ground terminal is on the same strip as L and N (TSDC, SUB)
    sym.ground(sh, 467.1, y9 + 3.6)
    sh.line(P(474.3, y9), P(517.4, y9))
    # 24VDC out to sheet 2000
    yb = 202.6
    sh.line(P(265.5, 182.4), P(265.5, yb), P(135.9, yb), P(135.9, 231.4))
    sym.wire_label(sh, 164.7, yb, PS_WIRE, "12AWG:BLU")
    sh.line(P(294.3, 182.4), P(294.3, yb), P(423.9, yb), P(423.9, 231.4))
    sym.wire_label(sh, 395.1, yb, PS_WIRE + "A", "12AWG:WHT/BLU")
    for x, label in ((135.9, "+24VDC"), (423.9, "0V")):
        sym.tilde(sh, x, 231.4)
        sh.text(label, x + 1.8, 224.1)
        sh.text(f"to {GROUP}01", x, 234.9, align="c")
