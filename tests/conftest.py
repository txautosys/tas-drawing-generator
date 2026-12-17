"""Golden tests: every example is run through the command lines in a scratch copy and what comes
out (the package, the printed report, the rows written to the workbook) is compared with a stored
copy in tests/golden/. A difference is either a regression or an intended change; an intended
change is recorded with `pytest --update-golden` and shows in the commit as a changed golden file.

Each job runs as its own process in its own scratch folder, as a user would run it, so the jobs
run side by side and nothing here touches the examples or the library in the repo.

The library comes from the workbooks in Library/, or, when TAS_TEST_DATABASE_URL names a Postgres
this may make databases in, from a database: the workbooks are loaded into one, exported as a
knowledge file, and that file imported into a second, which every job gets a copy of. The golden
copies are the same either way: that is the test.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import openpyxl
import pytest

sys.path.insert(0, str(Path(__file__).parent))
from fingerprint import fingerprint  # noqa: E402

REPO = Path(__file__).parent.parent
GOLDEN = Path(__file__).parent / "golden"
EXAMPLES = REPO / "examples"
DATABASE = os.environ.get("TAS_TEST_DATABASE_URL")
RECORD = ["Job", "Panel", "Name", "Customer", "Facility", "Type", "DI", "DO", "AI", "AO", "Cards", "Enclosure",
          "Backplane", "Spare %", "Status", "Checks", "Workbook", "Drawn"]      # the panel record, without Updated


def pytest_addoption(parser):
    parser.addoption("--update-golden", action="store_true", help="store what the commands produce now as the golden copy")


def _panels(workbook):
    wb = openpyxl.load_workbook(workbook, read_only=True, data_only=True)
    if "Panels" not in wb.sheetnames:            # a pricing BOM (bom_export.py) beside the workbook: not a job
        wb.close()
        return []
    rows = list(wb["Panels"].iter_rows(values_only=True))
    wb.close()
    head = list(rows[0])
    return [str(r[head.index("Panel")]) for r in rows[1:] if r[head.index("Panel")] and r[head.index("Drawing Prefix")]]


def _slug(*words):
    return "_".join("".join(c if c.isalnum() else "-" for c in str(w)).strip("-") for w in words)


def jobs():
    """Every job, by id: (kind, path under examples/, arguments)."""
    out = {}
    for wb in sorted(EXAMPLES.rglob("Drawings/*.xlsx")):
        rel = wb.relative_to(EXAMPLES)
        job = wb.stem.split()[0]
        for panel in _panels(wb):
            out[_slug("build", job, panel)] = ("build", rel, [panel])
            out[_slug("layout", job, panel)] = ("layout", rel, [panel, "--sizes"])
            if wb.stem.split()[0] in ("W000000", "W000001", "W000002", "W269211", "W234546", "W268709"):       # the stage 1 examples: a quote
                out[_slug("quote", job, panel)] = ("build", rel, [panel, "--quote"])
            if wb.stem.split()[0] in ("W000000", "W000002", "W269211"):                  # those with a Request tab filled in
                out[_slug("request", job, panel)] = ("request", rel, [panel])
    for pdf in sorted(EXAMPLES.rglob("TAS Reference/*.pdf")):
        out[_slug("qc", pdf.stem)[:80]] = ("qc", pdf.relative_to(EXAMPLES), ["--json"])
    return out


JOBS = jobs()


def _rows(workbook, tab, panel):
    """A tab's rows for a panel, as text: what a build wrote back."""
    wb = openpyxl.load_workbook(workbook, read_only=True, data_only=True)
    try:
        if tab not in wb.sheetnames:
            return []
        rows = list(wb[tab].iter_rows(values_only=True))
    finally:
        wb.close()
    return [["" if c is None else str(c) for c in r] for r in rows[1:] if r and str(r[0]) == panel]


def _digest(rows):
    return hashlib.sha256(json.dumps(rows).encode()).hexdigest()[:16]


# ---- the library in a database ----------------------------------------------------------------------
def _url(name):
    return DATABASE.rsplit("/", 1)[0] + "/" + name


def _admin(sql):
    import psycopg
    with psycopg.connect(DATABASE, autocommit=True) as db:
        for statement in sql:
            db.execute(statement)


