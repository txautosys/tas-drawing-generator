"""Library rows for the Xylem Nexicon pump station controller (plan phase 2b). Run from the repo root, as often as wanted:

    python generator/library_nexicon.py

It adds only what is missing (the Parts column "Slots" and the rows below), so after a merge that takes master's
copy of Parts.xlsx it is run again.

A Nexicon controller is a backplane of five slots (XBP 251) on the DIN rail, its supply (XBS 251) on the rail at its
left, the application manager (XAM 912) in slots 1 and 2, and one module in each slot to its right. On the Rack tab
the supply is slot 0, the application manager slot 1, the modules slots 3 to 5; the backplane comes with the
application manager (Requires) and is counted from the layout. TAS has no CAD drawing of these parts: each is a box
of the size Xylem's installation guide gives (its last pages, "Dimensions and weight").

Catalog numbers are Xylem's model names; the part number, where the guide prints one, is in Notes. The machine
module for a direct-on-line pump is not here: no installation guide for it was found.
"""
from pathlib import Path

import openpyxl

LIBRARY = Path(__file__).parent.parent / "Library"
MM = 25.4
GUIDE = "Size: Xylem Nexicon {} installation guide, Dimensions and weight ({} x {} mm wide x high, {} mm deep)."

# catalog: (description, kind, mounting, (w mm, h mm, d mm), onboard I/O, requires, slots, notes)
PARTS = {
    "XBS 251": ("NEXICON BACKPLANE SUPPLY, 12-30VDC INPUT, 24VDC OUTPUT FOR EXTERNAL DEVICES, 12V BATTERY BACKUP, HMI PORT",
                "BUS SUPPLY", "RAIL", (30, 120, 113), None, None, 1,
                "On the DIN rail at the left of the backplane. Its input is protected by an external overcurrent "
                "device limiting it to 250 W (installation guide)."),
    "XBP 251": ("NEXICON BACKPLANE, 5 SLOTS, DIN RAIL OR WALL MOUNT", "CHASSIS", "RAIL", (150, 119, 17), None, None, None,
                "The modules hang on it; a second backplane can be pushed on beside it. Drawn behind its modules: "
                "a slot left empty shows it bare."),
    "XAM 912": ("NEXICON APPLICATION MANAGER, UP TO 4 PUMPS, 6 DI, 4 DO, 2 AI, ETHERNET, 2 RS-485",
                "CONTROLLER", "CHASSIS", (60, 120, 107), "DI 6, DO 4, AI 2", "XBP 251", 2,
                "Xylem part number 847 16 00. Takes slots 1 and 2 of the backplane, which feeds it."),
    "FPM 611": ("NEXICON MACHINE MODULE, VARIABLE FREQUENCY DRIVE, 4 DI, 3 DO, 1 AI, 1 AO",
                "MACHINE MODULE", "CHASSIS", (30, 120, 107), "DI 4, DO 3, AI 1, AO 1", None, 1,
                "Xylem part number 848 24 00. One for each pump on a drive; any slot to the right of the application "
                "manager. Its I/O is dedicated to the pump."),
    "XDC 411": ("NEXICON DIGITAL I/O MODULE, 6 DI, 4 DO", "IO MODULE", "CHASSIS", (30, 120, 107), "DI 6, DO 4", None, 1,
                "Any slot to the right of the application manager."),
    "XAC 411": ("NEXICON ANALOG I/O MODULE, 4 AI, 4 AO", "IO MODULE", "CHASSIS", (30, 120, 107), "AI 4, AO 4", None, 1,
                "Xylem part number 848 41 00. Any slot to the right of the application manager."),
}
GUIDES = {"XBS 251": "XBS 251 Backplane Supply", "XBP 251": "XBP 251 Backplane", "XAM 912": "XAM 912 Application Manager",
          "FPM 611": "FPM 611 Machine Module VFD", "XDC 411": "XDC 411 Digital IO", "XAC 411": "XAC 411 Analog IO"}


def main():
    path = LIBRARY / "Parts.xlsx"
    wb = openpyxl.load_workbook(path)
    ws = wb["Parts"]
    head = [c.value for c in ws[1]]
    done = []
    if "Slots" not in head:                      # how many rack slots the part takes: blank is one
        ws.cell(1, len(head) + 1, "Slots")
        head.append("Slots")
        done.append("Parts: column Slots")
    have = {str(r[head.index("Catalog")]) for r in ws.iter_rows(min_row=2, values_only=True)}
    for catalog, (what, kind, mounting, (w, h, d), onboard, requires, slots, notes) in PARTS.items():
        if catalog in have:
            continue
        row = {"Catalog": catalog, "Mfg": "XYLEM", "Description": what, "Kind": kind, "Mounting": mounting,
               "Width (in)": round(w / MM, 3), "Height (in)": round(h / MM, 3), "Onboard I/O": onboard, "Requires": requires,
               "Placement": "RACK", "Slots": slots if slots != 1 else None,
               "Notes": GUIDE.format(GUIDES[catalog], w, h, d) + " " + notes}
        ws.append([row.get(h_) for h_ in head])
        done.append(f"Parts: {catalog} {kind} {w / MM:.2f} x {h / MM:.2f} in")
    if done:
        wb.save(path)
    print("\n".join(done) if done else "nothing to add")


if __name__ == "__main__":
    main()
