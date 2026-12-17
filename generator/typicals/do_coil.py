"""DO-COIL: the module's own relay contact drives a relay or contactor coil in the panel at 120VAC: output to A1,
A2 to the neutral bus (X2) the layout draws; the contact's common is fed from L1 (layouts.DigitalOutput). The
coil's contacts are drawn where they switch (the motor on the power sheet). The Tag is the relay (MCR1). TAS
W245536 REV 3.0 sheet 5001B: O-04, O-05 to MCR1, MCR2, A2 to X2."""
from fitz import Point as P

import symbols as sym
from sheet import Y

KIND = "DO"
DEVICES = {""}
GAUGE = "18AWG:RED"
MODULE_X = 312.2
COIL_X = 640.0
NEUTRAL_X = 760.0    # layouts.DigitalOutput draws the X2 bus here when a point is a DO-COIL


def draw(sh, ctx, pt, k, layout):
    line = layout.first_line + layout.pitch * k
    y = Y(line)
    ch = pt["Channel"]
    if not pt["Tag"]:
        sh.line(P(MODULE_X, y), P(MODULE_X + 30.0, y))
        return
    relay = pt["Tag"]
    sh.line(P(MODULE_X, y), P(COIL_X - 7.2, y))
    sym.wire_label(sh, (MODULE_X + COIL_X - 7.2) / 2 + 60.0, y, ctx.wire(line, ctx.address(ch), f"{relay}-A1"), GAUGE)
    sym.coil(sh, COIL_X, y, relay, ctx.ref(line))
    sh.line(P(COIL_X + 7.2, y), P(NEUTRAL_X, y))
    sym.wire_label(sh, (COIL_X + 7.2 + NEUTRAL_X) / 2, y, ctx.wire(line, f"{relay}-A2", "X2"), "18AWG:WHT")
    sym.junction(sh, NEUTRAL_X, y)
