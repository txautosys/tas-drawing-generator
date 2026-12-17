"""A panel's layout plan, as written in the project workbook's Layout tab, measured on a backplane.

Judgment (what goes where, which backplane) is the agent's, guided by standards/layout.md. This
code only measures, checks and draws what the plan says.

Layout tab, one row per entry (Panel | Area | Place | Group | Parts | Joined | Align | Notes):
  BACKPLANE  Group: the subpanel catalog (CP4836).
  AREA       Cuts the backplane into named rectangles, in the order written (LAY-023). Group: the area's name
             (CONTROL, POWER). Parts: what it takes of the backplane still uncut: LEFT 22, RIGHT 20, TOP 30,
             BOTTOM 12 (inches), or REST. Every other row then names its area in the Area column, and each
             area has its own ducts, rows and columns. A plan with no AREA row is one area: the backplane.
  MOUNT      A part bolted to the backplane in its area. Group: its tag (VFD3). Parts: its catalog. Align:
             "x, y" inches from the top-left of the area's free space (inside its ducts, under its rows), or
             blank: packed left to right, then a new line, each part keeping the clear space the library
             records for it on four sides (Clearance (in)), and never less than 1 in (LAY-036). Overlap or
             less than the library's clearance is reported.
             Pinned (LAY-047): "AT u, v", its top-left corner in inches from the backplane's top-left, as on a
             built board; "AT u, v, UPRIGHT" stands it on end (a ground bar). Its clearance is measured to its
             area's edges and to the pinned ducts.
             A bar stands upright at "LEFT END OF ROW n" (the rail starts after it) or "FOOT OF COLUMN n"
             (beside the rail, under the strips): where TAS bolts its ground bars (LAY-046).
  DUCT       Group: SIDE (or LEFT, RIGHT for one side), TOP, UNDER ROW 1, UNDER ROW 2 ..., BETWEEN.
             Parts: 1X3, 1.5X2, 1.5X4, 2X4, 3X4, 4X4, or NONE for no duct on that edge of an area.
             Pinned (LAY-047): Group AT (or AT 1, AT 2...), Parts the size, Align "u0, v0, u1, v1": a duct exactly there,
             inches from the backplane's top-left, as on a built board. One stick each.
  RAIL n     Pinned (LAY-047): where ROW n of its area runs, as on a built board: Parts "v, u0, u1", the rail's centre
             line v and its ends u0 to u1, inches from the backplane's top-left. The row then leaves the area's flow
             (its ducts and the rows above); its blocks pack from u0, or start where a block's Align "AT u" puts them.
  ROW n      A group on horizontal rail n, left to right. Group: its marker name (blank for the
             rack). Parts: catalog numbers ("3044131 x2"), or RACK for the PLC rack (RACK 1 for the
             second of two, by its number on the Rack tab). Joined: yes
             when it butts against the group before it (one block, LAY-003). Align: RIGHT for a
             block packed against the right end; the spare rail falls before it (LAY-006); "AT u" for a block
             that starts u inches from the backplane's left edge (LAY-047), as on a built board; NO CLAMPS for a
             block of latched devices with no end clamp at either end (LAY-048); "STACK 2" or "STACK 3" on a group of
             one device (RS-485 hubs): stacked in depth on one footprint, lettered QTY n STACKED, as in a column.
             Comma-separated: "AT 0.2, NO CLAMPS".
  COLUMN n   A terminal strip on vertical rail n, top down. Group: the strip's name. A card's
             strip is R0S<slot>-<DI|DO|AI|AO> and takes its parts from the card; other strips
             list their Parts (a breaker among them is turned onto the rail at the top). A column of
             rail devices (motor protectors, contactors: Placement COLUMN TURNED) lists them the same
             way, "140MT-C3E-C16 x4, 140MT-C3E-B63 x3": each is turned onto the rail, in the order written.
             Align "PITCH 2.6" gives each of them that much rail, the device in the middle of it, so the
             contactors of one column stand level with the protectors of the next. Align "STACK 2" or
             "STACK 3" on a device (RS-485 hub): that many stacked in depth on one footprint, lettered
             QTY n STACKED, as the RENA CTB SUB sheet (Matt 2026-12-02: the pucks stack up to 3 high).
             Joined: yes when it butts against the strip before it (one block, a marker between,
             end clamps only at the block's ends: LAY-015).
  FUTURE     A ROW group or COLUMN strip whose Group begins FUTURE is space kept for parts not bought: the parts
             it lists are placed and drawn as any others, under a hatched box lettered FUTURE, with no balloon,
             and are left off the BOM (LAY-043). It is a block of its own (not Joined).
  CALLOUT    Optional: a few words beside the backplane naming a major group, with a leader to it, as on TAS's Titan
             SUB sheet (DRW-036). Group: what it points at: a row group's or a strip's name (24VDC DIST, R0S1-DI),
             RACK, RACK 1, ROW 2 or COLUMN 1. Parts: the words, " / " for a second line (WELL NO.1 I/O). Align: LEFT
             or RIGHT of the backplane; blank takes the nearer side; add ABOVE (LEFT ABOVE, or ABOVE alone) to stop
             the arrow in the open space above the group, where parts beside it would sit under the leader. Major groups only. A sheet with callouts keeps
             its balloons on the minor parts only: the rack a callout names and the terminal strips carry none.
  ENCLOSURE  Group: the enclosure catalog (CSD603612); its sheet is drawn by enclosure.py.
  DOOR       Parts on the door. Group: nameplate text (E-STOP). Parts: catalogs, drawn on one
             centre (operator and guard). Align: where, CENTER, TOP, TOP LEFT, TOP RIGHT or
             "x, y" inches from the door's top-left.
  INSIDE     Parts inside the enclosure shown hidden on the front view (light, door switch);
             Align as for DOOR.
  SIDE       A part in a side wall's cutout (filter fan, exhaust grille, air conditioner): its face on that wall's side
             view, its profile through the wall on the front view, outside solid and inside dashed (LAY-050). Group:
             its nameplate. Parts: its catalog. Align: "LEFT, v" or "RIGHT, v", v inches from the enclosure's top to
             the part's centre.
  TOP        Parts on top of the enclosure (stack light, horn), drawn on the top view. Align:
             LEFT, RIGHT, CENTER or inches from the left end.
  BOTTOM     Parts through the enclosure's bottom (receptacles, connectors, glands), drawn on a bottom view under the
             front view, as TAS's AESI W245536 sheet 2. Group: what it is for (PE1); Parts: the catalog; Align "u, w":
             inches from the left end and back from the door (LAY-049).

Every part a row lists must have a Placement in Library/Parts.xlsx that names the row's place
(a DOOR part cannot go in a COLUMN): read() reports each by Layout cell. Blank is not recorded yet.
"""
import math
import re
from collections import Counter

import balloons as clear
import library
import names
import panel_layouts as pl
import power
from project import cell, rows, text

DUCT = {"1X3": 1.25, "1.5X2": 1.75, "1.5X4": 1.75, "2X4": 2.25, "3X4": 3.25, "4X4": 4.25, "NONE": 0.0}
CUTS = ("LEFT", "RIGHT", "TOP", "BOTTOM")
DUCT_PART = {"1X3": "F1X3WH6", "1.5X2": "F1.5X2WH6", "1.5X4": "F1.5X4WH6", "2X4": "F2X4WH6", "3X4": "F3X4WH6", "4X4": "F4X4WH6"}
CLEAR = 0.6          # in, part body to duct above and below (LAY-012)
PUBLISHED = ("DRIVE",)      # kinds whose maker publishes a mounting clearance: it is read and recorded, never defaulted (LAY-037)
MOUNT_GAP = 1.0      # in, a packed bolted part to its neighbour and to its area's edge, when the library asks less (LAY-036)
AIR_MOVERS = {"FAN", "GRILLE", "AIR CONDITIONER"}   # Kinds that move or pass the air: they may stand in a part's side clearance (LAY-051)
COL_TOP, COL_END, STRIP_GAP = 0.7, 0.4, 0.5      # column rail: first strip, rail end, between strips
STANDS = r"(LEFT END OF ROW|FOOT OF COLUMN) (\d+)"   # a bar bolted upright at a row's start or a column's foot (LAY-046)
PINNED_AT = r"AT\s*([\d.]+)\s*,\s*([\d.]+)(\s*,\s*UPRIGHT)?"    # a part bolted where a built board has it (LAY-047)
BAR_GAP = 0.3        # in, an upright bar to the rail it stands beside
BOTTOM_EDGE = 0.25   # in: side ducts, ducts between columns and column rails stop this far above the backplane's bottom edge,
                     # clear of a bent subpanel's fold (LAY-010; Matt 2026-11-13, Leonardo SCP on a Hoffman A60P60)
COL_SIDE = 1.5      # in, terminal ends to the duct on each side, the low end of what TAS draws (LAY-038): warned under, never refused
SCALES = [(0.25, '1/4" = 1"'), (3 / 16, '3/16" = 1"'), (0.125, '1/8" = 1"'), (7 / 64, '7/64" = 1"'), (3 / 32, '3/32" = 1"'),
          (5 / 64, '5/64" = 1"'), (1 / 16, '1/16" = 1"')]   # the largest that fits the sheet


class Plan:
    def __init__(self, panel, backplane, ducts, rows_, columns, notes, enclosure="", door=(), inside=(), top=(),
                 rack_slots=(), plugins=(), areas=None, mounts=(), inner=(), inner_panel=None):
        self.panel, self.backplane, self.ducts = panel, backplane, ducts
        self.rows, self.columns, self.notes = rows_, columns, notes
        # [{"name", "cut", "rows", "columns"}]: the backplane cut into areas, in order; one unnamed area when the plan
        # cuts none. rows and columns above are every area's, in area order.
        self.areas = areas or [{"name": "", "cut": None, "rows": self.rows, "columns": self.columns}]
        self.mounts = list(mounts)               # (area, tag, catalog, align) of the parts bolted to the backplane
        self.enclosure, self.door, self.inside, self.top = enclosure, list(door), list(inside), list(top)
        # a second surface that carries devices, on or behind the door (LAY-042): an inner door or swing-out panel the
        # outer door closes over, or a hinged cover on the door. inner_panel is (catalog, "x, y" of its top-left corner
        # on the enclosure's front, or ""); inner is its devices, placed as the door's are.
        self.inner, self.inner_panel = list(inner), inner_panel
        self.rack_slots = list(rack_slots)       # the slot of each rack part on the rail, in order
        self.plugins = list(plugins)             # (slot, catalog) of the plug-ins: in the controller, listed under the rack

    def duct(self, name, default="2X4", area=""):
        return self.ducts.get(f"{area}: {name}" if area else name, default)


def future(label):
    """A group or strip named FUTURE...: space kept, drawn hatched, not bought (LAY-043)."""
    return str(label or "").strip().upper().startswith("FUTURE")


