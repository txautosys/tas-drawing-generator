"""How each kind of I/O module is laid out across its wiring sheets.

A layout owns the sheet-level parts: the module box and its header, the screw terminals,
the vertical buses and their off-sheet arrows. How a single point is drawn is the
typical's job (typicals/), chosen per point from the Points tab.
"""
import re

from fitz import Point as P

import symbols as sym
from sheet import Y

# Supply wiring colours (TAS standard on the samples).
PLUS_GAUGE, ZERO_GAUGE = "18AWG:BLU", "18AWG:WHT/BLU"
BUS_LABEL_Y = 72.2  # where the source wire number reads on a bus

PIN_MARGIN = 1.8      # pt: a pin text keeps this clear of the card's edges

SHORT_MFG = {"ALLEN BRADLEY": "AB"}    # module header: maker as the TAS sheets print it


TEXT_LEFT = 50.0        # pt: right of the rung numbers down the left margin (500001 ..., ending at x 43)
TEXT_RIGHT = 1152.0     # pt: left of the bus a card's commons tie to on the right (x 1160)


def _wrap(sh, s, width):
    """s in lines no wider than width, broken between words."""
    out = []
    for w in s.split():
        if out and sh.width(out[-1] + " " + w) <= width:
            out[-1] += " " + w
        else:
            out.append(w)
    return out or [s]


class Layout:
    kind = ""
    title = ""            # sheet title in the title block
    group = 0             # sheet group: 4000s DI, 5000s DO ...
    per_sheet = 8         # points per sheet
    first_line = 6        # rung of the first point's terminal
    pitch = 4             # rungs per point
    box = (0, 0)          # module box x0, x1
    box_top = 97.3
    header_top = 33.6
    module_right = True   # module drawn at the right of the sheet

    def term_y(self, k):
        return Y(self.first_line + self.pitch * k)

    def point_text(self, sh, pt, y):
        """Beside the module, on the side away from the wiring: the description, then the PLC alias
        (the label, spaces and hyphens as underscores); a spare reads SPARE (DRW-003)."""
        alias = re.sub(r"[^A-Z0-9]+", "_", pt["Label"].upper()).strip("_")
        lines = ["SPARE"] if alias == "SPARE" else [s for s in (pt["Description"].upper(), alias) if s]
        x0, x1 = self.box
        right = x0 - (56.0 if self.kind == "DO" and getattr(self, "_commons", False) else 8.0)
        # wrapped clear of the rung numbers on the left and of the common bus at x 1160 on the right (DRW-024)
        width = (TEXT_RIGHT - x1 - 9.0) if self.module_right else (right - TEXT_LEFT)
        lines = [w for s in lines for w in _wrap(sh, s, width)]
        for i, s in enumerate(lines):
            top = y - 4.3 + 7.2 * i
            if self.module_right:
                sh.text(s, x1 + 9.0, top)
            else:
                sh.text(s, right, top, align="r")

    def pin_text(self, sh, s, x, top, align="c"):
        """A terminal's pin text (the maker's, TB1-2 or B5) under its screw, kept inside the card's box: a long pin
        centred on a screw by the card's edge would run across the edge (DRW-021, DRW-024)."""
        w = sh.width(s)
        left = x - (w / 2 if align == "c" else w if align == "r" else 0)
        x0, x1 = self.box
        sh.text(s, min(max(left, x0 + PIN_MARGIN), x1 - PIN_MARGIN - w), top)

    # ---- module box ---------------------------------------------------------
    def module(self, sh, ctx, first, last, items_bottom):
        x0, x1 = self.box
        cx = (x0 + x1) / 2
        if first:
            for i, s in enumerate([SHORT_MFG.get(ctx.mfg, ctx.mfg), ctx.catalog, f"RACK {ctx.rack}", f"SLOT {ctx.slot}", ctx.module_title]):
                sh.text(s, cx, self.header_top + 9.0 * i, size=7.77, align="c")
            sh.text(ctx.strip, cx, 83.1, size=7.77, align="c")
            top = self.box_top
        else:
            sh.text(ctx.strip, cx, 61.5, size=7.77, align="c")
            top = 79.3
        bottom = items_bottom + 27.0
        sh.line(P(x0, top), P(x0, bottom))
        sh.line(P(x1, top), P(x1, bottom))
        self._edge(sh, top, broken=not first)
        self._edge(sh, bottom, broken=not last)

    def _edge(self, sh, y, broken):
        x0, x1 = self.box
        if broken:
            sh.line(P(x0, y), P(x0 + 28.8, y), P(x0 + 32.4, y + 6.2), P(x0 + 39.6, y - 6.3),
                    P(x0 + 43.2, y), P(x1, y))
        else:
            sh.line(P(x0, y), P(x1, y))

    # ---- buses ----------------------------------------------------------------
    def bus(self, sh, ctx, x, top, bottom, label, wire=None, gauge=None, source=None,
            from_ref=None, to_ref=None, top_arrow=True, fed_from_below=False):
        """Vertical bus. source: supply wire it comes from (first sheet); from_ref / to_ref:
        line reference on the previous / next sheet when it runs across sheets. fed_from_below:
        the bus is fed from a later sheet (the DO jumper reaches 0V on the card's last sheet), so
        the words swap: "to" at the top, "from" at the bottom, as the TAS Rev C sheets read."""
        up, down = ("to", "from") if fed_from_below else ("from", "to")
        sh.line(P(x, top), P(x, bottom))
        if top_arrow and (source or from_ref):
            sym.tilde(sh, x, top)
            sh.text(f"{'from' if source else up} {source or from_ref}", x, top - 7.3, align="c")
            sh.text(label, x + 1.8, top + 3.5)
        if wire:
            head = top + 3.5 + 4.86 + 1.5 if top_arrow and (source or from_ref) else 0.0    # below the "+24VDC" at the head (DRW-024)
            ymid = sym.below_head(sh, BUS_LABEL_Y, head, wire, gauge)
            sh.vtext(wire, x - 5.6, ymid)
            sh.vtext(gauge, x + 1.9, ymid)
        if to_ref:
            sym.tilde(sh, x, bottom)
            sh.text(label, x + 1.8, bottom - 7.3)
            sh.text(f"{down} {to_ref}", x, bottom + 3.6, align="c")

    def sheet(self, sh, ctx, points, first, last):
        raise NotImplementedError


