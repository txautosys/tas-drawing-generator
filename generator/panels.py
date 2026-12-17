"""The record of every panel TAS has designed here, Library/Panels.xlsx, and the lookup for "have
we built one like this?" (LAY-009: a repeat of a proven board keeps its layout).

    python generator/panels.py [--type PLC|RIO] [--customer TEXT] [--di N --do N --ai N --ao N]

Lists recorded panels, the most similar first: same type and customer, then the nearest point
counts. Each row names the enclosure, backplane and spare that panel was built with, and its
workbook, whose Layout tab is the plan to start from.

The build writes the record (record()): one row per job and panel, replaced on every build, so it
follows the drawings without anyone keeping it. It also writes, for every catalog on the panel's BOM,
Library/Parts.xlsx "Used in" (the jobs and panels that use the part, "W258138 MPP") and "Last used"
(the latest Drawn date of those panels): a panel's Drawn is its latest Revisions date, not the day of
the build, so rebuilding an old panel changes nothing. A project whose Project tab says Demo: yes (a
made-up example) is not a use of any part.
"""
import datetime
import sys
from pathlib import Path

import openpyxl
from openpyxl.styles import Font, PatternFill

sys.path.insert(0, str(Path(__file__).parent))
import layout_plan  # noqa: E402
import library  # noqa: E402
import settings  # noqa: E402
import store  # noqa: E402
from project import rows, text  # noqa: E402

RECORD = library.LIBRARY / "Panels.xlsx"
HEAD = ["Job", "Panel", "Name", "Customer", "Facility", "Type", "DI", "DO", "AI", "AO", "Cards",
        "Enclosure", "Backplane", "Spare %", "Status", "Checks", "Workbook", "Updated", "Drawn"]


def _open():
    if RECORD.exists():
        return openpyxl.load_workbook(RECORD)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Panels"
    ws.append(HEAD)
    for c in ws[1]:
        c.font, c.fill = Font(bold=True), PatternFill("solid", fgColor="D9E1F2")
    ws.freeze_panes = "A2"
    return wb


def spare(plan):
    if not plan or not plan.backplane:
        return None
    try:
        g = layout_plan.Geometry(plan)
    except (ValueError, KeyError, TypeError):
        return None
    total = sum(r["rail"] for r in g.rows) + sum(c["rail"] for c in g.cols)
    free = sum(max(r["free"], 0) for r in g.rows) + sum(max(c["free"], 0) for c in g.cols)
    return round(100 * free / total) if total else None


def _where(xlsx):
    """Inside the repo: the path from its root, so the record reads the same on every machine."""
    path, root = Path(xlsx).resolve(), library.LIBRARY.parent.resolve()
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return str(path)


def drawn(revisions):
    """ISO date of the panel's latest Revisions row (the date on its drawings), "" when it has none."""
    found = []
    for r in revisions:
        v = str(r.get("Date", "")).strip()
        for fmt, n in (("%m/%d/%Y", 10), ("%Y-%m-%d", 10)):
            try:
                found.append(datetime.datetime.strptime(v[:n], fmt).date())
                break
            except ValueError:
                continue
    return max(found).isoformat() if found else ""


def panel_type(head):
    """RIO when the rack's first part (slot 0) is an adapter, else PLC: the Type of a panel in Panels.xlsx and the one
    the SUB sheet reads to decide on rail lengths (DRW-006)."""
    return "RIO" if library.get(head, "Kind") == "ADAPTER" else "PLC"


