"""The library in a database: what the workbooks hold is what the database gives back, and a knowledge
file carries all of it. Needs TAS_TEST_DATABASE_URL (see conftest.py); skipped without it."""
import sys

import pytest

from conftest import DATABASE, REPO, _url

pytestmark = pytest.mark.skipif(not DATABASE, reason="no TAS_TEST_DATABASE_URL")
sys.path.insert(0, str(REPO / "generator"))
sys.path.insert(0, str(REPO))


def test_rows_come_back_as_the_workbook_has_them(library):
    import store
    from server import knowledge
    with store.connect(_url(library["first"])) as db:
        for name in knowledge.TABS:
            names, rows = store.sheet(REPO / "Library", name)
            assert store.columns(db, name) == names
            assert store.read(db, name) == rows, name


def test_a_knowledge_file_carries_everything(library):
    import store
    from server import knowledge
    with store.connect(_url(library["first"])) as a, store.connect(_url(library["second"])) as b:
        assert knowledge.snapshot(a) == knowledge.snapshot(b)
    have = sorted(p.relative_to(library["footprints"]).as_posix() for p in library["footprints"].rglob("*.dxf"))
    want = sorted(p.relative_to(REPO / "Library").as_posix() for p in (REPO / "Library").rglob("*.dxf"))
    assert have == want and have


def test_prices_survive_a_reload_and_travel(library, tmp_path):
    import store
    from server import knowledge
    from conftest import _admin
    name = library["first"] + "_prices"
    library["made"].append(name)
    _admin([f"create database {name}"])
    with store.connect(_url(name)) as db:
        knowledge.load(db, REPO / "Library")
        knowledge.set_prices(db, [{"catalog": "2966171", "vendor": "A VENDOR", "price": "12.34", "currency": "USD",
                                   "quoted_on": "2026-11-11", "source": "hand", "note": None}])
        knowledge.load(db, REPO / "Library")                      # loading the workbooks again keeps prices
        assert [p["price"] for p in knowledge.prices(db)] == ["12.34"]
        knowledge.export(db, tmp_path / "k.zip", tmp_path / "none")
        knowledge.set_prices(db, [])
        knowledge.import_(db, tmp_path / "k.zip", tmp_path / "into")
        assert knowledge.prices(db)[0]["vendor"] == "A VENDOR"
