"""QC a drawing package against the TAS standards, from the PDF alone: works on any TAS package,
generated here or drawn by the CAD department.

    python generator/qc.py "<package>.pdf" [--json]

Each check enforces one standards entry and is named by it (DRW-012, LAY-015). A failure is an
error when the entry is a Rule and a warning when it is a Guideline, read from the entry itself
in standards/*.md, so a change of status there changes the check. A new standard that can be
checked from the drawing adds a function to CHECKS.

What it reads: the title block of every sheet, the TOC, the BOM table, balloons (numbered circles
on ENC, SUB and RACK; on a generated package also the balloon map the build embeds, for level), the rack and subpanel labels, and on each I/O sheet every channel (by its
R00:S01:CH00 label), the point text beside it and the ink in its device zone. The wiring checks
(references, wire numbers, fuses, relays, power) are erc.check_package, with the cards read from
the I/O sheets. Positions follow the TAS sheet template, which the CAD department's packages and
the generated ones share.

Exit status 1 when there are errors.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).parent))
import balloons as clear  # noqa: E402
import settings  # noqa: E402
import erc  # noqa: E402

HYPHENS = {0x2010: 45, 0x2011: 45, 0xAD: 45}
STANDARDS = settings.STANDARDS
NAME = re.compile(r"^(TAS-[A-Z0-9-]+)-([A-Z0-9]+)$")
CHANNEL = re.compile(r"^R(\d+):S(\d+):CH(\d+)$")
KIND = {"4": "DI", "5": "DO", "6": "AI", "7": "AO"}
# device zone per kind, relative to the channel label's line (the TAS I/O sheet template): x range,
# and y range from the label's centre
ZONE = {"DI": ((300, 350), (-26.4, -8)), "DO": ((745, 830), (-20, 20)),
        "AI": ((236, 292), (-34, 40)), "AO": ((925, 992), (-20, 42))}


# ---------------------------------------------------------------- reading the package
class Page:
    def __init__(self, page, index):
        self.index = index
        self.words = [(w[0], w[1], w[2], w[3], w[4].translate(HYPHENS)) for w in page.get_text("words")]
        tb = lambda x0, x1, y0, y1: [w for w in self.words if x0 <= w[0] < x1 and y0 <= w[1] < y1]
        name = [w[4] for w in tb(1030, 1224, 755, 775)]
        self.name = name[-1] if name else ""         # what the DRAWING NAME cell holds, read or not
        m = NAME.match(name[-1]) if name else None
        self.prefix, self.code = (m.group(1), m.group(2)) if m else ("", "?")
        self.lines = [" ".join(w[4] for w in sorted(ws)) for ws in _rows(tb(955, 1210, 698, 750))]
        m = re.search(r"(\d+)\s*OF\s*(\d+)", " ".join(w[4] for w in sorted(tb(985, 1036, 755, 775))
                                                         if not w[4].startswith("TAS")))
        self.number, self.total = (int(m.group(1)), int(m.group(2))) if m else (None, None)
        self.job = " ".join(w[4] for w in tb(300, 372, 758, 775) if re.fullmatch(r"[A-Z]?\d{4,}", w[4]))
        self.status = " ".join(w[4] for w in sorted(tb(20, 240, 758, 780)))
        self.revisions = [" ".join(w[4] for w in sorted(ws)) for ws in _rows(tb(478, 800, 708, 762))]
        self.page = page

    @property
    def title(self):
        return self.lines[-1] if self.lines else ""

    def drawn(self):
        """Line work as small boxes, and circles as (centre, radius)."""
        if not hasattr(self, "_ink"):
            self._ink, self._circles = [], []
            for d in self.page.get_drawings():
                items = d["items"]
                r = d["rect"]
                if items and all(it[0] == "c" for it in items) and abs(r.width - r.height) < 1.0:
                    self._circles.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2, r.width / 2))
                for it in items:
                    pts = [p for p in it[1:] if isinstance(p, fitz.Point)]
                    if it[0] == "re":
                        pts = [it[1].tl, it[1].br]
                    if pts:
                        self._ink.append((min(p.x for p in pts), min(p.y for p in pts),
                                          max(p.x for p in pts), max(p.y for p in pts)))
        return self._ink, self._circles


def _rows(words, tol=3.0):
    out = []
    for w in sorted(words, key=lambda w: w[1]):
        if out and abs(out[-1][0][1] - w[1]) <= tol:
            out[-1].append(w)
        else:
            out.append([w])
    return out


def read(pdf):
    doc = fitz.open(pdf)
    pages = []
    for i in range(len(doc)):
        page = doc[i]
        if page.rotation:                       # AutoCAD plots are stored rotated: read them upright
            one = fitz.open()
            one.insert_pdf(doc, from_page=i, to_page=i)
            page = one[0]
            page.remove_rotation()
        pages.append(Page(page, i + 1))
    return pages


def levels():
    """Standard ID -> 'error' (Rule) or 'warning' (Guideline), from the entries themselves."""
    out = {}
    for f in STANDARDS.glob("*.md"):
        lines = f.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            m = re.match(r"### ((?:DRW|LAY)-\d{3})", line)
            if m and i + 1 < len(lines):
                out[m.group(1)] = "error" if lines[i + 1].startswith("Rule") else "warning"
    return out


# ---------------------------------------------------------------- the checks
def title_block(pkg):
    """DRW-015: every sheet carries one drawing prefix, its own sheet number of the right total,
    and the same job number, customer lines, revisions and status."""
    out, pages = [], pkg["pages"]
    prefix = pkg["prefix"]
    for p in pages:
        if p.prefix != prefix:
            out.append((p, f"drawing name '{p.prefix}-{p.code}' does not carry the prefix {prefix}"))
        if (p.number, p.total) != (p.index, len(pages)):
            out.append((p, f"sheet number reads {p.number} OF {p.total}, it is {p.index} of {len(pages)}"))
    for p in pages:                                  # the sheet number, OF and the total keep apart; the scale keeps off its cell's border
        out += [(p, m) for m in _title_gaps(p)]
    for field, label in (("job", "job number"), ("status", "status")):
        common = Counter(getattr(p, field) for p in pages).most_common(1)[0][0]
        out += [(p, f"{label} '{getattr(p, field)}', the package says '{common}'") for p in pages
                if getattr(p, field) != common]
    job = Counter(p.job for p in pages).most_common(1)[0][0]
    if job and job not in prefix:
        out.append((None, f"job number {job} is not in the drawing prefix {prefix}"))
    head = Counter(tuple(p.lines[:3]) for p in pages).most_common(1)[0][0]
    out += [(p, f"title lines {' / '.join(p.lines[:3])} differ from {' / '.join(head)}")
            for p in pages if tuple(p.lines[:3]) != head]
    revs = Counter(tuple(p.revisions) for p in pages).most_common(1)[0][0]
    out += [(p, "revision rows differ from the rest of the package") for p in pages if tuple(p.revisions) != revs]
    return out


SCALE_CELL = (936.1, 989.9)     # the title block's SCALE cell, x (the TAS frame)


def _title_gaps(p):
    """DRW-015: in the SHEET No. cell the number, the frame's OF and the total do not touch ("26OF 26"), and a
    scale written in the SCALE cell does not sit on its border."""
    cell = sorted((w for w in p.words if 985 <= w[0] < 1036 and 755 <= w[1] < 775 and not w[4].startswith("TAS")))
    out = []
    for a, b in zip(cell, cell[1:]):
        if b[0] - a[2] < TITLE_GAP:
            out.append(f"'{a[4]}' and '{b[4]}' in the sheet number touch (gap {b[0] - a[2]:.1f} pt)")
    for w in p.words:
        if SCALE_CELL[0] - 3 < (w[0] + w[2]) / 2 < SCALE_CELL[1] + 3 and 762 <= w[1] < 775 and w[4] not in ("SCALE",):
            if w[0] < SCALE_CELL[0] + 1.0 or w[2] > SCALE_CELL[1] - 1.0:
                out.append(f"scale text '{w[4]}' sits on the border of its cell")
    return out


TITLE_GAP = 0.0         # pt: the words of the sheet number do not overlap


def toc(pkg):
    """DRW-018: the TOC lists every sheet, in order, numbered 1 to N."""
    page = pkg["by_code"].get("TOC")
    if not page:
        return [(None, "no TOC sheet")]
    columns = defaultdict(list)                 # reading order: each column top down
    for w in sorted((w for w in page.words if w[1] < 520 and NAME.match(w[4])), key=lambda w: (round(w[0] / 300), w[1])):
        num = [v for v in page.words if abs(v[1] - w[1]) < 3 and v[0] < w[0] and w[0] - v[0] < 60 and v[4].isdigit()]
        columns[round(w[0] / 300)].append((int(num[-1][4]) if num else None, w[4]))
    entries = [e for k in sorted(columns) for e in columns[k]]
    out = []
    names = [f"{p.prefix}-{p.code}" for p in pkg["pages"]]
    listed = [n for _, n in entries]
    for n in names:
        if n not in listed:
            out.append((page, f"{n} (sheet {names.index(n) + 1}) is not listed"))
    for n in listed:
        if n not in names:
            out.append((page, f"lists {n}, which is not a sheet of the package"))
    order = [n for n in listed if n in names]
    if order != [n for n in names if n in listed]:
        out.append((page, "the TOC does not list the sheets in package order"))
    for num, n in entries:
        if n in names and num != names.index(n) + 1:
            out.append((page, f"{n} is numbered {num}, it is sheet {names.index(n) + 1}"))
    return out


def bom_table(page):
    """Rows (item, qty, catalog) of the BOM sheet. Column widths differ between TAS packages, so
    they are read from the table: a row starts with the item and quantity numbers; the
    description column is the left edge most rows share; the catalog is the field just before it.
    A second table (the BOM carried on at the top right) is read the same way."""
    rows = [sorted(ws) for ws in _rows([w for w in page.words if 50 < w[1] < 700])]
    tables = defaultdict(list)
    for ws in rows:
        split = [i for i in range(2, len(ws) - 1) if ws[i][0] > 760       # the second table: item, qty
                 and ws[i][4].isdigit() and ws[i + 1][4].isdigit()]
        for part in ([ws] if not split else [ws[:split[0]], ws[split[0]:]]):
            if len(part) >= 3 and part[0][4].isdigit() and part[1][4].isdigit():
                tables[round(part[0][0] / 100)].append(part)
    out = []
    for parts in tables.values():
        starts = Counter(round(w[0]) for ws in parts for w in ws[2:])
        desc_x = max((x for x, n in starts.items() if n >= max(2, len(parts) // 2)), default=None)
        for ws in parts:
            before = [w for w in ws[2:] if desc_x is None or w[0] < desc_x - 2]
            out.append((int(ws[0][4]), int(ws[1][4]), before[-1][4] if before else ""))
    return out


def balloons(page):
    ink, circles = page.drawn()
    nums = []
    for x0, y0, x1, y1, t in page.words:
        if t.isdigit() and y0 < 700:
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            if any(abs(cx - x) < r and abs(cy - y) < r and 2.5 < r < 15 for x, y, r in circles):
                nums.append(int(t))
    return nums


def bom(pkg):
    """DRW-019: every balloon is a BOM item, and the cards on the I/O sheets match the BOM
    quantities. (Not every item is ballooned in TAS packages, so that is not checked.)"""
    page = pkg["by_code"].get("BOM")
    if not page:
        return [(None, "no BOM sheet")]
    table = bom_table(page)
    items = {i: (q, c) for i, q, c in table}
    out = []
    seen = defaultdict(set)
    for p in pkg["pages"]:
        if p.code in ("ENC", "SUB", "RACK") or p.code.startswith("SUB"):
            for n in balloons(p):
                seen[n].add(p.code)
    for n in sorted(seen):
        if n not in items:
            out.append((pkg["by_code"][sorted(seen[n])[0]], f"balloon {n} is not a BOM item"))
    by_cat = defaultdict(int)
    for i, (q, c) in items.items():
        by_cat[c] += q
    cards = Counter(cat for (slot, kind, first, cat) in pkg["cards"])
    for cat, n in cards.items():
        if cat and by_cat.get(cat) != n:
            out.append((page, f"{cat}: {n} on the I/O sheets, BOM quantity {by_cat.get(cat, 0)}"))
    return out


def io_points(pkg):
    """Per channel on the I/O sheets: (page, kind, slot, ch, y, label x, text lines)."""
    out = []
    for p in pkg["pages"]:
        kind = KIND.get(p.code[:1]) if p.code.isdigit() else None
        if not kind:
            continue
        for x0, y0, x1, y1, t in p.words:
            m = CHANNEL.match(t)
            if not m or y0 > 690:
                continue
            y = (y0 + y1) / 2
            right = kind in ("DI", "AI")                  # point text on the side away from the wiring
            near = [w for w in p.words if -8 <= (w[1] + w[3]) / 2 - y <= 12 and not CHANNEL.match(w[4])
                    and ((right and w[0] > x1 + 15) or (not right and w[2] < x0 - 3 and w[0] > x0 - 200))]
            text = [" ".join(w[4] for w in sorted(ws)) for ws in _rows(near)]
            out.append((p, kind, int(m.group(2)), int(m.group(3)), y, x0, text))
    return out


def point_text(pkg):
    """DRW-003: beside each channel, SPARE alone, or the description then the PLC alias."""
    out = []
    for p, kind, slot, ch, y, x, text in pkg["points"]:
        if text == ["SPARE"]:
            continue
        if not text:
            out.append((p, f"slot {slot} ch {ch}: no point text"))
        elif len(text) < 2 or not re.fullmatch(r"[A-Z0-9_]+", text[-1]):
            out.append((p, f"slot {slot} ch {ch}: '{' / '.join(text)}' is not description / PLC_ALIAS"))
    return out


def devices(pkg):
    """DRW-012: every used point draws its device; a spare draws none."""
    out = []
    for p, kind, slot, ch, y, x, text in pkg["points"]:
        (zx0, zx1), (dy0, dy1) = ZONE[kind]
        ink, _ = p.drawn()
        hit = any(b[2] >= zx0 and b[0] <= zx1 and b[3] >= y + dy0 and b[1] <= y + dy1 for b in ink)
        spare = text == ["SPARE"]
        if spare and hit:
            out.append((p, f"slot {slot} ch {ch}: spare, but a device or field wiring is drawn"))
        elif not spare and not hit:
            out.append((p, f"slot {slot} ch {ch} ({' / '.join(text)}): no device drawn"))
    return out


def plugin_slots(p):
    """Slots a sheet lists as plug-ins under the rack: "R0/S1 PLUG-IN 2080-IF4", or a run on one line,
    "R0/S1 to R0/S5 PLUG-IN 2080-IF4" (DRW-005)."""
    out = set()
    for ws in _rows(p.words):
        toks = [w[4] for w in sorted(ws)]
        if "PLUG-IN" not in toks:
            continue
        nums = [int(m.group(1)) for t in toks for m in [re.match(r"^R0/S(\d+)$", t)] if m]
        out.update(range(nums[0], nums[1] + 1) if "to" in toks and len(nums) == 2 else nums)
    return out


def rack_labels(pkg):
    """DRW-005: every rack module is labelled with its slot, the same on RACK and SUB (a plug-in is listed under
    the rack on both), and the I/O sheets' cards are the rack's."""
    out = []
    slots = lambda p: {int(m) for w in p.words for m in re.findall(r"^R0/S(\d+)$", w[4])}
    rack, sub = pkg["by_code"].get("RACK"), pkg["by_code"].get("SUB")
    io = {slot for slot, *_ in pkg["cards"]}
    for p in pkg["pages"]:
        if p.code.isdigit() and p.code[:1] in KIND:
            own = sheet_slot(p)
            for s in sorted({int(m) for w in p.words for m in re.findall(r"^R0/S(\d+)$", w[4])} - {own}):
                out.append((p, f"a slot R0/S{s} label on the sheet of slot {own}"))
    if rack:
        r = slots(rack) | plugin_slots(rack)
        if io:                                   # a quote package has no I/O sheets yet
            r -= {0}
            for s in sorted(io - r - {0}):      # slot 0 is the head: its own I/O (Micro800) has no card
                out.append((rack, f"card in slot {s} has I/O sheets but no R0/S{s} label on the rack"))
            for s in sorted(r - io):
                out.append((rack, f"R0/S{s} on the rack has no I/O sheets"))
        if sub:                                  # the SUB sheet draws the rack too: same modules, same plug-in list
            for s in sorted(r - {0} - slots(sub) - plugin_slots(sub)):
                out.append((sub, f"rack module R0/S{s} is not labelled on the subpanel"
                            + (" (the plug-ins are listed under the rack)" if s in plugin_slots(rack) else "")))
    return out


def strip_names(pkg):
    """LAY-015: every card's terminal strip is named on the subpanel (R0S1-DI)."""
    sub = pkg["by_code"].get("SUB")
    if not sub:
        return []
    named = {(int(s), k) for w in sub.words for s, k in re.findall(r"^R0S(\d+)-(DI|DO|AI|AO)$", w[4])}
    return [(sub, f"no strip named R0S{slot}-{kind}") for slot, kind, first, cat in pkg["cards"]
            if (slot, kind) not in named]