class DigitalInput(Layout):
    kind, title, group = "DI", "DIGITAL INPUT MODULE WIRING DIAGRAM", 4
    per_sheet, first_line, pitch = 8, 6, 4
    box, box_top, header_top = (864.1, 936.1), 79.3, 33.6
    bus_x = 691.3

    def sheet(self, sh, ctx, points, first, last):
        for k, pt in enumerate(points):
            y = self.term_y(k)
            sym.screw(sh, 871.0, y)
            sym.address(sh, 876.8, y, ctx.address(pt["Channel"]))
            self.point_text(sh, pt, y)
            name, pin = ctx.terminal(pt["Channel"], f"I{pt['Channel']:02d}", str(pt["Channel"]))
            self.pin_text(sh, pin, 870.3, y + 7.1)
            sh.text(name, 859.6, y + 2.6, align="r")
        commons_bus(self, sh, ctx, points, first, last, right=True)
        eyes = [k for k, pt in enumerate(points) if pt["Type"] == "DI-DIST" and pt["Device"] == "PE" and pt["Tag"]]
        if eyes:     # a three-wire photo eye's 0V (typicals/di_dist.py), from the module's 24V DIST circuit
            self.bus(sh, ctx, 651.0, 50.5, self.term_y(eyes[-1]) + 14.4, "0V", ctx.plus_source + "A", ZERO_GAUGE,
                     source=ctx.plus_source)
        bottom = Y(45) if not last else self.term_y(len(points) - 1) - 14.4
        top = 50.5
        self.bus(sh, ctx, self.bus_x, top, bottom, "+24VDC", ctx.plus_source, PLUS_GAUGE,
                 source=ctx.plus_source if first else None,
                 from_ref=None if first else ctx.prev_ref(45),
                 to_ref=None if last else ctx.next_ref(1))
        self.module(sh, ctx, first, last, self.term_y(len(points) - 1))


