"""Stage 1, the panel request: from a short description of a panel to its rack, spare points and a
first BOM, before any I/O list exists.

    python generator/request.py "<project workbook>.xlsx" PANEL            # check the request
    python generator/request.py "<project workbook>.xlsx" PANEL --apply    # write Rack, Points, BOM

The Request tab holds one row per field per panel (new_project.py writes the blank form). The
agent fills it from the user's description and asks for what is missing; this script checks it
and does the mechanical part:

  Rack    the controller or adapter in slot 0, then cards in slot order DI, DO, AI, AO, as many
          as the counts need. The counts already include growth: no spare is added. For a make the
          script builds no cards for (a Xylem Nexicon), or a panel with two controllers, the field
          Racks gives each rack's parts in slot order and the script writes them as given, after
          checking that they hold the points asked for.
  Points  every channel SPARE, typed with the default typical (DI-DRY, DO-RELAY, AI-2W, AO-2W).
          The I/O list (stage 2) replaces them with tags.
  BOM     the platform's standard lines (Picks, Need "standard"), the rack, and every part the
          request names that resolves to a pick or a catalog number.

Pick fields take a comma-separated list; each entry is a Need from Library/Parts.xlsx Picks
("E-stop", "network switch") or a catalog number, optionally "x2", with any note in brackets:
"E-stop, pushbutton (START, green) x2". An entry that resolves to nothing is reported for the
agent to settle with the user. --apply never overwrites: it refuses a panel that already has
Rack, Points or BOM rows.
"""
import math
import re
import sys
from collections import Counter
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).parent))
import library  # noqa: E402
import project  # noqa: E402
from project import rows, text  # noqa: E402

# (field, required, example, kind): kind count = a number of points, pick = parts, text = words
FIELDS = [
    ("Name", True, "MAIN PUMP PANEL", "text"),
    ("Panel type", True, "PLC (controller in this panel) or RIO (remote I/O on an adapter)", "text"),
    ("Platform", True, "Rockwell 5069 CompactLogix (the only platform drawn today)", "text"),
    ("Controller", True, "controller, or RIO adapter, or a catalog number", "pick"),
    ("Racks", False, "only for a make with no cards in Picks, or two controllers: each rack's parts in slot order, racks "
                     "parted by ';' (XBS 251, XAM 912, FPM 611 x3; XBS 251, XAM 912, XDC 411, XAC 411)", "text"),
    ("DI", True, "16 (counts include growth; no further spare is added)", "count"),
    ("DO", True, "32", "count"),
    ("AI", True, "16", "count"),
    ("AO", True, "8", "count"),
    ("Modbus devices", False, "4 (RS-485 field devices: each gets a fused power terminal and a pass-through)", "count"),
    ("Serial devices", False, "radar levels on the tanks, through Comfront isolators", "text"),
    ("Comms parts", False, "protocol converter large, RS-485 isolator x2", "pick"),
    ("Network", False, "network switch, remote access", "pick"),
    ("Power input", True, "120VAC", "text"),
    ("UPS", False, "UPS 40A, UPS battery", "pick"),
    ("HMI", False, "Graphite 7in on the door (not in Picks yet: ask for the catalog), HMI hood", "pick"),
    ("Door devices", False, "E-stop, E-stop guard, pushbutton (START, green)", "pick"),
    ("Accessories", False, "enclosure light, door switch", "pick"),
    ("Enclosure", False, "wall mount, Type 4/12 steel; size comes from the layout", "text"),
    ("Area", True, "general purpose, or Class I Div 2 (standards/profile-c1d2.md)", "text"),
    ("Notes", False, "", "text"),
]
CARD = {"DI": "DI card", "DO": "DO card", "AI": "AI card", "AO": "AO card"}
DEFAULT_TYPE = {"DI": "DI-DRY", "DO": "DO-RELAY", "AI": "AI-2W", "AO": "AO-2W"}


