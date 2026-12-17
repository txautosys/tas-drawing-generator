"""Racks: a panel with two controllers, of a make whose modules hang on a backplane (Xylem Nexicon), and a
panel with none (a junction box). Read from the two demo workbooks."""
import sys

import openpyxl
import pytest

from conftest import DATABASE, EXAMPLES, REPO

sys.path.insert(0, str(REPO / "generator"))
pytestmark = pytest.mark.skipif(bool(DATABASE), reason="reads the workbooks; the database copy is test_knowledge's")
NEXICON = EXAMPLES / "Nexicon Demo" / "Drawings" / "W000002 Nexicon Demo.xlsx"
BOX = EXAMPLES / "Junction Box Demo" / "Drawings" / "W000001 Junction Box Demo.xlsx"


def test_two_racks_each_on_its_backplane():
    import layout_plan
    import panel_layouts as pl
    import workbook
    job, revisions, modules, bom, rack_rows, plan, errors = workbook.load(NEXICON, "PSP")
    assert not errors
    assert sorted(rack_rows.of) == [0, 1]
    assert rack_rows.of[1] == [(0, "XBS 251"), (1, "XAM 912"), (3, "XDC 411"), (4, "XAC 411")]     # the manager takes two slots
    runs = [cats for row in plan.rows for b in row for _, cats in b["groups"] if isinstance(cats, pl.RackRun)]
    assert [(r.rack, r.chassis, r.slots) for r in runs] == [(0, "XBP 251", [0, 1, 3, 4, 5]), (1, "XBP 251", [0, 1, 3, 4])]
    assert layout_plan.counts(plan)["XBP 251"] == 2                    # the BOM's LAYOUT rule: one for each rack
    lengths = [layout_plan.block_length(b) for row in plan.rows for b in row if any(isinstance(c, pl.RackRun) for _, c in b["groups"])]
    assert lengths[0] == pytest.approx(lengths[1])                     # rack 1's empty slot is still backplane on the rail
    assert not layout_plan.bom_agrees(plan, rack_rows, bom)
    assert {(m["rack"], m["slot"], m["kind"]): m["points"] for m in modules if m["rack"] == 1} == {
        (1, 1, "DI"): 6, (1, 1, "DO"): 4, (1, 1, "AI"): 2, (1, 3, "DI"): 6, (1, 3, "DO"): 4, (1, 4, "AI"): 4, (1, 4, "AO"): 4}


def test_a_request_checks_its_racks_hold_the_points(tmp_path):
    import request
    wb = openpyxl.load_workbook(NEXICON)
    for r in wb["Request"].iter_rows(min_row=2):
        if r[1].value == "AO":
            r[2].value = "12"
    got, problems, parts = request.check(wb, "PSP")
    assert problems == ["AO: the racks hold 7, the request asks for 12"]
    assert request.racks(got)[1] == ["XBS 251", "XAM 912", "XDC 411", "XAC 411"]


def test_a_box_of_terminals_has_no_rack():
    import layout_plan
    import workbook
    job, revisions, modules, bom, rack_rows, plan, errors = workbook.load(BOX, "JB1")
    assert not errors and not rack_rows and not modules
    assert layout_plan.counts(plan)["3044102"] == 0 and layout_plan.drawn_counts(plan, rack_rows)["3044102"] == 48
    assert not layout_plan.bom_agrees(plan, rack_rows, bom)
