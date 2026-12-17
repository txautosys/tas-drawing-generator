"""Connector details: each receptacle through the enclosure's bottom (Layout BOTTOM rows, Kind RECEPTACLE), its pins and
where each lead lands, as TAS W245536 REV 3.0 sheet 12 (Jose, TURCK CONNECTOR DETAILS) draws them.

What a pin carries comes from the workbook, not from this code:
  - a receptacle whose tag is a point's Tag with Device PE is a 3-wire photo eye on an M12: pin 1 BRN +24VDC, pin 2 WHT
    not used, pin 3 BLU 0V, pin 4 BLK the point's terminal (typicals/di_dist.py wires the same eye on the DI sheet);
  - any other receptacle takes its leads from the Connections tab: To is the receptacle's tag, with its pin when the
    pins are numbered ("FIRE REL 1"), From the terminal the lead lands on ("TB1 14", "GND" for the ground bar, blank
    for a pin not used), Color the lead's colour and Notes what it carries ("POWER +", "MOTOR UP").
The +24VDC and 0V terminals (Rack tab Field Terminals, +24 and 0V) are drawn once, as buses down the sheet."""
import re

from fitz import Point as P

import library
import symbols as sym
from project import rows, text
from sheet import Y

SHEET = 9000            # after the I/O sheets; 6000 is the analog inputs' group
TITLE = "CONNECTOR DETAILS"
TERM_X = 120.0          # a lead's own terminal, left edge
PLUS_X, ZERO_X = 300.0, 330.0      # the +24VDC and 0V buses
FUNC_X = 470.0          # what the lead carries, right-aligned
PIN_X0, PIN_X1 = 480.0, 580.0      # the lead, labelled PIN n-COLOUR
BOX_X0, BOX_X1 = 610.0, 640.0      # the receptacle
WALL_X = 640.0          # the enclosure wall: ENCLOSURE left, FIELD right
CABLE_X = 760.0         # the field cable ends at the device
DEV_X = 780.0
PE_PINS = ((1, "BRN", "POWER +", "+24"), (2, "WHT", "NOT USED", None), (3, "BLU", "POWER -", "0V"), (4, "BLK", "SIGNAL", "PT"))


def receptacles(plan):
    """[(tag, catalog)] of the receptacles on the bottom view, left to right as the Layout tab lists them."""
    return [(g, cats[0]) for g, cats, _ in getattr(plan, "bottom", []) if cats and library.get(cats[0], "Kind") == "RECEPTACLE"]


def applies(plan):
    return bool(receptacles(plan))


def read(wb, panel):
    """The Connections and Devices rows the sheet draws from."""
    conns = [r for r in rows(wb["Connections"], panel) if text(r["To"])]
    devices = {text(d["Tag"]).upper(): text(d["Description"]) for d in rows(wb["Devices"], panel) if text(d["Tag"])}
    return conns, devices


def _split(t):
    t = text(t)
    strip, _, name = t.rpartition(" ")
    return (strip or None, name) if t else None


def leads(tag, modules, conns):
    """[(pin, colour, function, source)] of one receptacle; source ("TB1", "9"), "+24", "0V", "GND" or None; and the
    point it serves (or None)."""
    for m in modules:
        for ch, pt in sorted(m["channels"].items()):
            if pt["Tag"].upper() == tag.upper() and pt["Device"] == "PE":
                own = _split(pt.get("Terminal")) or (None, f"DI{ch}")
                return [(n, c, f, own if s == "PT" else s) for n, c, f, s in PE_PINS], (m, ch, pt)
    out = []
    for r in conns:
        mt = re.fullmatch(r"(.+?)(?:\s+(\d+))?", text(r["To"]).upper())
        if mt.group(1) != tag.upper():
            continue
        frm = text(r["From"]).upper()
        out.append((int(mt.group(2)) if mt.group(2) else None, text(r["Color"]).upper(), text(r["Notes"]).upper(),
                    frm if frm in ("GND", "+24", "0V") else _split(r["From"]) if frm else None))
    return out, None


