"""DI-DIST: input fed from the 24VDC distribution terminals, no fuse per point: +24VDC from a distribution terminal
to the field device, back on a DI terminal to the module. The OEM boxes TAS builds to the customer's drawing wire
their inputs this way (AESI door controller, TAS W245536 REV 3.0 sheets 4001A/B: TB1 35 to the contacts, back on
TB1 6 up). Device column:
  blank   a normally open contact
  NC      a normally closed contact (a permissive: stop, fire release), jumpered at the terminals when unused
  PE      a three-wire photo eye on an M12 receptacle: +24VDC (pin 1, BRN), signal (pin 4, BLK) to the DI terminal,
          0V (pin 3, BLU) to the 0V bus the layout draws for it
Field wiring dashed (DRW-012); a spare channel draws no device."""
from fitz import Point as P

import connectors
import symbols as sym
from sheet import Y

KIND = "DI"
DEVICES = {"", "NC", "PE"}
GAUGE = "18AWG:BRN"
DIST_X = 563.45      # the distribution terminal, where DI-DRY has its fused terminal
TERM_X = 568.9       # DI terminal, left edge
MODULE_X = 867.6     # module screw, left edge
CONTACT_X = 315.5    # field contact, left plate (as DI-DRY)
LOOP_X, RETURN_X = 280.9, 352.9
PE_X = 330.0         # photo eye: the diamond's centre
ZERO_X = 651.0       # the 0V bus the DI layout draws when a point has a photo eye (layouts.DigitalInput)


def draw(sh, ctx, pt, k, layout):
    line = layout.first_line + layout.pitch * k
    yf, yt = Y(line - 1), Y(line)
    ch = pt["Channel"]
    dev = pt["Device"]
    strip, name = ctx.field(pt, f"DI{ch}")
    if name.upper() == "NONE":      # a spare with no field terminal, as the OEM's drawing leaves it (Points Terminal NONE)
        return
    if pt["Tag"]:
        dashed = not pt.get("In Panel")
        if dev == "PE":
            yz = Y(line + 1)
            _photo_eye(sh, PE_X, yt, pt["Tag"])
            sh.line(P(PE_X, yt - 9.0), P(PE_X, yf), P(DIST_X - 1.0, yf), dashed=dashed)       # +24V, pin 1
            sh.text("1 BRN", PE_X + 2.0, yf + 2.0, size=3.88)
            sh.line(P(PE_X + 9.0, yt), P(TERM_X, yt), dashed=dashed)                          # signal, pin 4
            sh.text("4 BLK", PE_X + 11.0, yt + 1.6, size=3.88)
            sh.line(P(PE_X, yt + 9.0), P(PE_X, yz), P(TERM_X, yz), dashed=dashed)             # 0V, pin 3
            sh.text("3 BLU", PE_X + 2.0, yz + 1.6, size=3.88)
            sym.terminal(sh, TERM_X, yz, *_named(ctx.shared("0V", "0V")))
            sh.line(P(TERM_X + 14.4, yz), P(ZERO_X, yz))
            sym.junction(sh, ZERO_X, yz)
            sh.text(f"SEE CONNECTOR DETAILS, SHEET {connectors.SHEET}", PE_X - 40.0, yz + 6.0, size=3.88)
        else:
            for x in (CONTACT_X, CONTACT_X + 7.2):
                sh.line(P(x, yf - 4.8), P(x, yf + 4.7))
            if dev == "NC":
                sh.line(P(CONTACT_X - 2.0, yf + 5.5), P(CONTACT_X + 9.2, yf - 5.5))
            sh.line(P(CONTACT_X + 7.2, yf), P(DIST_X - 1.0, yf), dashed=dashed)
            sh.line(P(CONTACT_X, yf), P(LOOP_X, yf), P(LOOP_X, yf + 28.8), P(RETURN_X, yf + 28.8), P(RETURN_X, yt),
                    P(TERM_X, yt), dashed=dashed)
            if dev == "NC":
                sh.text("JUMPER WHEN NOT USED", CONTACT_X + 3.6, yf - 12.7, size=3.88, align="c")

    if pt["Tag"]:                   # a spare has its DI terminal only
        sym.terminal(sh, DIST_X - 1.0, yf, *_named(ctx.shared("+24", "+24")))
        sh.line(P(DIST_X + 13.4, yf), P(layout.bus_x, yf))
        sym.junction(sh, layout.bus_x, yf)

    sym.terminal(sh, TERM_X, yt, name, strip)
    sh.line(P(TERM_X + 14.4, yt), P(MODULE_X, yt))
    sym.wire_label(sh, (TERM_X + 14.4 + MODULE_X) / 2, yt,
                   ctx.wire(line, pt["Terminal"].replace(" ", "-") if pt.get("Terminal") else f"DI{ch}", ctx.address(ch)), GAUGE)


def _named(sn):
    """(name, strip) for symbols.terminal from (strip, name)."""
    return sn[1], sn[0]


def _photo_eye(sh, cx, cy, tag):
    """Photo eye: a diamond with the emitter arrow, as the TAS AESI sheets draw it."""
    r = 9.0
    sh.line(P(cx, cy - r), P(cx + r, cy), P(cx, cy + r), P(cx - r, cy), P(cx, cy - r))
    sh.line(P(cx - 3.5, cy + 3.5), P(cx + 3.0, cy - 3.0))
    sh.line(P(cx + 3.0, cy - 3.0), P(cx + 0.5, cy - 2.6))
    sh.line(P(cx + 3.0, cy - 3.0), P(cx + 2.6, cy - 0.5))
    sh.text(tag, cx - r - 3.0, cy - 2.0, align="r")
