"""The web pages, against scratch databases filled from the workbooks: the parts table and its filters, one
part (drawing, prices, edits), the panel record and the knowledge file. Needs TAS_TEST_DATABASE_URL (see
conftest.py); skipped without it."""
import os
import re
import sys
from html import escape
from urllib.parse import quote

import pytest

from conftest import DATABASE, REPO, _admin, _url

if not DATABASE:
    pytest.skip("no TAS_TEST_DATABASE_URL", allow_module_level=True)
sys.path.insert(0, str(REPO / "generator"))
sys.path.insert(0, str(REPO))

import store  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from server import knowledge  # noqa: E402
from server.app import create_app  # noqa: E402

PART = "5069-AENTR"       # a part with a footprint, a size, a placement, a Requires and a use


def link(catalog):
    return "/parts/" + quote(catalog, safe="/")


@pytest.fixture(scope="module")
def databases():
    """Three scratch databases: the library as the workbooks have it twice (one a database master is edited in)
    and an empty one a knowledge file is loaded into."""
    tag = f"web_t{os.getpid()}"
    names = {k: f"{tag}_{k}" for k in ("read", "edit", "empty")}
    _admin([f"create database {n}" for n in names.values()])
    for k in ("read", "edit"):
        with store.connect(_url(names[k])) as db:
            knowledge.load(db, REPO / "Library")
    try:
        yield {k: _url(n) for k, n in names.items()}
    finally:
        _admin([f"drop database if exists {n} with (force)" for n in names.values()])


@pytest.fixture(scope="module")
def workbooks(databases):
    with TestClient(create_app(databases["read"], "workbooks", REPO / "Library")) as client:
        yield client


@pytest.fixture(scope="module")
def editable(databases):
    with TestClient(create_app(databases["edit"], "database", REPO / "Library")) as client:
        yield client


def rows(url, tab="Parts"):
    with store.connect(url) as db:
        return store.read(db, tab)


def stored(url, catalog):
    with store.connect(url) as db:
        return db.execute("select data from parts where catalog = %s", (catalog,)).fetchone()[0]


def blank(value):
    return not str(value).strip()


def test_health_counts_the_parts(workbooks, databases):
    got = workbooks.get("/health")
    assert got.json() == {"ok": True, "parts": len(rows(databases["read"]))}
    assert workbooks.get("/", follow_redirects=False).headers["location"] == "/parts"


def test_the_user_is_shown(workbooks):
    assert "<span class=\"user\">dev</span>" in workbooks.get("/parts").text
    got = workbooks.get("/parts", headers={"Cf-Access-Authenticated-User-Email": "a.b@example.com"})
    assert "a.b@example.com" in got.text


def listed(client, **params):
    html = client.get("/parts", params=params).text
    shown = re.search(r"Showing (\d+) of (\d+) parts", html)
    return html, int(shown[1]), int(shown[2]), html.count('<td><a href="/parts/')


def test_the_parts_table_and_its_filters(workbooks, databases):
    parts = rows(databases["read"])
    html, shown, total, links = listed(workbooks)
    assert shown == links == total == len(parts)
    for key, label, missing in (("footprint", "No footprint", lambda r: blank(r["Footprint"])),
                                ("size", "No size", lambda r: blank(r["Width (in)"]) or blank(r["Height (in)"])),
                                ("placement", "No placement", lambda r: blank(r["Placement"]))):
        want = sum(1 for r in parts if missing(r))
        assert want
        assert int(re.search(label + r" <b>(\d+)</b>", html)[1]) == want
        _, shown, _, links = listed(workbooks, attention=key)
        assert shown == links == want
    kinds = sorted({r["Kind"] for r in parts} - {""})
    for kind in kinds:
        assert f'<option value="{kind}"' in html
    kind = kinds[0]
    assert listed(workbooks, kind=kind)[1] == sum(1 for r in parts if r["Kind"] == kind)
    needle = "controllogix"
    want = sum(1 for r in parts if needle in f"{r['Catalog']} {r['Mfg']} {r['Description']}".lower())
    assert want and listed(workbooks, q=needle.upper())[1] == want
    both = [r for r in parts if r["Kind"] == kind and blank(r["Footprint"])]
    assert listed(workbooks, kind=kind, attention="footprint")[1] == len(both)
    assert workbooks.get("/parts", params={"attention": "bogus"}).status_code == 400


def test_every_part_has_a_page(workbooks, databases):
    for r in rows(databases["read"]):
        got = workbooks.get(link(str(r["Catalog"])))
        assert got.status_code == 200, r["Catalog"]
        assert f"<h1>{escape(str(r['Catalog']))}</h1>" in got.text, r["Catalog"]
    assert workbooks.get("/parts/no-such-part").status_code == 404


