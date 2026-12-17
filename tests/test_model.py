"""The panel as data (generator/model.py): what the workbook says, as devices."""
import sys

import openpyxl
import pytest

from conftest import EXAMPLES, REPO, _panels

sys.path.insert(0, str(REPO / "generator"))
WORKBOOKS = sorted(EXAMPLES.rglob("Drawings/*.xlsx"))
CASES = [(wb, panel) for wb in WORKBOOKS for panel in _panels(wb)]


@pytest.mark.parametrize("workbook,panel", CASES, ids=[f"{w.stem.split()[0]}_{p}" for w, p in CASES])
def test_the_model_holds_what_the_workbook_says(workbook, panel):
    import library
    from workbook import read
    job, revisions, modules, bom, rack_rows, plan, errors, pm = read(workbook, panel)
    assert not errors
    assert pm.racks() == sorted({m["rack"] for m in modules})
    assert [(d.slot, d.catalog) for n in pm.racks() for d in pm.rack(n)] == [r for n in sorted(rack_rows.of) for r in sorted(rack_rows.of[n])]
    for m in modules:                            # a card's terminals come from the library, by its catalog
        card = pm.devices[f"R{m['rack']}S{m['slot']}"]
        assert card.kind == library.get(card.catalog, "Kind")
        listed = library.terminal(m["catalog"], m["kind"], 0)
        assert (listed is None) or (m["kind"], 0, *listed) in card.terminals()
    wb = openpyxl.load_workbook(workbook, read_only=True, data_only=True)
    head = [c.value for c in next(wb["Points"].iter_rows(max_row=1))]
    tags = {str(r[head.index("Tag")]) for r in wb["Points"].iter_rows(min_row=2, values_only=True)
            if str(r[0]) == panel and r[head.index("Tag")]}
    wb.close()
    assert tags - {panel} <= set(pm.devices)
    assert all(d.place for d in pm.devices.values())