class DigitalOutput(Layout):
    kind, title, group = "DO", "DIGITAL OUTPUT MODULE WIRING DIAGRAM", 5
    per_sheet, first_line, pitch = 8, 6, 4
    box, box_top, header_top = (244.9, 316.9), 97.1, 35.8
    module_right = False
    zero_x, plus_x, jumper_x = 475.3, 532.9, 1094.5

    def sheet(self, sh, ctx, points, first, last):
        self._commons = bool(ctx.commons)        # point text moves left of the commons bus
        for k, pt in enumerate(points):
            y = self.term_y(k)
            sym.screw(sh, 308.8, y)
            sym.address(sh, 258.4, y, ctx.address(pt["Channel"]))
            self.point_text(sh, pt, y)
            name, pin = ctx.terminal(pt["Channel"], f"O{pt['Channel']:02d}", str(pt["Channel"]))
            self.pin_text(sh, pin, 312.2, y + 7.1, "r")
            sh.text(name, 321.2, y + 2.6)
        y_last = self.term_y(len(points) - 1)
        items_bottom = y_last
        if ctx.commons and not any(pt["Type"] == "DO-RELAY" for pt in points):
            self._direct(sh, ctx, points, first, last)    # the module's contacts wired out directly (DO-DRY, DO-COIL)
            self.module(sh, ctx, first, last, max(y_last, self._commons_bottom))
            return
        if ctx.commons:   # relay outputs (Micro800): the commons are fed +24VDC, no module power
            commons_bus(self, sh, ctx, points, first, last, right=False)
            if last:      # the jumper's return to 0V runs under the last output's common
                items_bottom = y_last + 43.2
        elif last:  # module field power, LA+ / LA-
            n = ctx.points_per_module
            for i, (lbl, gauge, sfx) in enumerate((("LA+", PLUS_GAUGE, ""), ("LA-", ZERO_GAUGE, "A"))):
                y = y_last + 28.8 * (i + 1)
                sym.screw(sh, 308.8, y)
                self.pin_text(sh, str(n + i), 312.2, y + 7.1, "r")
                sh.text(lbl, 303.2, y - 1.9, align="r")
                sh.line(P(312.2, y), P(399.5, y))
                sym.wire_label(sh, 355.85, y, ctx.module_power + sfx, gauge)
                sym.htilde(sh, 399.5, y)
                sh.text(f"from {ctx.module_power}", 402.9, y - 1.9)
                sh.text("+24VDC" if i == 0 else "0V", 402.9, y + 3.8)
                items_bottom = y
        bottom = Y(45) - 7.2 if not last else y_last
        first_tap = self.term_y(0)
        for x, label, source, wire, gauge in (
                (self.zero_x, "0V", ctx.zero_source, ctx.zero_source + "A", ZERO_GAUGE),
                (self.plus_x, "+24VDC", ctx.plus_source, ctx.plus_source, PLUS_GAUGE)):
            self.bus(sh, ctx, x, 36.1, bottom, label, wire, gauge,
                     source=source if first else None,
                     from_ref=None if first else ctx.prev_ref(44),
                     to_ref=None if last else ctx.next_ref(1))
        # field-side jumper on the DO terminals; on the last sheet it returns to 0V
        jtop = first_tap if first else 36.1
        jbottom = items_bottom if last else bottom
        self.bus(sh, ctx, self.jumper_x, jtop, jbottom, "JUMPER", top_arrow=not first,
                 from_ref=None if first else ctx.prev_ref(44), to_ref=None if last else ctx.next_ref(1),
                 fed_from_below=True)
        if last:
            sh.line(P(self.zero_x, y_last), P(self.zero_x, items_bottom), P(self.jumper_x, items_bottom))
        self.module(sh, ctx, first, last, items_bottom)


    def _direct(self, sh, ctx, points, first, last):
        """Commons of contacts wired out directly: a group with a coil (DO-COIL) is fed from L1, 120VAC; a group of
        field contacts (DO-DRY) from the customer's common through a terminal, the groups jumpered together (TAS
        W245536 REV 3.0: "BHS POWER IN (AC/DC COMMON FOR BHS STATUS RLY)"); an all-spare group is left unfed. The
        coils' X2 bus at x 760 (typicals/do_coil.py)."""
        chans = [p["Channel"] for p in points]
        by_ch = {p["Channel"]: p for p in points}
        x0, _ = self.box
        screw_x, bus_x, term_x = x0 + 6.3, 200.0, 150.0
        prev, field, coils = -1, [], []
        self._commons_bottom = 0.0
        for name, pin, after, _ in ctx.commons:
            group = [by_ch[c] for c in range(prev + 1, after + 1) if c in by_ch]
            prev = after
            if after not in chans:
                continue
            y = self.term_y(chans.index(after)) + 28.8
            self._commons_bottom = max(self._commons_bottom, y)
            sym.screw(sh, screw_x, y)
            sh.text(name, screw_x + 5.0, y - 1.9)
            self.pin_text(sh, pin, screw_x, y + 7.1)
            if any(p["Type"] == "DO-COIL" and p["Tag"] for p in group):
                sh.line(P(screw_x - 1.8, y), P(term_x - 20.0, y))
                sym.wire_label(sh, (screw_x + term_x) / 2 - 10.0, y, ctx.wire(self._line(y), "L1", name), "18AWG:RED")
                sym.htilde(sh, term_x - 20.0, y)
                sh.text("from L1", term_x - 23.4, y - 1.9, align="r")
                sh.text("120VAC", term_x - 23.4, y + 3.8, align="r")
                coils.append(y)
            elif any(p["Tag"] for p in group):
                sh.line(P(screw_x - 1.8, y), P(bus_x, y))
                sym.junction(sh, bus_x, y)
                field.append((y, name))
        if field:
            ys = [y for y, _ in field]
            sh.line(P(bus_x, min(ys)), P(bus_x, max(ys)))
            y = min(ys)
            sh.line(P(bus_x, y), P(term_x + 14.4, y))
            strip, com = ctx.shared("COM", "COM")       # Rack Field Terminals: the customer's drawing's number (TB1 32)
            sym.terminal(sh, term_x, y, com, strip)
            sh.line(P(term_x, y), P(60.0, y), dashed=True)
            sh.text("CUSTOMER COMMON, AC OR DC", 62.0, y + 2.5, size=4.48)
            sym.wire_label(sh, (bus_x + term_x + 14.4) / 2, y, ctx.wire(self._line(y), "COM", field[0][1]), "18AWG:TAN")
        if any(p["Type"] == "DO-COIL" and p["Tag"] for p in points):
            ys = [self.term_y(k) for k, p in enumerate(points) if p["Type"] == "DO-COIL" and p["Tag"]]
            self.bus(sh, ctx, 760.0, 36.1, max(ys), "X2", source="X2 (120VAC)")

    def _line(self, y):
        """The rung a y sits on (sheet.Y inverted)."""
        return min(range(1, 46), key=lambda n: abs(Y(n) - y))