def _future_block(b):
    return future(b["groups"][0][0]) if isinstance(b, dict) else future(b[0][0])


def _parts(s):
    out = []
    for item in re.split(r"\s*,\s*", text(s)):
        if not item:
            continue
        m = re.fullmatch(r"(.+?)\s+[xX]\s*(\d+)", item)
        out.append((m.group(1).strip(), int(m.group(2))) if m else (item, 1))
    return out


MODBUS_FUSED, MODBUS_PASS = "3214366", "3214360"


def _only(parts, cat):
    """The count of a strip whose parts are all one catalog, else 0."""
    return sum(k for _, k in parts) if parts and all(c == cat for c, _ in parts) else 0


def modbus_alternating(block):
    """LAY-017: TAS lands each Modbus device's power and signal in one spot, a fused 3214366 then a 3214360 pass-through
    (A, B, GND), alternating down one strip (Matt 2026-12-02). Whatever the plan writes (a fused MODBUS PWR strip butted
    to a pass-through MODBUS strip, or one strip listing both), the block is drawn, counted and detailed that way: one
    strip, named as the pass-through strip (MODBUS)."""
    out, i = [], 0
    while i < len(block):
        name, parts, brk = block[i]
        card = names.STRIP.fullmatch(str(name or "").upper())
        n = _only(parts, MODBUS_FUSED)
        if (not card and not brk and n and str(name or "").upper() != "24VDC DIST" and i + 1 < len(block)
                and _only(block[i + 1][1], MODBUS_PASS) == n and not block[i + 1][2]):
            name, parts = block[i + 1][0], [(MODBUS_FUSED, n), (MODBUS_PASS, n)]
            i += 1
        if not card and not brk and str(name or "").upper() != "24VDC DIST":
            fused = sum(k for c, k in parts if c == MODBUS_FUSED)
            passes = sum(k for c, k in parts if c == MODBUS_PASS)
            if fused and fused == passes and all(c in (MODBUS_FUSED, MODBUS_PASS) for c, _ in parts):
                run = pl.Run([(MODBUS_FUSED, 1), (MODBUS_PASS, 1)] * fused)
                run.modbus = fused
                parts = run
        out.append((name, parts, brk))
        i += 1
    return out


def card_strip(module):
    """A card's terminal strip: (name, [(catalog, count)], breaker). See LAY-015."""
    n, kind = module["points"], module["kind"]
    parts = {"DI": [("3214366", n)], "DO": [("2966171", n), ("3046184", n)]}.get(kind, [("3214321", n)])
    return names.strip(module.get("rack", 0), module["slot"], kind), parts, None


# the zones of a Layout row's Place that a part's Placement must name (a rack part may also be listed on a ROW)
PLACE_ZONES = {"BACKPLANE": ("BACKPLANE",), "ENCLOSURE": ("ENCLOSURE",), "DOOR": ("DOOR",), "INSIDE": ("INSIDE",),
               "INNER": ("DOOR", "INNER"),
               "SIDE": ("DOOR", "SIDE", "TOP"),
               "TOP": ("TOP",), "BOTTOM": ("BOTTOM",), "ROW": ("ROW", "RACK"), "COLUMN": ("COLUMN",), "MOUNT": ("MOUNT",)}


def _rack_no(parts, of):
    """The rack a Layout row's Parts names: RACK is the lowest on the Rack tab, RACK 1 that one. None when
    the row lists parts."""
    m = re.fullmatch(r"RACK(?:\s+(\d+))?", parts.strip().upper())
    return None if not m else int(m.group(1)) if m.group(1) else min(of, default=0)


def _rack_run(n, rows_of):
    """Rack n's rail parts in slot order, as a row group's parts (pl.RackRun)."""
    run = pl.RackRun(c for _, c in sorted(rows_of) if pl.on_rail(c))
    run.rack = n
    run.slots = [s for s, c in sorted(rows_of) if pl.on_rail(c)]         # a plug-in takes a slot, no rail
    run.plugins = [(s, c) for s, c in sorted(rows_of) if library.get(c, "Mounting").upper() == "PLUGIN"]
    run.chassis = next((library.chassis(c) for c in run if library.chassis(c)), None)
    return run


def _placement(ws, r, place, group, parts, rack=None):
    """Problems, by cell, with the parts a Layout row places: a part whose Parts Placement does not name
    the place, or has none (library.py says what Placement is). A card's strip (R0S1-DI) takes its parts
    from the card; DUCT rows name sizes, not parts."""
    zone = PLACE_ZONES.get(re.sub(r"\s+\d+$", "", place))
    if not zone or place == "DUCT":
        return []
    if place in ("BACKPLANE", "ENCLOSURE") or (place == "INNER" and not parts):
        cats, at = [group], "Group"
    elif rack is not None:
        cats, at = rack, "Parts"
    elif names.STRIP.fullmatch(group.upper()) and not parts:
        return []
    else:
        cats, at = [c for c, _ in _parts(parts)], "Parts"
    out = []
    for cat in dict.fromkeys(cats):
        got = library.zones(cat)
        if not library.parts().get(cat):
            continue                              # not in the library: reported where it is first needed
        if not got:
            out.append(f"{cell(ws, r['_row'], at)}: {cat} has no Placement in Library/Parts.xlsx "
                       f"(a part the plan places needs one: {place} is {'/'.join(zone)})")
        elif not got & set(zone):
            out.append(f"{cell(ws, r['_row'], at)}: {cat} is placed in {place}; its Placement is "
                       f"{library.get(cat, 'Placement')}")
    return out


