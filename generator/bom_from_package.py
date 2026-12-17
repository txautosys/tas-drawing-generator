"""The BOMs drawn in an existing TAS package, read from where the words sit on its BOM sheets; and one of them
seeded into a project workbook.

    python generator/bom_from_package.py "<package>.pdf" "<project workbook>.xlsx" <panel>

read_boms() returns every BOM in the package: the numbered TAS table (ITEM QTY MFG CATALOG DESCRIPTION, with or
without a header, continued in a second column), the older lettered one (ITEM QUANTITY UNIT MANUFACTURER PART
NUMBER DESCRIPTION) and rotated sheets. It reads text only: a BOM that is a picture is not found. In the lettered
tables a description that wraps may carry a word of its neighbour's; quantities and catalog numbers do not.

Seeding: item numbers are kept as they are, gaps included, so balloons on carried layout sheets still
point at the right line. Parts whose count follows from the I/O get a Rule; their Qty is then
calculated on every build.
"""
import re
import sys
from pathlib import Path

import fitz
import openpyxl

sys.path.insert(0, str(Path(__file__).parent))
import project  # noqa: E402

RULES = {
    "5069-AENTR": "RACK", "5069-L330ER": "RACK",
    "5069-IB16": "RACK", "5069-OB16": "RACK", "5069-IF8": "RACK", "5069-OF8": "RACK",
    "5069-RTB18-SCREW": "IO_MODULES",
    "2966171": "DO",          # interposing relay per output
    "3046184": "DO",          # DO field terminal
    "3214366": "DI + DIST",   # fused: one per DI, plus the 24V DIST positions (power.py)
    "3214321": "AI + AO",     # fused 3-level: one per analog point
    "0800886": "LAYOUT",      # end clamps, as drawn on the subpanel layout
}


UNITS = {"EA", "FT", "IN", "PK", "PKG", "BOX", "LOT", "RL", "ROLL", "PC", "PCS", "EACH", "M"}


def page_words(page):
    """Words in the page as displayed: (x0, y0, x1, y1, text)."""
    m = page.rotation_matrix
    out = []
    for w in page.get_text("words"):
        r = fitz.Rect(w[:4]) * m
        r.normalize()
        out.append((r.x0, r.y0, r.x1, r.y1, w[4]))
    return out


def item_no(s):
    """An item mark as a number: 12, or A=1 ... Z=26, AA=27 (as a spreadsheet's columns). None when it is neither."""
    if s.isdigit() and len(s) <= 3:
        return int(s)
    if re.fullmatch(r"[A-Z]{1,2}", s):
        n = 0
        for ch in s:
            n = n * 26 + ord(ch) - 64
        return n
    return None


def item_columns(words):
    """Runs of item marks stacked in one column, counting up: [[word, ...], ...]."""
    cols = {}
    for w in words:
        if item_no(w[4]) is None:
            continue
        cx = (w[0] + w[2]) / 2
        key = next((k for k in cols if abs(k - cx) < 6), cx)
        cols.setdefault(key, []).append(w)
    out = []
    for ws in cols.values():
        ws.sort(key=lambda w: w[1])
        run = []
        for w in ws + [None]:
            if w is not None and run and w[4].isdigit() == run[-1][4].isdigit() \
                    and item_no(run[-1][4]) < item_no(w[4]) <= item_no(run[-1][4]) + 12 and w[1] - run[-1][1] < 90:
                run.append(w)
                continue
            if len(run) >= 4:
                out.append(run)
            run = [w] if w is not None else []
    return out


def columns(band, gap=3.5):
    """The x intervals the words of a table's rows occupy, left to right: its columns."""
    spans = sorted((w[0], w[2]) for w in band)
    out = []
    for a, b in spans:
        if out and a - out[-1][1] < gap:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def split_last(cols, band, n):
    """Columns with the last one split in two where most rows start a word at one x well inside it: a
    left-aligned description whose neighbour's longest catalog number reaches it."""
    c0, c1 = cols[-1]
    starts = {}
    for w in band:
        if c0 + 15 < w[0] <= c1:
            starts.setdefault(round(w[0]), set()).add(round(w[1]))
    best = max(starts, key=lambda x: len(starts[x]), default=None)
    if best is None or len(starts[best]) < 0.6 * n:
        return cols
    return cols[:-1] + [[c0, best - 1.5], [best - 0.5, c1]]


