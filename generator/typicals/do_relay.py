"""DO-RELAY: output drives an interposing relay coil to 0V; the relay's NO contact is
fed from +24VDC, and the field side lands on a DO terminal on the jumper bus. Device column:
blank: a field device circle on the dashed field wiring when the point is used, nothing when it
is spare (DRW-012); or a panel-mounted LIGHT-RED, LIGHT-AMBER or HORN wired from the contact to
the DO terminal."""
from fitz import Point as P

import symbols as sym
from sheet import Y

KIND = "DO"
DEVICES = {"", "LIGHT-RED", "LIGHT-AMBER", "HORN"}
DEVICE_X = 760.0
GAUGE = "18AWG:TAN"
MODULE_X = 312.2     # module screw, right edge
COIL_X = 446.6
CONTACT_X = 558.2
TERM_X = 1044.1
FIELD_X, FIELD_R = 804.7, 18.0     # field device circle on a used output (TAS Rev C)


def draw(sh, ctx, pt, k, layout):
    line = layout.first_line + layout.pitch * k
    y = Y(line)
    ch = pt["Channel"]
    relay = f"CR{ctx.first_point_index + ch}"     # relays run on across DO cards, as the fuses do
    ref = ctx.ref(line)

    sh.line(P(MODULE_X, y), P(COIL_X - 7.2, y))
    sym.wire_label(sh, (MODULE_X + COIL_X - 7.2) / 2, y, ctx.wire(line, ctx.address(ch), f"{relay}-A1"), GAUGE)
    sym.coil(sh, COIL_X, y, relay, ref)
    sh.line(P(COIL_X + 7.2, y), P(layout.zero_x, y))
    sym.junction(sh, layout.zero_x, y)

    sym.junction(sh, layout.plus_x, y)
    sh.line(P(layout.plus_x, y), P(CONTACT_X, y))
    sym.contact_no(sh, CONTACT_X, y, relay, ref)

    if pt["Device"]:
        tag = pt["Tag"] or pt["Device"]
        half = 9.0 if pt["Device"] == "HORN" else 5.07
        if pt["Device"] == "HORN":
            sym.horn(sh, DEVICE_X, y, tag)
        else:
            sym.pilot_light(sh, DEVICE_X, y, "R" if pt["Device"] == "LIGHT-RED" else "A", tag)
        sh.line(P(CONTACT_X + 7.2, y), P(DEVICE_X - half, y))
        sym.wire_label(sh, (CONTACT_X + 7.2 + DEVICE_X - half) / 2, y, ctx.wire(line, f"{relay}-14", tag), GAUGE)
        sh.line(P(DEVICE_X + half, y), P(TERM_X, y))
        sym.wire_label(sh, (DEVICE_X + half + TERM_X) / 2, y, ctx.wire(line, tag, f"DO{ch}"), GAUGE)
    elif pt["Tag"]:                 # a field device on every used output, its wiring dashed (DRW-012)
        sh.line(P(CONTACT_X + 7.2, y), P(FIELD_X - FIELD_R, y), dashed=True)
        sh.circle(P(FIELD_X, y), FIELD_R)
        sh.line(P(FIELD_X + FIELD_R, y), P(TERM_X, y), dashed=True)

    sym.terminal(sh, TERM_X, y, f"DO{ch}", ctx.tag)
    sh.line(P(TERM_X + 14.4, y), P(layout.jumper_x, y))
    sym.junction(sh, layout.jumper_x, y)