def read(wb, panel, modules, rack_rows):
    """The panel's plan, or None when it has none. Problems raise ValueError naming the cell."""
    if "Layout" not in wb.sheetnames:
        return None
    lines = rows(wb["Layout"], panel)
    if not lines:
        return None
    by_card = {names.key(m): m for m in modules}
    of = getattr(rack_rows, "of", None) or {0: list(rack_rows)}         # rack number -> its (slot, catalog) rows
    runs = {n: _rack_run(n, of[n]) for n in of}
    first = runs[min(runs)]
    rack_slots, plugins = first.slots, first.plugins
    backplane, ducts, rows_, columns, notes = "", {}, {}, {}, []
    wrong = []                                   # Placement problems, all reported at once
    enclosure, door, inside, top = "", [], [], []
    inner, inner_panel = [], None
    cuts, mounts = {}, []                        # area name -> its cut, in the order written; the bolted parts
    for r in lines:
        if text(r["Place"]).upper() == "AREA":
            name, cut = text(r["Group"]).upper(), text(r["Parts"]).upper().split()
            ok = cut in ([], ["REST"]) or (len(cut) == 2 and cut[0] in CUTS and cut[1].replace(".", "", 1).isdigit())
            if not name or name in cuts or not ok:
                raise ValueError(f"Layout row {r['_row']}: AREA needs a name of its own in Group and, in Parts, "
                                 "LEFT, RIGHT, TOP or BOTTOM with inches, or REST")
            cuts[name] = (cut[0], float(cut[1])) if len(cut) == 2 else None
    devs = power.devices((text(r["Group"]), [c for c, n in _parts(text(r["Parts"])) for _ in range(n)])
                         for r in lines if re.fullmatch(r"(ROW|COLUMN) \d+|DOOR|INSIDE|TOP", text(r["Place"]).upper())
                         and _rack_no(text(r["Parts"]), of) is None)      # as power.plan_devices: door parts too
    callouts, sides = [], []
    rails, pinned = {}, []                       # LAY-047: (area, row n) -> (v, u0, u1); [(area, size, box)]
    bottom = []                                  # LAY-049: (label, [catalog], "u, w") through the enclosure's bottom
    for r in lines:
        place, group, parts = text(r["Place"]).upper(), text(r["Group"]), text(r["Parts"])
        where = f"Layout row {r['_row']}"
        area = text(r.get("Area")).upper()
        if place == "AREA":
            continue
        if place == "SIDE":
            m = re.fullmatch(r"\s*(LEFT|RIGHT)\s*,\s*([\d.]+)\s*", text(r["Align"]).upper())
            if not m or not parts:
                raise ValueError(f"{where}: SIDE needs a catalog in Parts and Align \"LEFT, v\" or \"RIGHT, v\" (inches down from the top)")
            sides.append((group, [c for c, n in _parts(parts) for _ in range(n)], m.group(1), float(m.group(2))))
            wrong += _placement(wb["Layout"], r, place, group, parts, None)
            continue
        if place == "CALLOUT":
            side = " ".join(text(r["Align"]).upper().split())
            if not group or not parts or side not in ("", "LEFT", "RIGHT", "ABOVE", "LEFT ABOVE", "RIGHT ABOVE"):
                raise ValueError(f"{where}: CALLOUT needs what it points at in Group, the words in Parts, and Align LEFT, "
                                 "RIGHT or blank, with ABOVE to stop the arrow above the group")
            callouts.append((group.upper(), parts.upper(), side))
            continue
        if m := re.fullmatch(r"RAIL (\d+)", place):
            nums = [x for x in re.split(r"\s*,\s*", parts.strip()) if x]
            if len(nums) != 3 or not all(re.fullmatch(r"[\d.]+", x) for x in nums) or float(nums[1]) >= float(nums[2]):
                raise ValueError(f"{where}: RAIL needs Parts \"v, u0, u1\" (the rail's centre line and its two ends, inches "
                                 "from the backplane's top-left, u0 less than u1)")
            rails[(area, int(m.group(1)))] = tuple(float(x) for x in nums)
            continue
        if re.fullmatch(r"(ROW|COLUMN) \d+|MOUNT|DUCT", place) and (area not in cuts if cuts else area):
            raise ValueError(f"{where}: Area '{area}' (" + (f"the plan's areas are {', '.join(cuts)}" if cuts else
                             "the plan has no AREA rows: leave Area blank, or add them") + ")")
        rack = _rack_no(parts, of)
        if rack is not None and rack not in runs:
            raise ValueError(f"{where}: Parts '{parts}': the Rack tab has no rack {rack} for {panel}")
        rack = runs[rack] if rack is not None else None
        wrong += _placement(wb["Layout"], r, place, group, parts, rack)
        if place == "BACKPLANE":
            backplane = group
        elif place == "MOUNT":
            at_ = text(r["Align"]).upper()
            if at_ and not (re.fullmatch(r"\s*[\d.]+\s*,\s*[\d.]+\s*", at_) or re.fullmatch(STANDS, at_)
                            or re.fullmatch(PINNED_AT, at_.strip())):
                raise ValueError(f"{where}: Align '{at_}' (a MOUNT is placed at \"x, y\" inches, \"AT u, v\" on the "
                                 "backplane, LEFT END OF ROW n, FOOT OF COLUMN n, or left blank to be packed)")
            mounts += [(area, group, c, at_) for c, n in _parts(parts) for _ in range(n)]
        elif place == "ENCLOSURE":
            enclosure = group
        elif place == "BOTTOM":
            if not parts or not re.fullmatch(r"\s*[\d.]+\s*,\s*[\d.]+\s*", text(r["Align"])):
                raise ValueError(f"{where}: BOTTOM needs a catalog in Parts and Align \"u, w\" (inches from the left end, "
                                 "back from the door)")
            bottom.append((group, [c for c, n in _parts(parts) for _ in range(n)], text(r["Align"])))
        elif place == "INNER" and not parts:             # the surface itself: its catalog in Group, its corner in Align
            inner_panel = (group, text(r["Align"]))
        elif place == "INNER":
            inner.append((group, [c for c, n in _parts(parts) for _ in range(n)], text(r["Align"])))
        elif place in ("DOOR", "INSIDE", "TOP"):
            {"DOOR": door, "INSIDE": inside, "TOP": top}[place].append(
                (group, [c for c, n in _parts(parts) for _ in range(n)], text(r["Align"])))
        elif place == "DUCT" and re.fullmatch(r"AT(\s+\d+)?", group.upper()):
            box = [x for x in re.split(r"\s*,\s*", text(r["Align"]).strip()) if x]
            if parts.upper() not in DUCT or parts.upper() == "NONE" or len(box) != 4 or \
                    not all(re.fullmatch(r"[\d.]+", x) for x in box):
                raise ValueError(f"{where}: a pinned duct needs its size in Parts ({', '.join(d for d in DUCT if d != 'NONE')}) "
                                 "and Align \"u0, v0, u1, v1\" (inches from the backplane's top-left)")
            pinned.append((area, parts.upper(), tuple(float(x) for x in box)))
            ducts[(f"{area}: " if area else "") + group.upper()] = parts.upper()
        elif place == "DUCT":
            if parts.upper() not in DUCT:
                raise ValueError(f"{where}: duct size '{parts}' (use {', '.join(DUCT)})")
            ducts[(f"{area}: " if area else "") + group.upper()] = parts.upper()
        elif m := re.fullmatch(r"ROW (\d+)", place):
            ps = _parts(parts)
            if group.upper() == "24VDC DIST" and modules:        # on a row as in a column: as many fused terminals as the power sheet
                                                                 # uses; a panel with no I/O cards keeps the count written
                ps = [(c, power.positions_needed(modules, len(devs)) if c == "3214366" else k) for c, k in ps]
            cats = rack if rack is not None else [c for c, n in ps for _ in range(n)]
            row = rows_.setdefault((area, int(m.group(1))), [])
            words = [w for w in re.split(r"\s*,\s*", text(r["Align"]).upper().strip()) if w]
            at_u = next((m_ for w in words if (m_ := re.fullmatch(r"AT\s+([\d.]+)", w))), None)
            stack = next((int(m_.group(1)) for w in words if (m_ := re.fullmatch(r"STACK ([23])", w))), 1)
            bad = [w for w in words if w not in ("RIGHT", "NO CLAMPS") and not re.fullmatch(r"AT\s+[\d.]+|STACK [23]", w)]
            if bad or (stack > 1 and len(ps) != 1):
                raise ValueError(f"{where}: Align '{text(r['Align'])}' on a row (RIGHT, \"AT u\" in inches, NO CLAMPS, "
                                 "STACK 2 or 3 on a group of one catalog, comma-separated, or blank)")
            if stack > 1:       # LAY-020 on a row: devices stacked in depth, one footprint a stack, bought k times
                cats = Stacked([ps[0][0]] * -(-ps[0][1] // stack), stack=stack, bought=ps[0][1])
            groups = [(group or None, cats)]
            if (group.upper() == "24VDC DIST" and rack is None and len(ps) > 2
                    and library.get(ps[0][0], "Kind") == "BREAKER"):
                # LAY-003 on a row as in a column: CB2, its 0V terminal, then an end clamp before the fused run. The
                # run becomes an unnamed group joined to it, so the block puts the clamp and no second marker.
                head = sum(k for _, k in ps[:2])
                groups = [(group, cats[:head]), (None, cats[head:])]
            if text(r["Joined"]).lower() in ("yes", "y", "x") and row:
                row[-1]["groups"].extend(groups)
            else:
                row.append({"groups": groups, "right": "RIGHT" in words,
                            "at": float(at_u.group(1)) if at_u else None, "clamps": "NO CLAMPS" not in words})
        elif m := re.fullmatch(r"COLUMN (\d+)", place):
            col = columns.setdefault((area, int(m.group(1))), [])
            card = names.STRIP.fullmatch(group.upper())
            if card and not parts:
                mod = by_card.get((int(card.group(1)), int(card.group(2)), card.group(3)))
                if not mod:
                    raise ValueError(f"{where}: no {card.group(3)} card in slot {card.group(2)}"
                                     + (f" of rack {card.group(1)}" if card.group(1) != "0" else ""))
                strip = card_strip(mod)
            else:
                ps = _parts(parts)
                if group.upper() == "24VDC DIST":       # as many fused terminals as the power sheet uses
                    ps = [(c, power.positions_needed(modules, len(devs)) if c == "3214366" else k) for c, k in ps]
                turned = [(c, k) for c, k in ps if pl.turned(c)]         # one breaker heads its strip; more are a run of devices
                brk = (turned[0][0] if len(turned) == 1 and turned[0][1] == 1
                       and library.get(turned[0][0], "Kind") != "GATEWAY" else None)     # a gateway alone is a device, not a breaker
                run = pl.Run((c, n) for c, n in ps if c != brk)
                if pitch := re.fullmatch(r"PITCH ([\d.]+)", text(r["Align"]).upper()):
                    run.pitch = float(pitch.group(1))
                elif stack := re.fullmatch(r"STACK ([23])", text(r["Align"]).upper()):     # LAY-020: hubs stack in depth, up to 3
                    run.stack = int(stack.group(1))
                elif text(r["Align"]):
                    raise ValueError(f"{where}: Align '{text(r['Align'])}' on a column (use PITCH <inches>, STACK 2 or 3, "
                                     "or leave it blank)")
                strip = (group, run, brk)
            if text(r["Joined"]).lower() in ("yes", "y", "x") and col:
                col[-1].append(strip)
            else:
                col.append([strip])
        else:
            raise ValueError(f"{where}: place '{place}' (use BACKPLANE, AREA, DUCT, ROW n, RAIL n, COLUMN n, MOUNT, ENCLOSURE, "
                             "DOOR, INSIDE, TOP)")
        if text(r["Notes"]):
            notes.append(f"{place} {group}: {text(r['Notes'])}")
    if wrong:
        raise ValueError("\n".join(wrong))
    for cat in sorted({c for row in rows_.values() for b in row for _, cats in b["groups"] for c in cats}
                      | {c for col in columns.values() for block in col for _, ps, brk in block
                         for c in [c for c, _ in ps] + ([brk] if brk else [])}
                      | {c for _, cats, _ in door + inside + top for c in cats} | {c for _, _, c, _ in mounts}):
        if not library.footprint(cat) and not (library.number(cat, "Width (in)") and library.number(cat, "Height (in)")):
            raise ValueError(f"Layout: {cat} has no footprint and no Width/Height in Library/Parts.xlsx "
                             "(add the size from its datasheet, or fetch its drawing)")
    for col in columns.values():
        for i, block in enumerate(col):
            col[i] = modbus_alternating(block)
    areas = [{"name": a, "cut": cuts.get(a), "rows": [rows_[k] for k in sorted(rows_) if k[0] == a],
              "columns": [columns[k] for k in sorted(columns) if k[0] == a]} for a in (cuts or [""])]
    plan = Plan(panel, backplane, ducts, [r for a in areas for r in a["rows"]], [c for a in areas for c in a["columns"]],
                notes, enclosure, door, inside, top, rack_slots, plugins, areas, mounts, inner, inner_panel)
    plan.callouts = callouts
    plan.side = sides
    for key in rails:
        if key not in rows_:
            raise ValueError(f"Layout: RAIL {key[1]}" + (f" in {key[0]}" if key[0] else "") + ": no ROW of that number to pin")
    plan.rails, plan.pinned, plan.bottom = rails, pinned, bottom
    return plan


# ---------------------------------------------------------------- measuring
class Stacked(list):
    """A row group of one device stacked in depth (Align STACK n, LAY-020): the footprints drawn, one per stack, and
    how many are bought (Matt 2026-12-03: the CommFront hubs stack on the Payzone data box's bottom rail too)."""

    def __init__(self, cats, stack, bought):
        super().__init__(cats)
        self.stack, self.bought = stack, bought


def block_length(block):
    return pl._block(None, None, 0, 0, block["groups"], {}, clamps=block.get("clamps", True))


def block_of_strips(strips):
    return pl._strip_block(None, None, 0, 0, strips, {})


def _height(cat):
    f = pl._fp(cat)
    return f.width if pl.on_edge(cat) else f.height      # terminals stand on edge on a row


RAIL_HALF = 0.689    # in, half a 35 mm DIN rail's drawn width


def upright(f):
    """A bar drawn lying down (a GBK10 is 4.3 x 0.4 in), stood on end: TAS bolts ground bars upright (LAY-046)."""
    if f.width <= f.height:
        return f
    return type(f)([[(-v, u) for u, v in line] for line in f.lines], hidden=f.hidden)


def row_band(row):
    tallest = max((_height(c) for b in row for _, cats in b["groups"] for c in cats), default=4.0)
    return math.ceil((tallest + 2 * CLEAR) * 10) / 10


class Geometry:
    """Where the ducts, rails and blocks fall on a backplane, and how much rail is left."""

    def __init__(self, plan, backplane=None):
        bp = backplane or plan.backplane
        self.backplane = bp
        self.W, self.H = library.number(bp, "Width (in)"), library.number(bp, "Height (in)")
        if not (self.W and self.H):
            raise ValueError(f"{bp or 'no backplane'}: no Width/Height in the part library")
        self.rows, self.cols, self.areas, self.mounts, self.problems = [], [], [], [], []
        rest = [0.0, 0.0, self.W, self.H - BOTTOM_EDGE]     # the backplane not yet cut into an area (LAY-010: clear of its bottom edge)
        for a in plan.areas:
            self._area(plan, a, _cut(rest, a["cut"]))
        first = self.areas[0]                    # the whole backplane, when the plan cuts no areas
        self.side, self.top, self.col_top = first["left"], first["top"], first["col_top"]
        self.between, self.col_width = first["between"], first["col_width"]
        self._wall_parts(plan)

    def _wall_parts(self, plan):
        """What a side-wall part (LAY-050) puts through its wall, against the bolted parts (LAY-051). Its body inside is
        a rectangle on the backplane's plane: its height, centred where the plan puts it, reaching in from the wall as far
        as its side view goes (the backplane taken as centred in the enclosure; depth is not modelled, so this errs safe).
        It keeps MOUNT_GAP from every bolted part and stays out of their clear space above and below (a drive's inlet and
        outlet). A part whose job is to move or pass air (Kind FAN, GRILLE, AIR CONDITIONER) may stand in another part's
        clear space beside it: that space is kept for air, and the fan is the air (Matt 2026-11-18)."""
        sides = getattr(plan, "side", ())
        size = _enclosure_size(getattr(plan, "enclosure", "") or "")
        if not sides or not size:
            return
        import enclosure                         # here, not at the top: enclosure imports what imports this module
        H, W = size[0], size[1]
        ox, oy = (W - self.W) / 2, (H - self.H) / 2
        for label, cats, which, v in sides:
            cat = cats[0]
            prof = enclosure._wall_profile(cat, "LEFT")
            reach = max(prof.x1, 0.0)
            if reach <= 0.005:
                continue
            h = prof.height
            u0, u1 = (-ox, -ox + reach) if which == "LEFT" else (self.W + ox - reach, self.W + ox)
            v0, v1 = v - h / 2 - oy, v + h / 2 - oy
            air = (library.get(cat, "Kind") or "").upper() in AIR_MOVERS
            name = f"{label} {cat} (through the {which.lower()} wall)"
            for m in self.mounts:
                mu0, mv0, mu1, mv1 = m["box"]
                c = m["clear"]
                gap = max(mu0 - u1, u0 - mu1, mv0 - v1, v0 - mv1)
                if gap + 0.005 < MOUNT_GAP:
                    self.problems.append(f"{name}: {max(gap, 0):.2f} in from {m['tag']} {m['cat']}, LAY-036 asks {MOUNT_GAP:g}")
                    continue
                zones = [((mu0, mv0 - c["ABOVE"], mu1, mv0), "above"), ((mu0, mv1, mu1, mv1 + c["BELOW"]), "below")]
                if not air:
                    zones += [((mu0 - c["LEFT"], mv0, mu0, mv1), "left of"), ((mu1, mv0, mu1 + c["RIGHT"], mv1), "right of")]
                for (zu0, zv0, zu1, zv1), side in zones:
                    if zu1 - zu0 > 0.005 and zv1 - zv0 > 0.005 and min(u1, zu1) - max(u0, zu0) > 0.005 \
                            and min(v1, zv1) - max(v0, zv0) > 0.005:
                        self.problems.append(f"{name}: in the clear space {side} {m['tag']} {m['cat']} (LAY-051)")

    def _area(self, plan, a, box):
        """Measure one area: its ducts, rows, columns and bolted parts, in backplane inches."""
        name = a["name"]
        u0, v0, u1, v1 = box
        side = plan.duct("SIDE", area=name)
        left, right = DUCT[plan.duct("LEFT", side, name)], DUCT[plan.duct("RIGHT", side, name)]
        top = DUCT[plan.duct("TOP", area=name)]
        iu0, iu1 = u0 + left, u1 - right         # between its side ducts
        y = v0 + top
        for i, row in enumerate(a["rows"], start=1):
            band = row_band(row)
            lengths = [block_length(b) for b in row]
            pin = getattr(plan, "rails", {}).get((name, i))
            if pin:                              # a rail where a built board has it (LAY-047), out of the area's flow
                v, pu0, pu1 = pin
                need, why = _pinned_need(row, lengths, pu0, pu1)
                self.rows.append({"top": v - band / 2, "v": v, "band": band, "under": 0.0, "rail": pu1 - pu0,
                                  "need": need, "free": pu1 - pu0 - need, "lengths": lengths,
                                  "u0": pu0 - pl.RAIL_END, "u1": pu1 + pl.RAIL_END, "bar_u": pu0, "area": name, "n": i,
                                  "card": 0, "pinned": True})
                if why:
                    self.problems.append(f"ROW {i}{' in ' + name if name else ''}: {why}")
                y = max(y, v + band / 2)
                continue
            under = DUCT[plan.duct(f"UNDER ROW {i}", area=name)]
            lead = sum(upright(pl._fp(c)).width + BAR_GAP for m_area, _, c, at_ in plan.mounts
                       if m_area == name and at_ == f"LEFT END OF ROW {i}")     # the rail starts after a bar at its left end
            rail = iu1 - iu0 - lead - 2 * pl.RAIL_END
            left_blocks = [L for L, b in zip(lengths, row) if not b["right"]]
            need = sum(lengths) + pl.RACK_GAP * max(len(left_blocks) - 1, 0)
            self.rows.append({"top": y, "v": y + band / 2, "band": band, "under": under, "rail": rail,
                              "need": need, "free": rail - need, "lengths": lengths, "u0": iu0 + lead, "u1": iu1,
                              "bar_u": iu0 + pl.RAIL_END,
                              "area": name, "n": i,
                              "card": next((pl._pitch(c) for b in row for _, cats in b["groups"] for c in cats
                                            if library.get(c, "Kind") in ("DI", "DO", "AI", "AO")), 0)})   # rail one more card takes
            y += band + under
        n = len(a["columns"])
        between = DUCT[plan.duct("BETWEEN", "3X4", name)]
        col_width = (iu1 - iu0 - (n - 1) * between) / n if n else 0
        for i, col in enumerate(a["columns"]):
            u = iu0 + col_width / 2 + i * (col_width + between)
            rail = v1 - y - COL_END
            need = COL_TOP + sum(block_of_strips(b) for b in col) + STRIP_GAP * max(len(col) - 1, 0)
            widest = max((pl.across(c, pl.shown(s[1], k)) for b in col for s in b for c, k in s[1]), default=0)
            self.cols.append({"u": u, "rail": rail, "need": need, "free": rail - need, "widest": widest,
                              "top": y, "bottom": v1, "width": col_width, "area": name, "n": i + 1})
        self.areas.append({"name": name, "box": box, "left": left, "right": right, "top": top, "inner": (iu0, iu1),
                           "col_top": y, "between": between, "col_width": col_width, "rows": len(a["rows"]),
                           "columns": n})
        self._mounts(plan, name, (iu0, y, iu1, v1), n)

    def _mounts(self, plan, name, space, columns):
        """Place the area's bolted parts in its free space (inside its ducts, under its rows): at "x, y" from the
        space's top-left, or packed left to right then onto a new line, each keeping the clear space the library
        records for it. What does not fit, overlaps or lacks its clearance goes in self.problems."""
        mine = [m for m in plan.mounts if m[0] == name]
        su0, sv0, su1, sv1 = space
        where = f" in {name}" if name else ""
        x = line_top = line_foot = below = None
        prev = 0.0
        put = []
        for _, tag, cat, at_ in mine:
            f, c = pl._fp(cat), library.clearances(cat)
            w, h = f.width, f.height
            room = {side: max(need, MOUNT_GAP) for side, need in c.items()}       # what packing leaves round it
            if library.get(cat, "Kind") in PUBLISHED and not text(library.get(cat, "Clearance (in)")):
                self.problems.append(f"{tag} {cat}: no clearance in the library. Its maker publishes one: read the "
                                     f"installation manual and enter it in Parts, Clearance (in), the manual and page in Notes")
            if at_ and (s := re.fullmatch(STANDS, at_)):          # upright at a row's start or a column's foot (LAY-046)
                f = upright(f)
                w, h, n = f.width, f.height, int(s.group(2))
                if s.group(1) == "LEFT END OF ROW":
                    r = next((r for r in self.rows if r["area"] == name and r["n"] == n), None)
                    if r is None:
                        self.problems.append(f"{tag} {cat}: Align {at_}: no row {n}{where}"); continue
                    u, v = r["bar_u"], r["v"] - h / 2
                    if h + 0.2 > r["band"]:
                        self.problems.append(f"{tag} {cat}: {h:.1f} in tall, row {n}{where} is {r['band']:.1f} in between its ducts")
                else:
                    col = next((c for c in self.cols if c["area"] == name and c["n"] == n), None)
                    if col is None:
                        self.problems.append(f"{tag} {cat}: Align {at_}: no column {n}{where}"); continue
                    u, v = col["u"] + RAIL_HALF + BAR_GAP, col["bottom"] - COL_END - h
                    if col["top"] + col["need"] + BAR_GAP > v:
                        self.problems.append(f"{tag} {cat}: column {n}{where} has {col['free']:.1f} in free at its foot, "
                                             f"the bar is {h:.1f} in tall")
                    if u + w > col["u"] + col["width"] / 2:
                        self.problems.append(f"{tag} {cat}: wider than the room beside column {n}'s rail")
                put.append({"area": name, "tag": tag, "cat": cat, "box": (u, v, u + w, v + h), "clear": c, "upright": True})
                continue
            if at_ and (s := re.fullmatch(PINNED_AT, at_.strip())):     # where a built board has it (LAY-047)
                if s.group(3):
                    f = upright(f)
                    w, h = f.width, f.height
                u, v = float(s.group(1)), float(s.group(2))
                put.append({"area": name, "tag": tag, "cat": cat, "box": (u, v, u + w, v + h), "clear": c,
                            "upright": bool(s.group(3)), "pinned": True})
                continue
            if at_:
                px, py = (float(v) for v in at_.split(","))
                u, v = su0 + px, sv0 + py
            elif columns:
                self.problems.append(f"{tag} {cat}: give Align \"x, y\": its area{where} has terminal columns, so it is not packed")
                continue
            else:
                if x is None:                    # the first line starts under the space's top edge
                    x, line_top, line_foot, below = su0, sv0, sv0, 0.0
                u = x + max(prev, room["LEFT"])
                if u + w + room["RIGHT"] > su1 and x > su0:     # no room left on this line: the next one
                    line_top, x, prev = line_foot + below, su0, 0.0
                    u = x + room["LEFT"]
                v = line_top + room["ABOVE"]
                x, prev = u + w, room["RIGHT"]
                line_foot, below = max(line_foot, v + h), max(below, room["BELOW"])
            put.append({"area": name, "tag": tag, "cat": cat, "box": (u, v, u + w, v + h), "clear": c})
        box_u0, box_v0, box_u1, box_v1 = next(a["box"] for a in self.areas if a["name"] == name)
        for m in put:
            if m.get("upright") and not m.get("pinned"):      # placed by the row or column it stands at, not in the free space
                continue
            u, v, u2, v2 = m["box"]
            c = m["clear"]
            if m.get("pinned"):                  # a pinned part: room to its area's edges and to the pinned ducts round it
                room = {"left": u - box_u0, "right": box_u1 - u2, "above": v - box_v0, "below": box_v1 - v2}
                for _, size, (du0, dv0, du1, dv1) in getattr(plan, "pinned", ()):
                    if du0 < u2 - 0.005 and du1 > u + 0.005 and dv0 < v2 - 0.005 and dv1 > v + 0.005:
                        self.problems.append(f"{m['tag']} {m['cat']}: on the {size} duct at {du0:g}, {dv0:g}")
                        continue
                    if du0 < u2 and du1 > u:                     # the duct is above or below it
                        if dv1 <= v + 0.005:
                            room["above"] = min(room["above"], v - dv1)
                        elif dv0 >= v2 - 0.005:
                            room["below"] = min(room["below"], dv0 - v2)
                    if dv0 < v2 and dv1 > v:                     # beside it
                        if du1 <= u + 0.005:
                            room["left"] = min(room["left"], u - du1)
                        elif du0 >= u2 - 0.005:
                            room["right"] = min(room["right"], du0 - u2)
                sides = [(k, room[k], c[k.upper()]) for k in ("left", "right", "above", "below")]
            else:
                sides = (("left", u - su0, c["LEFT"]), ("right", su1 - u2, c["RIGHT"]),
                         ("above", v - sv0, c["ABOVE"]), ("below", sv1 - v2, c["BELOW"]))
            for side, room, need in sides:
                if room < -0.005:
                    self.problems.append(f"{m['tag']} {m['cat']}: {-room:.2f} in outside its area{where} on the {side}")
                elif room + 0.005 < need:
                    self.problems.append(f"{m['tag']} {m['cat']}: {room:.2f} in clear {side}, the library asks {need:g}")
        for i, a in enumerate(put):
            for b in put[i + 1:]:
                if _gap(a, b) is not None:
                    self.problems.append(_gap(a, b))
        self.mounts += put

    def fits(self):
        return (all(r["free"] >= 0 for r in self.rows) and all(c["free"] >= 0 for c in self.cols)
                and all(c["widest"] <= c["width"] for c in self.cols) and not self.problems)


def block_starts(r, row, lengths):
    """Where each of a row's blocks starts along its rail (backplane inches): packed from the left end with RACK_GAP
    between blocks, or at its own "AT u" (LAY-047); RIGHT blocks packed against the right end."""
    starts, u = [None] * len(row), r["u0"] + pl.RAIL_END
    for i, (b, L) in enumerate(zip(row, lengths)):
        if b["right"]:
            continue
        if b.get("at") is not None:
            u = b["at"]
        starts[i] = u
        u += L + pl.RACK_GAP
    u = r["u1"] - pl.RAIL_END
    for i in reversed(range(len(row))):
        if row[i]["right"]:
            u -= lengths[i]
            starts[i] = u
    return starts


def _pinned_need(row, lengths, u0, u1):
    """(rail a pinned row's blocks take, problem or ""): its blocks may not overlap or run off the rail."""
    starts = block_starts({"u0": u0 - pl.RAIL_END, "u1": u1 + pl.RAIL_END}, row, lengths)
    spans = sorted((s, s + L) for s, L in zip(starts, lengths))
    if not spans:
        return 0.0, ""
    for (a0, a1), (b0, b1) in zip(spans, spans[1:]):
        if b0 < a1 - 0.005:
            return u1 - u0 + (a1 - b0), f"blocks overlap by {a1 - b0:.2f} in at {b0:.2f} in"
    if spans[0][0] < u0 - 0.005 or spans[-1][1] > u1 + 0.005:
        over = max(u0 - spans[0][0], 0) + max(spans[-1][1] - u1, 0)
        return u1 - u0 + over, f"parts run off the rail ({spans[0][0]:.2f} to {spans[-1][1]:.2f} in on a rail {u0:g} to {u1:g})"
    return sum(lengths), ""


def _cut(rest, cut):
    """Take an area off the uncut backplane (rest = [u0, v0, u1, v1], changed in place): its box."""
    u0, v0, u1, v1 = rest
    if not cut:
        rest[:] = [u1, v1, u1, v1]
        return u0, v0, u1, v1
    side, n = cut
    if side == "LEFT":
        rest[0] = min(u0 + n, u1)
        return u0, v0, rest[0], v1
    if side == "RIGHT":
        rest[2] = max(u1 - n, u0)
        return rest[2], v0, u1, v1
    if side == "TOP":
        rest[1] = min(v0 + n, v1)
        return u0, v0, u1, rest[1]
    rest[3] = max(v1 - n, v0)
    return u0, rest[3], u1, v1


def _gap(a, b):
    """The problem between two bolted parts, or None: they overlap, or stand closer than the clear space either
    asks on the side that faces the other."""
    au0, av0, au1, av1 = a["box"]
    bu0, bv0, bu1, bv1 = b["box"]
    across = min(au1, bu1) - max(au0, bu0)        # > 0: one is above the other
    down = min(av1, bv1) - max(av0, bv0)          # > 0: they are side by side
    names = f"{a['tag']} {a['cat']} and {b['tag']} {b['cat']}"
    if across > 0.005 and down > 0.005:
        return f"{names} overlap"
    if down > 0.005:
        left, right = (a, b) if au0 < bu0 else (b, a)
        gap, need = right["box"][0] - left["box"][2], max(left["clear"]["RIGHT"], right["clear"]["LEFT"])
    elif across > 0.005:
        upper, lower = (a, b) if av0 < bv0 else (b, a)
        gap, need = lower["box"][1] - upper["box"][3], max(upper["clear"]["BELOW"], lower["clear"]["ABOVE"])
    else:
        return None
    return f"{names}: {gap:.2f} in apart, the library asks {need:g}" if gap + 0.005 < need else None


def next_card(kind, points):
    """Rail one more card of a kind takes, butted onto a block of its kind: marker and terminals."""
    one = card_strip({"slot": 0, "kind": kind, "points": points})
    return block_of_strips([one, one]) - block_of_strips([one])


def report(plan, modules, geometry=None):
    g = geometry or Geometry(plan)
    out = [f"{plan.panel} on {g.backplane} ({g.W} x {g.H} in): {'fits' if g.fits() else 'DOES NOT FIT'}"]
    for i, r in enumerate(g.rows, start=1):
        cards = f", room for {int(r['free'] // r['card'])} more cards" if r["card"] and r["free"] > 0 else ""
        out.append(f"  row {i}: rail {r['rail']:.1f} in, parts {r['need']:.1f}, free {r['free']:.1f}{cards}"
                   f" (band {r['band']:.1f} in)")
    for m in g.mounts:
        u, v, u2, v2 = m["box"]
        out.append(f"  bolted: {m['tag']} {m['cat']} {u2 - u:.1f} x {v2 - v:.1f} in at {u:.1f}, {v:.1f}"
                   + (f" ({m['area']})" if m["area"] else ""))
    out += [f"  PROBLEM {p}" for p in g.problems]
    sizes = {k: next_card(k, p) for k, p in (("DI", 16), ("DO", 16), ("AI", 8))}
    for i, (c, col) in enumerate(zip(g.cols, plan.columns), start=1):
        kinds = sorted({s[0].split("-")[-1] for b in col for s in b if names.STRIP.fullmatch(s[0].upper())})
        room = ", ".join(f"{int(c['free'] // sizes[k])} {k}" for k in kinds if k in sizes and c["free"] > 0)
        side = (c["width"] - c["widest"]) / 2
        warn = ("" if side >= COL_SIDE else f"; strips overlap the duct ({c['widest']:.1f} in wide, column {c['width']:.1f})" if side < 0
                else f"; WARN {side:.2f} in a side to the duct, TAS draws 1.5 to 2.25 (LAY-038): widen the channel or say why not")
        out.append(f"  column {i}: rail {c['rail']:.1f} in, strips {c['need']:.1f}, free {c['free']:.1f}"
                   + (f", room for {room} more strips" if room else "") + warn)
    total = sum(r["rail"] for r in g.rows) + sum(c["rail"] for c in g.cols)
    free = sum(max(r["free"], 0) for r in g.rows) + sum(max(c["free"], 0) for c in g.cols)
    out.append(f"  DIN rail free overall: {free:.1f} of {total:.1f} in ({100 * free / total:.0f}%)")
    out += duct_fill(plan, modules)
    return out


WIRE, PAIR, FILL = 0.012, 0.05, 0.30     # sq in: a single field conductor, a shielded pair; the share of a side duct field wire may take (LAY-044)


def duct_fill(plan, modules):
    """The field wire the I/O brings against a side duct, as if it all left by one side (LAY-044): a line for the
    report, a WARN when it is over FILL of the duct's opening. An estimate from the point count, not a wire schedule."""
    singles = 2 * sum(m["points"] for m in modules if m["kind"] in ("DI", "DO"))
    pairs = sum(m["points"] for m in modules if m["kind"] in ("AI", "AO"))
    wire = singles * WIRE + pairs * PAIR
    sizes = {plan.duct(side, plan.duct("SIDE", area=a["name"]), a["name"]) for a in plan.areas for side in ("LEFT", "RIGHT")} - {"NONE"}
    if not wire or not sizes:
        return []
    small = min(sizes, key=lambda z: DUCT[z])
    room = FILL * (DUCT[small] - 0.25) * 4.0
    bigger = next((z for z in ("2X4", "3X4", "4X4") if FILL * (DUCT[z] - 0.25) * 4.0 >= wire), None)
    line = f"  field wire: about {wire:.1f} sq in ({singles} conductors, {pairs} shielded pairs); a {small} side duct takes {room:.1f}"
    if wire > room:
        line += f": WARN, over if it leaves by one side" + (f"; {bigger} takes it" if bigger else "; split it between sides or add a duct") + " (LAY-044)"
    return [line]


def candidates(plan):
    """Every Concept subpanel in the library, smallest first, measured with this plan."""
    subs = [c for c, p in library.parts().items() if text(p.get("Kind")) == "SUBPANEL" and re.fullmatch(r"CP\d{4}", c)]
    out = []
    for c in sorted(subs, key=lambda c: library.number(c, "Width (in)") * library.number(c, "Height (in)")):
        try:
            out.append((c, Geometry(plan, c)))
        except ValueError:
            continue
    return out


def side_runs(plan, g):
    """The side ducts as they are built: [u0, v0, u1, v1, size], a duct above another of the same size and place joined."""
    runs = []
    for a in g.areas:
        (u0, v0, u1, v1), (iu0, iu1), side = a["box"], a["inner"], plan.duct("SIDE", area=a["name"])
        for d in ([[u0, v0, iu0, v1, plan.duct("LEFT", side, a["name"])]] if a["left"] else []) +                  ([[iu1, v0, u1, v1, plan.duct("RIGHT", side, a["name"])]] if a["right"] else []):
            up = next((r for r in runs if r[0] == d[0] and r[2] == d[2] and r[4] == d[4] and abs(r[3] - d[1]) < 0.01), None)
            if up:
                up[3] = d[3]
            else:
                runs.append(d)
    return runs


def counts(plan):
    """Parts the plan puts on the subpanel, by catalog (the BOM's LAYOUT rule): end clamps, marker
    carriers, strip parts, one 2 m DIN rail per rail run (each row and each column), and one duct
    stick per duct run (two sides, the top, one under each row, one between columns), as the TAS
    BOMs count them."""
    n = Counter()
    n["0801733"] = len(plan.rows) + len(plan.columns)
    columns = {a["name"]: len(a["columns"]) for a in plan.areas}
    stacked = False
    if len(plan.areas) > 1:                      # side ducts one above another of one size are one duct, one stick (as drawn)
        try:
            for run in side_runs(plan, Geometry(plan)):
                n[DUCT_PART[run[4]]] += 1
            stacked = True
        except ValueError:
            pass
    for key, size in plan.ducts.items():
        area, _, name = key.rpartition(": ")
        if stacked and name in ("SIDE", "LEFT", "RIGHT"):
            continue
        if size != "NONE":                       # SIDE: both sides; UNDER ROW n, LEFT, RIGHT: one each
            n[DUCT_PART[size]] += {"SIDE": 2, "TOP": 1, "BETWEEN": max(columns.get(area, 0) - 1, 0)}.get(name, 1)
    for row in plan.rows:
        for b in row:
            if _future_block(b):
                continue
            groups = b["groups"]
            n.update(cats.chassis for _, cats in groups if getattr(cats, "chassis", None))    # the backplane a rack hangs on
            n["0800886"] += (2 if b.get("clamps", True) else 0) + \
                sum(1 for g in range(1, len(groups)) if groups[g - 1][1] and pl.on_edge(groups[g - 1][1][-1]))
            n["0803122"] += sum(1 for label, _ in groups if label)
    for col in plan.columns:
        for block in col:
            if _future_block(block):
                continue
            n["0800886"] += 2
            for _, parts, breaker in block:
                n["0803122"] += 1
                n["0800886"] += 1 if breaker and len(parts) > 1 else 0     # a clamp closes the breaker's terminals
                for c, k in parts:
                    n[c] += k       # a stacked device (STACK n) is drawn once a stack and bought k times
                if breaker:
                    n[breaker] += 1
    return n


def placed(plan, rack_rows):
    """Every catalog the plan puts in the panel: rows, rack, columns, door, inside, the backplane,
    the enclosure and the ducts."""
    out = {c for c, k in counts(plan).items() if k} | {c for _, c in rack_rows}      # a count of 0 places none
    out |= {c for row in plan.rows for b in row if not _future_block(b) for _, cats in b["groups"] for c in cats}
    out |= {c for _, cats, _ in plan.door + plan.inside + plan.top + plan.inner + getattr(plan, "bottom", []) for c in cats}
    out |= {c for _, cats, _, _ in getattr(plan, "side", ()) for c in cats}
    out |= {plan.inner_panel[0]} if plan.inner_panel else set()
    out |= {c for _, _, c, _ in plan.mounts}
    out |= {c for c in (plan.backplane, plan.enclosure) if c}
    out |= {DUCT_PART[size] for size in plan.ducts.values() if size != "NONE"}
    return out


def drawn_counts(plan, rack_rows):
    """Every part the plan draws, by catalog and count: what counts() has (clamps, markers, strip parts,
    rails, ducts), the parts on the rows and in the rack (a plug-in takes no rail but is in the rack),
    the door, inside and top parts, the backplane and the enclosure."""
    n = counts(plan)
    rack = {c for _, c in rack_rows}
    for row in plan.rows:
        for b in row:
            if _future_block(b):
                continue
            for _, cats in b["groups"]:
                n.update(c for c in cats if c not in rack)      # the rack's parts are counted from the Rack tab
                if isinstance(cats, Stacked):                   # a stack is drawn once and bought k times
                    n[cats[0]] += cats.bought - len(cats)
    n.update(c for _, c in rack_rows)
    for _, cats, _ in plan.door + plan.inside + plan.top + plan.inner + getattr(plan, "bottom", []):
        n.update(cats)
    for _, cats, _, _ in getattr(plan, "side", ()):
        n.update(cats)
    if plan.inner_panel:
        n.update([plan.inner_panel[0]])
    n.update(c for _, _, c, _ in plan.mounts)
    n.update(c for c in (plan.backplane, plan.enclosure) if c)
    return n


def _maker(name):
    """A maker's name compared loosely: case, hyphens and spacing aside (ALLEN-BRADLEY = Allen Bradley)."""
    return " ".join(str(name).upper().replace("-", " ").split())


def bom_agrees(plan, rack_rows, bom):
    """Problems between the plan and the BOM, both ways: a part bought but not placed (so not drawn,
    and not powered), or placed but not bought; and, for a part whose BOM line is a Rule from the I/O
    (terminals, relays), a count drawn that is not the count bought (DRW-019)."""
    where = {c for c in placed(plan, rack_rows) if library.get(c, "Kind") != "HOLE"}   # a hole TAS cuts is not bought
    out = []
    for r in bom:
        cat = r["Catalog"]
        kind = library.get(cat, "Kind")
        if not kind:
            out.append(f"PART  BOM item {r['Item']} {cat}: not in the part library (Library/Parts.xlsx)")
        elif cat not in where and "NONE" not in library.zones(cat):     # NONE: the plan never places it (Parts Placement)
            out.append(f"PART  BOM item {r['Item']} {cat} ({kind.lower()}): on the BOM, not placed in the layout plan")
        maker = library.get(cat, "Mfg")     # a line edited in place keeps the old part's maker (Ranchland BPVFD rev 19)
        if kind and maker and r.get("Mfg") and _maker(r["Mfg"]) != _maker(maker):
            out.append(f"PART  BOM item {r['Item']} {cat}: maker {r['Mfg']}, the part library has {maker}")
    on_bom = {r["Catalog"] for r in bom}
    on_bom |= set(library.included(on_bom))        # a kit's handle is bought inside the kit (ASM-001)
    for cat in sorted(where - on_bom):
        out.append(f"PART  {cat}: placed in the layout plan, not on the BOM")
    drawn = drawn_counts(plan, rack_rows)  # DRW-019: what the plan draws, against what the BOM buys
    bought = Counter()
    for r in bom:
        bought[r["Catalog"]] += r["Qty"]
    items = {r["Catalog"]: r for r in reversed(bom)}
    for cat in sorted(bought):
        if cat not in drawn:
            continue
        rule = items[cat].get("Rule") or ""
        # DRW-020: relays carry 10% loose spares, bought and not drawn; every other part is bought as drawn
        want = math.ceil(drawn[cat] * 1.1) if library.get(cat, "Kind") == "RELAY" and "1.1" in rule else drawn[cat]
        if want != bought[cat]:
            out.append(f"COUNT {cat}: BOM item {items[cat]['Item']} buys {bought[cat]}"
                       + (f" ({rule})" if rule else "") + f", the SUB sheet draws {drawn[cat]}")
    return out


# ---------------------------------------------------------------- drawing
LABEL_MARGIN = 1.0      # pt: a marker's name keeps this clear of each end of its carrier


CALLOUT_TEXT = 6.5     # pt: Titan's group names are 7.3 on its sheet


def _callouts(sh, callouts, targets, left, right, K):
    """The few words beside the backplane that name its major groups, as TAS's Titan SUB sheet has them (DRW-036):
    the words stand above their group, a short level stub leaves them, and the leader slopes down to a small
    arrowhead that stops in the open space beside the group, clear of the part. left, right: the backplane's edges
    on the sheet."""
    ts, gap = CALLOUT_TEXT, 1.25 * CALLOUT_TEXT
    drop, short = 2.4 * K, max(3.0, 0.35 * K)          # how far above its group the words stand; the tip's distance from the part
    put = {"LEFT": [], "RIGHT": []}
    for name, words, align in callouts:
        box = targets.get(name)
        if not box:
            print(f"CALLOUT {name}: nothing of that name on the subpanel (a row group's or strip's name, RACK n, ROW n or COLUMN n)")
            continue
        above = "ABOVE" in align
        side = align.replace("ABOVE", "").strip() or ("LEFT" if (box[0] + box[2]) / 2 < (left + right) / 2 else "RIGHT")
        tip = (box[0] - short if side == "LEFT" else box[2] + short, box[1] + 0.3 * (box[3] - box[1]))
        if above:                                # the arrow stops over the group, so the leader passes over what is beside it,
            tip = ((box[0] + box[2]) / 2, box[1] - short - 2.0 * CALLOUT_TEXT)     # and over the tag written above it
        elif len(box) > 4:                         # a group joined to others has no open space beside it: the tip on the group
            tip = ((box[0] + box[2]) / 2, box[1] + 0.3 * (box[3] - box[1]))
        put[side].append((tip[1] - drop, words.split(" / "), tip))
    for side, group in put.items():
        x = left - 0.9 * K - 30.0 if side == "LEFT" else right + 3.4 * K + 12.0
        sgn = 1 if side == "LEFT" else -1
        group = sorted(group, key=lambda t: t[0])
        order = list(range(len(group)))          # which callout takes each slot down the margin
        for _ in range(len(group) ** 2):         # two leaders that cross swap their slots, until none does (Matt 2026-11-14:
            slots = _slots([group[i] for i in order], gap)       # "some of the labels had arrow lines that crossed")
            legs = [((x + sgn * 16.0, top + gap * len(group[i][1]) / 2 - 0.15 * ts), group[i][2]) for i, top in zip(order, slots)]
            pair = next(((a, b) for a in range(len(legs)) for b in range(a + 1, len(legs)) if _cross(*legs[a], *legs[b])), None)
            if pair is None:
                break
            order[pair[0]], order[pair[1]] = order[pair[1]], order[pair[0]]
        for i, top in zip(order, _slots([group[i] for i in order], gap)):
            _, lines, tip = group[i]
            h = gap * len(lines)
            for j, line in enumerate(lines):
                sh.text(line, x, top + j * gap, size=ts, align="r" if side == "LEFT" else "l")
            mid = top + h / 2 - 0.15 * ts
            knee = (x + sgn * 16.0, mid)
            sh.line(pl.P(x + sgn * 4.0, mid), pl.P(*knee), pl.P(*tip))
            dx, dy = tip[0] - knee[0], tip[1] - knee[1]
            n = (dx * dx + dy * dy) ** 0.5 or 1.0
            ux, uy = dx / n, dy / n                    # a small filled head, 4.5 pt long
            bx, by = tip[0] - 4.5 * ux, tip[1] - 4.5 * uy
            sh.shape.draw_polyline([tip, (bx - 1.4 * uy, by + 1.4 * ux), (bx + 1.4 * uy, by - 1.4 * ux), tip])
            sh.shape.finish(color=(0, 0, 0), fill=(0, 0, 0), width=0.3)


def _slots(group, gap):
    """The tops of the callouts' words down one margin, in the order given: each as near its own height as the one
    above it lets it be."""
    out, y_free = [], -1e9
    for y, lines, _ in group:
        h = gap * len(lines)
        top = max(y - h / 2, y_free)
        y_free = top + h + 0.6 * gap
        out.append(top)
    return out


def _cross(a0, a1, b0, b1):
    """True when segment a0-a1 crosses segment b0-b1 (touching ends do not count)."""
    def turn(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    d1, d2, d3, d4 = turn(b0, b1, a0), turn(b0, b1, a1), turn(a0, a1, b0), turn(a0, a1, b1)
    return d1 * d2 < 0 and d3 * d4 < 0


def fit_label(sh, text, size, room):
    """The size a marker's name is written at: the usual one, shrunk until it fits its carrier (room, pt, along the
    text) with LABEL_MARGIN each end (DRW-004: qc.marker_labels)."""
    w = sh.width(text, size)
    return size if w <= room - 2 * LABEL_MARGIN else size * (room - 2 * LABEL_MARGIN) / w


RAIL_TEXT = 4.86            # pt: the TAS rail length labels (27.69") are this size


def rail_label(sh, ink, kind, box, inches, keep=0):
    """Write a DIN rail's length (27.69") beside the rail at its top end (a row: above its left end; a column: beside its
    top, turned upright as TAS turns it) on the nearest place clear of line work, as the Main Pump sheets of the TAS packages
    do (DRW-006). box: the rail's drawn rectangle. keep: pt left free at a row's left end before the text, where an
    upright ground bar standing there takes its balloon (LAY-046). True when it found a place."""
    text = f'{inches:.2f}"'
    ts = RAIL_TEXT * min(1.0, pl.SCALE / 0.125)       # no larger against the parts than on a 1/8" sheet
    w, h = sh.width(text, ts), 0.8 * ts
    x0, y0, x1, y1 = box
    row = kind == "row"
    bw, bh = (w, h) if row else (h, w)
    best = None
    for side in (-1, 1):                              # above a row, else below it; left of a column, else right of it
        for dx in range(int(keep) if row else 0, int((x1 - x0) - bw) if row else 40, 1 if not row else 2):
            for dy in range(0, 40 if row else int((y1 - y0) - bh), 1):
                bx = x0 + 1 + dx if row else (x1 + 1 + dx if side > 0 else x0 - 1 - dx - bw)
                by = (y0 - 1 - dy - bh if side < 0 else y1 + 1 + dy) if row else y0 + 1 + dy
                d = dx * dx + dy * dy
                if best and d >= best[0]:
                    continue
                if not clear.box_hits(ink, bx, by, bx + bw, by + bh, pad=1.0, fills=True) and not any(
                        bx < b[2] and bx + bw > b[0] and by < b[3] + v and by + bh > b[1] - v
                        for b, v in [(r, 0) for r in pl.RESERVED] + [(p[1], 4 if p[2] else 0) for p in pl.PARTS]):
                    best = (d, bx, by)       # nor on a rack's slot lettering (R0/S0) or inside a part: the 35.44" sat on the E1240s (Payzone 2026-12-03)
        if best:
            break
    if not best:
        return False
    _, bx, by = best
    if row:
        sh.text(text, bx, by, size=ts)
    else:
        sh.vtext(text, bx, by + bh / 2, size=ts)
    # balloons and leaders keep off the text's full glyph box (one text size deep, as the PDF reports it and qc reads
    # it), not the 0.8 size searched for above: a leader 0.4 pt under the shorter box cut the 24.21" (Ranchland ASP rev 42)
    pl.RESERVED.append((bx, by, bx + bw, by + ts) if row else (bx, by, bx + ts, by + bh))
    return True


def bare_rail(rails, parts, least=0.0):
    """The longest stretch of DIN rail with no part on it, over every rail: (kind, box of the stretch on the sheet) or None.
    rails: [(kind, box, inches)] as draw collects them, parts: [(BOM item, outline, in the rack)] of the parts drawn
    (panel_layouts.PARTS). A stretch shorter than `least` pt has no room for a balloon."""
    best = None
    for kind, (rx0, ry0, rx1, ry1), _ in rails:
        row = kind == "row"
        lo, hi = (rx0, rx1) if row else (ry0, ry1)
        spans = sorted((max(b[0], rx0), min(b[2], rx1)) if row else (max(b[1], ry0), min(b[3], ry1))
                       for _, b, _ in parts if b[0] < rx1 and b[2] > rx0 and b[1] < ry1 and b[3] > ry0)
        at_ = lo
        for a, b in spans + [(hi, hi)]:
            if a - at_ >= least and (best is None or a - at_ > best[0]):
                best = (a - at_, kind, (at_, ry0, a, ry1) if row else (rx0, at_, rx1, a))
            at_ = max(at_, b)
    return best[1:] if best else None


def draw(sh, plan, items, rail_lengths=True):
    pl.RACK_SLOTS = plan.rack_slots              # the rack's labels carry its real slot numbers
    pl.PLUGINS = plan.plugins                    # listed under the rack (DRW-005)
    pl.start_balloons()                          # balloons wait for the finished sheet, then take clear space (DRW-022)
    g = Geometry(plan)
    W, H = g.W, g.H
    scales = ([(0.5, '1/2" = 1"'), (0.375, '3/8" = 1"')] if getattr(plan, "rails", None) else []) + SCALES   # a compact board drawn large (LAY-048)
    scale, scale_text = next(((s, t) for s, t in scales if W * 72 * s <= 1000 and H * 72 * s <= 630), SCALES[-1])
    pl.set_scale(scale)
    pl.BALLOON_R = max(3.0, min(6.5, 0.4 * 72 * scale))      # about 0.8 in across at the sheet's scale, as Titan's (DRW-022): 6.5 pt at 1/4", 3.6 at 1/8"
    K = pl.K
    X0, Y0 = (1224 - W * K) / 2, max(64.0, 1.3 * K + 40.0)      # room above for the width dimension at any scale

    def at(u, v):
        return X0 + u * K, Y0 + v * K

    if library.footprint(plan.backplane):
        pl._fp(plan.backplane).draw(sh, *at(W / 2, H / 2), scale, anchor="center")      # by its outline: Hoffman's has a 0.2 in flange, Saginaw's has none
    else:
        sh.rect(*at(-0.197, -0.197), *at(W + 0.197, H + 0.197))
        sh.rect(*at(0, 0), *at(W, H))
    pl.balloon(sh, *at(W + 0.75, 1.0), items.get(plan.backplane), outside=True,
               box=(*at(0, 0), *at(W, H)), axis="beside")                                          # beside the backplane, as TAS

    sh.flush()
    backplane_ink = clear.Ink(sh.page)              # the backplane's own lines (its mounting holes and slots): a duct's name keeps clear of them

    def duct(u0, v0, u1, v1, size):
        x0, y0 = at(u0, v0)
        x1, y1 = at(u1, v1)
        sh.rect(x0, y0, x1, y1)
        label, ts = f"WIREWAY {size}", min(7.77, 7.77 * scale / 0.25)
        w, flat = sh.width(label, ts), x1 - x0 > y1 - y0
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        room = int(((x1 - x0) if flat else (y1 - y0)) / 2 - w / 2 - 2.0)
        spot = lambda d: ((cx + d - w / 2, cy - ts * 0.45, cx + d + w / 2, cy - ts * 0.45 + 0.8 * ts) if flat
                          else (cx - ts * 0.39, cy + d - w / 2, cx - ts * 0.39 + 0.8 * ts, cy + d + w / 2))
        # the middle of the duct, else the nearest place along it clear of the backplane's ink (DRW-024)
        d = next((d for d in sorted(range(-room, room + 1), key=abs)
                  if not clear.box_hits(backplane_ink, *spot(d), pad=1.0)), 0)
        box = spot(d)
        if flat:
            sh.text(label, cx + d, cy - ts * 0.45, size=ts, align="c")
        else:
            sh.vtext(label, cx - ts * 0.39, cy + d, size=ts)
        pl.RESERVED.append(box)

    s, t = g.side, g.top
    runs = side_runs(plan, g)                    # side ducts: one above another of one size are one duct, drawn once
    starts = {(r[0], r[1]): r for r in runs}
    for a in g.areas:                            # each area's own ducts: sides, top, under each row, between columns
        name = a["name"]
        u0, v0, u1, v1 = a["box"]
        iu0, iu1 = a["inner"]
        side = plan.duct("SIDE", area=name)
        if a["left"] and (u0, v0) in starts:
            duct(*starts[(u0, v0)])
        if a["right"] and (iu1, v0) in starts:
            duct(*starts[(iu1, v0)])
        if a["top"]:
            duct(iu0, v0, iu1, v0 + a["top"], plan.duct("TOP", area=name))
        for r in (r for r in g.rows if r["area"] == name and r["under"]):
            duct(iu0, r["top"] + r["band"], iu1, r["top"] + r["band"] + r["under"],
                 plan.duct(f"UNDER ROW {r['n']}", area=name))
        for i in range(1, a["columns"]):
            u = iu0 + i * a["col_width"] + (i - 1) * a["between"]
            duct(u, a["col_top"], u + a["between"], v1, plan.duct("BETWEEN", "3X4", name))
    ballooned = set()
    for _, size, (du0, dv0, du1, dv1) in getattr(plan, "pinned", ()):        # ducts where a built board has them (LAY-047)
        duct(du0, dv0, du1, dv1, size)
        if size not in ballooned:                # one balloon for each size, on its first duct, as TAS's sheets
            ballooned.add(size)
            flat = du1 - du0 > dv1 - dv0
            pl.balloon(sh, *at((du0 + du1) / 2 + (4.0 if flat else 0.0), (dv0 + dv1) / 2 + (0.0 if flat else 4.0)),
                       items.get(DUCT_PART[size]), inside_ok=True, box=(*at(du0, dv0), *at(du1, dv1)))
    pl.balloon(sh, *at(s / 2, g.col_top + 1.0), items.get(DUCT_PART.get(plan.duct("SIDE", area=g.areas[0]["name"]))), inside_ok=True,
               box=(*at(0, 0), *at(s, H)))
    if g.rows and not g.rows[0].get("pinned"):     # a pinned row has no duct under it: its ducts are pinned too
        r = g.rows[0]
        pl.balloon(sh, *at(W / 2 + 4.0, r["top"] + r["band"] + r["under"] / 2),
                   items.get(DUCT_PART.get(plan.duct("UNDER ROW 1", area=g.areas[0]["name"]))), inside_ok=True,
                   box=(*at(s, r["top"] + r["band"]), *at(W - s, r["top"] + r["band"] + r["under"])))

    labels, strip_labels, rails, futures = [], [], [], []
    targets = {}                                 # what a CALLOUT may point at: its outline on the sheet
    named = {name for name, _, _ in getattr(plan, "callouts", ())}
    quiet = bool(named)                          # with callouts, balloons stay on the minor parts only (DRW-036)

    def target(b, n, u, L, r):
        """Record a row block's outline under its names; True when a callout names it (it then carries no balloon)."""
        box = (*at(u, r["top"] + 0.3), *at(u + L, r["top"] + r["band"] - 0.3))
        keys = [f"ROW {n}"]
        groups = b["groups"]
        for i, (label, cats) in enumerate(groups):
            if isinstance(cats, pl.RackRun):
                keys += [f"RACK {cats.rack}"] + (["RACK"] if "RACK" not in targets else [])
            elif label and len(groups) > 1:      # a group joined to others: its own stretch of the block, so a callout
                ends = [pl._block(None, at, r["v"], u, groups[:k], {}, None, clamps=b.get("clamps", True))
                        for k in (i, i + 1)]     # lands on it and not on the block's end
                g0 = ends[0] if i else u
                targets.setdefault(label.upper(), (*at(g0, r["top"] + 0.3), *at(ends[1], r["top"] + r["band"] - 0.3), "on"))
                keys.append(label.upper())
            elif label:
                keys.append(label.upper())
        for k in keys:
            targets.setdefault(k, box)
        return any(k in named for k in keys if not k.startswith("ROW ")) and any(isinstance(c, pl.RackRun) for _, c in b["groups"])
    for r, row in zip(g.rows, plan.rows):
        x0, y = at(r["u0"] + 0.3, r["v"])
        x1, _ = at(r["u1"] - 0.3, r["v"])
        sh.rect(x0, y - 0.689 * K, x1, y + 0.689 * K)
        rails.append(("row", (x0, y - 0.689 * K, x1, y + 0.689 * K), (x1 - x0) / K))
        starts = block_starts(r, row, r["lengths"])
        for b, L, u in zip(row, r["lengths"], starts):
            if b["right"]:
                continue
            fut = _future_block(b)
            hush = target(b, r["n"], u, L, r)
            pl.MUTE = hush
            pl._block(sh, at, r["v"], u, b["groups"], {} if fut else items, [] if fut else labels,
                      clamps=b.get("clamps", True))
            pl.MUTE = False
            if fut:
                futures.append((*at(u - 0.3, r["top"] + 0.15), *at(u + L + 0.3, r["top"] + r["band"] - 0.15)))
        for b, L, u in reversed(list(zip(row, r["lengths"], starts))):
            if b["right"]:
                fut = _future_block(b)
                hush = target(b, r["n"], u, L, r)
                pl.MUTE = hush
                pl._block(sh, at, r["v"], u, b["groups"], {} if fut else items, [] if fut else labels,
                          clamps=b.get("clamps", True))
                pl.MUTE = False
                if fut:
                    futures.append((*at(u - 0.3, r["top"] + 0.15), *at(u + L + 0.3, r["top"] + r["band"] - 0.15)))
    for c, col in zip(g.cols, plan.columns):
        x, y0 = at(c["u"], c["top"])
        _, y1 = at(c["u"], c["bottom"] - COL_END + 0.4)
        sh.rect(x - 0.689 * K, y0, x + 0.689 * K, y1)
        rails.append(("col", (x - 0.689 * K, y0, x + 0.689 * K, y1), (y1 - y0) / K))
        v = c["top"] + COL_TOP
        for block in col:
            fut = _future_block(block)
            pl.MUTE = quiet
            v1_ = pl._strip_block(sh, at, c["u"], v, block, {} if fut else items, None if fut else strip_labels)
            pl.MUTE = False
            if fut:
                half = max(max((pl.across(c_, pl.shown(s_[1], k_)) for s_ in block for c_, k_ in s_[1]), default=2.0) / 2 + 0.7, 1.7)
                futures.append((*at(c["u"] - half, v - 0.45), *at(c["u"] + half, v1_ + 0.45)))      # well clear of the strips
                targets.setdefault(block[0][0].upper(), futures[-1])
            v = v1_ + STRIP_GAP
    sh.flush()
    for x0, y0, x1, y1 in futures:                  # space kept, not bought: a light hatch over the parts and the one word (LAY-043)
        step = 0.6 * K
        d = -(y1 - y0)
        while d < x1 - x0:
            a, b_ = max(d, 0.0), min(d + (y1 - y0), x1 - x0)
            sh.shape.draw_line((x0 + a, y0 + (a - d)), (x0 + b_, y0 + (b_ - d)))
            d += step
        sh.shape.finish(color=(0.45, 0.45, 0.45), width=0.3, closePath=False)
        sh.shape.draw_rect(pl.fitz.Rect(x0, y0, x1, y1))
        sh.shape.finish(color=(0, 0, 0), width=0.5, dashes="[4.5 2.25] 0")
        ts = min(7.77, 7.77 * scale / 0.25)
        w = sh.width("FUTURE", ts)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        sh.shape.draw_rect(pl.fitz.Rect(cx - w / 2 - 2, cy - ts * 0.6, cx + w / 2 + 2, cy + ts * 0.6))
        sh.shape.finish(color=(1, 1, 1), fill=(1, 1, 1), width=0)
        sh.flush()                                  # the word over its white ground
        sh.text("FUTURE", cx, cy - ts * 0.45, size=ts, align="c")
        pl.RESERVED.append((x0, y0, x1, y1))
    mount_tags, bars = [], []
    for m in g.mounts:                              # the bolted parts, each by its outline, its tag over it (LAY-023)
        u0, v0, u1, v1 = m["box"]
        f = upright(pl._fp(m["cat"])) if m.get("upright") else pl._fp(m["cat"])
        box = f.draw(sh, *at((u0 + u1) / 2, (v0 + v1) / 2), scale, anchor="center", wipe=True)
        pl.note(items, m["cat"], box)
        mount_tags.append((m["tag"], (box[0] + box[2]) / 2, box[1], box[3] if m.get("upright") else None))
        if m.get("upright"):
            bars.append(box)
        targets.setdefault(str(m["tag"]).upper(), box)                 # a bolted part is pointed at by its tag
        pl.balloon(sh, box[2] + pl.BALLOON_R + 3.0, (box[1] + box[3]) / 2, items.get(m["cat"]), box=box, axis="beside")
    sh.flush()                                      # marker labels over the parts' wipes
    for tag, x, y, foot in mount_tags:
        ts = min(7.77, 7.77 * scale / 0.25)          # as a duct's name
        if foot is not None:                        # an upright bar is lettered under its foot, clear of the rail's length
            y = foot + 1.55 * ts
        sh.text(tag, x, y - 1.25 * ts, size=ts, align="c")      # clear above the part's outline, as TAS letters PDB1, GNDLUG1, LR1
        w = sh.width(tag, ts)
        pl.RESERVED.append((x - w / 2, y - 1.3 * ts, x + w / 2, y - 0.3 * ts))
    for label, x, y, box in labels:                  # a name fits its carrier: shrunk as TAS does ("INCOMING 120VAC" in 3.04 pt)
        size = fit_label(sh, label, 3.5 * scale / 0.25, box[3] - box[1])
        sh.vtext(label, x - 1.4 * scale / 0.25, y, size=size)
        w = sh.width(label, size)
        pl.LABELS.append((label, (x - 1.4 * scale / 0.25, y - w / 2, x - 1.4 * scale / 0.25 + 0.72 * size, y + w / 2), box))
    for label, x, y, box in strip_labels:
        size = fit_label(sh, label, 3.5 * scale / 0.25, box[2] - box[0])
        sh.text(label, x, y - 0.5 * size, size=size, align="c")
        w = sh.width(label, size)
        pl.LABELS.append((label, (x - w / 2, y - 0.5 * size, x + w / 2, y + 0.22 * size), box))

    ink = clear.Ink(sh.page)
    for kind, box, inches in rails if rail_lengths else ():      # each DIN rail's length, where the shop reads it (DRW-006)
        stands = kind == "row" and any(box[0] - 12 <= b[2] <= box[0] + 1 and b[1] < box[3] and b[3] > box[1] for b in bars)
        if not rail_label(sh, ink, kind, box, inches, keep=2 * pl.BALLOON_R + 4 if stands else 0):
            print(f"{plan.panel}: no clear place for the {inches:.2f} in rail's length on the SUB sheet")

    bare = bare_rail(rails, pl.PARTS, 2 * pl.BALLOON_R + 4.0)      # the DIN rail's balloon, on its longest bare stretch, as TAS does (DRW-019)
    if bare:
        row = bare[0] == "row"
        x0_, y0_, x1_, y1_ = bare[1]
        pl.balloon(sh, (x0_ + x1_) / 2 if row else x1_ + pl.BALLOON_R + 4.0, y0_ - pl.BALLOON_R - 4.0 if row else (y0_ + y1_) / 2,
                   items.get("0801733"), box=bare[1], axis="above" if row else "beside")

    for label, _, _, box in strip_labels:           # a strip is pointed at by its marker; drawn before the balloons, which then keep off the leaders
        targets.setdefault(label.upper(), (box[0] - 0.9 * K, box[1], box[2] + 0.9 * K, box[3] + 1.2 * K))   # out to the terminals' ends
    for c in g.cols:
        targets.setdefault(f"COLUMN {c['n']}", (*at(c["u"] - 1.0, c["top"] + 0.5), *at(c["u"] + 1.0, c["top"] + 2.5)))
    _callouts(sh, getattr(plan, "callouts", ()), targets, at(0, 0)[0], at(W, 0)[0], K)
    sh.flush()
    pl._dim_h(sh, *at(-0.197, -1.3), W + 0.394, pl._frac(W))
    pl._dim_v(sh, *at(W + 1.8, -0.197), H + 0.394, pl._frac(H))      # drawn before the balloons, which keep off them
    sh.flush()
    m = 1.6 if getattr(plan, "rails", None) else 0.0      # a pinned compact board (LAY-048) has no clear plate left:
    stuck = pl.place_balloons(sh, (*at(-m, -m), *at(W + m, H + m)))      # its balloons may stand round it, with leaders
    pl.BALLOON_R = 6.5
    if stuck:
        print(f"{plan.panel}: no clear space for balloon(s) {', '.join(map(str, stuck))} on the SUB sheet")
    sh.text(scale_text, 963.0, 765.5, size=5.6, align="c")                # title block SCALE box, centred in the cell (936.1 to 989.9)


def _enclosure_size(catalog):
    """Height, width, depth of an enclosure from its catalog number (enclosure._size), or None."""
    m = re.search(r"(\d{2})[A-Z]*(\d{2})(\d{2})", catalog)
    return tuple(int(g) for g in m.groups()) if m else None