DUCT_PART = re.compile(r"^F\d(\.\d)?X\d")     # a duct's own balloon may sit in the duct (TAS: balloons 30 and 31)


def _leaders(pkg, p):
    """[(start, end)] of the leader lines the generator drew on a sheet, from the embedded balloon map."""
    doc = fitz.open(pkg["pdf"])
    if "balloon-map.json" not in doc.embfile_names():
        return []
    sheet = json.loads(doc.embfile_get("balloon-map.json")).get(str(p.index - 1)) or {}
    out = []
    for b in sheet.get("balloons", []):
        if b.get("leader"):
            tx, ty = b["leader"]
            dx, dy = tx - b["x"], ty - b["y"]
            d = (dx * dx + dy * dy) ** 0.5 or 1.0
            out.append(((b["x"] + dx / d * b["r"], b["y"] + dy / d * b["r"]), (tx, ty)))
    return out


def _near(seg, a, b, tol=0.2):
    x0, y0, x1, y1 = seg[:4]
    return ((abs(x0 - a[0]) < tol and abs(y0 - a[1]) < tol and abs(x1 - b[0]) < tol and abs(y1 - b[1]) < tol)
            or (abs(x1 - a[0]) < tol and abs(y1 - a[1]) < tol and abs(x0 - b[0]) < tol and abs(y0 - b[1]) < tol))


