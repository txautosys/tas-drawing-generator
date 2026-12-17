"""Symbols, measured from the TAS sample sheets. Each takes the sheet and an anchor point.

Anchors: wire-connection points sit on a rung (a line-reference y), so symbols line up
with wires without anyone nudging them.
"""
from fitz import Point as P

# Fuse terminal body, offsets from the centre of its left connection circle. Drawn tilted,
# as on the TAS sheets; "down" leans like the DI/AI fuses, "up" is the AO mirror image.
_FUSE_DOWN = [
    [(21.15, 2.1), (3.35, -3.8), (5.45, -10.1), (23.25, -4.2), (21.15, 2.1)],
    [(6.65, -9.6), (4.65, -3.3)],
    [(21.95, -4.6), (19.95, 1.7)],
    [(3.05, -7.4), (4.35, -6.9)],
    [(22.25, -1.1), (23.55, -0.6)],
]
BUS_TEXT = 4.61       # size of a bus's vertical wire number and gauge


def below_head(sh, ymid, head_clear, *texts):
    """ymid for a bus's vertical labels (centred on it, reading upward): moved down until the longest text starts
    below head_clear, the bottom of the "+24VDC" / "0V" label at the bus head, so the two never overprint
    (DRW-024; the power sheets and the I/O sheets share it)."""
    return max(ymid, head_clear + max(sh.width(t, BUS_TEXT) for t in texts) / 2)


FUSE_SPAN = 25.2  # left circle centre to right circle centre


def fuse_terminal(sh, x, y, rating, tag, strip, lean="down"):
    """x = centre of the left (field) circle, y = rung. Connects at x-1.75 and x+FUSE_SPAN+1.75."""
    for poly in _FUSE_DOWN:
        pts = [P(x + (dx if lean == "down" else FUSE_SPAN - dx), y + dy) for dx, dy in poly]
        sh.line(*pts)
    sh.circle(P(x, y), 1.75)
    sh.circle(P(x + FUSE_SPAN, y), 1.75)
    cx = x + FUSE_SPAN / 2
    sh.text(strip, cx, y - 23.5, align="c")
    sh.text(tag, cx, y - 16.3, align="c")
    sh.text_centred(rating, x + (13.3 if lean == "down" else FUSE_SPAN - 13.3), y - 3.5,
                    size=3.88, angle=-17.6 if lean == "down" else 17.6)


def terminal(sh, x0, y, label, strip=None):
    """Plain terminal block, 0.2" x 0.1", x0 = left edge, centred on rung y."""
    sh.rect(x0, y - 3.6, x0 + 14.4, y + 3.6)
    sh.text(label, x0 + 7.2, y - 1.6, size=4.48, align="c")
    if strip:
        sh.text(strip, x0 + 7.2, y - 9.1, align="c")


def ground(sh, x, y):
    """Earth symbol hanging from (x, y)."""
    sh.line(P(x, y), P(x, y + 1.8))
    sh.line(P(x - 3.4, y + 1.8), P(x + 3.35, y + 1.8))
    sh.line(P(x - 2.3, y + 3.4), P(x + 2.2, y + 3.4))
    sh.line(P(x - 1.15, y + 5.2), P(x + 1.15, y + 5.2))


def screw(sh, cx, y):
    """Module screw terminal."""
    sh.circle(P(cx, y), 3.4)
    sh.line(P(cx + 2.4, y - 2.4), P(cx - 2.4, y + 2.4))


def address(sh, x0, y, text):
    """PLC address tag beside a module terminal."""
    sh.rect(x0, y - 3.6, x0 + 44.64, y + 3.6)
    sh.text(text, x0 + 22.32, y - 1.5, size=4.34, align="c")


def junction(sh, x, y):
    sh.circle(P(x, y), 1.65, fill=True)


def tilde(sh, x, y):
    """Off-sheet arrow at the end of a vertical bus."""
    sh.bezier(P(x - 4.5, y), P(x - 3.0, y - 1.47), P(x - 1.5, y - 1.47), P(x, y))
    sh.bezier(P(x, y), P(x + 1.5, y + 1.47), P(x + 3.0, y + 1.47), P(x + 4.5, y))


def htilde(sh, x, y):
    """Off-sheet arrow at the end of a horizontal wire."""
    sh.bezier(P(x, y - 4.5), P(x + 1.47, y - 3.0), P(x + 1.47, y - 1.5), P(x, y))
    sh.bezier(P(x, y), P(x - 1.47, y + 1.5), P(x - 1.47, y + 3.0), P(x, y + 4.5))


def coil(sh, cx, y, tag, xref):
    sh.circle(P(cx, y), 7.2)
    sh.text(tag, cx, y - 12.7, align="c")
    sh.text("A1", cx - 17.2, y + 1.7)
    sh.text("A2", cx + 10.8, y + 1.7)
    sh.text(xref, cx, y + 8.9, align="c")


