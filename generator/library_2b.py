"""Library rows that plan phase 2b moves out of the code. Run from the repo root, as often as wanted:

    python generator/library_2b.py

It adds only what is missing, so after a merge that takes master's copy of a library workbook it is
run again. Each fact here was a line of code that named a part by its catalog number.

Parts.xlsx, Label: where a rack head's make and catalog go on its face (panel_layouts._module_text).
Terminals.xlsx, Kind POWER: a controller's or adapter's 24V inputs, in the order the 24VDC sheet feeds
them from DIST positions 0 and 1 (power._controller).
"""
from pathlib import Path

import openpyxl

LIBRARY = Path(__file__).parent.parent / "Library"
SOURCE = "TAS 24VDC sheets (HOFL and JED 2000, Well Panel 2000); in generator/power.py until 2026-11-11"
LABELS = {"5069-AENTR": "TURNED 0.82 1.15",      # on the blank upper face, left of the LEDs
          "5069-L330ER": "ACROSS 1.45"}          # across the middle face, as the samples
POWER = {"5069-AENTR": ["MOD PWR", "SA PWR"], "5069-L330ER": ["MOD PWR", "SA PWR"],
         "2080-LC50-48QWB": ["24VDC"], "2080-L50E-48QWB": ["24VDC"]}


def main():
    done = []
    path = LIBRARY / "Parts.xlsx"
    wb = openpyxl.load_workbook(path)
    ws = wb["Parts"]
    head = [c.value for c in ws[1]]
    cat, label = head.index("Catalog") + 1, head.index("Label") + 1
    for row in range(2, ws.max_row + 1):
        want = LABELS.get(str(ws.cell(row, cat).value))
        if want and not ws.cell(row, label).value:
            ws.cell(row, label, want)
            done.append(f"Parts: {ws.cell(row, cat).value} Label {want}")
    if done:
        wb.save(path)

    path = LIBRARY / "Terminals.xlsx"
    wb = openpyxl.load_workbook(path)
    ws = wb["Terminals"]
    head = [c.value for c in ws[1]]
    have = {(str(r[head.index("Catalog")]), str(r[head.index("Kind")])) for r in ws.iter_rows(min_row=2, values_only=True)}
    added = False
    for catalog, names in POWER.items():
        if (catalog, "POWER") in have:
            continue
        for ch, name in enumerate(names):
            ws.append([{"Catalog": catalog, "Kind": "POWER", "Channel": ch, "Terminal": name, "Source": SOURCE}.get(h)
                       for h in head])
        done.append(f"Terminals: {catalog} POWER {', '.join(names)}")
        added = True
    if added:
        wb.save(path)
    print("\n".join(done) if done else "nothing to add")


if __name__ == "__main__":
    main()
