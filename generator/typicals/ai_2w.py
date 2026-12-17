"""AI-2W: two-wire, loop-powered transmitter. +24VDC through a fused terminal out to the
field, the signal back on an AI terminal to IN+, a GND terminal for the shield. A used channel
draws the transmitter at the left on dashed wiring; a spare draws none."""
from fitz import Point as P

import symbols as sym
from sheet import Y

KIND = "AI"
DEVICES = {""}
GAUGE = "18AWG:WHT"
FUSE_X = 549.05
TERM_X = 554.5
MODULE_X = 867.6
DEVICE_X = 302.8     # field transmitter's terminals; its circle to the left (TAS Rev C)


def draw(sh, ctx, pt, k, layout):
    line = layout.first_line + layout.pitch * k
    yf, yt = Y(line - 1), Y(line)
    ch = pt["Channel"]

    sym.fuse_terminal(sh, FUSE_X, yf, pt["Fuse"] or "1/4A", ctx.fuse_tag(ch), ctx.tag)
    sh.line(P(FUSE_X + sym.FUSE_SPAN + 1.75, yf), P(layout.bus_x, yf))
    sym.junction(sh, layout.bus_x, yf)

    sym.terminal(sh, TERM_X, yt, f"AI{ch}")
    sh.line(P(TERM_X + 14.4, yt), P(MODULE_X, yt))
    sym.wire_label(sh, (TERM_X + 14.4 + MODULE_X) / 2, yt, ctx.wire(line, f"AI{ch}", ctx.address(ch)), GAUGE)

    sym.terminal(sh, TERM_X, yt + 14.4, "GND")
    sym.ground(sh, TERM_X + 14.4, yt + 18.0)

    if pt["Tag"]:                   # the transmitter, its wiring dashed; a spare draws none (DRW-012)
        sym.field_device(sh, DEVICE_X, yf, "", left=True)
        sh.line(P(DEVICE_X, yf), P(FUSE_X - 1.75, yf), dashed=True)
        sh.line(P(DEVICE_X, yt), P(TERM_X, yt), dashed=True)