def balloon_clearance(pkg):
    """DRW-022: a balloon overlaps no line work (a duct, a part outline, the backplane edge, a rail, another
    balloon) and sits inside no part or duct, except a duct's own balloon in its duct."""
    out = []
    bom_page = pkg["by_code"].get("BOM")
    cat = {i: c for i, q, c in bom_table(bom_page)} if bom_page else {}
    for p in pkg["pages"]:
        if p.code not in ("SUB", "RACK"):
            continue
        ink = clear.Ink(p.page)
        leaders = _leaders(pkg, p)
        lines = {s[4] for s in ink.segs if any(_near(s, a, b) for a, b in leaders)} if leaders else set()
        for n, cx, cy, r, path in clear.balloons(p.page, ink):
            skip = {path} | lines                     # a leader starts on its balloon's circle
            hit = ink.hits(cx, cy, r, skip=skip, margin=0.3, inside_ok=bool(DUCT_PART.match(cat.get(n, ""))))
            if hit:
                what = "sits inside a part or duct outline" if hit[0] == "inside" else "overlaps line work"
                out.append((p, f"balloon {n} at ({cx:.0f}, {cy:.0f}) {what} near ({hit[1]:.0f}, {hit[2]:.0f})"))
    return out


LEADER_TOUCH = 0.6      # pt: a leader's end this near its part's line is on it


