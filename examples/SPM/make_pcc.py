"""Make the SPM PCC example workbook (run from the worktree root): the panel TAS built as W234546, entered as a
stage 1 panel: rack, circuits, layout, and a BOM of what the subpanel holds."""
import subprocess
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, "generator")
import project  # noqa: E402

path = Path("examples/SPM/PCC/Drawings/W234546 SPM PCC.xlsx")
path.parent.mkdir(parents=True, exist_ok=True)
if path.exists():
    path.unlink()
project.new(path)
wb = openpyxl.load_workbook(path)
P = "PCC"


def put(tab, **row):
    ws = wb[tab]
    head = [c.value for c in ws[1]]
    assert not set(row) - set(head), (tab, set(row) - set(head))
    ws.append([row.get(h) for h in head])


ws = wb["Project"]
values = {"Customer": "SPM OIL AND GAS", "Facility": "PRODUCTION TEST STAND", "Job Number": "W234546", "Status": "PRELIMINARY"}
for r in range(2, ws.max_row + 1):
    if ws.cell(r, 1).value in values:
        ws.cell(r, 2, values[ws.cell(r, 1).value])
put("Panels", Panel=P, Name="PCC - POWER FEED, PLC AND MOTOR CONTROL PANEL", **{"Drawing Prefix": "TAS-W234546-PCC"},
    Notes="The subpanel of TAS-VFDPLC-W234546-PCC (as built 2024), entered to compare the tool's layout with TAS's SUB sheet. "
          "No I/O list: every point is a spare. Door and enclosure parts are not entered.")

CARDS = ["5069-L330ER", "5069-IB16", "5069-IB16", "5069-OB16", "5069-OB16", "5069-IF8", "5069-OF8", "5069-IB16", "5069-IF8"]
TYPE = {"5069-IB16": ("DI-DRY", 16), "5069-OB16": ("DO-RELAY", 16), "5069-IF8": ("AI-2W", 8), "5069-OF8": ("AO-2W", 8)}
for slot, cat in enumerate(CARDS):
    put("Rack", Panel=P, Rack=0, Slot=slot, Catalog=cat)
    if cat in TYPE:
        for ch in range(TYPE[cat][1]):
            put("Points", Panel=P, Slot=slot, Channel=ch, Type=TYPE[cat][0], Label="SPARE")

ATL, VFD = "MOTOR-ATL", "MOTOR-VFD"
MOTORS = [("M1", ATL, "MARLEY CHILLER COOLING SYSTEM", "40 HP", None, "PROTECTOR=140G-G2C3-C70, CONTACTOR=100-C85EJ10"),
          ("M2", ATL, "MAIN LUBE TANK RECIRCULATION PUMP", "20 HP", None, "PROTECTOR=140MT-D9E-C36, CONTACTOR=100-C37EJ10"),
          ("M3", VFD, None, "15 HP", None, "PROTECTOR=140MT-C3E-C25, DRIVE=LSLV0150H100-4COFN"),
          ("M4", VFD, None, "15 HP", None, "PROTECTOR=140MT-C3E-C25, DRIVE=LSLV0150H100-4COFN"),
          ("M5", ATL, None, "10 HP", None, "PROTECTOR=140MT-C3E-C20, CONTACTOR=100-C16EJ10")]
MOTORS += [(f"M{n}", ATL, None, "7.5 HP", None, "PROTECTOR=140MT-C3E-C16, CONTACTOR=100-C12EJ10") for n in (6, 7, 8, 9)]
MOTORS += [(f"M{n}", ATL, None, hp, None, "PROTECTOR=140MT-C3E-B63, CONTACTOR=100-C09EJ10") for n, hp in ((10, "5 HP"), (11, "5 HP"), (12, "3 HP"))]
MOTORS += [("M13", ATL, None, "3 HP", None, "PROTECTOR=140MT-C3E-C10, CONTACTOR=100-C09EJ10"),
           ("M14", ATL, None, "1 HP", "120 1PH", "PROTECTOR=140MT-C3E-C20, CONTACTOR=100-C23EJ10")]
