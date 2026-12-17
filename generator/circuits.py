"""Circuits: one row of the workbook's Circuits tab ("M5, MOTOR-ATL, 10 HP") becomes the devices of that
circuit, by its template in the library.

    python generator/circuits.py "<project workbook>.xlsx" PANEL            # what each circuit comes to, and why
    python generator/circuits.py "<project workbook>.xlsx" PANEL --apply    # add the BOM lines it needs

Circuits tab (Panel | Tag | Template | Description | Load | Volts | Parts | Notes):
  Tag       the load's tag, ending in its number (M5). The number names every part of the circuit (DRW-029).
  Template  a row of the library's Templates tab (MOTOR-ATL, MOTOR-VFD).
  Load      "10 HP", or "10 HP 14 A" when the nameplate current is known and differs from the table's.
  Volts     480 (the default), or "120 1PH" for a single-phase load.
  Parts     a part chosen by a person in place of the template's: "PROTECTOR=140MT-C3E-C20, CONTACTOR=100-C16EJ10".

Library, Template Parts (Template | Role | Tag | Part | Qty | Notes): the devices a circuit of the template has.
  Tag   the device's tag, {n} standing for the load's number: MCP{n}, MC{n}, TS:M{n}.
  Part  a catalog number, or SIZED <KIND> [<FAMILY>]: picked for the load's current from the Ranges tab
        (design.select), the working shown.

Sizing is design.py's; this module only applies it. A circuit that cannot be worked out (no template, a
load the tables do not cover, no part with an entered range) is a problem naming its cell: nothing is guessed.
--apply adds a BOM line with Rule CIRCUITS for each part the circuits need that the BOM lacks; the quantity
is then counted from the circuits at every build, as RACK and LAYOUT lines are.
"""
import re
import sys
from collections import Counter
from pathlib import Path

import openpyxl

import design
import library
import project
import store
from project import cell, rows, text

TAB = "Circuits"


def templates():
    """{template: [Template Parts row]} from the library."""
    out = {text(r["Template"]).upper(): [] for r in store.tab("Templates") if text(r["Template"])}
    for r in store.tab("Template Parts"):
        out.setdefault(text(r["Template"]).upper(), []).append(r)
    return out


def _load(ws, r):
    """(hp, stated amps or None, volts, phases) of a Circuits row, or raises ValueError naming the cell."""
    load, volts = text(r["Load"]).upper(), text(r["Volts"]).upper() or "480"
    hp = re.search(r"([\d./]+)\s*HP", load)
    amps = re.search(r"([\d.]+)\s*A\b", load)
    if not hp:
        raise ValueError(f"{cell(ws, r['_row'], 'Load')}: load '{text(r['Load'])}' (write the horsepower: \"10 HP\")")
    v = re.match(r"(\d+)", volts)
    if not v:
        raise ValueError(f"{cell(ws, r['_row'], 'Volts')}: volts '{text(r['Volts'])}' (480, or \"120 1PH\")")
    return hp.group(1), float(amps.group(1)) if amps else None, int(v.group(1)), 1 if "1PH" in volts else 3


def expand(ws, r, known=None):
    """One circuit: ([(role, tag, catalog, qty)], working lines). Raises ValueError (its problem, by cell)."""
    known = templates() if known is None else known
    tag, name = text(r["Tag"]), text(r["Template"]).upper()
    if name not in known or not known[name]:
        raise ValueError(f"{cell(ws, r['_row'], 'Template')}: no template '{name}' in the library "
                         f"(known: {', '.join(sorted(k for k, v in known.items() if v)) or 'none'})")
    n = re.search(r"(\d+)$", tag)
    if not n:
        raise ValueError(f"{cell(ws, r['_row'], 'Tag')}: tag '{tag}' must end in the load's number (M5)")
    hp, stated, volts, phases = _load(ws, r)
    chosen = {k.strip(): v for k, v in re.findall(r"([A-Z ]+?)\s*=\s*([^,\s]+)", text(r["Parts"]).upper())}
    try:
        amps, working = design.flc(hp, volts, phases)
        if stated:
            working.append(f"nameplate {stated:g} A is used, not the table's {amps:g} A")
            amps = stated
        size, how = design.conductor(amps)
        working += how
        out = []
        for p in known[name]:
            role, part = text(p["Role"]).upper(), text(p["Part"])
            if role in chosen:
                catalog = chosen[role]
                working.append(f"{role.lower()} {catalog}: chosen on the Circuits tab")
            elif part.upper().startswith("SIZED"):
                _, kind, *family = part.upper().split()
                catalog, why = design.select(kind, amps, " ".join(family))
                working += why
            else:
                catalog = part
            out.append((role, text(p["Tag"]).replace("{n}", n.group(1)), catalog, int(p["Qty"] or 1)))
    except design.NotCovered as e:
        raise ValueError(f"{cell(ws, r['_row'], 'Tag')}: {tag}: {e}") from None
    return out, [f"{size} AWG conductors"] + working


def read(wb, panel):
    """(circuits, problems) of a panel: circuits = [{"tag", "template", "description", "parts", "working"}]."""
    if TAB not in wb.sheetnames:
        return [], []
    ws, known, out, problems, seen = wb[TAB], templates(), [], [], set()
    for r in rows(ws, panel):
        tag = text(r["Tag"])
        if tag in seen:
            problems.append(f"{cell(ws, r['_row'], 'Tag')}: {tag} is listed twice")
            continue
        seen.add(tag)
        try:
            parts, working = expand(ws, r, known)
        except ValueError as e:
            problems.append(str(e))
            continue
        out.append({"tag": tag, "template": text(r["Template"]).upper(), "description": text(r["Description"]),
                    "parts": parts, "working": working})
    return out, problems


def counts(circuits):
    """Catalog -> how many the circuits need (the BOM's CIRCUITS rule)."""
    n = Counter()
    for c in circuits:
        for _, _, catalog, qty in c["parts"]:
            n[catalog] += qty
    return n


def main(path, panel, apply=False):
    wb = openpyxl.load_workbook(path)
    found, problems = read(wb, panel)
    for c in found:
        print(f"{c['tag']} ({c['template']}{', ' + c['description'] if c['description'] else ''})")
        for role, tag, catalog, qty in c["parts"]:
            print(f"    {tag:10} {catalog}" + (f" x{qty}" if qty > 1 else "")
                  + ("" if catalog in library.parts() else "   NOT IN THE PART LIBRARY"))
        for line in c["working"]:
            print(f"      - {line}")
    for p in problems:
        print("  PROBLEM", p)
    if problems or not apply:
        return 1 if problems else 0
    ws = wb["BOM"]
    have = {text(r["Catalog"]) for r in rows(ws, panel)}
    head = project.head(ws)
    item = max([int(r["Item"]) for r in rows(ws, panel) if text(r["Item"])] or [0])
    added = 0
    for catalog in counts(found):
        if catalog in have:
            continue
        item += 1
        added += 1
        line = {"Panel": panel, "Item": item, "Rule": "CIRCUITS", "Mfg": library.get(catalog, "Mfg"), "Catalog": catalog,
                "Description": library.get(catalog, "Description")}
        ws.append([line.get(h) for h in head])
    wb.save(path)
    print(f"{panel}: {added} BOM lines added (Rule CIRCUITS)")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sys.exit(main(args[0], args[1], "--apply" in sys.argv))