def balloon_level(pkg):
    """DRW-022: a balloon sits level with its own part, or points to it with a leader: beside (down a column)
    or above (along a rail) the part it labels, with no part of another BOM item level with it too. Reads the
    balloon map the generator embeds in the package (every SUB balloon, its part's outline, its leader and
    the outline of every part drawn); a package without the map (the CAD department's) is not checked."""
    doc = fitz.open(pkg["pdf"])
    if "balloon-map.json" not in doc.embfile_names():
        return []
    got = json.loads(doc.embfile_get("balloon-map.json"))
    out = []
    for p in pkg["pages"]:
        sheet = got.get(str(p.index - 1))
        if not sheet or "balloons" not in sheet:
            continue
        parts = [(i, tuple(b)) for i, b, *_ in sheet["parts"]]
        ink = None
        for b in sheet["balloons"]:
            if not b["box"]:
                continue
            box, n = tuple(b["box"]), b["item"]
            if b.get("leader"):                       # a leader ends ON its own part's drawn lines, not its bounding box
                ink = ink or clear.Ink(p.page)
                lines = clear.part_ink(ink, box)
                end = clear.nearest_on(lines, *b["leader"])
                if end and end[0][0] <= LEADER_TOUCH:
                    out += _leader_level(pkg, p, sheet, ink, b, box, parts)
                    continue
                out.append((p, f"balloon {n} at ({b['x']:.0f}, {b['y']:.0f}): its leader ends at ({b['leader'][0]:.0f}, "
                               f"{b['leader'][1]:.0f}), "
                               + (f"{end[0][0]:.1f} pt from" if end else "no ink of") + " its part's lines"))
                continue
            if clear.own_part(b["x"], b["y"], b["r"], n, box, parts, b["inside_ok"], b.get("axis", "any"), b.get("host")):
                continue
            near = min(((clear.gap(b["x"], b["y"], bx), i) for i, bx in parts if i != n), default=None)
            level_with = sorted({i for i, bx in parts if i != n and clear.level(b["x"], b["y"], b["r"], bx, False, 0.3)})
            out.append((p, f"balloon {n} at ({b['x']:.0f}, {b['y']:.0f}) is not level with its part"
                        + (f", it is level with item {', '.join(map(str, level_with))}" if level_with
                           else f", the nearest part is item {near[1]}" if near and near[0] < clear.gap(b["x"], b["y"], box) else "")))
    return out


def _leader_level(pkg, p, sheet, ink, b, box, parts):
    """DRW-022: a leader balloon's first choice is a place level with no other item's part. A leader balloon that is level
    with another item's part (its centre within the part's span) is reported when the sheet had a place that was clear,
    level with no other part and led to its own part's ink within the search (balloons.lone_place, the search the SUB
    sheet places it with, asked again of the finished sheet with the balloon and its leader taken out)."""
    n, r = b["item"], b["r"]
    host = b.get("host")
    if not clear.level_with_other(b["x"], b["y"], r, n, parts, host) or "bounds" not in sheet:
        return []
    if not getattr(ink, "reserved", False):
        for i, box_ in enumerate(sheet.get("reserved", [])):      # text is not line work, but a balloon would sit on it
            ink.add_rect(*box_, -1000 - i, True)
        ink.reserved = True
    circle = min(((abs(cx - b["x"]) + abs(cy - b["y"]), path) for cx, cy, rr, path in ink.circles), default=(1e9, None))
    skip = {circle[1]} if circle[0] < 1.0 else set()
    for a, c in _leaders(pkg, p):
        if abs(a[0] - b["x"]) < r + 1 and abs(a[1] - b["y"]) < r + 1:       # this balloon's own leader
            skip |= {s[4] for s in ink.segs if _near(s, a, c)}
    ax, ay = b.get("ask", (b["x"], b["y"]))                  # searched from where the balloon was asked for, as the build did
    alt = clear.lone_place(ink, ax, ay, r, n, box, parts, tuple(sheet["bounds"]), b["inside_ok"], skip, host)
    if not alt:
        return []
    level_with = sorted({i for i, bx in parts if i not in (n, host) and clear.level(b["x"], b["y"], r, bx, False, 0.0)})
    return [(p, f"balloon {n} at ({b['x']:.0f}, {b['y']:.0f}) has a leader and is level with item {', '.join(map(str, level_with))}"
                f", with a place level with no other part free at ({alt[0]:.0f}, {alt[1]:.0f})")]


