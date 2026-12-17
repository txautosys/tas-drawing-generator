"""The part library, Library/Parts.xlsx: one row per catalog number (Parts tab), shared by every
project, and the Picks tab, the usual part for each need a panel request names.

Columns are read by header, so a part can carry any attribute a layout guideline or a profile
needs (clearances, ratings, heat) by adding a column. Footprint is the front-view drawing in
Library/; Width and Height are its size in inches (typed from the datasheet when there is no
drawing); Pitch is the rail length one part takes where that differs from its drawing.
"""
from functools import lru_cache

import settings
import store
from project import text

LIBRARY = settings.LIBRARY
PARTS = LIBRARY / "Parts.xlsx"


@lru_cache(maxsize=None)
def parts():
    return {text(r["Catalog"]): r for r in store.tab("Parts")}


@lru_cache(maxsize=None)
def picks():
    """The Picks tab: TAS's usual part for a need ("DI card", "controller", "E-stop"), and the
    standard lines every panel of the platform carries (Need "standard")."""
    return store.tab("Picks")


@lru_cache(maxsize=None)
def stock():
    """The Stock tab: the enclosure and backplane pairs TAS buys, most used first."""
    return store.tab("Stock")


def pick(need):
    """First pick for a need, by name (case ignored), or None."""
    return next((r for r in picks() if text(r["Need"]).lower() == need.lower()), None)




@lru_cache(maxsize=None)
def _terminals():
    """Library/Terminals.xlsx: a module's terminal names and pin numbers, per channel, and its
    commons (Channel blank; After = the channel the common is drawn after; Feeds = 0V or +24V).
    Modules not listed draw the 5069 labels."""
    out = {}
    for r in store.tab("Terminals"):
        key = (text(r["Catalog"]), text(r["Kind"]))
        out.setdefault(key, {"ch": {}, "commons": []})
        if text(r["Channel"]):
            out[key]["ch"][int(r["Channel"])] = (text(r["Terminal"]), text(r["Pin"]))
        else:
            out[key]["commons"].append((text(r["Terminal"]), text(r["Pin"]), int(r["After"] or 0),
                                        text(r["Feeds"]) or "0V"))
    return out


def terminal(catalog, kind, ch):
    """(terminal name, pin) of a channel, or None when the module has no terminal map."""
    return _terminals().get((catalog, kind), {}).get("ch", {}).get(ch)


def terminals_of(catalog):
    """[(kind, channel, name, pin)] of every terminal the library lists for a part, commons with channel None."""
    out = []
    for (cat, kind), t in _terminals().items():
        if cat == catalog:
            out += [(kind, ch, name, pin) for ch, (name, pin) in sorted(t["ch"].items())]
            out += [(kind, None, name, pin) for name, pin, _, _ in t["commons"]]
    return out


def power_inputs(catalog):
    """The names of a controller's or adapter's 24V inputs, in the order the 24VDC sheet feeds them."""
    return [name for name, _ in (v for _, v in sorted(_terminals().get((catalog, "POWER"), {}).get("ch", {}).items()))]


def commons(catalog, kind):
    """[(name, pin, after channel, feeds)] of a module's commons, in order."""
    return _terminals().get((catalog, kind), {}).get("commons", [])


def get(catalog, column):
    return text(parts().get(catalog, {}).get(column, ""))


# Placement: comma-separated places, each a zone and optional modifier words, the usual place first
#   RACK       the rack row with the controller or adapter, in slot order (ROW n, Parts RACK)
#   PLUGIN     inside the controller's plug-in slot: on the Rack tab, takes no rail
#   ROW        a horizontal DIN rail; EDGE: stands on edge (terminals, clamps, markers)
#   COLUMN     a vertical terminal-column rail; STRIP: down the rail in a terminal strip;
#              CENTRED: centred on the column, several side by side (LAY-020); TURNED: turned onto the rail
#   DOOR, INSIDE, TOP   on the door, inside the enclosure, on top of it; BOTTOM through its bottom (LAY-049)
#   MOUNT      bolted to the backplane (a drive, a disconnect, a distribution block): Layout Place MOUNT
#   BACKPLANE, ENCLOSURE   the subpanel and enclosure the plan names
#   NONE       the plan never places it: it rides on a placed part, is counted from the I/O or is cut to length
# Blank: not recorded yet. A part the plan places must have one (layout_plan.read).
ZONES = ("RACK", "PLUGIN", "ROW", "COLUMN", "MOUNT", "DOOR", "INNER", "INSIDE", "TOP", "BOTTOM", "BACKPLANE", "ENCLOSURE",
         "NONE")
MODIFIERS = ("CENTRED", "TURNED", "EDGE", "STRIP")
FUSED = "24V FUSED"        # Power: its own fused circuit on the 24V DIST strip (DRW-009)


@lru_cache(maxsize=None)
def placement(catalog):
    """{zone: {modifiers}} from the part's Placement, {} when blank or the part is not in the library."""
    raw = get(catalog, "Placement")
    out = {}
    for item in raw.upper().split(","):
        words = item.split()
        if not words:
            continue
        bad = [w for w in words[:1] if w not in ZONES] + [w for w in words[1:] if w not in MODIFIERS]
        if bad:
            raise ValueError(f"Library/Parts.xlsx Parts row {parts()[catalog]['_row']} ({catalog}): Placement "
                             f"'{raw}' has '{bad[0]}' (zones {', '.join(ZONES)}; modifiers {', '.join(MODIFIERS)})")
        out.setdefault(words[0], set()).update(words[1:])
    return out


def zones(catalog):
    return set(placement(catalog))


