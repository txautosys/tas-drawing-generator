"""Circuits (generator/circuits.py): a row of the Circuits tab becomes the parts of that circuit, by its
template, on a workbook made for the test."""
import sys

import openpyxl
import pytest

from conftest import DATABASE, REPO

sys.path.insert(0, str(REPO / "generator"))
pytestmark = pytest.mark.skipif(bool(DATABASE), reason="reads the workbooks; the database copy is test_knowledge's")


@pytest.fixture
def workbook(tmp_path):
    import project
    path = tmp_path / "W000001 Motors.xlsx"
    project.new(path)
    wb = openpyxl.load_workbook(path)
    wb["Panels"].append(["MCC", "MOTOR PANEL", "TAS-W000001-MCC", None, None])
    rows = [("M5", "MOTOR-ATL", "TRANSFER PUMP", "10 HP", None, "PROTECTOR=140MT-C3E-C20, CONTACTOR=100-C16EJ10"),
            ("M3", "MOTOR-VFD", "AUX LUBE SUPPLY PUMP", "15 HP", 480, "PROTECTOR=140MT-C3E-C25, DRIVE=LSLV0150H100-4COFN"),
            ("M6", "MOTOR-ATL", "FAN", "7.5 HP", None, None),                 # nothing chosen: the tables must pick
            ("M7", "MOTOR-STAR-DELTA", "PUMP", "50 HP", None, None),
            ("PUMP", "MOTOR-ATL", "PUMP", "5 HP", None, None),
            ("M8", "MOTOR-ATL", "CHILLER", "40 HP", None, None)]      # 52 A: past the 140MT family, so nothing is picked
    for tag, template, what, load, volts, parts in rows:
        wb["Circuits"].append(["MCC", tag, template, what, load, volts, parts, None])
    wb.save(path)
    return path


def test_a_circuit_becomes_its_parts_with_the_working(workbook):
    import circuits
    found, problems = circuits.read(openpyxl.load_workbook(workbook), "MCC")
    assert [c["tag"] for c in found] == ["M5", "M3", "M6"]
    # M6 has nothing chosen: the maker's ranges pick its protector and contactor for 11 A
    assert found[2]["parts"][:2] == [("PROTECTOR", "MCP6", "140MT-C3E-C16", 1), ("CONTACTOR", "MC6", "100-C12EJ10", 1)]
    assert found[0]["parts"] == [("PROTECTOR", "MCP5", "140MT-C3E-C20", 1), ("CONTACTOR", "MC5", "100-C16EJ10", 1),
                                 ("FIELD TERMINAL", "TS:M5", "3044225", 3), ("FIELD GROUND", "TS:M5", "3044241", 1)]
    assert found[0]["working"][0] == "14 AWG conductors"
    assert "protector 140MT-C3E-C20: chosen on the Circuits tab" in found[0]["working"]
    assert [t for _, t, _, _ in found[1]["parts"]] == ["MCP3", "VFD3", "TS:M3", "TS:M3"]
    assert circuits.counts(found) == {"140MT-C3E-C20": 1, "100-C16EJ10": 1, "3044225": 9, "3044241": 3,
                                      "140MT-C3E-C25": 1, "LSLV0150H100-4COFN": 1, "140MT-C3E-C16": 1, "100-C12EJ10": 1}


def test_what_cannot_be_worked_out_is_a_problem_by_cell_not_a_guess(workbook):
    import circuits
    _, problems = circuits.read(openpyxl.load_workbook(workbook), "MCC")
    assert len(problems) == 3
    assert problems[0].startswith("Circuits!C5: no template 'MOTOR-STAR-DELTA' in the library (known: MOTOR-ATL, MOTOR-VFD)")
    assert problems[1].startswith("Circuits!B6: tag 'PUMP' must end in the load's number")
    assert problems[2].startswith("Circuits!B7: M8: no PROTECTOR 140MT with an entered range that includes 52 A")


def test_the_panel_model_and_the_bom_rule_take_the_circuits(workbook):
    import circuits
    from workbook import read
    wb = openpyxl.load_workbook(workbook)
    for row in (4, 5, 6, 7):                           # leave the two circuits that have their parts chosen
        for col in range(1, 9):
            wb["Circuits"].cell(row, col).value = None
    wb.save(workbook)
    assert circuits.main(workbook, "MCC", apply=True) == 0
    bom = [[c.value for c in r] for r in openpyxl.load_workbook(workbook)["BOM"].iter_rows(min_row=2)]
    assert [(r[3], r[5]) for r in bom] == [("CIRCUITS", "140MT-C3E-C20"), ("CIRCUITS", "100-C16EJ10"), ("CIRCUITS", "3044225"),
                                           ("CIRCUITS", "3044241"), ("CIRCUITS", "140MT-C3E-C25"), ("CIRCUITS", "LSLV0150H100-4COFN")]
    job, revisions, modules, bom, rack_rows, plan, errors, pm = read(workbook, "MCC")
    assert {r["Catalog"]: r["Qty"] for r in bom}["3044225"] == 6
    assert pm.devices["MC5"].catalog == "100-C16EJ10" and pm.devices["VFD3"].kind == "DRIVE"
    assert pm.devices["M5"].place == "FIELD"