def record(xlsx, job, modules, rack_rows, plan, status, checks, bom=(), revisions=()):
    """Replace this job and panel's row with what was just built, and the use of the BOM's parts."""
    head = next((c for _, c in sorted(getattr(rack_rows, "first", rack_rows))), "")
    points = {k: sum(m["points"] for m in modules if m["kind"] == k) for k in ("DI", "DO", "AI", "AO")}
    row = {"Job": job["Job Number"], "Panel": job["Panel Id"], "Name": job["Panel"],
           "Customer": job.get("Customer", ""), "Facility": job.get("Facility", ""),
           "Type": panel_type(head), **points,
           "Cards": len(modules), "Enclosure": plan.enclosure if plan else "",
           "Backplane": plan.backplane if plan else "", "Spare %": spare(plan), "Status": status,
           "Checks": checks, "Workbook": _where(xlsx),
           "Updated": datetime.date.today().isoformat(), "Drawn": drawn(revisions)}
    demo = text(job.get("Demo")).lower() in ("yes", "y", "true", "x")
    token, used = f"{row['Job']} {row['Panel']}", [] if demo else [r["Catalog"] for r in bom]
    if settings.DATABASE:                          # the server: the record and the parts' use are in the database
        store.record_use(token, used, store.save_panel(row, HEAD))
        return
    wb = _open()
    ws = wb["Panels"]
    for i, h in enumerate(HEAD, start=1):          # a record made before a column was added gains it
        if ws.cell(1, i).value != h:
            ws.cell(1, i, h).font = Font(bold=True)
            ws.cell(1, i).fill = PatternFill("solid", fgColor="D9E1F2")
    for r in reversed(rows(ws)):
        if text(r["Job"]) == row["Job"] and text(r["Panel"]) == row["Panel"]:
            ws.delete_rows(r["_row"])
    ws.append([row[h] for h in HEAD])
    try:
        wb.save(RECORD)
    except PermissionError:
        print(f"{RECORD.name} is open in Excel: the panel record was not updated.")
    dates = {f"{text(r['Job'])} {text(r['Panel'])}": text(r["Drawn"]) for r in rows(ws)}
    record_use(token, used, dates)


def record_use(token, catalogs, dates):
    """Parts.xlsx Used in / Last used: take this panel (token, "W258138 MPP") off every part, put it on the
    catalogs, and set each part's Last used to the latest Drawn date (dates: token -> ISO date) of the
    panels left in its Used in. Written only when something changed."""
    wb = openpyxl.load_workbook(library.PARTS)
    ws = wb["Parts"]
    names = [text(c.value) for c in ws[1]]
    for h, width in (("Last used", 11), ("Used in", 30)):
        if h not in names:
            c = ws.cell(1, len(names) + 1, h)
            c.font, c.fill = Font(bold=True), PatternFill("solid", fgColor="D9E1F2")
            ws.column_dimensions[c.column_letter].width = width
            names.append(h)
    cat, last, used = (names.index(h) + 1 for h in ("Catalog", "Last used", "Used in"))
    wanted, changed = set(catalogs), False
    for r in range(2, ws.max_row + 1):
        c = text(ws.cell(r, cat).value)
        if not c:
            continue
        tokens = {t for t in text(ws.cell(r, used).value).split("; ") if t} - {token}
        if c in wanted:
            tokens.add(token)
        new_used = "; ".join(sorted(tokens)) or None
        new_last = max((dates.get(t, "") for t in tokens), default="") or None
        if (new_used, new_last) != (ws.cell(r, used).value, ws.cell(r, last).value):
            ws.cell(r, used).value, ws.cell(r, last).value = new_used, new_last
            changed = True
    if changed:
        try:
            wb.save(library.PARTS)
        except PermissionError:
            print(f"{library.PARTS.name} is open in Excel: Used in and Last used were not updated.")


def main(args):
    want = {k: None for k in ("type", "customer", "di", "do", "ai", "ao")}
    for i, a in enumerate(args):
        if a.startswith("--") and a[2:] in want and i + 1 < len(args):
            want[a[2:]] = args[i + 1]
    found = store.tab("Panels")
    if not found:
        print("no panels recorded yet")
        return 0

    def distance(r):
        d = 0 if not want["type"] or text(r["Type"]) == want["type"].upper() else 1000
        d += 0 if not want["customer"] or want["customer"].lower() in text(r["Customer"]).lower() else 500
        for k in ("di", "do", "ai", "ao"):
            if want[k] is not None:
                d += abs(int(r[k.upper()] or 0) - int(want[k]))
        return d

    print(f"{'Job':9} {'Panel':10} {'Type':4} {'DI':>3} {'DO':>3} {'AI':>3} {'AO':>3}  {'Enclosure':16} "
          f"{'Backplane':10} Spare  Customer / Workbook")
    for r in sorted(found, key=distance)[:15]:
        print(f"{text(r['Job']):9} {text(r['Panel']):10} {text(r['Type']):4} {text(r['DI']):>3} "
              f"{text(r['DO']):>3} {text(r['AI']):>3} {text(r['AO']):>3}  {text(r['Enclosure']):16} "
              f"{text(r['Backplane']):10} {text(r['Spare %']):>4}%  {text(r['Customer'])} / {text(r['Workbook'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
