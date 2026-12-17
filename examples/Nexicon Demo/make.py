"""Make the Nexicon demo workbook (run from the repo root): a made-up pump station panel on two Xylem Nexicon
controllers, taken from a request to a quote package. Stage 1 only: racks, spare points, BOM, layout."""
import subprocess
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, "generator")
import project  # noqa: E402

path = Path("examples/Nexicon Demo/Drawings/W000002 Nexicon Demo.xlsx")
path.parent.mkdir(parents=True, exist_ok=True)
if path.exists():
    path.unlink()
project.new(path)
wb = openpyxl.load_workbook(path)
P = "PSP"


def put(tab, **row):
    ws = wb[tab]
    head = [c.value for c in ws[1]]
    assert not set(row) - set(head), (tab, set(row) - set(head))
    ws.append([row.get(h) for h in head])


ws = wb["Project"]
values = {"Customer": "TAS", "Facility": "DEMO PUMP STATION", "Job Number": "W000002", "Status": "PRELIMINARY"}
for r in range(2, ws.max_row + 1):
    if ws.cell(r, 1).value in values:
        ws.cell(r, 2, values[ws.cell(r, 1).value])
ws.append(["Demo", "yes"])                      # a made-up example: it counts as no use of its parts
put("Panels", Panel=P, Name="PUMP STATION CONTROL PANEL", **{"Drawing Prefix": "TAS-W000002-PSP"},
    Notes="Made-up request to show a panel on a make other than Rockwell and with two controllers; only parts in the library.")
REQUEST = {
    "Name": "PUMP STATION CONTROL PANEL",
    "Panel type": "PLC",
    "Platform": "Xylem Nexicon",
    "Controller": "XAM 912",
    "Racks": "XBS 251, XAM 912, FPM 611 x3; XBS 251, XAM 912, XDC 411, XAC 411",
    "DI": "24", "DO": "16", "AI": "8", "AO": "6",
    "Network": "network switch",
    "Power input": "120VAC",
    "Door devices": "HOA switch x3, push-to-test light x3",
    "Accessories": "enclosure light, door switch",
    "Enclosure": "wall mount, Type 4/12 steel",
    "Area": "general purpose",
    "Notes": "Rack 0 runs three booster pumps on drives (a machine module each); rack 1 is the station's own I/O. "
             "One slot of rack 1 is left empty.",
}
for field, value in REQUEST.items():
    put("Request", Panel=P, Field=field, Value=value)
wb.save(path)
print(subprocess.run([sys.executable, "generator/request.py", str(path), P, "--apply"], capture_output=True, text=True).stdout)

# the layout: the agent's part, by standards/layout.md, started from the Stage 1 Demo (LAY-009)
wb = openpyxl.load_workbook(path)


def lay(place, group=None, parts=None, joined=None, align=None, notes=None):
    put("Layout", Panel=P, Place=place, Group=group, Parts=parts, Joined=joined, Align=align, Notes=notes)


lay("BACKPLANE", "CP4836", notes="Two rows (power and network, then the two controllers side by side) over four terminal columns.")
lay("ENCLOSURE", "CSD483612")
for name, size in (("SIDE", "3X4"), ("TOP", "2X4"), ("UNDER ROW 1", "2X4"), ("UNDER ROW 2", "2X4"), ("BETWEEN", "3X4")):
    lay("DUCT", name, size)
lay("ROW 1", "INCOMING 120VAC", "2907566, 3044131 x2, 3044157")
lay("ROW 1", "PWS1", "CP20.241", joined="yes")
lay("ROW 1", "ESW", "SISGM1040-284-LRT", align="RIGHT")
lay("ROW 2", None, "RACK", notes="Rack 0: the booster pumps' controller.")
lay("ROW 2", None, "RACK 1", align="RIGHT", notes="Rack 1: the station's controller; slot 5 of its backplane is empty.")
lay("COLUMN 1", "24VDC DIST", "2907573, 3044131, 3214366 x16")
strips = {1: ["R0S1-DI", "R0S3-DI", "R0S4-DI", "R0S5-DI"],
          2: ["R1S1-DI", "R1S3-DI", "R0S1-DO", "R0S3-DO", "R0S4-DO", "R0S5-DO"],
          3: ["R1S1-DO", "R1S3-DO", "R0S1-AI", "R0S3-AI", "R0S4-AI", "R0S5-AI"],
          4: ["R1S1-AI", "R1S4-AI", "R0S3-AO", "R0S4-AO", "R0S5-AO", "R1S4-AO"]}
for col, names_ in strips.items():
    for i, name in enumerate(names_):
        lay(f"COLUMN {col}", name, joined="yes" if i and name[-2:] == names_[i - 1][-2:] else None)
for i in range(3):
    lay("DOOR", f"PUMP {i + 1} RUN", "800T-PTH16G", align=f"{12 + 6 * i}, 14")
    lay("DOOR", f"PUMP {i + 1}", "800T-J2A", align=f"{12 + 6 * i}, 19")
lay("INSIDE", None, "7l.46.0.024.2200", align="TOP")
lay("INSIDE", None, "ALFSWD", align="TOP RIGHT")
wb.save(path)
for cmd in (["generator/layout.py", str(path), P, "--bom"], ["generator/layout.py", str(path), P],
            ["generator/build.py", str(path), P, "--quote"]):
    out = subprocess.run([sys.executable] + cmd, capture_output=True, text=True)
    print(out.stdout[-3000:], out.stderr[-3000:])