def leader_ends(pkg):
    """DRW-022: the leader down from a module to its make-and-catalog label (the 2085-OF4 and 2085-ECR, Parts Label
    BELOW; RACK and SUB) starts ON the module's drawn lines: its end is within LEADER_TOUCH of the module's ink, and
    a line is drawn from it. Reads the leaders the generator embeds in the package; a package without them (the CAD
    department's) is not checked."""
    out = []
    for p in pkg["pages"]:
        leaders = _sheet_map(pkg, p).get("leaders")
        if not leaders:
            continue
        ink = clear.Ink(p.page)
        for lead in leaders:
            end, box = lead["end"], lead["box"]
            near = clear.nearest_on(clear.part_ink(ink, box), *end)
            if not near or near[0][0] > LEADER_TOUCH:
                out.append((p, f"label leader at ({end[0]:.0f}, {end[1]:.0f}) ends "
                            + (f"{near[0][0]:.1f} pt from" if near else "on no ink of") + " its module's lines"))
            elif not any(s[4] not in ink.thin and abs(s[0] - end[0]) < 0.3 and abs(s[1] - end[1]) < 0.3 and s[3] > s[1] + 1.0
                         for s in ink.segs):
                out.append((p, f"label leader at ({end[0]:.0f}, {end[1]:.0f}): no line is drawn down from the module"))
    return out


def cover_for(pkg):
    """DRW-026: the cover says who the package is for under FOR: (the customer's logo, or the customer's name where there is
    no logo file), not a blank. Read from the rendered page: the logo's box holds an image even where it is clipped away."""
    p = pkg["by_code"].get("CVR")
    fors = [w for w in p.words if w[4] == "FOR:" and w[1] < 650]       # (older title blocks also print "DESIGNED/ENGINEERED FOR:")
    if not fors:
        return []
    top = fors[0][3]
    pix = p.page.get_pixmap(dpi=36, clip=fitz.Rect(250, top + 6, 974, 650), colorspace=fitz.csGRAY)
    if any(v < 245 for v in pix.samples):
        return []
    return [(p, "nothing under FOR: (no customer logo and no customer name)")]


def _sheet_map(pkg, p):
    """What the generator embedded about a sheet (balloons, parts, marker names, strip blocks): {} for a package without
    the map (the CAD department's)."""
    if "map" not in pkg:
        doc = fitz.open(pkg["pdf"])
        pkg["map"] = json.loads(doc.embfile_get("balloon-map.json")) if "balloon-map.json" in doc.embfile_names() else {}
    return pkg["map"].get(str(p.index - 1)) or {}


OVERLAP = 0.6           # pt: two parts overlapping by more than this in both directions are one on top of the other


def part_overlap(pkg):
    """LAY-022: no two parts drawn on the subpanel overlap, except the modules of the PLC rack, whose bus connectors
    overlap as the modules do. Reads the parts the generator embeds (every part's outline on the sheet)."""
    out = []
    for p in pkg["pages"]:
        parts = _sheet_map(pkg, p).get("parts", [])
        for k, (i, a, *ra) in enumerate(parts):
            for j, b, *rb in parts[k + 1:]:
                if ra and rb:
                    continue
                ox, oy = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
                if ox > OVERLAP and oy > OVERLAP:
                    out.append((p, f"item {i} and item {j} overlap by {ox:.1f} x {oy:.1f} pt at ({max(a[0], b[0]):.0f}, "
                                   f"{max(a[1], b[1]):.0f})"))
    return out


LABEL_CLEAR = 0.5       # pt: a marker's name keeps this clear of its carrier's ends


def marker_labels(pkg):
    """LAY-004: a marker's name fits its carrier (it does not run past the carrier's ends). Reads the name and carrier
    boxes the generator embeds."""
    out = []
    for p in pkg["pages"]:
        for text, t, c in _sheet_map(pkg, p).get("labels", []):
            if t[0] < c[0] + LABEL_CLEAR or t[1] < c[1] + LABEL_CLEAR or t[2] > c[2] - LABEL_CLEAR or t[3] > c[3] - LABEL_CLEAR:
                out.append((p, f"marker name '{text}' at ({t[0]:.0f}, {t[1]:.0f}) is longer than its carrier "
                               f"({max(t[3] - t[1], t[2] - t[0]):.1f} pt of text, {max(c[3] - c[1], c[2] - c[0]):.1f} pt carrier)"))
    return out


def tsdc_strips(pkg):
    """DRW-025: the strip details draw each block of strips as the SUB sheet builds it: the same strips under the same
    markers between the same number of end clamps, every kind of part in a stack ballooned. Reads the SUB sheet's
    blocks and each stack the TSDC sheets draw (both embedded by the generator)."""
    sub = pkg["by_code"].get("SUB")
    details = [(p, st) for p in pkg["pages"] if p.code.startswith("TSDC") for st in _sheet_map(pkg, p).get("strips", [])]
    if not sub or not details:
        return []
    out = []
    built = {tuple(b["names"]): b for b in _sheet_map(pkg, sub).get("strips", [])}
    drawn = {}
    for p, st in details:
        drawn[tuple(st["names"])] = (p, st)
        b = built.get(tuple(st["names"]))
        name = " + ".join(st["names"])
        if not b:
            whole = next((k for k in built if set(st["names"]) & set(k)), None)
            out.append((p, f"stack {name} is not a block of the SUB sheet"
                        + (f", which builds {' + '.join(whole)} as one block between {built[whole]['clamps']} end clamps" if whole else "")))
            continue
        if st["clamps"] != b["clamps"]:
            out.append((p, f"stack {name}: {st['clamps']} end clamps drawn, the SUB sheet builds it with {b['clamps']}"))
        if st["markers"] != b["markers"]:
            out.append((p, f"stack {name}: {st['markers']} markers drawn, the SUB sheet has {b['markers']}"))
        out += [(p, f"stack {name}: part {c} is drawn but not ballooned") for c in st["kinds"] if c not in st["ballooned"]]
    for names in built:
        if names not in drawn:
            out.append((sub, f"block {' + '.join(names)} of the SUB sheet is not on the strip details"))
    return out


