"""Read the parts list of a customer's EPLAN schematic (PDF): the pages headed
DEVICE | MANUFACTURER | ORDER NUMBER | DESCRIPTION | TECNICHAL DATA | QUANTITY | SHEET.

    python generator/bom_from_eplan.py "<schematic.pdf>"            print the lines
    python generator/bom_from_eplan.py "<schematic.pdf>" out.xlsx   write them: tab Lines as drawn, tab Parts summed

A line is one quantity cell; the words between it and the next belong to it, each in the column it stands in. A
line with no device tag belongs to the device above it (an enclosure and its accessories, a drive and its options).
"""
import collections
import re
import sys

import fitz

HEADS = ("DEVICE", "MANUFACTURER", "ORDER", "DESCRIPTION", "TECNICHAL", "QUANTITY", "SHEET")
NAMES = ("Device", "Mfg", "Catalog", "Description", "Technical data", "Qty", "Sheet")


def page_lines(page):
    words = page.get_text("words")
    head = {}
    for x0, y0, x1, y1, w, *_ in words:
        if w in HEADS and w not in head:
            head[w] = (x0, y0)
    if len(head) < len(HEADS) or max(y for _, y in head.values()) - min(y for _, y in head.values()) > 4:
        return []
    top = max(y for _, y in head.values())
    starts = [head[h][0] - 3 for h in HEADS]
    body = [w for w in words if w[1] > top + 6]
    qty = sorted((w for w in body if abs(w[0] - head["QUANTITY"][0]) < 12 and re.fullmatch(r"\d+([.,]\d+)?", w[4])),
                 key=lambda w: w[1])
    if not qty:
        return []
    mids = [(a[1] + b[1]) / 2 for a, b in zip(qty, qty[1:])]
    bands = zip([qty[0][1] - 6] + mids, mids + [qty[-1][1] + 30])
    foot = min((w[1] for w in body if w[4] in ("CREATED", "CUSTOMER", "DESIGNATION") and w[1] > qty[-1][1]), default=1e9)
    out = []
    for lo, hi in bands:
        cells = collections.defaultdict(list)
        for x0, y0, x1, y1, w, *_ in sorted((w for w in body if lo <= w[1] < min(hi, foot)), key=lambda w: (round(w[1] / 3), w[0])):
            col = max(i for i, s in enumerate(starts) if x0 >= s) if x0 >= starts[0] else 0
            cells[NAMES[col]].append(w)
        row = {n: " ".join(cells[n]) for n in NAMES}
        row["Device"] = " ".join(w for w in cells["Device"] if w.startswith("-"))  # page and cross references stand there too
        row["Qty"] = float(row["Qty"].split()[0].replace(",", ".")) if row["Qty"] else None
        out.append(row)
    return out


def read_parts(path):
    """Every parts-list line of the schematic, in order, the device tag carried down to its untagged lines."""
    doc, out, device = fitz.open(path), [], ""
    for n, page in enumerate(doc, 1):
        for row in page_lines(page):
            device = row["Device"] or device
            row.update({"Device": device, "Page": n})
            out.append(row)
    return out


def summed(lines):
    """One row a catalog number: quantity summed, the devices that carry it."""
    parts = collections.OrderedDict()
    for r in lines:
        p = parts.setdefault((r["Mfg"], r["Catalog"]), {"Mfg": r["Mfg"], "Catalog": r["Catalog"], "Description": r["Description"],
                                                         "Technical data": r["Technical data"], "Qty": 0, "Devices": []})
        p["Qty"] += r["Qty"] or 0
        if r["Device"] not in p["Devices"]:
            p["Devices"].append(r["Device"])
    return [dict(p, Devices=" ".join(p["Devices"])) for p in parts.values()]


def write(lines, out):
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Lines"
    heads = ["Device", "Mfg", "Catalog", "Description", "Technical data", "Qty", "Sheet", "Page"]
    ws.append(heads)
    for r in lines:
        ws.append([r[h] for h in heads])
    ws = wb.create_sheet("Parts")
    heads = ["Mfg", "Catalog", "Description", "Technical data", "Qty", "Devices"]
    ws.append(heads)
    for r in summed(lines):
        ws.append([r[h] for h in heads])
    wb.save(out)


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")
    lines = read_parts(sys.argv[1])
    if len(sys.argv) > 2:
        write(lines, sys.argv[2])
        print(len(lines), "lines,", len(summed(lines)), "parts ->", sys.argv[2])
    else:
        for r in lines:
            print(f"{r['Qty']:>5g} | {r['Device']:14} | {r['Mfg']:22} | {r['Catalog']:26} | {r['Description'][:44]:44} | {r['Technical data'][:50]}")
        print(len(lines), "lines,", len(summed(lines)), "parts")