def blank_rows(panel):
    """The empty form for one panel, as Request rows."""
    return [{"Panel": panel, "Field": f, "Value": None, "Example": ex} for f, _, ex, _ in FIELDS]


def entries(value):
    """'E-stop, pushbutton (START, green) x2' -> [('E-stop', 1, ''), ('pushbutton', 2, 'START, green')]"""
    out, depth, cur = [], 0, ""
    for ch in value + ",":
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            if cur.strip():
                m = re.fullmatch(r"(.*?)(?:\s*\((.*)\))?(?:\s+x\s*(\d+))?", cur.strip())
                out.append((m.group(1).strip(), int(m.group(3) or 1), m.group(2) or ""))
            cur = ""
        else:
            cur += ch
    return out


def resolve(name):
    """Catalog for a Need or a catalog number, or None."""
    if name in library.parts() or any(text(r["Catalog"]) == name for r in library.picks()):
        return name
    p = library.pick(name)
    return text(p["Catalog"]) if p else None


def check(wb, panel):
    """(values, problems, parts): parts = [(catalog, qty, note)] the pick fields resolve to."""
    got = {text(r["Field"]): text(r["Value"]) for r in rows(wb["Request"], panel)}
    problems, parts = [], []
    for field, required, example, kind in FIELDS:
        v = got.get(field, "")
        if not v:
            if required:
                problems.append(f"{field}: missing (e.g. {example})")
            continue
        if kind == "count" and not v.isdigit():
            problems.append(f"{field}: '{v}' is not a number of points")
        if kind == "pick":
            for name, qty, note in entries(v):
                cat = resolve(name)
                if not cat:
                    problems.append(f"{field}: '{name}' is not a pick or a catalog number")
                elif note and cat != name:        # "pushbutton (START, green)": a pick has one color
                    problems.append(f"{field}: '{name} ({note})' picks {cat}, which may not be {note}: "
                                    "give the catalog number")
                elif field != "Controller":
                    parts.append((cat, qty, note))
    if got.get("Racks"):
        have = Counter()
        for n, rack in enumerate(racks(got)):
            for cat in rack:
                if cat not in library.parts():
                    problems.append(f"Racks: '{cat}' (rack {n}) is not in the part library")
                have.update(dict(_ios(cat)))
        for kind in DEFAULT_TYPE:
            if not problems and have[kind] < int(got.get(kind) or 0):
                problems.append(f"{kind}: the racks hold {have[kind]}, the request asks for {got[kind]}")
    elif got.get("Platform") and not platform(got):
        problems.append(f"Platform: '{got['Platform']}': the script builds racks for Rockwell 5069 and Micro800; "
                        "for another make, list each rack's parts in Racks")
    return got, problems, parts


def racks(got):
    """The Racks field as [[catalog, ...], ...]: one list per rack, its parts in slot order."""
    return [[cat for cat, qty, _ in entries(rack) for _ in range(qty)] for rack in got.get("Racks", "").split(";") if rack.strip()]


def _ios(cat):
    """[(kind, points)] of the I/O a rack part carries: a card's own, or what is on board a controller or a
    mixed module (Parts Onboard I/O)."""
    kind = library.get(cat, "Kind")
    if kind in DEFAULT_TYPE:
        return [(kind, int(library.get(cat, "Points")))]
    return [(k, int(n)) for k, n in re.findall(r"(DI|DO|AI|AO)\s*(\d+)", library.get(cat, "Onboard I/O"))]


def platform(got):
    """5069 or MICRO800, from the Platform field; None for one not drawn yet."""
    p = got.get("Platform", "").upper()
    if "MICRO8" in p or "2080" in p:
        return "MICRO800"
    return "5069" if "5069" in p else None