for tag, template, what, load, volts, parts in MOTORS:
    put("Circuits", Panel=P, Tag=tag, Template=template, Description=what, Load=load, Volts=volts, Parts=parts,
        Notes="Parts as TAS built them (sheets 0000 to 0002)")

C, M, D, B = "CONTROL", "MAIN", "DRIVES", "BRANCH"


def lay(place, group=None, parts=None, joined=None, align=None, area=None, notes=None):
    put("Layout", Panel=P, Area=area, Place=place, Group=group, Parts=parts, Joined=joined, Align=align, Notes=notes)


lay("BACKPLANE", "A72P72", notes="TAS's own: Hoffman A72CPX7218LPFTCG, 68 x 68 subpanel.")
lay("AREA", C, "LEFT 22", notes="LAY-025: control at the left, as TAS's (0 to 22 in).")
lay("AREA", M, "LEFT 15.9", notes="The main breaker and distribution blocks: 22 to 37 7/8 on TAS's sheet.")
lay("AREA", D, "TOP 20.4", notes="LAY-027: the two 15 HP drives in a bay; TAS's is the top 20 in of the right part.")
lay("AREA", B, "REST", notes="LAY-026 Varies: 13 branches as three columns, protectors, contactors, motor strips.")
for name, size in (("SIDE", "2X4"), ("TOP", "2X4"), ("UNDER ROW 1", "2X4"), ("UNDER ROW 2", "2X4"), ("UNDER ROW 3", "2X4"),
                   ("UNDER ROW 4", "2X4"), ("BETWEEN", "2X4")):
    lay("DUCT", name, size, area=C)
lay("ROW 1", "TS:1", "1489-M1C300, 3044102, 1489-M1C050, 1489-M1C070, 1489-M1C100 x2, 3046032 x3, 3214362 x7", area=C,
    notes="120VAC distribution, as TAS's TSLV sheet: CB1, CB2 to CB5, FU1 to FU3, neutrals.")
lay("ROW 1", "TS:CT", "3044102 x3, 3046223 x3", area=C)
lay("ROW 1", "CT1-CT3", "ACTR2000-42L-S x3", align="RIGHT", area=C)
lay("ROW 2", "PWS1-PWS2", "1606-XLB480E x2", area=C)
lay("ROW 2", "RM1", "1606-XLSRED40", joined="yes", area=C)
lay("ROW 3", "TS:2", "1489-M1C100, 1489-M1C200, 3214325 x22", area=C, notes="24VDC distribution: CB6, CB7, FU1 to FU22.")
lay("ROW 3", "CR101", "700S-P1020A1", area=C)
lay("ROW 3", "ESW1", "LMX-1202M-SFP", align="RIGHT", area=C)
lay("ROW 4", None, "RACK", area=C)
AI, AO, DI, DO = "3214321 x8, 3214366 x8, 3044157 x2", "3214321 x8, 3044157 x2", "3214325 x16", "2909524 x16"
lay("COLUMN 1", "R0S5-AI", AI, area=C, notes="SPM's strips, as TAS's TSLV sheet draws them, not the tool's standard card strips.")
lay("COLUMN 1", "R0S6-AO", AO, joined="yes", area=C)
lay("COLUMN 1", "R0S8-AI", AI, area=C, notes="Taken as R0S5: TAS's sheet for it was not read.")
lay("COLUMN 1", "R0S7-DI", DI, area=C, notes="Taken as R0S1.")
lay("COLUMN 2", "R0S1-DI", DI, area=C)
lay("COLUMN 2", "R0S2-DI", DI, joined="yes", area=C)
lay("COLUMN 2", "R0S3-DO", DO, area=C)
lay("COLUMN 2", "R0S4-DO", DO, joined="yes", area=C)
for area, ducts in ((M, (("LEFT", "NONE"), ("RIGHT", "3X4"), ("TOP", "NONE"))), (D, (("LEFT", "2X4"), ("RIGHT", "NONE"), ("TOP", "NONE"))),
                    (B, (("LEFT", "NONE"), ("RIGHT", "3X4"), ("TOP", "2X4"), ("BETWEEN", "2X4")))):
    for name, size in ducts:
        lay("DUCT", name, size, area=area)
