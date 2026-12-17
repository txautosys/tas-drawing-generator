"""Areas and bolted parts on the backplane (layout_plan: AREA, MOUNT; LAY-023): the Stage 1 Demo panel moved
onto a larger backplane as its control area, with a power area of bolted parts beside it. The bolted parts
are made up for the test (TEST-DRIVE, TEST-DISC) and exist only in the test's copy of the library."""
import os
import shutil
import subprocess
import sys

import fitz
import openpyxl
import pytest

from conftest import DATABASE, EXAMPLES, REPO

pytestmark = pytest.mark.skipif(bool(DATABASE), reason="edits a copy of the library workbooks")
PARTS = [("TEST-DRIVE", "DRIVE", 6, 12, "ABOVE 4 BELOW 4 LEFT 1 RIGHT 1"), ("TEST-DISC", "DISCONNECT", 8, 10, None),
         ("TEST-DRIVE-NEW", "DRIVE", 6, 12, None)]                  # a drive nobody has read the manual for
RAIL = [("TEST-MCP", "PROTECTOR", 1.77, 3.8), ("TEST-MC", "CONTACTOR", 1.77, 3.2)]      # rail devices, turned in a column


@pytest.fixture
def scratch(tmp_path):
    shutil.copytree(EXAMPLES / "Stage 1 Demo", tmp_path / "examples" / "Stage 1 Demo", ignore=shutil.ignore_patterns("GEN-*.pdf"))
    (tmp_path / "Library").mkdir()
    for f in (REPO / "Library").glob("*.xlsx"):
        shutil.copy2(f, tmp_path / "Library")
    wb = openpyxl.load_workbook(tmp_path / "Library" / "Parts.xlsx")
    ws = wb["Parts"]
    head = [c.value for c in ws[1]]
    for catalog, kind, w, h, clear in PARTS:
        row = {"Catalog": catalog, "Mfg": "TEST", "Description": f"TEST {kind}", "Kind": kind, "Mounting": "PANEL",
               "Width (in)": w, "Height (in)": h, "Placement": "MOUNT", "Clearance (in)": clear}
        ws.append([row.get(h_) for h_ in head])
    for catalog, kind, w, h in RAIL:
        row = {"Catalog": catalog, "Mfg": "TEST", "Description": f"TEST {kind}", "Kind": kind, "Mounting": "DIN",
               "Width (in)": w, "Height (in)": h, "Placement": "ROW, COLUMN TURNED"}
        ws.append([row.get(h_) for h_ in head])
    wb.save(tmp_path / "Library" / "Parts.xlsx")
    return tmp_path


def plan(scratch, mounts, columns=()):
    """Rewrite the demo's Layout: its rows and columns in a CONTROL area, the mounts in a POWER area beside it."""
    path = scratch / "examples" / "Stage 1 Demo" / "Drawings" / "W000000 Demo.xlsx"
    wb = openpyxl.load_workbook(path)
    ws = wb["Layout"]
    head = [c.value for c in ws[1]] + ["Area"]
    ws.cell(1, len(head), "Area")
    for r in range(2, ws.max_row + 1):
        place = str(ws.cell(r, 2).value)
        if place == "BACKPLANE":
            ws.cell(r, 3, "A60P60")
        elif place.split()[0] in ("ROW", "COLUMN", "DUCT"):
            ws.cell(r, len(head), "CONTROL")
    new = [("AREA", "CONTROL", "LEFT 34.2", None, None), ("AREA", "POWER", "REST", None, None),
           ("DUCT", "LEFT", "NONE", None, "POWER"), ("DUCT", "RIGHT", "2X4", None, "POWER"), ("DUCT", "TOP", "2X4", None, "POWER")]
    new += [("MOUNT", tag, cat, at_, "POWER") for tag, cat, at_ in mounts]
    new += [(f"COLUMN {n}", name, parts, None, "POWER") for n, (name, parts) in enumerate(columns, start=1)]
    for place, group, parts, align, area in new:
        row = {"Panel": "PLC", "Place": place, "Group": group, "Parts": parts, "Align": align, "Area": area}
        ws.append([row.get(h) for h in head])
    wb.save(path)
    return path


def run(scratch, script, *args):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", TAS_LIBRARY=str(scratch / "Library"), TAS_FOOTPRINTS=str(REPO / "Library"))
    return subprocess.run([sys.executable, str(REPO / "generator" / script), *map(str, args)], cwd=scratch, env=env,
                          capture_output=True, text=True, encoding="utf-8")


