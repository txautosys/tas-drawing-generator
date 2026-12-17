"""Start a panel's layout plan from one TAS has built: copy the Layout rows of a panel in another workbook.

    python generator/start_layout.py "<workbook>.xlsx" PANEL --from "<source workbook>.xlsx" SOURCE_PANEL

Copies the source panel's rows to the workbook's Layout tab under PANEL (which must have no rows there yet) and
lists the catalog numbers the copied plan names that this panel's BOM does not have: those are the cells to
change. Nothing is decided here: which plan to start from, and every change after, is the agent's
(`standards/starting-layouts.md`). Then `layout.py "<workbook>" PANEL --sizes` measures it.
"""
import re
import sys

import openpyxl

HEAD = ["Panel", "Area", "Place", "Group", "Parts", "Joined", "Align", "Notes"]
PLACES = ("BACKPLANE", "ENCLOSURE", "AREA", "DUCT")          # their Parts cell is a size or a word, not a part


def rows_of(ws, panel):
    head = [c.value for c in ws[1]]
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] == panel:
            d = dict(zip(head, r))
            yield [d.get(h) for h in HEAD]


def main(target, panel, source, source_panel):
    src = openpyxl.load_workbook(source, read_only=True)
    rows = list(rows_of(src["Layout"], source_panel))
    if not rows:
        sys.exit(f"{source}: no Layout rows for {source_panel}")
    wb = openpyxl.load_workbook(target)
    ws = wb["Layout"]
    head = [c.value for c in ws[1]]
    if any(r[0].value == panel for r in ws.iter_rows(min_row=2)):
        sys.exit(f"{target}: {panel} already has a layout plan; clear its rows first")
    if "Area" not in head:                                    # an older workbook: add the column the plans use
        ws.insert_cols(2)
        ws.cell(1, 2, "Area")
        head = [c.value for c in ws[1]]
    for r in rows:
        d = dict(zip(HEAD, r), Panel=panel)
        ws.append([d.get(h) for h in head])
    wb.save(target)
    bom = {str(r[5]) for r in wb["BOM"].iter_rows(min_row=2, values_only=True) if r[0] == panel and r[5]}
    named = []
    for r in rows:
        d = dict(zip(HEAD, r))
        cells = [d["Group"]] if d["Place"] in ("BACKPLANE", "ENCLOSURE") else [] if d["Place"] in PLACES else [d["Parts"]]
        for cell in cells:
            for part in re.split(r",\s*", str(cell or "")):
                part = re.sub(r"\s+x\d+$", "", part).strip()
                if part and part != "RACK" and part not in bom and part not in named:
                    named.append(part)
    print(f"{panel}: {len(rows)} rows copied from {source_panel}")
    if named:
        print("named by the copied plan and not on this panel's BOM (change or add):")
        for part in named:
            print("  ", part)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) != 5 or a[2] != "--from":
        sys.exit(__doc__)
    main(a[0], a[1], a[3], a[4])