def test_a_part_page_shows_what_the_library_knows(workbooks, databases):
    html = workbooks.get(link(PART)).text
    data = stored(databases["read"], PART)
    for column in store.columns(store.connect(databases["read"]), "Parts"):
        assert "<th><label for=" in html and column.replace("&", "&amp;") in html
    for place in data["Used in"].split("; "):
        assert f"<li>{place}</li>" in html
    assert 'href="/parts/5069-RTB5-SCREW"' in html          # Requires "adapter RTB" is a Picks need
    assert "Parts are edited in Parts.xlsx" in html and "<textarea" not in html


def test_the_footprint_drawing(workbooks, databases):
    parts = rows(databases["read"])
    with_one = [r for r in parts if not blank(r["Footprint"])]
    for r in with_one[:3]:
        got = workbooks.get(link(str(r["Catalog"])) + "/footprint.svg")
        assert got.status_code == 200 and got.headers["content-type"].startswith("image/svg+xml")
        assert "max-age" in got.headers["cache-control"]
        assert "<path " in got.text and "viewBox=" in got.text
    without = next(r for r in parts if blank(r["Footprint"]))
    assert workbooks.get(link(str(without["Catalog"])) + "/footprint.svg").status_code == 404
    assert workbooks.get("/parts/no-such-part/footprint.svg").status_code == 404


def test_prices_are_added_and_removed(workbooks, databases):
    page = link(PART)
    form = {"vendor": "ACME", "price": "12.5", "currency": "", "quoted_on": "2026-11-01", "source": "hand", "note": "n<b>"}
    got = workbooks.post(page + "/prices", data=form, follow_redirects=False)
    assert got.status_code == 303 and got.headers["location"].startswith(page)
    form.update(vendor="BETA", price="9", quoted_on="2026-11-05")
    workbooks.post(page + "/prices", data=form)
    html = workbooks.get(page).text
    assert html.index("BETA") < html.index("ACME")                   # newest first
    assert "12.50" in html and "n&lt;b&gt;" in html
    with store.connect(databases["read"]) as db:
        found = db.execute("select id, currency from prices where catalog = %s order by id", (PART,)).fetchall()
    assert [c for _, c in found] == ["USD", "USD"]
    for i, _ in found:
        assert workbooks.post(f"{page}/prices/{i}/delete", follow_redirects=False).status_code == 303
    assert "No price recorded" in workbooks.get(page).text
    assert workbooks.post(f"{page}/prices/{found[0][0]}/delete").status_code == 404


@pytest.mark.parametrize("bad", [{"vendor": " "}, {"price": "0"}, {"price": "-3"}, {"price": "abc"}, {"price": ""},
                                 {"price": "nan"}, {"quoted_on": "11/05/2026"}])
def test_a_bad_price_is_refused(workbooks, databases, bad):
    form = dict({"vendor": "ACME", "price": "5", "quoted_on": ""}, **bad)
    assert workbooks.post(link(PART) + "/prices", data=form).status_code == 422
    with store.connect(databases["read"]) as db:
        assert db.execute("select count(*) from prices").fetchone()[0] == 0


def test_a_price_on_a_catalog_with_odd_characters(workbooks, databases):
    odd = next(r["Catalog"] for r in rows(databases["read"]) if re.search(r"[ #/]", str(r["Catalog"])))
    page = link(str(odd))
    assert workbooks.post(page + "/prices", data={"vendor": "ACME", "price": "1"}).status_code == 200
    with store.connect(databases["read"]) as db:
        assert db.execute("delete from prices where catalog = %s", (odd,)).rowcount == 1


def test_edits_are_refused_while_the_workbooks_are_the_master(workbooks, databases):
    before = stored(databases["read"], PART)
    assert workbooks.post(link(PART), data={"Notes": "changed"}).status_code == 403
    assert stored(databases["read"], PART) == before
    assert workbooks.post("/admin/reload").status_code == 200


def test_an_edit_keeps_the_types_the_workbook_has(editable, databases):
    page = link(PART)
    assert "<textarea" in editable.get(page).text
    got = editable.post(page, data={"Width (in)": "2.50", "Height (in)": "6", "Points": "16", "Title": "007",
                                    "Notes": "123", "Pitch (in)": "", "Clearance (in)": "1.5",
                                    "Mfg": " ROCKWELL ", "Catalog": "ignored", "Used in": "ignored"},
                        follow_redirects=False)
    assert got.status_code == 303
    data = stored(databases["edit"], PART)
    assert data["Width (in)"] == 2.5 and isinstance(data["Height (in)"], int) and data["Points"] == 16
    assert data["Title"] == "007" and data["Notes"] == "123" and data["Mfg"] == "ROCKWELL"
    assert data["Clearance (in)"] == 1.5 and "Pitch (in)" not in data
    assert data["Catalog"] == PART and data["Used in"].startswith("W258138")
    editable.post(page, data={"Clearance (in)": "ABOVE 1.0 BELOW 2", "Placement": "row edge, column strip"})
    data = stored(databases["edit"], PART)
    assert data["Clearance (in)"] == "ABOVE 1.0 BELOW 2" and data["Placement"] == "row edge, column strip"
    with store.connect(databases["edit"]) as db:
        assert db.execute("select mfg, updated_at > now() - interval '1 minute' from parts where catalog = %s",
                          (PART,)).fetchone() == ("ROCKWELL", True)


