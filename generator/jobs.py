"""The BOMs of the jobs TAS has built, by job: Library/Jobs.xlsx, read from the packages' own BOM sheets.

    python generator/jobs.py "<folder of TAS packages>"     # read every package's BOMs into Jobs.xlsx
    python generator/jobs.py --show <words of a job's name> # that job's BOM, and which lines the library lacks
    python generator/jobs.py --missing [n]                  # parts the library lacks, the most used first

Tabs:
  Jobs   one row a BOM. Job, Job No, Package, Page, Title, Lines, In library are written here; Customer,
         Panel type and Notes are filled by hand (or by an agent, from the package) and kept on a re-read.
  Lines  every line of every BOM: Job, Item, Qty, Unit, Mfg, Catalog, Description, In library.
  Parts  every catalog number seen, with the jobs it is on: worked out from Lines on each run, never edited.

A job is named in chat ("another panel like the JH Newbury ABB") and started from its lines. A BOM read twice
(the same package filed under two names) is one job in Parts; its second Jobs row says which it repeats.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).parent))
import bom_from_package  # noqa: E402
import library  # noqa: E402
import settings  # noqa: E402

BOOK = Path(settings.LIBRARY) / "Jobs.xlsx"
JOBS = ["Job", "Job No", "Package", "Page", "Title", "Lines", "In library", "Customer", "Panel type", "Notes"]
KEPT = ("Customer", "Panel type", "Notes")
LINES = ["Job", "Item", "Qty", "Unit", "Mfg", "Catalog", "Description", "In library"]
PARTS = ["Catalog", "Mfg", "Description", "Jobs", "Qty", "In library", "On jobs"]
MAKERS = {"A-B": "ALLEN BRADLEY", "AB": "ALLEN BRADLEY", "ALLEN-BRADLEY": "ALLEN BRADLEY", "PHOENIX": "PHOENIX CONTACT"}
SAME = "Same BOM as "


def catalog(raw):
    """A catalog number as the library spells it: a Phoenix number that lost its leading zero gets it back, and one
    the BOM's cell wrapped (5069-RTB18-SCRE W) is joined again when the library has the joined number."""
    cat = " ".join(str(raw or "").split())
    have = library.parts()
    if cat in have:
        return cat
    for k in (cat.upper(), "0" + cat if re.fullmatch(r"\d{6}", cat) else None, cat.upper().replace(" ", "")):
        if k and k in have:
            return k
    return cat.upper()


def maker(raw):
    m = " ".join(str(raw or "").upper().split())
    return MAKERS.get(m, m)


def read_folder(folder):
    """[(job fields, [line fields])] for every BOM in the folder's packages, in name order."""
    out = []
    for f in sorted(Path(folder).glob("*.pdf")):
        try:
            boms = bom_from_package.read_boms(f)
        except Exception as e:                   # one unreadable package does not stop the rest
            print(f"{f.name}: not read ({e})")
            continue
        no = re.search(r"W\d{6,7}(\.\d)?", f.name)
        for b in boms:
            name = " ".join(f.stem.split()) + (f" (p{b['page']})" if len(boms) > 1 else "")
            lines = [{"Job": name, "Item": r["Item"], "Qty": float(r["Qty"]) if "." in r["Qty"] else int(r["Qty"]),
                      "Unit": r["Unit"], "Mfg": maker(r["Mfg"]), "Catalog": catalog(r["Catalog"]),
                      "Description": r["Description"]} for r in b["rows"]]
            for ln in lines:
                ln["In library"] = "yes" if ln["Catalog"] in library.parts() else ""
            out.append(({"Job": name, "Job No": no.group(0) if no else "", "Package": f.name, "Page": b["page"],
                         "Title": b["title"], "Lines": len(lines),
                         "In library": sum(1 for ln in lines if ln["In library"])}, lines))
    for f in sorted((Path(folder) / "boms").glob("BOM_*.xls*")):
        out += read_export(f)
    return out


def read_export(path):
    """The panels of a TAS BOM export (the "Group-wise Items" sheet, an xlsx whatever its extension): one job a
    group of part lines. Totals, labour and groups of fewer than five part lines are left out; so are the prices."""
    import io
    rows = list(openpyxl.load_workbook(io.BytesIO(Path(path).read_bytes()), read_only=True, data_only=True)
                .worksheets[0].iter_rows(values_only=True))
    text = lambda v: " ".join(str(v if v is not None else "").replace("_x000D_", " ").split())
    at = next(i for i, r in enumerate(rows) if "Catalog_No" in [text(v) for v in r])
    no = re.search(r"W\d{6,7}(\.\d)?", text(rows[0][0]) + " " + path.name)
    title = re.sub(r"^W\d+\s*/\s*", "", text(rows[0][1])).strip(" /")
    groups, group = [], None
    for r in rows[at + 1:]:
        if re.fullmatch(r"\(\d+\)", text(r[0])):
            group = (text(r[1]), [])
            groups.append(group)
        elif group and text(r[2]) and text(r[3]):
            try:
                qty = float(r[5] or 0)
            except ValueError:
                qty = 0
            if qty:
                group[1].append({"Item": text(r[0]), "Qty": int(qty) if qty == int(qty) else qty, "Unit": text(r[4]),
                                 "Mfg": maker(r[3]), "Catalog": catalog(r[2]), "Description": text(r[1])})
    out = []
    for name, lines in groups:
        if len(lines) < 5 or name.lower().startswith(("total", "labor")):
            continue
        job = f"{no.group(0) if no else path.stem[:8]} {title}: {name}"
        for ln in lines:
            ln.update({"Job": job, "In library": "yes" if ln["Catalog"] in library.parts() else ""})
        out.append(({"Job": job, "Job No": no.group(0) if no else "", "Package": path.name, "Page": "",
                     "Title": "BOM export", "Lines": len(lines), "In library": sum(1 for ln in lines if ln["In library"])},
                    lines))
    return out