def table(words, run, right):
    """The rows of the table whose item column is run: [{Item, Qty, Unit, a, b, Description}]."""
    edge = max(w[2] for w in run)
    mid = [(w[1] + w[3]) / 2 for w in run]
    half = sorted(b - a for a, b in zip(mid, mid[1:]))[len(mid) // 2] / 2 if len(mid) > 1 else 6
    tops = [mid[0] - half] + [(a + b) / 2 for a, b in zip(mid, mid[1:])]
    bottoms = tops[1:] + [mid[-1] + half]
    band = [w for w in words if edge + 1 < w[0] < right and tops[0] <= (w[1] + w[3]) / 2 < bottoms[-1]]
    heights = sorted(w[3] - w[1] for w in band)
    cols = columns(band, max(3.5, 0.55 * heights[len(heights) // 2])) if band else []   # a word space is under half the type's height
    def cells_of(cols):
        out = []
        for w, top, bottom in zip(run, tops, bottoms):
            mine = [x for x in band if top <= (x[1] + x[3]) / 2 < bottom]
            out.append((w[4], [" ".join(x[4] for x in sorted(mine, key=lambda x: (round(x[1] / 4), x[0]))
                                        if c[0] - 0.5 <= x[0] <= c[1]) for c in cols]))
        return out

    def units(rows):
        return len(rows[0][1]) > 1 and all(c[1].upper() in UNITS or not c[1] for _, c in rows) and any(c[1] for _, c in rows)

    if len(cols) < 3:
        return []
    rows = cells_of(cols)
    if len(cols) < (5 if units(rows) else 4):     # no column of its own for the description
        cols = split_last(cols, band, len(run))
        rows = cells_of(cols)
    # a maker's two words set wide apart read as two columns (ALLEN | BRADLEY): the second is blank on the rows of a
    # one-word maker, or both hold nothing but a few single words. They are one column.
    k = 1
    while k + 1 < min(len(cols), 6):
        left, right_ = [c[k] for _, c in rows], [c[k + 1] for _, c in rows]
        blank = sum(1 for x in right_ if not x) / len(rows)
        word = lambda xs: all(re.fullmatch(r"[A-Za-z&.-]+", x) for x in xs if x)       # noqa: E731
        few = lambda xs: len(set(xs)) <= max(3, len(rows) // 3)                         # noqa: E731
        if word(left) and word(right_) and any(right_) and (0.1 <= blank or (few(left) and few(right_))):
            for _, c in rows:
                c[k:k + 2] = [" ".join(x for x in c[k:k + 2] if x)]
            cols[k:k + 2] = [[cols[k][0], cols[k + 1][1]]]
        else:
            k += 1
    if len(cols) < 4:
        return []
    # the leading columns: quantity, a unit when every row's is one, then two of maker and catalog
    lead = 2 if units(rows) else 1
    if len(cols) < lead + 3:
        return []
    end = lead + 2                                   # description starts here
    stop = len(cols)
    for i in range(end + 1, len(cols)):              # a wide empty strip ends the table
        if cols[i][0] - cols[i - 1][1] >= 20:
            stop = i
            break
    out = []
    for mark, c in rows:
        if not re.fullmatch(r"\d+(\.\d+)?", c[0]):
            continue
        out.append({"Item": mark, "Qty": c[0], "Unit": c[1] if lead == 2 else "", "a": c[lead], "b": c[lead + 1],
                    "Description": " ".join(x for x in c[end:stop] if x)})
    return out


def named(rows):
    """Rows with their two middle columns named: the maker is the one with fewer digits in it."""
    digits = lambda k: sum(ch.isdigit() for r in rows for ch in r[k]) / max(1, sum(len(r[k]) for r in rows))  # noqa: E731
    mfg, cat = ("a", "b") if digits("a") <= digits("b") else ("b", "a")
    out = []
    for r in rows:
        m, c = r[mfg], r[cat]
        if sum(ch.isdigit() for ch in m) >= 4 and not any(ch.isdigit() for ch in c) and c:
            m, c = c, m                          # swapped on the drawing itself
        if m or c or r["Description"]:
            out.append({"Item": r["Item"], "Qty": r["Qty"], "Unit": r["Unit"], "Mfg": m, "Catalog": c,
                        "Description": r["Description"]})
    return out


def read_boms(path):
    """Every BOM in a package: [{"page", "title", "rows"}]. A BOM continued in a second column is one BOM."""
    doc = fitz.open(path)
    out = []
    for i, page in enumerate(doc):
        t = page.get_text()
        if not re.search(r"BILL\s+OF\s+MATERIAL", t, re.I) or "TABLE OF CONTENTS" in t.upper():
            continue
        title = next((" ".join(s.split()) for s in t.splitlines() if re.search(r"BILL\s+OF\s+MATERIAL", s, re.I)), "")
        words = page_words(page)
        runs = item_columns(words)
        got = []
        for run in runs:
            x = (run[0][0] + run[0][2]) / 2
            y0, y1 = run[0][1], run[-1][3]
            right = min(((r[0][0] + r[0][2]) / 2 - 8 for r in runs
                         if (r[0][0] + r[0][2]) / 2 > x + 60 and not (r[-1][3] < y0 or r[0][1] > y1)), default=1e9)
            rows = table(words, run, right)
            if len(rows) >= 4:
                got.append(rows)
        got.sort(key=lambda rows: item_no(rows[0]["Item"]))
        boms = []
        for rows in got:
            first = item_no(rows[0]["Item"])
            home = next((b for b in boms if first >= item_no(b[-1]["Item"]) and first > 3), None)
            if home is not None:
                home.extend(rows)
            else:
                boms.append(list(rows))
        out += [{"page": i + 1, "title": title, "rows": named(b)} for b in boms]
    return out


def read_bom(path):
    """The first BOM in a package, as workbook BOM rows."""
    boms = read_boms(path)
    if not boms:
        raise SystemExit(f"no BOM sheet read in {path}")
    return [{"Item": item_no(r["Item"]), "Qty": int(float(r["Qty"])), "Mfg": r["Mfg"], "Catalog": r["Catalog"],
             "Description": r["Description"]} for r in boms[0]["rows"]]


def main(package, workbook, panel):
    rows = read_bom(package)
    wb = openpyxl.load_workbook(workbook)
    project.replace_rows(wb["BOM"], panel, [dict(r, Rule=RULES.get(r["Catalog"], "")) for r in rows])
    wb.save(workbook)
    print(f"{panel}: {len(rows)} BOM lines from {Path(package).name}, "
          f"{sum(1 for r in rows if r['Catalog'] in RULES)} with rules")


if __name__ == "__main__":
    main(*sys.argv[1:4])
