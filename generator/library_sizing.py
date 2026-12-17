"""Make Library/Sizing.xlsx, the tables generator/design.py sizes from, where it does not exist yet:

    python generator/library_sizing.py

It never overwrites: once the workbook is there it is the master copy and is edited by hand (or, after
the cut-over, in the app). The rows below are the first entry, typed 2026-11-11. None has been checked by
a TAS engineer (Checked is blank on every row): design.py says so in everything it works out from them.

Code tables: NFPA 70 (NEC) Table 430.250 (three-phase motors, the 460V column), Table 430.248 (single-phase,
the 115V column), Table 310.16 (copper, the 75 C column), 430.22 (conductors at 125% of full-load current).
They agree with every motor on the SPM PCC and Rainmaker sheets (tests/test_design.py).
Ranges: only what a TAS package shows: the rating printed on the sheet beside the part. Min is blank on
all of them: the setting ranges are to be entered from Rockwell's selection guides.
"""
from pathlib import Path

import openpyxl

PATH = Path(__file__).parent.parent / "Library" / "Sizing.xlsx"
NEC = "NFPA 70 Table "
FLC3 = {"1/2": 1.1, "3/4": 1.6, "1": 2.1, "1.5": 3.0, "2": 3.4, "3": 4.8, "5": 7.6, "7.5": 11, "10": 14, "15": 21,
        "20": 27, "25": 34, "30": 40, "40": 52, "50": 65, "60": 77, "75": 96, "100": 124, "125": 156, "150": 180,
        "200": 240}
FLC1 = {"1/6": 4.4, "1/4": 5.8, "1/3": 7.2, "1/2": 9.8, "3/4": 13.8, "1": 16, "1.5": 20, "2": 24, "3": 34, "5": 56,
        "7.5": 80, "10": 100}
AMPACITY = {"14": 20, "12": 25, "10": 35, "8": 50, "6": 65, "4": 85, "3": 100, "2": 115, "1": 130, "1/0": 150,
            "2/0": 175, "3/0": 200, "4/0": 230}
SPM = "TAS W234546 SPM PCC sheets 0000-0002 (rating printed beside the part)"
RANGES = [("PROTECTOR", "140MT", "140MT-C3E-B63", 6.3), ("PROTECTOR", "140MT", "140MT-C3E-C10", 10),
          ("PROTECTOR", "140MT", "140MT-C3E-C16", 16), ("PROTECTOR", "140MT", "140MT-C3E-C20", 20),
          ("PROTECTOR", "140MT", "140MT-C3E-C25", 25), ("PROTECTOR", "140MT", "140MT-D9E-C36", 36),
          ("CONTACTOR", "100-C", "100-C09EJ10", 9), ("CONTACTOR", "100-C", "100-C12EJ10", 12),
          ("CONTACTOR", "100-C", "100-C16EJ10", 16), ("CONTACTOR", "100-C", "100-C23EJ10", 23),
          ("CONTACTOR", "100-C", "100-C37EJ10", 37), ("CONTACTOR", "100-C", "100-C85EJ10", 85)]


def main():
    if PATH.exists():
        print(f"{PATH.name} is there already: not touched")
        return
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sizing"
    ws.append(["Table", "Key", "Value", "Unit", "Source", "Checked"])
    for hp, a in FLC3.items():
        ws.append(["FLC 460V 3PH", hp, a, "A", NEC + "430.250, 460V", None])
    for hp, a in FLC1.items():
        ws.append(["FLC 115V 1PH", hp, a, "A", NEC + "430.248, 115V", None])
    for size, a in AMPACITY.items():
        ws.append(["AMPACITY CU 75C", size, a, "A", NEC + "310.16, copper 75 C", None])
    ws.append(["RULE", "CONDUCTOR", 1.25, "x FLC", "NFPA 70 430.22", None])
    ws2 = wb.create_sheet("Ranges")
    ws2.append(["Kind", "Family", "Catalog", "Min (A)", "Max (A)", "Source", "Checked"])
    for kind, family, catalog, top in RANGES:
        ws2.append([kind, family, catalog, None, top, SPM, None])
    for sheet in (ws, ws2):
        for cell in sheet[1]:
            cell.font = openpyxl.styles.Font(bold=True)
        for col, width in zip("ABCDEFG", (20, 16, 18, 10, 10, 70, 12)):
            sheet.column_dimensions[col].width = width
    wb.save(PATH)
    print(f"wrote {PATH}")


if __name__ == "__main__":
    main()