def cards(got):
    """[(kind, catalog)] in slot order after the controller or adapter.

    5069: cards by kind (Picks "DI card" ...). Micro800: the controller's on-board I/O first
    (Library Onboard I/O), then analog inputs on plug-ins in its plug-in slots (Picks "Micro800 AI
    plug-in", up to the controller's Plug-in slots), then expansion modules (Picks "Micro800 DI
    expansion" ...); the end cap is added by apply()."""
    out = []
    if platform(got) == "MICRO800":
        head = resolve(entries(got["Controller"])[0][0])
        onboard = dict((k, int(n)) for k, n in re.findall(r"(DI|DO|AI|AO)\s*(\d+)", library.get(head, "Onboard I/O")))
        free = int(library.number(head, "Plug-in slots") or 0)
        for kind in ("DI", "DO", "AI", "AO"):
            n = max(int(got.get(kind) or 0) - onboard.get(kind, 0), 0)
            plug = library.pick(f"Micro800 {kind} plug-in")
            if plug and n:
                per = int(library.get(text(plug["Catalog"]), "Points") or 1)
                k = min(math.ceil(n / per), free)
                out += [(kind, text(plug["Catalog"]))] * k
                free -= k
                n = max(n - k * per, 0)
            if n:
                exp = library.pick(f"Micro800 {kind} expansion")
                per = int(library.get(text(exp["Catalog"]), "Points") or 1)
                out += [(kind, text(exp["Catalog"]))] * math.ceil(n / per)
        return out
    for kind in ("DI", "DO", "AI", "AO"):
        n = int(got.get(kind) or 0)
        cat = text(library.pick(CARD[kind])["Catalog"])
        per = int(library.get(cat, "Points") or 1)
        out += [(kind, cat)] * math.ceil(n / per)
    return out


def _required(rack, plat):
    """[(catalog, Picks row or None)] the rack's parts require (Parts Requires), once each, in rack order. A
    Picks row for another platform is left out (a 5069 RTB kit has no place on a Micro800)."""
    out = {}
    for _, cat in rack:
        for entry, need, pick in library.requires(cat):
            if need is None:
                raise ValueError(f"Library/Parts.xlsx: {cat} requires '{entry}', which is not a pick or a catalog number")
            if pick and text(pick.get("Platform")) and text(pick.get("Platform")).upper() != plat:
                continue
            out.setdefault(need, pick)
    return list(out.items())