STRIP_TAG = re.compile(r"^(TS: ?)?[0-9A-Z]+ ?(VAC|VDC|V) ?DIST\.?$")
TAGGED = re.compile(r"^[A-Z]{2,3}\d{1,2}$")


def tag_spelling(pkg):
    """DRW-023: a strip or device tag is spelled the same on every sheet: no tag written two ways (PWS1 and
    PSW1), every strip tag on a power sheet (1000, 2000, 8000) and over the fuses and terminals of an I/O sheet is a TS: tag
    that the strip details list."""
    out = []
    seen = defaultdict(lambda: defaultdict(set))             # letters and digits, as spelled -> sheets
    for p in pkg["pages"]:
        if p.code in ("CVR", "TOC", "SYM", "TAS", "BOM"):
            continue
        for w in p.words:
            if TAGGED.match(w[4]) and w[1] < 700:
                letters, digits = re.sub(r"\d", "", w[4]), re.sub(r"\D", "", w[4])
                seen[(tuple(sorted(letters)), digits)][w[4]].add(p.code)
    for spellings in seen.values():
        if len(spellings) > 1:
            names = sorted(spellings, key=lambda t: -len(spellings[t]))
            out.append((None, "tag spelled " + " and ".join(f"{t} (sheet {', '.join(sorted(spellings[t]))})" for t in names)))
    details = {" ".join(t.split()) for p in pkg["pages"] if p.code.startswith("TSDC") for t in _lines(p)
               if t.startswith("TS:")}
    shown = {w[4] for p in pkg["pages"] if p.code.startswith("TSDC") for w in p.words}
    if shown:                                                   # a breaker a power sheet draws is on the strip details
        for p in pkg["pages"]:
            if p.code in ("1000", "2000"):
                out += [(p, f"breaker {t} is drawn here but not on the strip details") for t in
                        sorted({w[4] for w in p.words if re.fullmatch(r"CB\d", w[4]) and w[1] < 700}) if t not in shown]
    tags = Counter(" ".join(t.split()) for p in pkg["pages"] if p.code.startswith("TSDC") for t in _lines(p)
                   if t.startswith("TS:"))
    out += [(None, f"strip tag '{t}' is on {n} strips of the strip details: a tag names one strip")
            for t, n in sorted(tags.items()) if n > 1]
    for p in pkg["pages"]:
        if p.code not in ("1000", "2000", "8000"):
            continue
        for t in sorted({" ".join(t.split()) for t in _lines(p)}):
            if STRIP_TAG.match(t) and not t.startswith("TS:"):
                out.append((p, f"strip tag '{t}' is not written as a TS: tag"))
            elif t.startswith("TS:") and details and t not in details:
                out.append((p, f"strip tag '{t}' is not on the terminal strip details ({', '.join(sorted(details))})"))
    return out + _io_tags(pkg, details)


STRIP_LABEL = re.compile(r"^(TS: ?)?R0/?S\d+(-R0S\d+)?(-?(DI|DO|AI|AO))?$")      # a strip tag; a channel address (R0S10AI0, R0S0DI01) has digits after the kind


def _io_strip_labels(p):
    """The strip tags an I/O wiring sheet prints over its fuses and terminals (4.9 pt: the module's own R0/S4 over its box
    is larger and is the slot, not a strip tag)."""
    text = lambda sp: " ".join(sp["text"].translate(HYPHENS).split())
    return sorted({text(sp) for b in p.page.get_text("dict")["blocks"] for ln in b.get("lines", [])
                   for sp in ln["spans"] if sp["size"] < 6 and ln["bbox"][1] < 700 and STRIP_LABEL.match(text(sp))})


def _io_tags(pkg, details):
    """DRW-023 on the I/O wiring sheets: the tag over a card's fuses and terminals is a strip tag of the strip details
    (TS:R0S0DI, not R0/S0). With no strip details there is nothing to compare it with."""
    out = []
    if not details:
        return out
    for p in pkg["pages"]:
        if not (p.code.isdigit() and p.code[:1] in KIND):
            continue
        for t in _io_strip_labels(p):
            if t not in details:
                out.append((p, f"strip tag '{t}' is not on the terminal strip details ({', '.join(sorted(d for d in details if d.startswith('TS:R0S')))}): "
                               f"an I/O sheet prints the strip's own tag"))
    return out


RS485_STRIP = re.compile(r"^TS: ?(MODBUS|RS-?485|485)\b")
MB_TAG = re.compile(r"^MB\d+$")


def rs485_sheets(pkg):
    """DRW-028: a panel with Modbus (RS-485) devices has its RS485 wiring sheets: an 80xx sheet, or one titled RS485 (the TAS
    packages with them: RENA CTB 8000-8008, Civitas University 8000-8001, Magnolia 8000-8002, Cow Horn 8000). Devices are the
    strips named MODBUS or 485 on the strip details; where those name the devices MB1 ..., each device is on an RS485 sheet.
    Only a package with wiring sheets is read (a quote package has none yet)."""
    pages = pkg["pages"]
    if not any(p.code.isdigit() and p.code[:1] in "1245678" for p in pages):
        return []
    details = [p for p in pages if p.code.startswith("TSDC")]
    strips = {" ".join(t.split()) for p in details for t in _lines(p) if RS485_STRIP.match(" ".join(t.split()))}
    if not strips:
        return []
    sheets = [p for p in pages if (p.code.isdigit() and p.code.startswith("8")) or re.search(r"RS-?485", p.title.upper())]
    if not sheets:
        return [(None, f"strip details list {', '.join(sorted(strips))}, but the package has no RS485 wiring sheet (80xx): the "
                       f"gateway's RS-485, the hub's outputs and each device's A, B and GND are not drawn")]
    out = []
    devices = sorted({w[4] for p in details for w in p.words if MB_TAG.match(w[4])}, key=lambda t: int(t[2:]))
    drawn = {w[4] for p in sheets for w in p.words if MB_TAG.match(w[4])}
    for t in devices:
        if t not in drawn:
            out.append((sheets[0], f"device {t} is on the strip details but not on the RS485 sheets ({', '.join(p.code for p in sheets)})"))
    return out