def _tab(wb, name, head, rows_):
    ws = wb[name] if name in wb.sheetnames else wb.create_sheet(name)
    ws.delete_rows(1, ws.max_row)
    ws.append(head)
    for r in rows_:
        ws.append([r.get(h, "") for h in head])
    ws.freeze_panes = "A2"
    for i, h in enumerate(head, start=1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = {"Description": 70, "Job": 48, "Package": 48,
                                                                           "Title": 30, "On jobs": 80, "Notes": 40}.get(h, 16)


def parts_of(jobs):
    """One row a catalog number, the most used first; a repeated BOM counts once."""
    seen = defaultdict(lambda: {"jobs": [], "qty": 0, "mfg": "", "desc": ""})
    for job, lines in jobs:
        if str(job.get("Notes", "")).startswith(SAME):
            continue
        for ln in lines:
            if not ln["Catalog"] or set(ln["Catalog"]) <= set("-"):
                continue
            p = seen[ln["Catalog"]]
            if job["Job"] not in p["jobs"]:
                p["jobs"].append(job["Job"])
            p["qty"] += ln["Qty"]
            p["mfg"], p["desc"] = p["mfg"] or ln["Mfg"], p["desc"] or ln["Description"]
    rows_ = [{"Catalog": c, "Mfg": p["mfg"], "Description": p["desc"], "Jobs": len(p["jobs"]), "Qty": p["qty"],
              "In library": "yes" if c in library.parts() else "", "On jobs": "; ".join(p["jobs"])} for c, p in seen.items()]
    return sorted(rows_, key=lambda r: (-r["Jobs"], r["Catalog"]))


def write(folder):
    jobs = read_folder(folder)
    kept = {}
    if BOOK.exists():
        ws = openpyxl.load_workbook(BOOK)["Jobs"]
        head = [c.value for c in ws[1]]
        for r in ws.iter_rows(min_row=2, values_only=True):
            row = dict(zip(head, r))
            kept[row["Job"]] = {k: row.get(k) or "" for k in KEPT}
    first = {}
    for job, lines in jobs:
        job.update(kept.get(job["Job"], {}))
        key = tuple((ln["Catalog"], ln["Qty"]) for ln in lines)
        if key in first:
            job["Notes"] = SAME + first[key]
        else:
            first[key] = job["Job"]
            if str(job.get("Notes", "")).startswith(SAME):
                job["Notes"] = ""
    wb = openpyxl.load_workbook(BOOK) if BOOK.exists() else openpyxl.Workbook()
    if "Sheet" in wb.sheetnames:
        del wb["Sheet"]
    _tab(wb, "Jobs", JOBS, [j for j, _ in jobs])
    _tab(wb, "Lines", LINES, [ln for _, lines in jobs for ln in lines])
    parts = parts_of(jobs)
    _tab(wb, "Parts", PARTS, parts)
    wb.save(BOOK)
    own = [j for j, _ in jobs if not str(j.get("Notes", "")).startswith(SAME)]
    print(f"{BOOK}: {len(own)} jobs ({len(jobs) - len(own)} repeats), {sum(j['Lines'] for j in own)} lines, "
          f"{len(parts)} catalog numbers, {sum(1 for p in parts if p['In library'])} in the library")


def _book():
    if not BOOK.exists():
        raise SystemExit(f"{BOOK} is not written yet: python generator/jobs.py \"<folder of packages>\"")
    wb = openpyxl.load_workbook(BOOK, read_only=True)
    return {n: [dict(zip([c for c in next(wb[n].iter_rows(values_only=True))], r))
                for r in list(wb[n].iter_rows(min_row=2, values_only=True))] for n in ("Jobs", "Lines", "Parts")}


def show(words):
    book = _book()
    hits = [j for j in book["Jobs"] if all(w.lower() in f"{j['Job']} {j['Customer'] or ''} {j['Panel type'] or ''}".lower()
                                           for w in words)]
    if not hits:
        raise SystemExit("no job has all of: " + " ".join(words))
    if len(hits) > 1:
        print("\n".join(f"{j['Job']}  ({j['Lines']} lines, {j['In library']} in the library)" for j in hits))
        return
    job = hits[0]
    print(f"{job['Job']}: {job['Lines']} lines, {job['In library']} in the library  [{job['Package']} p{job['Page']}]")
    for ln in book["Lines"]:
        if ln["Job"] == job["Job"]:
            print(f"  {str(ln['Item']):>3} {str(ln['Qty']):>4}  {'' if ln['In library'] else 'NOT IN LIBRARY ':15}"
                  f"{ln['Catalog'] or ''} | {ln['Mfg'] or ''} | {ln['Description'] or ''}")


def missing(n):
    rows_ = [p for p in _book()["Parts"] if not p["In library"]][:n]
    for p in rows_:
        print(f"  {p['Jobs']:>3} jobs  {p['Catalog']} | {p['Mfg'] or ''} | {(p['Description'] or '')[:80]}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    if args[0] == "--show":
        show(args[1:])
    elif args[0] == "--missing":
        missing(int(args[1]) if len(args) > 1 else 40)
    elif args[0].startswith("-"):                 # an unknown flag is not a folder to read: it once rewrote the workbook empty
        raise SystemExit(__doc__)
    else:
        write(args[0])