def apply(path, panel, got, parts):
    wb = openpyxl.load_workbook(path)
    for tab in ("Rack", "Points", "BOM"):
        if rows(wb[tab], panel):
            return [f"{tab} already has rows for {panel}: --apply writes only an empty panel"]
    if got.get("Racks"):                          # as given: a part takes as many slots as the library says (Slots)
        placed = []
        for n, parts_ in enumerate(racks(got)):
            slot = 0
            for cat in parts_:
                placed.append((n, slot, cat))
                slot += int(library.number(cat, "Slots") or 1)
    else:
        head = resolve(entries(got["Controller"])[0][0])
        placed = [(0, 0, head)] + [(0, s + 1, cat) for s, (_, cat) in enumerate(cards(got))]
    rack = [(slot, cat) for _, slot, cat in placed]
    for n, slot, cat in placed:
        _append(wb["Rack"], Panel=panel, Rack=n, Slot=slot, Catalog=cat)
    if any(n for n, _, _ in placed) and "Rack" not in project.head(wb["Points"]):
        wb["Points"].cell(1, wb["Points"].max_column + 1, "Rack")       # two racks: each point says which is its own
    points = 0
    for n, slot, cat in placed:                   # on-board I/O (Micro800, Nexicon) and every card: SPARE
        for kind, count in _ios(cat):
            for ch in range(count):
                _append(wb["Points"], Panel=panel, Rack=n, Slot=slot, Channel=ch, Type=DEFAULT_TYPE[kind], Label="SPARE")
                points += 1
    try:
        need = _required(rack, platform(got))  # what the rack's parts require (Parts Requires)
    except ValueError as e:
        return [str(e)]
    for cat, _ in need:
        if library.get(cat, "Kind") == "END CAP":  # expansion modules end in a cap: the rack's last part, one per rack
            _append(wb["Rack"], Panel=panel, Rack=0, Slot=len(rack), Catalog=cat)
            rack.append((len(rack), cat))
    lines, seen = [], {}
    modbus = int(got.get("Modbus devices") or 0)
    for p in library.picks():
        if text(p["Need"]).lower() == "standard":
            if text(p.get("Platform")) and text(p.get("Platform")).upper() != platform(got):
                continue                          # a 5069 RTB kit has no place on a Micro800
            if text(p["Rule"]) == "MODBUS" and not modbus:
                continue                          # no Modbus devices: no pass-throughs
            lines.append((text(p["Catalog"]), p["Qty"], text(p["Rule"])))
    for cat in dict.fromkeys(c for _, c in rack):
        lines.append((cat, None, "RACK"))
    for cat, pick in need:                                                    # e.g. the slot 0 part's power plug: RTB5 on an adapter
        if library.get(cat, "Kind") != "END CAP" and cat not in [c for c, _, _ in lines]:
            lines.append((cat, None, "LAYOUT") if library.get(cat, "Kind") == "CHASSIS" else       # one for each rack the plan draws
                         (cat, pick["Qty"] if pick else 1, text(pick["Rule"]) if pick else ""))
    for cat, qty, note in parts:
        if cat in seen:
            seen[cat][1] += qty
        else:
            seen[cat] = [cat, qty, ""]
            lines.append(seen[cat])
    item = 0
    for cat, qty, rule in lines:
        item += 1
        pick = next((r for r in library.picks() if text(r["Catalog"]) == cat), {})
        _append(wb["BOM"], Panel=panel, Item=item, Qty=qty, Rule=rule or None,
                Mfg=library.get(cat, "Mfg") or text(pick.get("Mfg")), Catalog=cat,
                Description=library.get(cat, "Description") or text(pick.get("Description")))
    p = project.panels(wb).get(panel)
    if p and not text(p["Name"]) and got.get("Name"):
        wb["Panels"].cell(p["_row"], project.head(wb["Panels"]).index("Name") + 1, got["Name"])
    wb.save(path)
    missing = sorted({cat for cat, _, _ in lines if cat not in library.parts()})
    out = [f"{panel}: {len(rack) - 1} cards, {points} spare points, {item} BOM lines written"]
    if missing:
        out.append("not in the part library yet (add a Parts row, and a footprint for the layout): "
                   + ", ".join(missing))
    out.append("after the layout: add the plan's enclosure, backplane and ducts to the BOM (ducts with "
               "Rule LAYOUT); build --quote says READY when the plan and the BOM agree")
    out.append("next: write the Layout plan (standards/layout.md, start from a similar panel), "
               "then layout.py --sizes")
    return out


def main(path, panel, do_apply=False):
    wb = openpyxl.load_workbook(path, data_only=True)
    if "Request" not in wb.sheetnames or not rows(wb["Request"], panel):
        print(f"{panel}: no Request rows (python generator/new_project.py adds the form)")
        return 1
    got, problems, parts = check(wb, panel)
    if not problems:
        made = _count([c for r in racks(got) for c in r] if got.get("Racks") else [c for _, c in cards(got)])
        print(f"{panel}: " + (", ".join(f"{n} x {c}" for c, n in made) or "no cards"))
    for p in problems:
        print("  -", p)
    if problems:
        print(f"{panel}: request incomplete, nothing written")
        return 1
    missing = sorted({c for c, _, _ in parts if c not in library.parts()})
    if missing:
        print("  not in the part library yet (add a Parts row with its size before the layout): "
              + ", ".join(missing))
    if do_apply:
        for line in apply(path, panel, got, parts):
            print(line)
    return 0


def _append(ws, **values):
    """A row by header name: the tabs are read by header, so their columns may be in any order."""
    ws.append([values.get(h) for h in project.head(ws)])


def _count(cats):
    return [(c, cats.count(c)) for c in dict.fromkeys(cats)]


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sys.exit(main(args[0], args[1], "--apply" in sys.argv))
