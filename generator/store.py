"""Where the part library and the panel record are kept: the workbooks in Library/ (a PC, the chat
tool) or a database (the server, settings.DATABASE). Either way a tab comes back as the same rows,
dicts keyed by the tab's headers with blank cells "" and "_row", so nothing that reads the library
knows which it was.

In the database a row is stored whole, as the workbook had it (text and numbers by header), so a
part can still carry any attribute by gaining a column; schema.sql names the tables.
"""
import json
from pathlib import Path

import openpyxl

import settings
from project import rows, text

# tab -> (workbook in Library/, sheet)
FILES = {"Parts": ("Parts.xlsx", "Parts"), "Picks": ("Parts.xlsx", "Picks"), "Stock": ("Parts.xlsx", "Stock"),
         "Terminals": ("Terminals.xlsx", "Terminals"), "Panels": ("Panels.xlsx", "Panels"),
         "Sizing": ("Sizing.xlsx", "Sizing"), "Ranges": ("Sizing.xlsx", "Ranges"),
         "Templates": ("Templates.xlsx", "Templates"), "Template Parts": ("Templates.xlsx", "Template Parts")}
TABLES = {"Parts": "parts", "Picks": "picks", "Stock": "stock", "Terminals": "terminals", "Panels": "panels",
          "Sizing": "sizing", "Ranges": "ranges", "Templates": "templates", "Template Parts": "template_parts"}
SCHEMA = Path(__file__).parent / "schema.sql"


def tab(name):
    """The rows of a library tab ([] when it does not exist yet)."""
    if settings.DATABASE:
        with connect() as db:
            return read(db, name)
    return sheet(settings.LIBRARY, name)[1]


def sheet(folder, name):
    """(headers, rows) of a library tab in the workbooks of a folder; ([], []) when the workbook is not there."""
    file, title = FILES[name]
    path = Path(folder) / file
    if not path.exists():
        return [], []
    wb = openpyxl.load_workbook(path, data_only=True)
    if title not in wb.sheetnames:
        return [], []
    ws = wb[title]
    return [text(c.value) for c in ws[1] if text(c.value)], rows(ws)


# ---- the database ---------------------------------------------------------------------------------
def connect(url=None):
    import psycopg
    return psycopg.connect(url or settings.DATABASE)


def create(db):
    """Make the tables (safe to run on a database that has them)."""
    db.execute(SCHEMA.read_text(encoding="utf-8"))


def columns(db, name):
    return [r[0] for r in db.execute("select name from library_columns where tab = %s order by position", (name,))]


def set_columns(db, name, names):
    db.execute("delete from library_columns where tab = %s", (name,))
    for i, h in enumerate(names):
        db.execute("insert into library_columns (tab, position, name) values (%s, %s, %s)", (name, i, h))


def read(db, name):
    """A tab's rows from the database, shaped as project.rows() shapes a sheet's."""
    names = columns(db, name)
    out = []
    for position, data in db.execute(f"select position, data from {TABLES[name]} order by position"):
        d = {h: data.get(h, "") for h in names}
        d["_row"] = position
        out.append(d)
    return out


def _insert(db, name, position, data):
    if name == "Parts":
        db.execute("insert into parts (catalog, position, data) values (%s, %s, %s)",
                   (text(data.get("Catalog")), position, json.dumps(data)))
    elif name == "Panels":
        db.execute("insert into panels (job, panel, position, data) values (%s, %s, %s, %s)",
                   (text(data.get("Job")), text(data.get("Panel")), position, json.dumps(data)))
    else:
        db.execute(f"insert into {TABLES[name]} (position, data) values (%s, %s)", (position, json.dumps(data)))


def write(db, name, names, found):
    """Replace a tab with these rows (dicts by header; "_row" is kept as the row's place)."""
    db.execute(f"delete from {TABLES[name]}")
    set_columns(db, name, names)
    for n, r in enumerate(found, start=2):
        _insert(db, name, r.get("_row", n), {h: r[h] for h in names if r.get(h) not in ("", None)})


def save_panel(row, names):
    """The panel record: replace this job and panel's row, at the end, as the workbook's is. Returns every
    recorded panel's Drawn date by "JOB PANEL"."""
    with connect() as db:
        if columns(db, "Panels") != list(names):
            set_columns(db, "Panels", names)
        db.execute("delete from panels where job = %s and panel = %s", (row["Job"], row["Panel"]))
        last = db.execute("select coalesce(max(position), 1) from panels").fetchone()[0]
        _insert(db, "Panels", last + 1, {h: row[h] for h in names if row.get(h) not in ("", None)})
        return {f"{text(r['Job'])} {text(r['Panel'])}": text(r["Drawn"]) for r in read(db, "Panels")}


def record_use(token, catalogs, dates):
    """Used in / Last used of every part, as panels.record_use keeps them in the workbook."""
    wanted = set(catalogs)
    with connect() as db:
        names = columns(db, "Parts")
        for h in ("Last used", "Used in"):
            if h not in names:
                names.append(h)
                set_columns(db, "Parts", names)
        for catalog, data in db.execute("select catalog, data from parts order by position").fetchall():
            tokens = {t for t in text(data.get("Used in")).split("; ") if t} - {token}
            if catalog in wanted:
                tokens.add(token)
            new = {k: v for k, v in data.items() if k not in ("Used in", "Last used")}
            if tokens:
                new["Used in"] = "; ".join(sorted(tokens))
            last = max((dates.get(t, "") for t in tokens), default="")
            if last:
                new["Last used"] = last
            if new != data:
                db.execute("update parts set data = %s, updated_at = now() where catalog = %s", (json.dumps(new), catalog))
