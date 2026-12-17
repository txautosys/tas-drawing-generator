"""Check a panel's layout plan and size its backplane.

    python generator/layout.py "<project workbook>.xlsx" <PANEL> [--sizes]
    python generator/layout.py "<project workbook>.xlsx" <PANEL> --bom     # add the BOM lines the plan needs

Prints how the plan sits on its backplane: rail used and free per row and terminal column, room
for more cards, overall DIN rail spare. --sizes measures the same plan on every Concept subpanel
in the part library and on every stock enclosure (Library/Parts.xlsx Stock), smallest first, and
names the smallest stock fit with about 20% spare (LAY-001).

--bom writes a BOM line for every part the plan places that the BOM lacks: the rack's parts with Rule
RACK, a part the plan counts with Rule LAYOUT (counted again at every build), any other with the count
the plan draws. It never changes a line that is there. A junction box's whole BOM comes this way.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import openpyxl  # noqa: E402

import layout_plan  # noqa: E402
import library  # noqa: E402
import project  # noqa: E402
from project import rows, text  # noqa: E402
from workbook import load  # noqa: E402


def add_bom(xlsx, panel, plan, rack_rows):
    wb = openpyxl.load_workbook(xlsx)
    ws = wb["BOM"]
    head = project.head(ws)
    have = {text(r["Catalog"]) for r in rows(ws, panel)}
    item = max([int(r["Item"]) for r in rows(ws, panel) if text(r["Item"])] or [0])
    rack = {c for _, c in rack_rows}
    counted, drawn = layout_plan.counts(plan), layout_plan.drawn_counts(plan, rack_rows)
    added = 0
    for cat in sorted((layout_plan.placed(plan, rack_rows) | set(drawn)) - have):
        item += 1
        added += 1
        line = {"Panel": panel, "Item": item, "Mfg": library.get(cat, "Mfg"), "Catalog": cat,
                "Description": library.get(cat, "Description")}
        if cat in rack:
            line["Rule"] = "RACK"
        elif cat in counted and counted[cat] == drawn.get(cat, counted[cat]):
            line["Rule"] = "LAYOUT"
        else:
            line["Qty"] = drawn.get(cat, 1)
        ws.append([line.get(h) for h in head])
    wb.save(xlsx)
    print(f"{panel}: {added} BOM lines added from the layout plan")


def main(xlsx, panel, *flags):
    job, revisions, modules, bom, rack_rows, plan, errors = load(xlsx, panel)
    for e in errors:
        print("  -", e)
    if not plan:
        print(f"{panel}: no layout plan on the Layout tab")
        return 1
    if "--bom" in flags:
        add_bom(xlsx, panel, plan, rack_rows)
        return 0
    if plan.backplane:
        print("\n".join(layout_plan.report(plan, modules)))
    if "--sizes" in flags or not plan.backplane:
        print("\nSame plan on each Concept subpanel (W x H in):")
        for cat, g in layout_plan.candidates(plan):
            rows = " ".join(f"row{i} {r['free']:+.1f}" for i, r in enumerate(g.rows, start=1))
            cols = " ".join(f"col{i} {c['free']:+.1f}" for i, c in enumerate(g.cols, start=1))
            narrow = "" if all(c["widest"] + 0.6 <= g.col_width for c in g.cols) else "  columns too narrow"
            total = sum(r["rail"] for r in g.rows) + sum(c["rail"] for c in g.cols)
            free = sum(max(r["free"], 0) for r in g.rows) + sum(max(c["free"], 0) for c in g.cols)
            spare = f"{100 * free / total:3.0f}% spare" if g.fits() and total else "         "
            print(f"  {cat:7} {g.W:4.1f} x {g.H:4.1f}  {'fits ' if g.fits() else 'no   '} {spare}  {rows}  {cols}{narrow}")
        print("\nStock enclosures (Library/Parts.xlsx Stock tab), smallest first:")
        fits = []
        area = lambda r: ((library.number(text(r["Backplane"]), "Width (in)") or 999)
                          * (library.number(text(r["Backplane"]), "Height (in)") or 999))
        for r in sorted(library.stock(), key=area):
            enc, bp = text(r["Enclosure"]), text(r["Backplane"])
            try:
                g = layout_plan.Geometry(plan, bp)
            except (ValueError, KeyError, TypeError, ZeroDivisionError):
                print(f"  {enc:18} {bp:14} not measured (no backplane size in the library)")
                continue
            total = sum(x["rail"] for x in g.rows) + sum(c["rail"] for c in g.cols)
            free = sum(max(x["free"], 0) for x in g.rows) + sum(max(c["free"], 0) for c in g.cols)
            spare = 100 * free / total if total else 0
            ok = g.fits()
            if ok:
                fits.append((spare, enc, bp))
            print(f"  {enc:18} {bp:14} {text(r['Size (H x W x D in)']):14} {text(r['Mounting'])[:22]:22} "
                  + (f"fits, {spare:.0f}% spare" if ok else "does not fit"))
        best = next((f for f in fits if f[0] >= 20), fits[0] if fits else None)
        if best:
            print(f"  smallest stock fit with about 20% spare: {best[1]} / {best[2]} ({best[0]:.0f}%)"
                  " (LAY-001; a repeat of a board TAS has built keeps that board's layout, LAY-009)")
    for n in plan.notes:
        print("  note:", n)
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