def draw(sh, plan, modules, conns, devices):
    sh.line_refs(SHEET)
    shared = {}
    for m in modules:
        shared.update(m.get("field_terminals") or {})
    named = {k: _split(v) for k, v in shared.items()}
    blocks = []
    line = 4
    for tag, cat in receptacles(plan):
        ls, point = leads(tag, modules, conns)
        if not ls:
            continue
        blocks.append((tag, cat, line, ls, point))
        line += len(ls) + 3
    buses = {"+24": [], "0V": []}
    for tag, cat, top, ls, point in blocks:
        for i, (pin, colour, func, src) in enumerate(ls):
            y = Y(top + i)
            pin_text = f"PIN {pin}-{colour}" if pin else colour
            sh.text(func or "NOT USED", FUNC_X, y - 1.9, align="r")
            sh.line(P(PIN_X0, y), P(PIN_X1, y), P(BOX_X0, y))
            sh.text(pin_text, (PIN_X0 + PIN_X1) / 2, y - 6.0, align="c")
            if src is None:
                continue
            end = FUNC_X - sh.width(func or "NOT USED") - 4.0
            src = next((k for k, v in named.items() if v and src == v and k in buses), src)    # TB1 36 is the 0V bus
            if src in buses:
                x = PLUS_X if src == "+24" else ZERO_X
                buses[src].append(y)
                sh.line(P(x, y), P(end, y))
                sym.junction(sh, x, y)
            elif src == "GND":
                sh.line(P(TERM_X + 14.4, y), P(end, y))
                sh.line(P(TERM_X + 14.4, y), P(TERM_X + 14.4, y + 4.0))
                sym.ground(sh, TERM_X + 14.4, y + 4.0)
            else:
                strip, name = src
                sym.terminal(sh, TERM_X, y, name, strip)
                sh.line(P(TERM_X + 14.4, y), P(end, y))
        y0, y1 = Y(top) - 5.0, Y(top + len(ls) - 1) + 5.0
        sh.rect(BOX_X0, y0, BOX_X1, y1)
        sh.text(tag, WALL_X - 3.0, y0 - 13.0, align="r")                 # inside the wall: the receptacle is the panel's
        sh.text(cat, WALL_X - 3.0, y0 - 7.0, size=3.88, align="r")
        ym = (y0 + y1) / 2
        sh.line(P(BOX_X1, ym), P(CABLE_X, ym), dashed=True)
        _device(sh, tag, ym, point, devices)
    for src, ys in buses.items():
        if not ys:
            continue
        x = PLUS_X if src == "+24" else ZERO_X
        top = Y(2)
        sh.line(P(x, top), P(x, max(ys)))
        strip, name = named.get(src) or (None, src)
        sym.terminal(sh, x - 7.2, top - 7.2, name, strip)
        sh.text("+24VDC" if src == "+24" else "0VDC", x, top - 25.0, size=3.88, align="c")
    sh.line(P(WALL_X, Y(2)), P(WALL_X, Y(line)))
    sh.text("ENCLOSURE", WALL_X - 4.0, Y(line) + 2.0, size=6.48, align="r")
    sh.text("FIELD", WALL_X + 4.0, Y(line) + 2.0, size=6.48)


def _device(sh, tag, y, point, devices):
    """The field end of a receptacle's cable: the photo eye (as the DI sheet draws it) or a box naming the device."""
    if point:
        m, ch, pt = point
        r = 9.0
        cx = CABLE_X + r
        sh.line(P(cx, y - r), P(cx + r, y), P(cx, y + r), P(cx - r, y), P(cx, y - r))
        sh.line(P(cx - 3.5, y + 3.5), P(cx + 3.0, y - 3.0))
        name = (library.terminal(m["catalog"], m["kind"], ch) or (f"DI{ch}", ""))[0]
        lines = [pt["Description"].upper(), f"{pt['Tag']}  {name}"]
        for i, s in enumerate(lines):
            sh.text(s, DEV_X + 12.0, y - 6.0 + 7.2 * i)
        return
    desc = devices.get(tag.upper(), "")
    words, lines = desc.upper().split(), []
    for w in words:
        if lines and sh.width(lines[-1] + " " + w) <= 200.0:
            lines[-1] += " " + w
        else:
            lines.append(w)
    lines = [tag] + lines
    h = 7.2 * len(lines) + 6.0
    sh.rect(CABLE_X, y - h / 2, CABLE_X + 215.0, y + h / 2)
    for i, s in enumerate(lines):
        sh.text(s, CABLE_X + 5.0, y - h / 2 + 3.0 + 7.2 * i)
