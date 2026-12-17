"""AO-2W: two-wire output to a field device. OUT+ through a fused terminal, AO- return
to the module's OUT- common, shielded pair with the drain on a GND terminal. A spare channel
draws its fuse and terminals only, no field cable or device."""
from fitz import Point as P

import symbols as sym
from sheet import Y

KIND = "AO"
DEVICES = {""}
PLUS_GAUGE, MINUS_GAUGE = "18AWG:WHT", "18AWG:BLK"
MODULE_X = 370.0     # module screw, right edge
FUSE_X = 649.85
TERM_X = 655.3
FIELD_X = 921.7      # field device terminals
SHIELDS = (698.5, 885.7)


def draw(sh, ctx, pt, k, layout):
    line = layout.first_line + layout.pitch * k
    y = Y(line)
    ch = pt["Channel"]

    # OUT+ through the fuse to the field
    sh.line(P(MODULE_X, y), P(FUSE_X - 1.75, y))
    sym.wire_label(sh, (MODULE_X + FUSE_X - 1.75) / 2, y, ctx.wire(line, ctx.address(ch), ctx.fuse_tag(ch)), PLUS_GAUGE)
    sym.fuse_terminal(sh, FUSE_X, y, pt["Fuse"] or "1/4A", ctx.fuse_tag(ch), ctx.tag, lean="up")
    used = bool(pt["Tag"])          # a spare stops at its terminals: no field cable (TAS Rev C)
    if used:
        sh.line(P(FUSE_X + sym.FUSE_SPAN + 1.75, y), P(FIELD_X, y), dashed=True)

    # AO- return: terminal to the return bus, field side dashed
    sym.terminal(sh, TERM_X, y + 14.4, f"AO{ch}")
    sh.line(P(layout.return_x, y + 14.4), P(TERM_X, y + 14.4))
    sym.junction(sh, layout.return_x, y + 14.4)
    if used:
        sh.line(P(TERM_X + 14.4, y + 14.4), P(FIELD_X, y + 14.4), dashed=True)

    # OUT- to the common bus
    sh.line(P(MODULE_X, y + 28.8), P(layout.common_x, y + 28.8))
    sym.junction(sh, layout.common_x, y + 28.8)
    if k == 0 and ctx.sheet_index == 0:
        # the module's commons are tied to the AO- returns once, on the card's first sheet, by the wire that
        # starts at line 7 and runs across both buses (TAS JED Pond RIO 7000: 700007, 18AWG:BLK, OUT0- to the AO bus);
        # the buses carry it from sheet to sheet, so a floating bus pair never reaches a terminal (DRW-012)
        yt = y + 14.4
        sh.line(P(layout.common_x, yt), P(layout.return_x, yt))
        sym.junction(sh, layout.common_x, yt)
        sym.wire_label(sh, (layout.common_x + layout.return_x) / 2, yt,
                       ctx.wire(line + 1, f"{ctx.address(ch)} OUT-", f"AO{ch}"), MINUS_GAUGE)

    # shield, drain to GND
    sym.terminal(sh, TERM_X, y + 28.8, "GND")
    sym.ground(sh, TERM_X + 14.4, y + 32.4)
    if used:
        for x in SHIELDS:
            sym.shield(sh, x, y)
        sh.line(P(SHIELDS[0] + 7.15, y + 21.6), P(SHIELDS[0] + 7.15, y + 28.8), P(TERM_X + 14.4, y + 28.8))

    if pt["Tag"]:
        sym.field_device(sh, FIELD_X, y, pt["Tag"])
