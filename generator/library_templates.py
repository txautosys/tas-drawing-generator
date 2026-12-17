"""Make Library/Templates.xlsx, the circuit templates generator/circuits.py expands, where it does not
exist yet:

    python generator/library_templates.py

It never overwrites: once the workbook is there it is the master copy. First entry 2026-11-11, from the
SPM PCC (W234546) as built: an across-the-line starter and a drive branch, each with the motor's field
terminals as that panel has them (three UT 35 and a UT 35-PE per motor). The drive itself is chosen on the
Circuits tab (Parts: DRIVE=...): no drive selection table has been entered.
"""
from pathlib import Path

import openpyxl

PATH = Path(__file__).parent.parent / "Library" / "Templates.xlsx"
SPM = "TAS W234546 SPM PCC, sheets 0000-0002, SUB, BOM"
TEMPLATES = [("MOTOR-ATL", "Across-the-line motor branch: protector, contactor, field terminals, motor", "POWER BRANCH", SPM),
             ("MOTOR-VFD", "Drive branch: protector, drive, field terminals, motor", "POWER BRANCH", SPM)]
PARTS = [("MOTOR-ATL", "PROTECTOR", "MCP{n}", "SIZED PROTECTOR 140MT", 1, "its overload range must include the motor's full-load amps"),
         ("MOTOR-ATL", "CONTACTOR", "MC{n}", "SIZED CONTACTOR 100-C", 1, ""),
         ("MOTOR-ATL", "FIELD TERMINAL", "TS:M{n}", "3044225", 3, "T1, T2, T3: UT 35"),
         ("MOTOR-ATL", "FIELD GROUND", "TS:M{n}", "3044241", 1, "GND: UT 35-PE"),
         ("MOTOR-VFD", "PROTECTOR", "MCP{n}", "SIZED PROTECTOR 140MT", 1, ""),
         ("MOTOR-VFD", "DRIVE", "VFD{n}", "SIZED DRIVE", 1, "no drive table yet: choose it on the Circuits tab (DRIVE=...)"),
         ("MOTOR-VFD", "FIELD TERMINAL", "TS:M{n}", "3044225", 3, "T1, T2, T3: UT 35"),
         ("MOTOR-VFD", "FIELD GROUND", "TS:M{n}", "3044241", 1, "GND: UT 35-PE")]


def main():
    if PATH.exists():
        print(f"{PATH.name} is there already: not touched")
        return
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Templates"
    ws.append(["Template", "What", "Renderer", "Seen in"])
    for row in TEMPLATES:
        ws.append(list(row))
    ws2 = wb.create_sheet("Template Parts")
    ws2.append(["Template", "Role", "Tag", "Part", "Qty", "Notes"])
    for row in PARTS:
        ws2.append(list(row))
    for sheet in (ws, ws2):
        for c in sheet[1]:
            c.font = openpyxl.styles.Font(bold=True)
        for col, width in zip("ABCDEF", (14, 22, 14, 28, 8, 60)):
            sheet.column_dimensions[col].width = width
    wb.save(PATH)
    print(f"wrote {PATH}")


if __name__ == "__main__":
    main()
