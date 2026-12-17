"""The knowledge set: the part library (parts, picks, stock pairs, terminals), the panel record, prices
and the footprint drawings. Three moves, each repeatable:

    python -m server.knowledge load [Library folder]    the workbooks into the database (one way: the workbooks
                                                        stay the master copy until the cut-over, see the plan)
    python -m server.knowledge export <file.zip>        everything, as one file
    python -m server.knowledge import <file.zip>        that file into a database (an empty one, or to replace)

The database is settings.DATABASE (TAS_DATABASE_URL); footprints are read from and written to
settings.FOOTPRINTS. A load or an import replaces the library's tabs whole; prices are kept by a load
(the workbooks have none) and replaced by an import.
"""
import json
import sys
import zipfile
from pathlib import Path

from . import generator  # noqa: F401  (puts the modules of the generator on the path)
import settings
import store
from project import text

TABS = ("Parts", "Picks", "Stock", "Terminals", "Panels", "Sizing", "Ranges", "Templates", "Template Parts")
PRICE = ("catalog", "vendor", "price", "currency", "quoted_on", "source", "note")
DRAWINGS = (".dxf",)         # what the build reads; the .dwg beside each is its source and stays where it was fetched


def load(db, folder=None):
    """The workbooks of a Library folder into the database. Returns {tab: rows loaded}."""
    store.create(db)
    kept = prices(db)
    counts = {}
    for name in TABS:
        names, found = store.sheet(folder or settings.LIBRARY, name)
        if name == "Parts":
            seen = set()
            for r in found:
                c = text(r["Catalog"])
                if c in seen:
                    raise ValueError(f"Parts.xlsx row {r['_row']}: catalog '{c}' is listed twice")
                seen.add(c)
        if name not in ("Parts", "Picks", "Stock", "Terminals") and not names:
            continue                     # no record yet: the first build makes it; no sizing tables in an older library
        store.write(db, name, names, found)
        counts[name] = len(found)
    set_prices(db, [p for p in kept if p["catalog"] in {text(r["Catalog"]) for r in store.read(db, "Parts")}])
    return counts


def prices(db):
    return [dict(zip(PRICE, (r[0], r[1], str(r[2]), r[3], r[4].isoformat() if r[4] else None, r[5], r[6])))
            for r in db.execute(f"select {', '.join(PRICE)} from prices order by catalog, quoted_on, id")]


def set_prices(db, found):
    db.execute("delete from prices")
    for p in found:
        db.execute(f"insert into prices ({', '.join(PRICE)}) values (%s, %s, %s, %s, %s, %s, %s)",
                   [p.get(k) for k in PRICE])


def snapshot(db):
    """Everything the database holds of the knowledge set, as plain data."""
    return {"version": 1,
            "tabs": {name: {"columns": store.columns(db, name), "rows": store.read(db, name)} for name in TABS},
            "prices": prices(db)}


def export(db, path, footprints=None):
    """One file: library.json and the footprint drawings."""
    folder = Path(footprints or settings.FOOTPRINTS)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("library.json", json.dumps(snapshot(db), indent=1))
        files = sorted(f for f in folder.rglob("*") if f.suffix.lower() in DRAWINGS)
        for f in files:
            z.write(f, "footprints/" + f.relative_to(folder).as_posix())
    return len(files)


def import_(db, path, footprints=None):
    """That file into the database, and its drawings into the footprint folder."""
    folder = Path(footprints or settings.FOOTPRINTS)
    store.create(db)
    with zipfile.ZipFile(path) as z:
        got = json.loads(z.read("library.json"))
        if got.get("version") != 1:
            raise ValueError(f"{path}: version {got.get('version')} of the knowledge file is not known here")
        db.execute("delete from prices")
        for name in TABS:
            tab = got["tabs"].get(name, {"columns": [], "rows": []})     # a file made before a tab existed has none of it
            store.write(db, name, tab["columns"], tab["rows"])
        set_prices(db, got["prices"])
        drawings = [n for n in z.namelist() if n.startswith("footprints/") and not n.endswith("/")]
        for n in drawings:
            target = (folder / n[len("footprints/"):]).resolve()
            if folder.resolve() not in target.parents:
                raise ValueError(f"{path}: '{n}' would be written outside the footprint folder")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(z.read(n))
    return {name: len(got["tabs"].get(name, {"rows": []})["rows"]) for name in TABS}, len(drawings)


def main(args):
    if not settings.DATABASE or not args or args[0] not in ("load", "export", "import") or \
            (args[0] != "load" and len(args) < 2):
        print(__doc__)
        return 2
    with store.connect() as db:
        if args[0] == "load":
            print("loaded:", load(db, args[1] if len(args) > 1 else None))
        elif args[0] == "export":
            print(f"{args[1]}: library and {export(db, args[1])} drawings")
        else:
            counts, drawings = import_(db, args[1])
            print(f"imported: {counts}, {drawings} drawings")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
