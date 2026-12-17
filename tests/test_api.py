"""api.py returns what the commands print, with the facts beside it. One quote and one check, each
in a process of its own, as the server will call them."""
import json
import os
import shutil
import subprocess
import sys

from conftest import EXAMPLES, REPO

CALL = "import json, sys; sys.path.insert(0, sys.argv[1]); import api; print(json.dumps(getattr(api, sys.argv[2])(*json.loads(sys.argv[3]))))"


def call(fn, args, cwd, library):
    env = dict(os.environ, TAS_LIBRARY=str(library), TAS_FOOTPRINTS=str(REPO / "Library"), PYTHONIOENCODING="utf-8")
    done = subprocess.run([sys.executable, "-c", CALL, str(REPO / "generator"), fn, json.dumps(args)], cwd=cwd, env=env,
                          capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stderr[-2000:]
    return json.loads(done.stdout.strip().splitlines()[-1])


def test_quote(tmp_path):
    shutil.copytree(EXAMPLES / "Stage 1 Demo", tmp_path / "Stage 1 Demo", ignore=shutil.ignore_patterns("GEN-*.pdf"))
    (tmp_path / "Library").mkdir()
    for f in (REPO / "Library").glob("*.xlsx"):
        shutil.copy2(f, tmp_path / "Library")
    got = call("build", ["Stage 1 Demo/Drawings/W000000 Demo.xlsx", ["PLC"], True], tmp_path, tmp_path / "Library")
    assert got["ok"] and got["output"][-1] == "PLC: quote READY"
    panel = got["panels"][0]
    assert panel["ready"] and panel["problems"] == [] and panel["package"].endswith("GEN-TAS-W000000-PLCPNL QUOTE.pdf")
    assert [s["drawing"].rsplit("-", 1)[1] for s in panel["sheets"]] == ["CVR", "TOC", "BOM", "ENC", "SUB", "RACK"]


def test_check_package(tmp_path):
    pdf = next((EXAMPLES / "Waste Connections" / "JED").rglob("TAS Reference/*POND RIO.pdf"))
    got = call("check_package", [str(pdf)], tmp_path, REPO / "Library")
    assert not got["ok"] and got["prefix"]
    assert any(f["standard"] == "DRW-019" and "balloon 40" in f["message"] for f in got["findings"])
