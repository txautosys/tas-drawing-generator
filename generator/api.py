"""The generator as functions that return data, for a program to call (the server); the command
lines stay as they are for people and agents. Each function runs the same code as its command and
returns what the command printed, line by line, with the facts a program needs beside it.

Run each call in a process of its own (the server's workers do): the library is read once per
process and the drawing code keeps per-sheet state in its modules.
"""
import contextlib
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))


def _run(fn, *args, **kwargs):
    """(what fn returned, the lines it printed)."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        value = fn(*args, **kwargs)
    return value, out.getvalue().splitlines()


def build(workbook, panels=(), quote=False):
    """Draw the packages of a project workbook's panels (all with a Drawing Prefix when none is named).
    {"ok", "output", "panels": [{"panel", "quote", "status", "package", "sheets", "ready", "problems",
    and for a full package "erc_ready", "qc_pass", "findings"}]}"""
    import build as _build
    results = []
    status, output = _run(_build.build, workbook, list(panels), quote, results)
    return {"ok": status == 0, "output": output, "panels": results}


def check_package(pdf):
    """QC any package against the standards, from the PDF alone.
    {"ok", "package", "prefix", "findings": [{"level", "standard", "sheet", "message"}]}"""
    import qc
    (prefix, found), _ = _run(qc.run, str(pdf))
    return {"ok": not any(f["level"] == "error" for f in found), "package": Path(pdf).name, "prefix": prefix,
            "findings": found}


def request(workbook, panel, apply=False):
    """Check a panel's Request tab; with apply, write its rack, spare points and first BOM. {"ok", "output"}"""
    import request as _request
    status, output = _run(_request.main, str(workbook), panel, apply)
    return {"ok": not status, "output": output}


def import_io_list(io_list, workbook):
    """Put an I/O list's points on their channels in the workbook. {"ok", "output"}"""
    import import_io_list as _import
    status, output = _run(_import.main, str(io_list), str(workbook))
    return {"ok": not status, "output": output}


def layout(workbook, panel, sizes=False):
    """Measure a panel's layout plan; with sizes, every stock enclosure it fits. {"ok", "output"}"""
    import layout as _layout
    status, output = _run(_layout.main, str(workbook), panel, *(["--sizes"] if sizes else []))
    return {"ok": not status, "output": output}


def new_project(workbook, panels):
    """Start a project workbook, or add panels to one. {"ok", "output"}"""
    import new_project as _new
    status, output = _run(_new.main, str(workbook), list(panels))
    return {"ok": not status, "output": output}
