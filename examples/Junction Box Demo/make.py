"""Make the junction box demo workbook (run from the repo root): a made-up field junction box, two rows of
terminals in a stock enclosure. No rack, no request: the Layout tab is the whole design and the BOM is
counted from it (layout.py --bom)."""
import subprocess
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, "generator")
import project  # noqa: E402

path = Path("examples/Junction Box Demo/Drawings/W000001 Junction Box Demo.xlsx")
path.parent.mkdir(parents=True, exist_ok=True)
if path.exists():
    path.unlink()
project.new(path)
wb = openpyxl.load_workbook(path)
P = "JB1"


def put(tab, **row):
    ws = wb[tab]
    head = [c.value for c in ws[1]]
    assert not set(row) - set(head), (tab, set(row) - set(head))
    ws.append([row.get(h) for h in head])


ws = wb["Project"]
values = {"Customer": "TAS", "Facility": "DEMO PUMP STATION", "Job Number": "W000001", "Status": "PRELIMINARY"}
for r in range(2, ws.max_row + 1):
    if ws.cell(r, 1).value in values:
        ws.cell(r, 2, values[ws.cell(r, 1).value])
ws.append(["Demo", "yes"])                      # a made-up example: it counts as no use of its parts
put("Panels", Panel=P, Name="FIELD JUNCTION BOX", **{"Drawing Prefix": "TAS-W000001-JB1"},
    Notes="Made-up box to show a panel with no controller: 48 signal terminals and 12 for 120VAC, with grounds.")
put("Layout", Panel=P, Place="BACKPLANE", Group="CP2424", Notes="The smallest stock box (LAY-001): two rows, 45% of the rail free.")
put("Layout", Panel=P, Place="ENCLOSURE", Group="CSD242410")
for name in ("SIDE", "TOP", "UNDER ROW 1", "UNDER ROW 2"):
    put("Layout", Panel=P, Place="DUCT", Group=name, Parts="2X4")
put("Layout", Panel=P, Place="ROW 1", Group="TS:1", Parts="3044102 x48, 3046223 x2", Notes="Signals, 24VDC.")
put("Layout", Panel=P, Place="ROW 2", Group="TS:2", Parts="3044131 x12, 3044157 x2", Notes="120VAC.")
wb.save(path)
for cmd in (["generator/layout.py", str(path), P, "--bom"], ["generator/layout.py", str(path), P],
            ["generator/build.py", str(path), P, "--quote"]):
    out = subprocess.run([sys.executable] + cmd, capture_output=True, text=True)
    print(out.stdout[-3000:], out.stderr[-3000:])
