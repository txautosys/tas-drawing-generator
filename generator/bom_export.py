"""The panel's bill of materials as a plain sheet for the CAD department and inside sales: Item, Qty, Description,
Part Number, Price (left blank: inside sales prices it). Matt 2026-12-03: "with each drawing i would like an excel sheet
that is just the bom qty part description part number price". Item stays so a line matches its balloon on the drawings;
the lines run in the drawing BOM's order, and what ships loose comes last under a SHIP LOOSE heading, as on the BOM sheet.

    python generator/bom_export.py "<project workbook>.xlsx" PANEL

build.py writes it with every package; this runs it alone. Writes "<PANEL> BOM.xlsx" beside the workbook, with the
quantities the drawing package carries (the ones counted from the layout and the I/O included).
"""
import sys
from pathlib import Path

import openpyxl
from openpyxl.styles import Font

import front

COLUMNS = (("Item", 7), ("Qty", 7), ("Description", 90), ("Part Number", 26), ("Price", 12))


def export(xlsx, panel, bom=None):
    if bom is None:
        import build
        bom = build.read(xlsx, panel)[3]
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "BOM"
    ws.append([c for c, _ in COLUMNS])
    for cell, (_, width) in zip(ws[1], COLUMNS):
        cell.font = Font(bold=True)
        ws.column_dimensions[cell.column_letter].width = width
    rows = sorted(bom, key=lambda r: r["Item"])
    loose = next((i for i, r in enumerate(rows) if front.ship_loose(r.get("Description"))), None)
    if loose is not None and not all(front.ship_loose(r.get("Description")) for r in rows[loose:]):
        loose = None                              # ship-loose lines not all at the end: no heading (bom_order puts them there)
    for i, r in enumerate(rows):
        if i == loose:
            ws.append([])
            ws.append([None, None, "SHIP LOOSE"])
            ws.cell(ws.max_row, 3).font = Font(bold=True)
        ws.append([r["Item"], r["Qty"], r.get("Description"), r["Catalog"], None])
    ws.column_dimensions["E"].number_format = '"$"#,##0.00'
    for row in ws.iter_rows(min_row=2, min_col=5, max_col=5):
        row[0].number_format = '"$"#,##0.00'
    ws.freeze_panes = "A2"
    out = Path(xlsx).with_name(f"{panel} BOM.xlsx")
    try:
        wb.save(out)
    except PermissionError:
        print(f"{out.name} is open in Excel: close it and build again for a fresh BOM sheet.")
        return None
    print(f"{out}: {len(bom)} lines")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    export(*sys.argv[1:])