POWER_SHEETS = ("1000", "2000", "8000")


def _wired_sheet(p):
    """The sheets whose text is checked for overprint: the power sheets, the I/O wiring sheets and the strip details."""
    return p.code in POWER_SHEETS or (p.code.isdigit() and p.code[:1] in KIND) or p.code.startswith("TSDC")


def _overprinted(p):
    """[(a, b)] pairs of words on a sheet whose boxes overlap."""
    words = [w for w in p.words if w[1] < 700 and w[0] > 46]
    box = lambda w: (w[0] + 0.4, w[1] + 0.4, w[2] - 0.4, w[3] - 0.4)
    out = []
    for i, a in enumerate(words):
        ax0, ay0, ax1, ay1 = box(a)
        for b in words[i + 1:]:
            bx0, by0, bx1, by1 = box(b)
            if min(ax1, bx1) - max(ax0, bx0) > 0.6 and min(ay1, by1) - max(ay0, by0) > 0.6:
                out.append((a, b))
    return out


def _cut_words(p):
    """[word] on a sheet with a line through it: a vertical line across the middle of its letters, or a horizontal one
    along most of its length at the height of its letters (a wire or edge through a label). A line along the
    word's edge or clear of it does not count."""
    segs = []
    for d in p.page.get_drawings():
        for it in d["items"]:
            if it[0] == "l":
                segs.append((it[1], it[2]))
            elif it[0] == "re":
                r = it[1]
                segs += [(r.tl, r.tr), (r.tr, r.br), (r.br, r.bl), (r.bl, r.tl)]
    out = []
    for w in p.words:
        if w[1] >= 700 or w[0] <= 46:
            continue
        h, wd = w[3] - w[1], w[2] - w[0]
        ix0, ix1, iy0, iy1 = w[0] + 0.15 * h, w[2] - 0.15 * h, w[1] + 0.3 * h, w[3] - 0.3 * h     # the inside of the letters
        if ix1 <= ix0 or iy1 <= iy0:
            continue
        for a, b in segs:
            if abs(a.x - b.x) < 0.05 and ix0 < a.x < ix1 and min(a.y, b.y) < iy0 and max(a.y, b.y) > iy1:
                out.append(w)
                break
            if abs(a.y - b.y) < 0.05 and iy0 < a.y < iy1 and min(a.x, b.x) < ix0 + 0.3 * (ix1 - ix0)                     and max(a.x, b.x) > ix1 - 0.3 * (ix1 - ix0):
                out.append(w)
                break
    return out


RAIL_LENGTH = re.compile(r'^\d+\.\d\d"$')


def _sub_text(p):
    """DRW-024 on the subpanel sheet: the duct names (WIREWAY 2X4) and rail lengths (27.69") have no line of the sheet through them
    (the backplane's mounting holes, a rail, a part) and no other word over them. Parts and markers carry their own text,
    so only these labels, which sit on open backplane, are read."""
    ink = clear.Ink(p.page)
    words = [w for w in p.words if w[1] < 700 and w[0] > 46]
    out = []
    for w in words:
        if not (w[4].startswith("WIREWAY") or RAIL_LENGTH.match(w[4])):
            continue
        hit = clear.box_hits(ink, w[0] + 0.4, w[1] + 0.4, w[2] - 0.4, w[3] - 0.4)
        if hit:
            out.append((p, f"'{w[4]}' at ({w[0]:.0f}, {w[1]:.0f}) has a line through it, near ({hit[1]:.0f}, {hit[2]:.0f})"))
        for o in words:
            if o is not w and min(w[2], o[2]) - max(w[0], o[0]) > 0.6 and min(w[3], o[3]) - max(w[1], o[1]) > 0.6:
                out.append((p, f"'{w[4]}' and '{o[4]}' overprint at ({w[0]:.0f}, {w[1]:.0f})"))
    return out


def text_overlap(pkg):
    """DRW-024: nothing is printed over anything else on a power sheet (1000, 2000, 8000): no two pieces of text
    overlap, and no device or supply box has its edge through a piece of text (a tag riding on the box's
    top line). On the I/O wiring sheets and the strip details no two words overlap and no line runs through a word
    (a maker's pin label across the card's edge, a name across a bus, a tag across a relay's centre line)."""
    out = []
    for p in pkg["pages"]:
        if p.code == "SUB":
            out += _sub_text(p)
        if not _wired_sheet(p):
            continue
        out += [(p, f"'{a[4]}' and '{b[4]}' overprint at ({a[0]:.0f}, {a[1]:.0f})") for a, b in _overprinted(p)]
        out += [(p, f"'{w[4]}' at ({w[0]:.0f}, {w[1]:.0f}) has a line through it") for w in _cut_words(p)]
        if p.code not in POWER_SHEETS:
            continue
        words = [w for w in p.words if w[1] < 700 and w[0] > 46]
        box = lambda w: (w[0] + 0.4, w[1] + 0.4, w[2] - 0.4, w[3] - 0.4)
        rects = []
        for d in p.page.get_drawings():
            for it in d["items"]:
                if it[0] == "re" and it[1].width >= 25 and it[1].height >= 20 and it[1].width * it[1].height < 60000                         and it[1].y1 < 700:
                    rects.append(it[1])
        cut = {}
        for w in words:
            x0, y0, x1, y1 = box(w)
            for r in rects:
                if r.x0 < x1 and r.x1 > x0 and r.y0 < y1 and r.y1 > y0 and (
                        y0 < r.y0 < y1 or y0 < r.y1 < y1 or x0 < r.x0 < x1 or x0 < r.x1 < x1):
                    cut.setdefault((round(r.x0), round(r.y0)), []).append(w)
                    break
        for (rx, ry), ws in cut.items():
            ws.sort(key=lambda w: (round(w[1]), w[0]))
            out.append((p, f"'{' '.join(w[4] for w in ws)}' at ({ws[0][0]:.0f}, {ws[0][1]:.0f}) is cut by the edge of the "
                           f"box at ({rx}, {ry})"))
    return out