def test_bolted_parts_are_packed_with_their_clearance(scratch):
    path = plan(scratch, [("VFD1", "TEST-DRIVE", None), ("VFD2", "TEST-DRIVE", None), ("DISC1", "TEST-DISC", None)])
    out = run(scratch, "layout.py", path, "PLC").stdout
    assert "PLC on A60P60 (56.0 x 56.0 in): fits" in out
    # the power area is 56 - 34.2 = 21.8 in wide less a 2.25 in duct: two drives with 1 in each side, then the
    # disconnect on the next line, under the drives' 4 in of clear space and its own 1 in (LAY-036)
    assert "  bolted: VFD1 TEST-DRIVE 6.0 x 12.0 in at 35.2, 6.2 (POWER)" in out
    assert "  bolted: VFD2 TEST-DRIVE 6.0 x 12.0 in at 42.2, 6.2 (POWER)" in out
    assert "  bolted: DISC1 TEST-DISC 8.0 x 10.0 in at 35.2, 23.2 (POWER)" in out
    assert "PROBLEM" not in out
    assert "row 1: rail 27.1 in, parts 22.4, free 4.7" in out          # the control area measures as the demo's CP3636 does


def test_the_subpanel_sheet_draws_both_areas(scratch):
    path = plan(scratch, [("VFD1", "TEST-DRIVE", None), ("VFD2", "TEST-DRIVE", None), ("DISC1", "TEST-DISC", None)])
    run(scratch, "build.py", path, "PLC", "--quote")
    pdf = next(path.parent.glob("GEN-*QUOTE.pdf"))
    doc = fitz.open(pdf)
    sub = next(p for p in doc if "WIREWAY" in p.get_text())           # the SUB sheet is the one with ducts on it
    words = sub.get_text()
    assert all(tag in words for tag in ("VFD1", "VFD2", "DISC1", "R0/S1", "24VDC DIST"))
    assert words.count("WIREWAY 2X4") == 4 and words.count("WIREWAY 3X4") == 2      # control: top, under the row; power: top, right


def test_too_little_clearance_and_overlap_are_problems(scratch):
    path = plan(scratch, [("VFD1", "TEST-DRIVE", "1, 4"), ("VFD2", "TEST-DRIVE", "7.5, 4"), ("DISC1", "TEST-DISC", "9, 12")])
    out = run(scratch, "layout.py", path, "PLC").stdout
    assert "DOES NOT FIT" in out
    assert "PROBLEM VFD1 TEST-DRIVE and VFD2 TEST-DRIVE: 0.50 in apart, the library asks 1" in out
    assert "PROBLEM VFD2 TEST-DRIVE and DISC1 TEST-DISC overlap" in out


def test_motor_protectors_and_contactors_stand_turned_in_columns(scratch):
    """As SPM PCC draws 14 branches: a column of protectors and a column of contactors, each turned onto its rail."""
    path = plan(scratch, [], [("MCP", "TEST-MCP x5"), ("MC", "TEST-MC x3, TEST-MCP x2")])
    out = run(scratch, "layout.py", path, "PLC").stdout
    # two end clamps, a marker and five devices 1.77 in wide down the rail
    assert out.count("strips 10.7, free 42.4") == 2 and "PROBLEM" not in out
    run(scratch, "build.py", path, "PLC", "--quote")
    doc = fitz.open(next(path.parent.glob("GEN-*QUOTE.pdf")))
    sub = next(p for p in doc if "WIREWAY" in p.get_text())
    k = 72 * 0.125                                                       # the sheet draws this backplane at 1/8 in to the inch
    turned = [d["rect"] for d in sub.get_drawings() if abs(d["rect"].width - 3.8 * k) < 0.3 and abs(d["rect"].height - 1.77 * k) < 0.3]
    assert len({(round(r.x0), round(r.y0)) for r in turned}) == 7        # seven protectors, their 3.8 in across the rail


def test_a_drive_without_its_makers_clearance_is_a_problem_not_a_guess(scratch):
    path = plan(scratch, [("VFD1", "TEST-DRIVE-NEW", None), ("DISC1", "TEST-DISC", None)])
    out = run(scratch, "layout.py", path, "PLC").stdout
    assert "DOES NOT FIT" in out
    assert "PROBLEM VFD1 TEST-DRIVE-NEW: no clearance in the library. Its maker publishes one" in out
    assert "DISC1" not in out.split("PROBLEM", 1)[1]                 # a disconnect has none published: the 1 in default holds