def test_a_form_posted_as_shown_changes_nothing(editable, databases):
    before = {str(r["Catalog"]): stored(databases["edit"], str(r["Catalog"])) for r in rows(databases["edit"])}
    columns = store.columns(store.connect(databases["edit"]), "Parts")
    for catalog, data in list(before.items())[:25]:
        shown = {h: ("" if h not in data else str(data[h])) for h in columns}
        editable.post(link(catalog), data=shown, follow_redirects=False)
        assert stored(databases["edit"], catalog) == data, catalog


@pytest.mark.parametrize("field,value", [("Placement", "SIDEWAYS"), ("Placement", "ROW SPINNING"),
                                         ("Clearance (in)", "ABOVE x"), ("Clearance (in)", "lots"),
                                         ("Width (in)", "wide"), ("Points", "1_6"), ("Plug-in slots", "nan")])
def test_a_bad_value_is_refused_and_the_row_stays(editable, databases, field, value):
    before = stored(databases["edit"], PART)
    got = editable.post(link(PART), data={field: value, "Notes": "kept?"})
    assert got.status_code == 422 and value in got.text and "kept?" in got.text      # what was typed comes back
    assert stored(databases["edit"], PART) == before


def test_the_panel_record(workbooks, databases):
    html = workbooks.get("/panels").text
    names = rows(databases["read"], "Panels")
    assert html.count("<tbody>") == 1 and all(h in html for h in store.columns(store.connect(databases["read"]), "Panels"))
    assert html.count("<tr>") == len(names) + 1
    keys = [f"{r['Job']}</td><td>{r['Panel']}</td>" for r in reversed(names)]
    assert [html.index(k) for k in keys] == sorted(html.index(k) for k in keys)      # newest first


def test_the_knowledge_page_and_reload(workbooks, databases, editable):
    html = workbooks.get("/admin").text
    for tab, n in (("Parts", len(rows(databases["read"]))), ("Picks", len(rows(databases["read"], "Picks")))):
        assert re.search(rf"<th>{tab}</th><td class=\"num\">{n}</td>", html)
    got = workbooks.post("/admin/reload")
    assert got.status_code == 200 and "Reloaded from the workbooks" in got.text
    assert editable.post("/admin/reload").status_code == 403


def test_the_knowledge_file_goes_out_and_in(workbooks, databases, tmp_path):
    page = link(PART)
    workbooks.post(page + "/prices", data={"vendor": "ACME", "price": "3.25", "quoted_on": "2026-11-01"})
    sent = workbooks.get("/admin/knowledge.zip")
    assert sent.status_code == 200 and re.search(r'filename="tas-knowledge-\d{4}-\d\d-\d\d\.zip"',
                                                 sent.headers["content-disposition"])
    with TestClient(create_app(databases["empty"], "workbooks", tmp_path / "footprints")) as second:
        files = {"file": ("k.zip", sent.content, "application/zip")}
        refused = second.post("/admin/import", files=files)
        assert refused.status_code == 422 and rows(databases["empty"]) == []
        assert second.post("/admin/import", data={"confirm": "yes"}, files={"file": ("k.zip", b"junk")}).status_code == 422
        got = second.post("/admin/import", data={"confirm": "yes"}, files=files)
        assert got.status_code == 200 and "Loaded k.zip" in got.text
    with store.connect(databases["read"]) as a, store.connect(databases["empty"]) as b:
        assert knowledge.snapshot(a) == knowledge.snapshot(b)
        assert knowledge.snapshot(b)["prices"][0]["vendor"] == "ACME"
        a.execute("delete from prices")
    assert list((tmp_path / "footprints").rglob("*.dxf"))


def test_clearance_takes_all_four_sides(editable, databases):
    page = link(PART)
    assert editable.post(page, data={"Clearance (in)": "ABOVE 4 BELOW 4 LEFT 2 RIGHT 2"},
                         follow_redirects=False).status_code == 303
    assert stored(databases["edit"], PART)["Clearance (in)"] == "ABOVE 4 BELOW 4 LEFT 2 RIGHT 2"
    assert editable.post(page, data={"Clearance (in)": "SIDEWAYS 2"}).status_code == 422


def test_a_form_on_another_site_changes_nothing(editable, databases):
    page, before = link(PART), stored(databases["edit"], PART)
    assert editable.post(page, data={"Notes": "from elsewhere"}, headers={"Sec-Fetch-Site": "cross-site"}).status_code == 403
    assert editable.post(page + "/prices", data={"vendor": "X", "price": "1"},
                         headers={"Sec-Fetch-Site": "same-site"}).status_code == 403
    assert stored(databases["edit"], PART) == before