def included(catalogs):
    """{part: kit} for the parts that come inside a kit's own catalog number (Parts, Includes: "194R-PY, 194R-S1" on
    194R-C30-1753-PYS1). Such a part is placed and drawn (the kit's handle on the door) and never bought on a line of
    its own; its balloon carries the kit's item (ASM-001, Matt 2026-11-14: "we do not need extras")."""
    out = {}
    for kit in catalogs:
        for part in get(kit, "Includes").replace(";", ",").split(","):
            if part.strip():
                out.setdefault(part.strip(), kit)
    return out


def placed_as(catalog, zone, modifier):
    """True when the part's Placement gives the zone with the modifier (COLUMN CENTRED, ROW EDGE ...)."""
    return modifier in placement(catalog).get(zone, ())


def requires(catalog):
    """What must come with the part: [(entry, catalog or None, Picks row or None)], in the order written.
    An entry is a Picks Need ("adapter RTB") or a catalog number; None when it resolves to neither."""
    out = []
    for entry in get(catalog, "Requires").split(","):
        entry = entry.strip()
        if not entry:
            continue
        row = pick(entry)
        if row:
            out.append((entry, text(row["Catalog"]), row))
        elif entry in parts():
            out.append((entry, entry, next((r for r in picks() if text(r["Catalog"]) == entry), None)))
        else:
            out.append((entry, None, None))
    return out


def footprint(catalog):
    return get(catalog, "Footprint") or None


def number(catalog, column):
    v = get(catalog, column)
    return float(v) if v else None


SIDES = ("ABOVE", "BELOW", "LEFT", "RIGHT")


def parse_clearance(raw):
    """{"ABOVE", "BELOW", "LEFT", "RIGHT"} inches from a Clearance (in) cell: one number is the room below, or the
    sides written out, "ABOVE 1.0 BELOW 1.0", "ABOVE 4 BELOW 4 LEFT 2 RIGHT 2". ValueError when it is neither."""
    out = dict.fromkeys(SIDES, 0.0)
    raw = text(raw)
    if not raw:
        return out
    try:
        out["BELOW"] = float(raw)
        return out
    except ValueError:
        pass
    words = raw.upper().replace(",", " ").split()
    for i, w in enumerate(words):
        if w in out and i + 1 < len(words):
            out[w] = float(words[i + 1])
        elif w not in out and not w.replace(".", "", 1).isdigit():
            raise ValueError(f"Clearance (in) '{raw}' is a number (room below) or sides with their inches: "
                             "ABOVE n BELOW n LEFT n RIGHT n")
    return out


def clearances(catalog):
    """The clear space a part needs on each side, inches: {"ABOVE", "BELOW", "LEFT", "RIGHT"}. On a rail it is room for
    the leads that leave the part (LAY-021); for a part bolted to the backplane (a drive, a PC) it is the maker's
    spacing for air and wiring, on all four sides."""
    try:
        return parse_clearance(get(catalog, "Clearance (in)"))
    except ValueError as e:
        raise ValueError(f"Library/Parts.xlsx Parts row {parts()[catalog]['_row']} ({catalog}): {e}") from None


def clearance(catalog):
    """(above, below) inches of clear rail a part leaves beyond it for the leads that leave it (LAY-021). The Parts column
    Clearance (in) holds one number, the room below (the SignalFire gateway's antenna jack), or the sides written out:
    "ABOVE 1.0 BELOW 1.0" for a part whose top connectors are wired too."""
    c = clearances(catalog)
    return c["ABOVE"], c["BELOW"]


def heat(catalog):
    """Watts of heat the part gives off in the enclosure, from the Parts column Heat (W); None when not recorded."""
    return number(catalog, "Heat (W)")


def chassis(catalog):
    """The backplane a rack module sits on, when it needs one (Parts Requires names a part of Kind CHASSIS: a Nexicon
    application manager and its XBP 251), else None. Such a module is fed from the backplane, not from terminals of
    its own."""
    return next((c for _, c, _ in requires(catalog) if c and get(c, "Kind") == "CHASSIS"), None)


def plugin_bays(catalog):
    """[(x0, y0, x1, y1)] inches, in the controller's footprint, of the bay each plug-in slot sits in (slot 1 first), from the
    Parts column Plug-in bays (in): the first bay's x0 y0 x1 y1, then the pitch to the next. [] when the part has none."""
    raw = text(get(catalog, "Plug-in bays (in)"))
    if not raw:
        return []
    x0, y0, x1, y1, pitch = (float(v) for v in raw.split())
    return [(x0 + i * pitch, y0, x1 + i * pitch, y1) for i in range(int(number(catalog, "Plug-in slots") or 0))]


@lru_cache(maxsize=None)
def _acade_lookup():
    """TAS's ACADE footprint lookup (Library/ACADE footprint lookup.csv): [(catalog or pattern, drawing path)]."""
    import csv
    path = settings.LIBRARY / "ACADE footprint lookup.csv"
    if not path.exists():
        return ()
    with open(path, encoding="utf-8-sig", newline="") as f:
        return tuple((r["Catalog"].strip(), r["Drawing (under Libs/TAS_Panel)"].strip())
                     for r in csv.DictReader(f) if r.get("Catalog") and r.get("Drawing (under Libs/TAS_Panel)"))


def tas_drawing(catalog):
    """The TAS CAD library drawing for a catalog number: its exact row in the ACADE lookup, else the family row whose
    wildcard matches (1489-M3* for 1489-M3D010: one drawing serves every rating). None when TAS has none (DRW-038)."""
    import fnmatch
    rows = _acade_lookup()
    exact = next((p for c, p in rows if c.upper() == catalog.upper()), None)
    if exact:
        return exact
    family = [(c, p) for c, p in rows if "*" in c and fnmatch.fnmatchcase(catalog.upper(), c.upper())]
    return max(family, key=lambda cp: len(cp[0]))[1] if family else None