def _lines(p):
    """The text lines of a sheet's drawing area, one string per line as placed."""
    return [" ".join(s["text"] for s in ln["spans"]).translate(HYPHENS).strip()
            for b in p.page.get_text("dict")["blocks"] for ln in b.get("lines", []) if ln["bbox"][1] < 700]


def wiring(pkg):
    """DRW-008 (references, wire numbers), DRW-009 (fuses, power), DRW-010 (relays): erc.py."""
    errors, warnings = erc.check_package(pkg["pdf"], pkg["prefix"], [(s, k, f) for s, k, f, c in pkg["cards"]])
    std = {"REF": "DRW-008", "WIRE": "DRW-008", "FUSE": "DRW-009", "POWER": "DRW-009", "TAG": "DRW-010",
           "TEXT": "DRW-008", "GAUGE": "DRW-008", "NET": "DRW-027"}
    return [(None, e.split(None, 1)[1], "error" if e in errors else "warning", std.get(e.split()[0], "DRW-008"))
            for e in errors + warnings]


CHECKS = [("DRW-015", title_block), ("DRW-018", toc), ("DRW-019", bom), ("DRW-003", point_text),
          ("DRW-012", devices), ("DRW-005", rack_labels), ("LAY-015", strip_names), ("DRW-022", balloon_clearance), ("DRW-022", balloon_level), ("DRW-022", leader_ends), ("DRW-026", cover_for), ("LAY-022", part_overlap), ("LAY-004", marker_labels), ("DRW-025", tsdc_strips), ("DRW-023", tag_spelling), ("DRW-024", text_overlap), ("DRW-028", rs485_sheets),
          ("DRW-008", wiring)]


# ---------------------------------------------------------------- running
def sheet_slot(p):
    """The slot an I/O sheet draws: the module box's own label (the large R0/Sn above the box),
    else the R0/Sn most of the sheet carries."""
    if not hasattr(p, "_slot"):
        big = [int(m.group(1)) for b in p.page.get_text("dict")["blocks"] for ln in b.get("lines", [])
               for sp in ln["spans"] if sp["size"] > 6 and ln["bbox"][1] < 120
               for m in [re.match(r"^R0/S(\d+)$", sp["text"].strip())] if m]
        labels = Counter(int(m) for w in p.words for m in re.findall(r"^R0/S(\d+)$", w[4]) if w[1] < 690)
        p._slot = big[0] if big else (labels.most_common(1)[0][0] if labels else None)
    return p._slot


def cards_of(pages):
    """(slot, kind, first sheet, catalog) per card, from the I/O sheets."""
    first, cat = {}, {}
    for p in pages:
        kind = KIND.get(p.code[:1]) if p.code.isdigit() else None
        slot = sheet_slot(p) if kind else None
        if slot is None:
            continue
        key = (slot, kind)
        if int(p.code) < first.get(key, 9999):
            first[key] = int(p.code)
            cat[key] = next((w[4] for w in p.words if re.match(r"^\d{4}-[A-Z0-9]+$", w[4]) and w[1] < 60), cat.get(key, ""))
    return [(s, k, f, cat.get((s, k), "")) for (s, k), f in sorted(first.items())]


def run(pdf, skip=()):
    pages = read(pdf)
    named = Counter(p.prefix for p in pages if p.prefix)
    if not named:                                # every check reads the TAS frame: say so, check nothing
        held = pages[0].name if pages else ""
        why = (f"sheet 1 reads '{held}'" if held.startswith("TAS-") else
               "nothing is where the TAS frame has DRAWING NAME: the sheets are on another frame")
        return "", [{"level": "error", "standard": "DRW-015", "sheet": "",
                     "message": f"no sheet carries a TAS drawing name (TAS-<job>-<panel>-<sheet>), so nothing "
                                f"else was checked; {why}"}]
    prefix = named.most_common(1)[0][0]
    pkg = {"pdf": pdf, "pages": pages, "prefix": prefix, "by_code": {p.code: p for p in pages}}
    pkg["cards"] = cards_of(pages)
    pkg["points"] = io_points(pkg)
    level = levels()
    found = []
    for std, fn in CHECKS:
        if fn.__name__ in skip:
            continue
        for f in fn(pkg):
            page, msg = f[0], f[1]
            lvl = f[2] if len(f) > 2 else level.get(std, "warning")
            sid = f[3] if len(f) > 3 else std
            found.append({"level": lvl, "standard": sid, "sheet": page.code if page else "",
                          "message": msg})
    return prefix, found


def main(pdf, as_json=False):
    prefix, found = run(pdf)
    errors = [f for f in found if f["level"] == "error"]
    if as_json:
        print(json.dumps({"package": Path(pdf).name, "prefix": prefix, "findings": found}, indent=1))
    else:
        print(f"{Path(pdf).name}: QC {'PASS' if not errors else 'FAIL'}, {len(errors)} errors, "
              f"{len(found) - len(errors)} warnings")
        for f in sorted(found, key=lambda f: (f["level"] != "error", f["standard"], f["sheet"])):
            print(f"  {f['level'].upper():7} {f['standard']}  {f['sheet']:6} {f['message']}")
    return 1 if errors else 0


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sys.exit(main(args[0], "--json" in sys.argv))
