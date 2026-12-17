"""DI-DRY: dry contact input. +24VDC through a fused terminal to the device, back on a DI terminal
to the module. Device column: E-STOP or PB (door-mounted pushbuttons wired in the panel, drawn
with their wire numbers), else a normally open contact for every tagged point (DRW-012): solid
when the device is in the panel ("In Panel"), dashed with dashed wiring when it is in the field.
A spare channel draws no device."""
from fitz import Point as P

import symbols as sym
from sheet import Y

KIND = "DI"
DEVICES = {"", "E-STOP", "PB"}
GAUGE = "18AWG:BRN"
FUSE_X = 563.45      # left circle of the fused terminal
TERM_X = 568.9       # DI terminal, left edge
MODULE_X = 867.6     # module screw, left edge
DEVICE_X = 318.6     # E-stop or pushbutton, left terminal centre (the TAS Rev C sheets)
CONTACT_X = 315.5    # field contact, left plate: lines up with the E-stop's left terminal
LOOP_X, RETURN_X = 280.9, 352.9     # the return loop from the device back to the DI terminal


def draw(sh, ctx, pt, k, layout):
    line = layout.first_line + layout.pitch * k
    yf, yt = Y(line - 1), Y(line)
    ch = pt["Channel"]

    if pt["Device"] in ("E-STOP", "PB"):
        if pt["Device"] == "E-STOP":
            sym.estop(sh, DEVICE_X, yf, "E-STOP", pt["Tag"])
        else:
            sym.pushbutton_no(sh, DEVICE_X, yf, pt["Label"].upper() or "PB", pt["Tag"])
        sh.line(P(DEVICE_X + 27.0, yf), P(FUSE_X - 1.75, yf))
        sym.wire_label(sh, 460.9, yf, ctx.wire(line - 1, pt["Tag"] or pt["Device"], ctx.fuse_tag(ch)), GAUGE)
        sh.line(P(DEVICE_X - 1.8, yf), P(LOOP_X, yf), P(LOOP_X, yf + 28.8), P(RETURN_X, yf + 28.8), P(RETURN_X, yt), P(TERM_X, yt))
        sym.wire_label(sh, 460.9, yt, ctx.wire(line, pt["Tag"] or pt["Device"], f"DI{ch}"), GAUGE)
    elif pt["Tag"]:                 # DRW-012: a contact for every used input, dashed in the field
        dashed = not pt.get("In Panel")
        for x in (CONTACT_X, CONTACT_X + 7.2):
            sh.line(P(x, yf - 4.8), P(x, yf + 4.7))
        sh.line(P(CONTACT_X + 7.2, yf), P(FUSE_X - 1.75, yf), dashed=dashed)
        sh.line(P(CONTACT_X, yf), P(LOOP_X, yf), P(LOOP_X, yf + 28.8), P(RETURN_X, yf + 28.8), P(RETURN_X, yt),
                P(TERM_X, yt), dashed=dashed)

    sym.fuse_terminal(sh, FUSE_X, yf, pt["Fuse"] or "1A", ctx.fuse_tag(ch), ctx.tag)
    sh.line(P(FUSE_X + sym.FUSE_SPAN + 1.75, yf), P(layout.bus_x, yf))
    sym.junction(sh, layout.bus_x, yf)

    sym.terminal(sh, TERM_X, yt, f"DI{ch}", ctx.tag)
    sh.line(P(TERM_X + 14.4, yt), P(MODULE_X, yt))
    sym.wire_label(sh, (TERM_X + 14.4 + MODULE_X) / 2, yt, ctx.wire(line, f"DI{ch}", ctx.address(ch)), GAUGE)
