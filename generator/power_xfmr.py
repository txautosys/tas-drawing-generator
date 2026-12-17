"""The power sheet of a small box fed at 480V single phase through its own control transformer, with its 24VDC
distributed straight from the supply's terminals (no fused circuit per card): the OEM boxes TAS builds to a
customer's design (AESI door controller, TAS W245536 REV 3.0 sheet 1001 POWER DISTRIBUTION WIRING SHEET).

Left half: 480VAC in on terminals H1, H4, the 2-pole breaker CB1, transformer T1, the 1-pole breaker CB2 on X1
to terminal L1; X2 to terminal X2, bonded to ground. Right half: the 120VAC ladder between L1 and X2:
  - a reversing motor when the panel has two DO-COIL relays (MCR1 up, MCR2 down): L1 through the customer's
    E-stop (jumpered until installed) to terminal 2, each relay's NO contact through the other's NC contact to
    terminals 3 (up) and 4 (down), out to the motor on its 7/8" receptacle (BLU up, BLK down, WHT common to X2,
    BRN ground: sheet 12 of the TAS package),
  - L1 to the commons of the coil outputs (layouts.DigitalOutput: "from L1"),
  - the 24VDC supply, and its +24VDC and 0V distribution terminals, which feed the I/O sheets.
Used by build.py when the BOM has a TRANSFORMER and every point is wired unfused (DI-DIST, DO-DRY, DO-COIL).
"""
from fitz import Point as P

import library
import symbols as sym
from sheet import Y

SHEET = 1000
HALF = 590.4
L1_X, X2_X = 660.0, 1150.0          # the 120VAC ladder's rails, right half
DIST_LINE = 73                     # the +24VDC distribution rung (0V the rung below): the I/O sheets' source


def wire(line, suffix=""):
    return f"{SHEET}{line:02d}{suffix}"


def plus_source():
    return wire(DIST_LINE)


def unfused(modules):
    """Every point of the panel is wired without a fuse of its own, so its 24VDC comes from this sheet."""
    pts = [p for m in modules for p in m["channels"].values()]
    return bool(pts) and all(p["Type"] in ("DI-DIST", "DO-DRY", "DO-COIL") for p in pts)


def applies(bom, modules):
    return any(library.get(r["Catalog"], "Kind") == "TRANSFORMER" for r in bom) and unfused(modules)


def title(bom):
    t = next((r for r in bom if library.get(r["Catalog"], "Kind") == "TRANSFORMER"), None)
    return "480VAC - POWER DISTRIBUTION" if t and "480" in (t["Description"] or library.get(t["Catalog"], "Description")) \
        else "POWER DISTRIBUTION"


def _yr(line):
    """y of a right-half line (46 up)."""
    return Y(line - 45)


def _cb(sh, x, y, tag, rating, poles=1):
    """Breaker on a horizontal wire: x = left circle centre."""
    for i in range(poles):
        yy = y + 28.8 * i
        sh.circle(P(x, yy), 1.75)
        sh.circle(P(x + 25.3, yy), 1.75)
        sh.bezier(P(x + 1.25, yy - 1.6), P(x + 6.35, yy - 9.0), P(x + 18.95, yy - 9.0), P(x + 24.05, yy - 1.6))
    if poles > 1:
        sh.line(P(x + 12.65, y - 6.8), P(x + 12.65, y + 28.8 * (poles - 1) - 6.8), dashed=True)
    sh.text(tag, x + 12.65, y - 21.6, align="c")
    sh.text(rating, x + 12.65, y - 14.4, align="c")


def _nc(sh, x0, y, tag, ref, pins):
    sym.contact_no(sh, x0, y, tag, ref, pins)
    sh.line(P(x0 - 2.0, y + 5.5), P(x0 + 9.2, y - 5.5))