class AnalogInput(Layout):
    kind, title, group = "AI", "ANALOG INPUT MODULE WIRING DIAGRAM", 6
    per_sheet, first_line, pitch = 4, 6, 10
    box, box_top, header_top = (864.1, 936.1), 97.3, 33.6
    bus_x = 676.9
    shield_line = 43

    def sheet(self, sh, ctx, points, first, last):
        tied = bool(ctx.commons) and len(points) > 1      # the COMs are tied to a bus at x 850 (below)
        for k, pt in enumerate(points):
            ch = pt["Channel"]
            y = self.term_y(k)
            sym.screw(sh, 871.0, y)
            sym.address(sh, 876.8, y, ctx.address(ch))
            self.point_text(sh, pt, y)
            name, pin = ctx.terminal(ch, f"IN {ch}+", str(2 * ch))
            self.pin_text(sh, pin, 870.3, y + 7.1)
            sh.text(name, 847.0 if tied else 859.5, y + 2.6, align="r")      # left of the COM tie bus at 850, which runs past it
            ym = y + 57.6
            sym.screw(sh, 871.9, ym)
            com = next((c for c in ctx.commons if c[2] == ch), None)     # plug-in: a COM per channel
            sh.text(com[0] if com else f"IN {ch}-", 877.6, ym - 1.9)
            self.pin_text(sh, com[1] if com else str(2 * ch + 1), 870.3, ym + 6.7)
        if ctx.commons and len(points) > 1:      # the COMs are tied together to 0V (TAS Micro800 sheets)
            ys_ = [self.term_y(k) + 57.6 for k in range(len(points))]
            sh.line(P(850.0, ys_[0]), P(850.0, ys_[-1]))
            for yy in ys_:
                sh.line(P(850.0, yy), P(868.5, yy))
                sym.junction(sh, 850.0, yy)
        if last:   # the last channel's IN- returns to 0V of the card's 24V DIST circuit (power.py)
            ym = self.term_y(len(points) - 1) + 57.6
            sh.line(P(780.0, ym), P(868.5, ym))
            sym.wire_label(sh, 823.0, ym, ctx.plus_source + "A", "18AWG:WHT/BLU")
            sym.htilde(sh, 780.0, ym)
            sh.text(f"from {ctx.plus_source}", 776.4, ym - 1.9, align="r")
            sh.text("0V", 776.4, ym + 3.8, align="r")
        ys = Y(self.shield_line)
        if not ctx.commons:                      # a 5069 card's shield terminal; plug-ins have none
            sym.screw(sh, 871.9, ys)
            sh.text("SHLD", 877.6, ys - 1.9)
            self.pin_text(sh, str(ctx.points_per_module * 2 + ctx.sheet_index), 870.3, ys + 6.7)
        else:
            ys = self.term_y(len(points) - 1) + 57.6
        bottom = 684.1 if not last else self.term_y(len(points) - 1) - 14.4
        self.bus(sh, ctx, self.bus_x, 36.1, bottom, "+24VDC", ctx.plus_source, PLUS_GAUGE,
                 source=ctx.plus_source if first else None,
                 from_ref=None if first else ctx.prev_ref(45),
                 to_ref=None if last else ctx.next_ref(1))
        self.module(sh, ctx, first, last, ys)