for tag, cat in (("GNDLUG1", "PB2-600-2N"), ("MCP1", "140G-G2C3-C70"), ("DISC1", "140G-N6S3-E12"), ("PDB1", "PB5123"), ("PDB2", "1353605")):
    lay("MOUNT", tag, cat, area=M)
lay("MOUNT", "VFD3", "LSLV0150H100-4COFN", area=D)
lay("MOUNT", "VFD4", "LSLV0150H100-4COFN", area=D)
lay("COLUMN 1", "MCP2-MCP14", "140MT-D9E-C36, 140MT-C3E-C25 x2, 140MT-C3E-C20, 140MT-C3E-C16 x4, 140MT-C3E-B63 x3, 140MT-C3E-C10, "
    "140MT-C3E-C20", align="PITCH 2.6", area=B, notes="In motor order, M2 to M14.")
lay("COLUMN 2", "MC1-MC14", "100-C85EJ10, 100-C37EJ10, 100-C16EJ10, 100-C12EJ10 x4, 100-C09EJ10 x4, 100-C23EJ10", align="PITCH 2.6",
    area=B, notes="In motor order; M3 and M4 are on drives and have none.")
lay("COLUMN 2", "TS:PTS1", "1489-M1C400, 3044225, 3044241", area=B, notes="120VAC feeds to the test stands.")
lay("COLUMN 2", "TS:PTS2", "1489-M2C350, 3044225, 3044241", joined="yes", area=B)
for n in range(1, 15):
    lay("COLUMN 3", f"TS:M{n}", "3044225 x3, 3044241", joined="yes" if n > 1 else None, area=B)
wb.save(path)

# the BOM: the circuits' parts, then every other part the layout places, each counted by its rule
print(subprocess.run([sys.executable, "generator/circuits.py", str(path), P, "--apply"], capture_output=True, text=True).stdout[-300:])
import layout_plan  # noqa: E402
import library  # noqa: E402
import workbook as wbk  # noqa: E402

job, revisions, modules, bom, rack_rows, plan, errors, pm = wbk.read(path, P)
print("errors after circuits:", errors[:8])
where = layout_plan.placed(plan, rack_rows)
wb = openpyxl.load_workbook(path)
ws = wb["BOM"]
head = [c.value for c in ws[1]]
col = {h: i + 1 for i, h in enumerate(head)}
have = {}
for r in range(2, ws.max_row + 1):
    have[str(ws.cell(r, col["Catalog"]).value)] = r
for cat in ("3044225", "3044241"):              # the test stand feeds use two more of each than the motors: count the strips
    ws.cell(have[cat], col["Rule"], "LAYOUT")
item = ws.max_row - 1
rack = {r["Catalog"] for r in rack_rows} if rack_rows and isinstance(rack_rows[0], dict) else set(CARDS)
counted, drawn = layout_plan.counts(plan), layout_plan.drawn_counts(plan, rack_rows)
for cat in sorted((where | set(drawn)) - set(have)):
    item += 1
    line = {"Panel": P, "Item": item, "Mfg": library.get(cat, "Mfg"), "Catalog": cat, "Description": library.get(cat, "Description")}
    if cat in rack:
        line["Rule"] = "RACK"
    elif cat in counted and counted[cat] == drawn.get(cat, counted[cat]):
        line["Rule"] = "LAYOUT"                 # counted from the plan at every build
    else:
        line["Qty"] = drawn.get(cat, 1)         # a part on a row or bolted on: as many as the plan draws
    ws.append([line.get(h) for h in head])
wb.save(path)
print("BOM lines:", ws.max_row - 1)