def contact_no(sh, x0, y, tag, xref, pins=("11", "14")):
    """Normally-open contact; x0 = left plate."""
    sh.line(P(x0, y - 4.8), P(x0, y + 4.7))
    sh.line(P(x0 + 7.2, y - 4.8), P(x0 + 7.2, y + 4.7))
    sh.text(tag, x0 + 3.6, y - 12.7, align="c")
    sh.text(pins[0], x0 - 9.0, y + 1.7)
    sh.text(pins[1], x0 + 10.8, y + 1.7)
    sh.text(xref, x0 + 3.6, y + 8.9, align="c")


def estop(sh, x, y, label, tag):
    """Mushroom-head E-stop pushbutton; x = left terminal centre, y = rung."""
    sh.circle(P(x, y - 0.2), 1.8)
    sh.circle(P(x + 25.2, y - 0.2), 1.8)
    sh.line(P(x, y + 1.6), P(x + 25.2, y + 1.6))
    sh.line(P(x + 12.6, y - 9.9), P(x + 12.6, y + 1.6))
    sh.bezier(P(x + 17.1, y - 7.7), P(x + 15.6, y - 9.9), P(x + 9.6, y - 9.9), P(x + 8.1, y - 7.7))
    sh.text(label, x + 12.6, y - 23.5, align="c")
    sh.text(tag, x + 12.6, y - 16.3, align="c")


def shield(sh, x0, y):
    """Cable shield oval around a pair: x0 = left side, y = upper conductor rung."""
    k = 7.15 * 4 / 3  # cubic control offset for a semicircle
    sh.bezier(P(x0, y), P(x0, y - k), P(x0 + 14.3, y - k), P(x0 + 14.3, y))
    sh.bezier(P(x0, y + 14.4), P(x0, y + 14.4 + k), P(x0 + 14.3, y + 14.4 + k), P(x0 + 14.3, y + 14.4))
    sh.line(P(x0, y), P(x0, y + 14.4), dashed=True)
    sh.line(P(x0 + 14.3, y), P(x0 + 14.3, y + 14.4), dashed=True)


def field_device(sh, x, y, tag, left=False):
    """Two-wire field device: open terminals + (on y) and - (y + 14.4) at x, a 50pt circle to the
    right, or to the left when left (the AI sheets, mirrored side to side)."""
    # The edge farther from the circle's centre runs longer to meet it, so the - tab is
    # the + tab mirrored top to bottom.
    d = -1 if left else 1
    sh.line(P(x + d * 16.8, y - 3.6), P(x, y - 3.6), P(x, y + 3.6), P(x + d * 14.6, y + 3.6))
    sh.line(P(x + d * 14.6, y + 10.8), P(x, y + 10.8), P(x, y + 18.0), P(x + d * 16.8, y + 18.0))
    tx = x + 4.9 if not left else x - 9.4
    sh.text("+", tx, y - 1.9)
    sh.text("-", tx, y + 12.5)
    sh.circle(P(x + d * 39.5, y + 7.2), 25.15)
    if tag:
        sh.text(tag, x + d * 39.5, y + 1.7, align="c")


def wire_label(sh, x_mid, y, number, gauge):
    sh.text(number, x_mid, y - 5.3, size=4.61, align="c")
    sh.text(gauge, x_mid, y + 1.9, size=4.61, align="c")


def pushbutton_no(sh, x, y, label, tag):
    """Momentary normally-open pushbutton (TAS legend); x = left terminal centre, y = rung."""
    sh.circle(P(x, y), 2.31)
    sh.circle(P(x + 25.2, y), 2.31)
    sh.line(P(x, y - 4.3), P(x + 25.2, y - 4.3))
    sh.line(P(x + 12.6, y - 4.3), P(x + 12.6, y - 9.5))
    sh.text(label, x + 12.6, y - 23.5, align="c")
    sh.text(tag, x + 12.6, y - 16.3, align="c")


def pilot_light(sh, cx, y, letter, tag):
    """Pilot light (TAS legend, standard): circle with colour letter and four rays."""
    sh.circle(P(cx, y), 5.07)
    for sx in (-1, 1):
        for sy in (-1, 1):
            sh.line(P(cx + sx * 5.43, y + sy * 5.43), P(cx + sx * 7.95, y + sy * 7.95))
    sh.text(letter, cx, y - 1.75, align="c")
    sh.text(tag, cx, y - 16.3, align="c")


def horn(sh, cx, y, tag):
    """Horn (TAS legend): box on the rung with its flare above."""
    sh.rect(cx - 9.0, y - 7.2, cx + 9.0, y + 7.2)
    sh.line(P(cx - 3.36, y - 7.2), P(cx - 9.0, y - 15.06), P(cx + 9.0, y - 15.06), P(cx + 3.36, y - 7.2))
    sh.text(tag, cx, y - 23.5, align="c")