class AnalogOutput(Layout):
    kind, title, group = "AO", "ANALOG OUTPUT MODULE WIRING DIAGRAM", 7
    per_sheet, first_line, pitch = 4, 6, 10
    box, box_top, header_top = (302.5, 374.5), 97.3, 35.8
    module_right = False
    common_x, return_x = 417.7, 604.9   # OUT- common, AO- return
    shield_line = 41

    def sheet(self, sh, ctx, points, first, last):
        for k, pt in enumerate(points):
            ch = pt["Channel"]
            y = self.term_y(k)
            sym.screw(sh, 366.6, y)
            sym.address(sh, 316.1, y, ctx.address(ch))
            self.point_text(sh, pt, y)
            name, pin = ctx.terminal(ch, f"O{ch:02d} +", str(2 * ch))
            self.pin_text(sh, pin, 370.0, y + 7.1, "r")
            sh.text(name, 379.0, y + 2.6)
            ym = y + 28.8
            sym.screw(sh, 367.3, ym)
            com = next((c for c in ctx.commons if c[2] == ch), None)
            self.pin_text(sh, com[1] if com else str(2 * ch + 1), 370.9, ym + 5.3, "r")
            sh.text(com[0] if com else f"O{ch:02d} -", 378.1, ym + 5.3)
        ys = Y(self.shield_line)
        sym.screw(sh, 367.3, ys)
        self.pin_text(sh, str(ctx.points_per_module * 2 + ctx.sheet_index), 370.9, ys + 5.3, "r")
        sh.text("SHLD", 378.1, ys + 5.3)
        n = len(points)
        for x, end_line in ((self.common_x, 45), (self.return_x, 44)):
            top = self.term_y(0) + 14.4 if first else 43.3
            last_tap = self.term_y(n - 1) + (28.8 if x == self.common_x else 14.4)
            self.bus(sh, ctx, x, top, Y(end_line) if not last else last_tap, "0VDC",
                     from_ref=None if first else ctx.prev_ref(end_line),
                     to_ref=None if last else ctx.next_ref(1))
        self.module(sh, ctx, first, last, ys)


def commons_bus(layout, sh, ctx, points, first, last, right):
    """A module's group commons (Micro800 on-board I/O: COM0 ... to 0V for inputs, CM0 ... from
    +24VDC for relay outputs), each on the free rung under the channel it follows, tied by a bus
    that enters on the module's first sheet from its 24V DIST circuit and runs on across sheets."""
    if not ctx.commons:
        return
    chans = [p["Channel"] for p in points]
    here = [c for c in ctx.commons if c[2] in chans]
    later = any(c[2] > chans[-1] for c in ctx.commons)
    x0, x1 = layout.box
    screw_x, bus_x = (x1 - 7.2, 1160.0) if right else (x0 + 6.3, 196.0)   # clear of the header
    ys = []
    for name, pin, after, feeds in here:
        y = layout.term_y(chans.index(after)) + 28.8
        sym.screw(sh, screw_x, y)
        if right:
            sh.text(name, screw_x - 5.0, y - 1.9, align="r")
            layout.pin_text(sh, pin, screw_x, y + 7.1)
            sh.line(P(screw_x + 1.8, y), P(bus_x, y))
        else:
            sh.text(name, screw_x + 5.0, y - 1.9)
            layout.pin_text(sh, pin, screw_x, y + 7.1)
            sh.line(P(bus_x, y), P(screw_x - 1.8, y))
        sym.junction(sh, bus_x, y)
        ys.append(y)
    feeds = ctx.commons[0][3]
    source = ctx.plus_source if feeds == "0V" else ctx.module_power
    label = "0V" if feeds == "0V" else "+24VDC"
    top = 36.1
    bottom = Y(45) if later else (max(ys) if ys else top)
    if not first and not ys and not later:
        return
    layout.bus(sh, ctx, bus_x, top, bottom, label, source + ("A" if feeds == "0V" else ""),
               ZERO_GAUGE if feeds == "0V" else PLUS_GAUGE,
               source=source if first else None,
               from_ref=None if first else ctx.prev_ref(45),
               to_ref=ctx.next_ref(1) if later and not last else None)


LAYOUTS = {c.kind: c() for c in (DigitalInput, DigitalOutput, AnalogInput, AnalogOutput)}
