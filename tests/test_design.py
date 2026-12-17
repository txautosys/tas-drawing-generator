"""The design rules (generator/design.py), against motors TAS has built: every branch of the SPM PCC
(W234546, sheets 0000 to 0002, as built) and the Rainmaker V3 drive panel (W268709, sheet 0000)."""
import sys

import pytest

from conftest import DATABASE, REPO

sys.path.insert(0, str(REPO / "generator"))
pytestmark = pytest.mark.skipif(bool(DATABASE), reason="reads the workbooks; the database copy is test_knowledge's")

# tag, HP, volts, phases, FLC printed, protector, contactor, wire: as the SPM PCC sheets draw them
SPM = [("M1", 40, 480, 3, 52, "140G-G2C3-C70", "100-C85EJ10", "6"), ("M2", 20, 480, 3, 27, "140MT-D9E-C36", "100-C37EJ10", "10"),
       ("M3", 15, 480, 3, 21, "140MT-C3E-C25", "", "10"), ("M4", 15, 480, 3, 21, "140MT-C3E-C25", "", "10"),
       ("M5", 10, 480, 3, 14, "140MT-C3E-C20", "100-C16EJ10", "10"),
       ("M6", 7.5, 480, 3, 11, "140MT-C3E-C16", "100-C12EJ10", "12"), ("M7", 7.5, 480, 3, 11, "140MT-C3E-C16", "100-C12EJ10", "12"),
       ("M8", 7.5, 480, 3, 11, "140MT-C3E-C16", "100-C12EJ10", "12"), ("M9", 7.5, 480, 3, 11, "140MT-C3E-C16", "100-C12EJ10", "12"),
       ("M10", 5, 480, 3, 7.6, "140MT-C3E-B63", "100-C09EJ10", "12"), ("M11", 5, 480, 3, 7.6, "140MT-C3E-B63", "100-C09EJ10", "12"),
       ("M12", 3, 480, 3, 4.8, "140MT-C3E-B63", "100-C09EJ10", "12"), ("M13", 3, 480, 3, 4.8, "140MT-C3E-C10", "100-C09EJ10", "12"),
       ("M14", 1, 120, 1, 16, "140MT-C3E-C20", "100-C23EJ10", "12")]
RAINMAKER = [(30, 40, "6"), (20, 27, "8")]         # HP, FLA printed, wire


def test_the_tables_give_the_full_load_amps_tas_prints():
    import design
    for tag, hp, volts, phases, printed, *_ in SPM:
        assert design.flc(hp, volts, phases)[0] == printed, tag
    for hp, printed, _ in RAINMAKER:
        assert design.flc(hp)[0] == printed


def test_no_built_conductor_is_smaller_than_the_tables_ask():
    import design
    for tag, hp, volts, phases, _, _, _, wire in SPM:
        assert design.bigger(wire, design.conductor(design.flc(hp, volts, phases)[0])[0]), tag
    for hp, _, wire in RAINMAKER:
        assert design.bigger(wire, design.conductor(design.flc(hp)[0])[0])


def test_checking_the_spm_panel_finds_the_protectors_that_do_not_suit_their_motors():
    import design
    found = [f for row in SPM for f in design.check_branch(row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7])]
    assert found == ["M10: 7.6 A FLC is above protector 140MT-C3E-B63's 6.3 A",
                     "M11: 7.6 A FLC is above protector 140MT-C3E-B63's 6.3 A",
                     "M13: protector 140MT-C3E-C10's lowest setting, 6.3 A, is 131% of its 4.8 A FLC (limit 115%: NFPA 70 "
                     "430.32(A)(1), a motor not marked with a 1.15 service factor or a 40 C rise)"]
    # M2 (30 A lowest on 27 A) and M5 (14.5 A on 14 A) are set above full-load amps but inside the limit: no finding


def test_working_says_where_each_number_is_from_and_that_it_is_unchecked():
    import design
    amps, why = design.flc(10)
    size, how = design.conductor(amps)
    assert (amps, size) == (14, "14")
    assert why == ["10 HP at 480V 3-phase is 14 A: NFPA 70 Table 430.250, 460V (not yet checked by TAS)"]
    assert how[0].startswith("conductors carry 1.25 x 14 A = 17.5 A: NFPA 70 430.22")


def test_a_load_the_tables_do_not_cover_is_refused():
    import design
    with pytest.raises(design.NotCovered):
        design.flc(300)
    with pytest.raises(design.NotCovered):
        design.flc(10, 208)
    with pytest.raises(design.NotCovered):          # the 140MT family ends at 36 A: nothing is picked for a 40 HP
        design.select("PROTECTOR", 52, "140MT")


def test_parts_are_picked_from_the_makers_ranges():
    import design
    # the 7.5 HP, 11 A motors TAS built on the 16 A protector and 12 A contactor: the tables pick the same
    assert design.select("PROTECTOR", 11, "140MT")[0] == "140MT-C3E-C16"
    assert design.select("CONTACTOR", 11, "100-C")[0] == "100-C12EJ10"
    # the 5 HP, 7.6 A motors TAS drew on the 6.3 A protector take the 10 A one
    part, why = design.select("PROTECTOR", 7.6, "140MT")
    assert part == "140MT-C3E-C10" and "covers 6.3 to 10 A: Rockwell product page" in why[0]


def test_common_parts_before_exact_fits():
    import design
    # Matt's example: four circuits that could take 2, 2.2, 2.8 and 3 A parts all take the 3 A part when each allows it
    circuits = {"A": (2, 3), "B": (2.2, 3.5), "C": (2.8, 4), "D": (3, 5)}
    assert design.common(circuits, [2, 2.5, 3, 4, 5]) == {"A": 3, "B": 3, "C": 3, "D": 3}
    # a circuit whose limit is lower keeps its own size; the rest still share one
    assert design.common({"A": (2, 2.5), "B": (2.8, 4), "C": (3, 5)}, [2, 3, 4]) == {"B": 3, "C": 3, "A": 2}
    with pytest.raises(design.NotCovered):
        design.common({"A": (6, 7)}, [2, 3, 4])