def draw(sh, bom, modules, ps, cb_ratings):
    """ps = (maker, catalog, rating); cb_ratings = (CB1 primary, CB2 secondary)."""
    for half in (0, 1):
        for k in range(45):
            sh.text(f"{SHEET}{45 * half + k + 1:02d}", 42.3 + HALF * half, Y(k + 1) - 1.9, align="r")
    xf = next((r for r in bom if library.get(r["Catalog"], "Kind") == "TRANSFORMER"), {})
    va = next((w for w in (xf.get("Description") or library.get(xf.get("Catalog", ""), "Description")).replace(",", " ").split()
               if w.endswith("VA")), "")

    # ---- left half: 480VAC in, CB1, T1, CB2 --------------------------------------------------------------------
    y1, y4 = Y(4), Y(6)
    sh.text("480VAC 1 PHASE 60HZ, SUPPLIED BY CUSTOMER", 60.0, Y(2) - 2.0)
    for y, name in ((y1, "H1"), (y4, "H4")):
        sym.htilde(sh, 70.0, y)
        sh.line(P(70.0, y), P(100.0, y), dashed=True)
        sym.terminal(sh, 100.0, y, name, "TB1")
        sh.line(P(114.4, y), P(158.25, y))
    sym.wire_label(sh, 136.0, y1, wire(4), "14AWG:BRN")
    sym.wire_label(sh, 136.0, y4, wire(6), "14AWG:ORN")
    _cb(sh, 160.0, y1, "CB1", cb_ratings[0], poles=2)
    for y, name, w in ((y1, "H1", wire(4, "A")), (y4, "H4", wire(6, "A"))):
        sh.line(P(187.05, y), P(250.0, y))
        sym.wire_label(sh, 218.0, y, w, "14AWG:BRN" if name == "H1" else "14AWG:ORN")
        sh.text(name, 252.0, y - 6.5)
    # T1: primary and secondary windings face to face
    tx0, tx1 = 250.0, 330.0
    for x in (tx0 + 22.0, tx1 - 22.0):
        for i in range(4):
            yc = y1 + 3.6 + 7.2 * i
            sh.bezier(P(x, yc - 3.6), P(x + (4.0 if x < 290 else -4.0), yc - 3.6), P(x + (4.0 if x < 290 else -4.0), yc + 3.6), P(x, yc + 3.6))
    sh.line(P(288.0, y1 - 2.0), P(288.0, y4 + 2.0))
    sh.line(P(292.0, y1 - 2.0), P(292.0, y4 + 2.0))
    sh.line(P(tx0, y1), P(tx0 + 22.0, y1), P(tx0 + 22.0, y1 + 0.0))
    sh.line(P(tx0, y4), P(tx0 + 22.0, y4))
    sh.line(P(tx1 - 22.0, y1), P(tx1, y1))
    sh.line(P(tx1 - 22.0, y4), P(tx1, y4))
    sh.text("T1", 290.0, y1 - 21.6, align="c")
    sh.text(f"{va} TRANSFORMER".strip(), 290.0, y1 - 14.4, align="c")
    sh.text("X1", tx1 - 2.0, y1 - 6.5, align="r")
    sh.text("X2", tx1 - 2.0, y4 - 6.5, align="r")
    # X1 -> CB2 -> L1;  X2 -> terminal X2, bonded
    sh.line(P(tx1, y1), P(378.25, y1))
    sym.wire_label(sh, 355.0, y1, wire(4, "B"), "14AWG:RED")
    _cb(sh, 380.0, y1, "CB2", cb_ratings[1])
    sh.line(P(407.05, y1), P(440.0, y1))
    sym.terminal(sh, 440.0, y1, "L1", "TB1")
    sh.line(P(454.4, y1), P(520.0, y1), P(520.0, Y(1) - 13.0), P(L1_X, Y(1) - 13.0), P(L1_X, _yr(48)))
    sym.wire_label(sh, 490.0, y1, wire(4, "C"), "14AWG:RED")
    sh.line(P(tx1, y4), P(440.0, y4))
    sym.wire_label(sh, 385.0, y4, wire(6, "B"), "14AWG:WHT")
    sym.terminal(sh, 440.0, y4, "X2", "TB1")
    sym.ground(sh, 447.2, y4 + 3.6)
    sh.line(P(454.4, y4), P(540.0, y4), P(540.0, Y(1) - 8.0), P(X2_X, Y(1) - 8.0), P(X2_X, _yr(48)))
    sym.wire_label(sh, 497.0, y4, wire(6, "C"), "14AWG:WHT")
    sh.text("L1", L1_X + 3.0, Y(1) - 1.0)
    sh.text("X2", X2_X + 3.0, Y(1) - 1.0)

    # ---- right half: the 120VAC ladder -------------------------------------------------------------------------
    coils = [p for m in modules for p in m["channels"].values() if p["Type"] == "DO-COIL" and p["Tag"]]
    bottom = _yr(64)
    sh.line(P(L1_X, _yr(48)), P(L1_X, bottom))
    sh.line(P(X2_X, _yr(48)), P(X2_X, bottom))
    if len(coils) == 2:
        up, down = coils
        ya, yb, yc = _yr(49), _yr(52), _yr(55)
        sym.junction(sh, L1_X, ya)
        sh.line(P(L1_X, ya), P(700.0, ya))
        sym.wire_label(sh, 680.0, ya, wire(49), "14AWG:RED")
        sym.terminal(sh, 700.0, ya, "L1", "TB1")
        sh.line(P(714.4, ya), P(745.0, ya), dashed=True)
        _nc(sh, 745.0, ya, "E-STOP", "", ("", ""))
        sh.text("CUSTOMER E-STOP, JUMPER UNTIL INSTALLED", 748.6, ya + 8.0, size=3.88, align="c")
        sh.line(P(752.2, ya), P(780.0, ya), dashed=True)
        sym.terminal(sh, 780.0, ya, "2", "TB1")
        sh.line(P(794.4, ya), P(830.0, ya))
        sym.junction(sh, 812.0, ya)
        sh.line(P(812.0, ya), P(812.0, yb), P(830.0, yb))
        for y, a, b, term, label, colour, n in ((ya, up, down, "3", "MOTOR UP", "BLU", 49), (yb, down, up, "4", "MOTOR DOWN", "BLK", 52)):
            sym.contact_no(sh, 830.0, y, a["Tag"], "", ("11", "14"))
            sh.line(P(837.2, y), P(880.0, y))
            _nc(sh, 880.0, y, b["Tag"], "", ("31", "32"))
            sh.line(P(887.2, y), P(955.0, y))
            sym.wire_label(sh, 928.0, y, wire(n, "A"), "14AWG:RED")
            sym.terminal(sh, 955.0, y, term, "TB1")
            sh.line(P(969.4, y), P(1000.0, y), dashed=True)
            sh.text(f"{colour}", 985.0, y - 5.3, size=4.61, align="c")
            sh.text(label, 1004.0, y - 2.0, size=4.48)
        # the motor on its 7/8" receptacle: the common to X2, the ground
        sh.rect(1000.0, ya - 10.0, 1070.0, yc + 10.0)
        sh.text("DOOR MOTOR", 1035.0, yb + 16.0, align="c")
        sh.text('ON 7/8" RECEPTACLE', 1035.0, yb + 23.0, size=3.88, align="c")
        sh.text("COMMON", 1004.0, yc - 2.0, size=4.48)
        sh.line(P(1070.0, yc), P(1100.0, yc), dashed=True)
        sh.text("WHT", 1085.0, yc - 5.3, size=4.61, align="c")
        sym.terminal(sh, 1100.0, yc, "X2", "TB1")
        sh.line(P(1114.4, yc), P(X2_X, yc))
        sym.junction(sh, X2_X, yc)
        sh.line(P(1035.0, yc + 10.0), P(1035.0, yc + 18.0))
        sh.text("BRN", 1038.0, yc + 12.0, size=4.61)
        sym.ground(sh, 1035.0, yc + 18.0)
    # L1 to the coil outputs' common (layouts.DigitalOutput)
    yl = _yr(58)
    sym.junction(sh, L1_X, yl)
    sh.line(P(L1_X, yl), P(760.0, yl))
    sym.wire_label(sh, 710.0, yl, wire(58), "18AWG:RED")
    sym.htilde(sh, 760.0, yl)
    sh.text("to 5000", 764.0, yl - 1.9)
    sh.text("RELAY OUTPUT COMMON (120VAC COILS)", 764.0, yl + 3.8)
    # the 24VDC supply
    maker, catalog, rating = ps
    yL, yN = _yr(61), _yr(63)
    px0, px1 = 800.0, 890.0
    sh.rect(px0, yL - 14.0, px1, _yr(67) + 8.0)
    sh.text("DC POWER SUPPLY PWS1", (px0 + px1) / 2, yL - 21.6, align="c")
    sh.text(maker, (px0 + px1) / 2, yN + 4.0, align="c")
    sh.text(catalog, (px0 + px1) / 2, yN + 11.0, align="c")
    sym.junction(sh, L1_X, yL)
    sh.line(P(L1_X, yL), P(px0 + 3.4, yL))
    sym.wire_label(sh, 730.0, yL, wire(61), "14AWG:RED")
    sym.screw(sh, px0 + 6.8, yL)
    sh.text("L", px0 + 12.0, yL - 1.9)
    sym.screw(sh, px1 - 6.8, yL)
    sh.text("N", px1 - 12.0, yL - 1.9, align="r")
    sh.line(P(px1 - 3.4, yL), P(X2_X, yL))
    sym.junction(sh, X2_X, yL)
    sym.wire_label(sh, 1020.0, yL, wire(61, "A"), "14AWG:WHT")
    sym.screw(sh, px1 - 6.8, yN)
    sh.text("GND", px1 - 12.0, yN - 1.9, align="r")
    sh.line(P(px1 - 3.4, yN), P(930.0, yN))
    sym.ground(sh, 930.0, yN)
    # +24VDC and 0V out to the distribution terminals, then to the I/O sheets
    yp, yz = _yr(DIST_LINE), _yr(DIST_LINE + 1)
    sh.text("+24VDC", px0 + 8.0, _yr(67) - 1.9)
    sh.text("0V", px1 - 22.0, _yr(67) - 1.9)
    sh.text(rating, (px0 + px1) / 2, _yr(67) - 1.9, align="c")
    sym.screw(sh, px0 + 14.0, _yr(67) + 4.0)
    sym.screw(sh, px1 - 14.0, _yr(67) + 4.0)
    for x, y, name, gauge, sfx in ((px0 + 14.0, yp, "+24", "16AWG:BLU", ""), (px1 - 14.0, yz, "0V", "16AWG:WHT/BLU", "A")):
        sh.line(P(x, _yr(67) + 7.4), P(x, y), P(980.0, y))
        sym.wire_label(sh, 950.0, y, wire(DIST_LINE - 1 if not sfx else DIST_LINE + 1), gauge)    # supply to the terminals
        sym.terminal(sh, 980.0, y, name, "TB1 24VDC DIST")
        sh.line(P(994.4, y), P(1060.0, y))
        sym.wire_label(sh, 1027.0, y, wire(DIST_LINE, sfx), gauge.replace("16AWG", "18AWG"))      # carried to the I/O sheets
        sym.htilde(sh, 1060.0, y)
        sh.text("to 400001", 1064.0, y - 1.9)
        sh.text("+24VDC" if name == "+24" else "0V", 1064.0, y + 3.8)
