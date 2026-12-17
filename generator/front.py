"""Package sheets other than the I/O wiring: cover, table of contents, the fixed TAS sheets,
the BOM, and sheets carried over unchanged from an existing package."""
from pathlib import Path

import fitz
from fitz import Point as P

ASSETS = Path(__file__).parent / "assets" / "sheets"
DRAWING_AREA = fitz.Rect(0, 0, 1224, 700)

TITLES = {
    "CVR": "COVER SHEET",
    "TOC": "TABLE OF CONTENTS",
    "SYM": "SYMBOLS AND DESIGNATIONS",
    "TAS": "TAS PROJECT GUIDELINES",
    "BOM": "BILL OF MATERIALS",
}

_assets = {}


def _asset(code):
    if code not in _assets:
        _assets[code] = fitz.open(ASSETS / f"{code}.pdf")
    return _assets[code]


def stamp(sh, doc, clip, index=0):
    sh.page.show_pdf_page(clip, doc, index, clip=clip)


def fixed(sh, code):
    """SYM and TAS: the same on every TAS package."""
    stamp(sh, _asset(code), DRAWING_AREA)


def cover(sh, job):
    t = sh.title_text
    for s, base in ((job["Customer"], 60.4), (job["Facility"], 88.3), (job["Panel"], 116.2)):
        t(s, 612.0, base, 19.81, "c")
    stamp(sh, _asset("CVR"), fitz.Rect(400, 180, 830, 350))   # "designed and manufactured by", TAS logo, "for:"
    if job.get("Logo"):
        sh.page.insert_image(fitz.Rect(342.2, 371.8, 881.8, 603.1), filename=str(job["Logo"]), keep_proportion=True)
    else:                                       # no logo file: the customer's name under FOR:, a line on as the cover's lines run (36 pt) (DRW-026)
        t(job["Customer"], 612.0, 373.7, 19.81, "c")
    t(job["Status"], 612.0, 673.3, 17.81, "c", italic=True)


def table(sh, cols, top, header, rows, header_size=5.3):
    """Grid of rows 0.15" high; cols = x edges; rows = list of cell lists. Cells are
    (text, align) with align l, c."""
    pitch = 10.8
    bottom = top + pitch * (len(rows) + 1)
    for x in cols:
        sh.line(P(x, top), P(x, bottom))
    for i in range(len(rows) + 2):
        y = top + pitch * i
        sh.line(P(cols[0], y), P(cols[-1], y))
    for r, cells in enumerate([header] + rows):
        y = top + pitch * r + 2.9
        for (x0, x1), (text, align) in zip(zip(cols, cols[1:]), cells):
            size = header_size if r == 0 else 4.86
            room = x1 - x0 - 6.2
            if sh.width(text, size) > room:            # shrink to the cell, never past it
                size *= room / sh.width(text, size)
            if align == "c":
                sh.text(text, (x0 + x1) / 2, y, size=size, align="c")
            else:
                sh.text(text, x0 + 3.1, y, size=size)


TOC_ROWS = 44


def toc(sh, entries):
    """entries: (sheet number, drawing name, title). Past 44 rows the table carries on in a second
    column on the right, header repeated, as the TAS packages do it."""
    for k, x in enumerate((0, 611.9)):
        part = entries[TOC_ROWS * k:TOC_ROWS * (k + 1)]
        if part:
            table(sh, [36.1 + x, 80.7 + x, 276.5 + x, 558.8 + x], 39.7,
                  [("SH", "l"), ("FILENAME", "l"), ("DWGDESC", "l")],
                  [[(str(n), "l"), (name, "l"), (title, "l")] for n, name, title in part])
    if len(entries) > 2 * TOC_ROWS:
        raise ValueError(f"TOC: {len(entries)} sheets, more than two columns of {TOC_ROWS}")
    stamp(sh, _asset("TOC"), fitz.Rect(30, 520, 1210, 690))   # drawing-number legend


BOM_ROWS = 57                         # above the title block


def ship_loose(description):
    """A BOM line that ships loose, not mounted in the panel: its description says so (SHIPS LOOSE, SHIP LOOSE)."""
    d = str(description or "").upper()
    return "SHIP LOOSE" in d or "SHIPS LOOSE" in d


def bom(sh, rows):
    """rows: dicts with Item, Qty, Mfg, Catalog, Description. Past BOM_ROWS the table carries on in
    a narrower second column at the top right."""
    sh.line(P(36.1, 36.1), P(752.5, 36.1))
    sh.line(P(36.1, 36.1), P(36.1, 57.7))
    sh.line(P(752.5, 36.1), P(752.5, 57.7))
    sh.text("BILL OF MATERIALS", 40.0, 42.0, size=9.0)
    if len(rows) > 2 * BOM_ROWS:
        raise ValueError(f"BOM: {len(rows)} items, more than two columns of {BOM_ROWS}")
    head = [("ITEM", "c"), ("QTY", "c"), ("MFG", "c"), ("CATALOG", "c"), ("DESCRIPTION", "l")]
    cells = [[(str(r["Item"]), "c"), (str(r["Qty"]), "c"), (r["Mfg"], "c"), (r["Catalog"], "c"),
              (r["Description"], "l")] for r in rows]
    loose = next((i for i, r in enumerate(rows) if ship_loose(r["Description"])), None)
    if loose is not None and all(ship_loose(r["Description"]) for r in rows[loose:]):
        blank = [("", "c")] * 4                 # the ship-loose lines last, after a gap and their own heading (Matt 2026-12-03)
        cells[loose:loose] = [blank + [("", "l")], blank + [("SHIP LOOSE", "l")]]
    table(sh, [36.1, 87.9, 132.5, 263.6, 409.0, 752.5], 57.7, head, cells[:BOM_ROWS])
    if cells[BOM_ROWS:]:     # carries on at the top right, as the TAS packages do it (ECU005)
        table(sh, [770.0, 794.0, 818.0, 882.0, 962.0, 1188.0], 57.7, head, cells[BOM_ROWS:])


def carried_sheets(path, prefix_old):
    """Sheets of an existing package to reuse as they are: everything except the sheets this
    generator draws (24VDC power, I/O). Returns (code, title, baked single-page doc) in package order."""
    src = fitz.open(path)
    out = []
    for i, page in enumerate(src):
        text = page.get_text()
        code = None
        for line in text.splitlines():
            line = line.strip()
            if line.startswith(prefix_old + "-"):
                code = line[len(prefix_old) + 1:]
        if not code or code in TITLES or (code.isdigit() and code[0] in "24567"):   # drawn here
            continue
        out.append((code, _title_of(page), _baked(src, i)))
    return out


def _title_of(page):
    """The sheet title line of a TAS title block (the line above SCALE / SHEET No.)."""
    m = page.rotation_matrix
    for t in page.get_texttrace():
        o = fitz.Point(t["chars"][0][2]) * m
        if 740 < o.y < 752 and o.x > 950:
            return "".join(chr(c[0]) for c in t["chars"]).strip()
    return ""


def _baked(doc, index):
    out = fitz.open()
    out.insert_pdf(doc, from_page=index, to_page=index)
    out[0].remove_rotation()
    return out
