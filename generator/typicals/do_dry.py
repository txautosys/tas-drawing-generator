"""DO-DRY: the module's own relay contact wired straight to a field terminal, no interposing relay. The contact's
common is fed by the customer's system through a terminal (the layout draws it), so the same panel switches
120VAC or 24VDC for them (AESI door controller, TAS W245536 REV 3.0 sheets 5001A, 4002, 4003: "BHS STATUS (CAN BE
AC/DC)"). Device column blank: a field device circle on dashed field wiring when the point is used (DRW-012);
nothing past the terminal when it is spare."""
from fitz import Point as P

import symbols as sym
from sheet import Y

KIND = "DO"
DEVICES = {""}
GAUGE = "18AWG:TAN"
MODULE_X = 312.2     # module screw, right edge (layouts.DigitalOutput)
TERM_X = 700.0
FIELD_X, FIELD_R = 860.0, 18.0


def draw(sh, ctx, pt, k, layout):
    line = layout.first_line + layout.pitch * k
    y = Y(line)
    ch = pt["Channel"]
    strip, name = ctx.field(pt, f"DO{ch}")
    if name.upper() == "NONE":      # a spare with no field terminal (Points Terminal NONE)
        sh.line(P(MODULE_X, y), P(MODULE_X + 30.0, y))
        return
    sh.line(P(MODULE_X, y), P(TERM_X, y))
    sym.wire_label(sh, (MODULE_X + TERM_X) / 2 + 60.0, y,
                   ctx.wire(line, ctx.address(ch), pt["Terminal"].replace(" ", "-") if pt.get("Terminal") else f"DO{ch}"), GAUGE)
    sym.terminal(sh, TERM_X, y, name, strip)
    if pt["Tag"]:
        dashed = not pt.get("In Panel")
        sh.line(P(TERM_X + 14.4, y), P(FIELD_X - FIELD_R, y), dashed=dashed)
        sh.circle(P(FIELD_X, y), FIELD_R)
        sh.text(pt["Tag"], FIELD_X, y - 2.0, align="c")