@pytest.fixture(scope="session")
def library(tmp_path_factory):
    """Where the jobs read the library: {} for the workbooks, or the database made from them by way of a
    knowledge file ({"template", "footprints", "first", "second", "made"})."""
    if not DATABASE:
        yield {}
        return
    sys.path.insert(0, str(REPO))
    from server import knowledge
    import store
    tag = f"t{os.getpid()}"
    first, second = f"golden_{tag}_a", f"golden_{tag}_b"
    made = [first, second]
    _admin([f"create database {first}", f"create database {second}"])
    scratch = tmp_path_factory.mktemp("knowledge")
    with store.connect(_url(first)) as db:
        knowledge.load(db, REPO / "Library")
        knowledge.export(db, scratch / "knowledge.zip", REPO / "Library")
    with store.connect(_url(second)) as db:
        knowledge.import_(db, scratch / "knowledge.zip", scratch / "footprints")
    try:
        yield {"template": second, "footprints": scratch / "footprints", "first": first, "second": second, "made": made}
    finally:
        _admin([f"drop database if exists {name} with (force)" for name in made])


def run_job(name, scratch, library):
    kind, rel, args = JOBS[name]
    root = scratch / name
    project = rel.parts[0]
    shutil.copytree(EXAMPLES / project, root / "examples" / project,
                    ignore=shutil.ignore_patterns("GEN-*.pdf", "~$*"))
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    if library:                              # a database of its own, copied from the imported one; no workbooks at all
        database = f"job_{library['template'][7:-2]}_{len(library['made'])}_{abs(hash(name)) % 10 ** 8}"
        library["made"].append(database)
        _admin([f"create database {database} template {library['template']}"])
        env.update(TAS_DATABASE_URL=_url(database), TAS_LIBRARY=str(root / "Library"),
                   TAS_FOOTPRINTS=str(library["footprints"]), TAS_CACHE=str(library["footprints"].parent / "cache"))
    else:
        (root / "Library").mkdir()
        for f in (REPO / "Library").glob("*.xlsx"):
            shutil.copy2(f, root / "Library")
        env.update(TAS_LIBRARY=str(root / "Library"), TAS_FOOTPRINTS=str(REPO / "Library"))
    target = (Path("examples") / rel).as_posix()
    script = {"build": "build.py", "layout": "layout.py", "request": "request.py", "qc": "qc.py"}[kind]
    done = subprocess.run([sys.executable, str(REPO / "generator" / script), target, *args], cwd=root, env=env,
                          capture_output=True, text=True, encoding="utf-8")
    result = {"exit": done.returncode,
              "output": done.stdout.replace("\\", "/").replace("\r\n", "\n").rstrip("\n").split("\n")}
    if done.returncode not in (0, 1) or "Traceback" in done.stderr:
        result["stderr"] = done.stderr[-2000:]
    if kind == "qc":
        result["output"] = json.loads(done.stdout) if done.stdout.strip().startswith("{") else result["output"]
    if kind == "build":
        folder = (root / target).parent
        result["packages"] = {p.name: fingerprint(p) for p in sorted(folder.glob("GEN-*.pdf"))}
        panel, job = args[0], name.split("_")[1]
        result["workbook"] = {tab: _digest(_rows(root / target, tab, panel)) for tab in ("Derived", "BOM")}
        if library:
            import store
            with store.connect(env["TAS_DATABASE_URL"]) as db:
                found = [r for r in store.read(db, "Panels") if str(r["Job"]) == job and str(r["Panel"]) == panel]
            result["record"] = [[str(r[h]) for h in RECORD] for r in found]
        else:                                # the panel's row in the record, without the day it was built
            result["record"] = [r[:17] + r[18:] for r in _rows(root / "Library" / "Panels.xlsx", "Panels", job)
                                if r[1] == panel]
    return result


@pytest.fixture(scope="session")
def results(request, tmp_path_factory, library):
    """Run the selected jobs once, side by side."""
    scratch = tmp_path_factory.mktemp("jobs")
    wanted = sorted({item.callspec.params["job"] for item in request.session.items
                     if hasattr(item, "callspec") and "job" in item.callspec.params})
    with ThreadPoolExecutor(max_workers=max(2, (os.cpu_count() or 4) // 2)) as pool:
        return dict(zip(wanted, pool.map(lambda n: run_job(n, scratch, library), wanted)))
