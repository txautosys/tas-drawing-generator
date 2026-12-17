"""Build the drawing package for each panel of a project workbook (or the panels named).

    python generator/build.py "<project workbook>.xlsx" [PANEL ...] [--quote]

Per panel with a Drawing Prefix, writes "GEN-<TAS package file name>.pdf" beside the workbook: cover, table
of contents, symbols, TAS guidelines, BOM, the rack and subpanel layouts, sheets carried unchanged
from the package named in the panel's "Carry From", then the I/O wiring sheets. Sheet numbers are
counted. Refreshes the panel's Derived rows (wire list) and calculated BOM quantities. A panel
whose rows do not check is not drawn; its problems are listed.

--quote (stage 1) draws only the quote sheets, QUOTE_SHEETS, to "GEN-... QUOTE.pdf": nothing is
wired yet, so there is no ERC and the workbook is not written.
"""
import re
import sys
from pathlib import Path

import fitz
import openpyxl

sys.path.insert(0, str(Path(__file__).parent))
import front  # noqa: E402
import enclosure  # noqa: E402
import erc  # noqa: E402
import layout_plan  # noqa: E402
import library  # noqa: E402
import names  # noqa: E402
import panel_layouts  # noqa: E402
import power  # noqa: E402
import power_xfmr  # noqa: E402
import connectors  # noqa: E402
import qc  # noqa: E402
import panels  # noqa: E402
import tsdc  # noqa: E402
from layouts import LAYOUTS  # noqa: E402
from sheet import Sheet  # noqa: E402
from typicals import TYPICALS  # noqa: E402
import project  # noqa: E402
from workbook import package_path, read  # noqa: E402


def _split(t):
    """"TB1 6" -> ("TB1", "6"); blank -> None."""
    t = (t or "").strip()
    if not t:
        return None
    strip, _, name = t.rpartition(" ")
    return (strip or None, name)


class SheetContext:
    """Everything a layout or typical needs to know about the sheet it is drawing."""

    def __init__(self, module, layout, sheet_no, sheet_index, first_point_index, panel, tag=None):
        self.rack, self.slot = module["rack"], module["slot"]
        self.catalog, self.mfg, self.module_title = module["catalog"], module["mfg"], module["title"]
        self.points_per_module = module["points"]
        self.plus_source, self.zero_source = module["plus_source"], module["zero_source"]
        self.module_power = module["module_power"]
        self.strip = names.label(self.rack, self.slot)     # the module's slot, over its box
        self.tag = tag or f"TS:{names.card(self.rack, self.slot)}"           # the strip tag over its fuses and terminals, as the strip details print it
        self.kind, self.onboard = module["kind"], module.get("onboard", False)
        self.field_terminals = module.get("field_terminals") or {}
        self.commons = library.commons(self.catalog, self.kind)    # Micro800: COM0, CM0 ...
        self.group = layout.group
        self.sheet_no, self.sheet_index = sheet_no, sheet_index
        self.first_point_index = first_point_index   # running count of this kind before the module
        self._panel, self._used = panel, {}

    def field(self, pt, default):
        """(strip, name) of a point's field terminal: the Points tab's Terminal ("TB1 6", as an OEM drawing numbers one
        strip, TAS W245536 REV 3.0), else the card's strip tag and the generator's name (DI0)."""
        return _split(pt.get("Terminal")) or (self.tag, default)

    def shared(self, key, default):
        """(strip, name) of a terminal the points share (+24, 0V, COM): the Rack tab's Field Terminals, else default."""
        return _split(self.field_terminals.get(key.upper())) or (self.tag, default)

    def terminal(self, ch, default_name, default_pin):
        """The channel's terminal name and pin: from Library/Terminals.xlsx, else the 5069 labels."""
        return library.terminal(self.catalog, self.kind, ch) or (default_name, default_pin)

    def address(self, ch):
        return f"R{self.rack:02d}:S{self.slot:02d}:CH{ch:02d}"

    def fuse_tag(self, ch):
        return f"FU{self.group * 1000 + self.first_point_index + ch}"

    def ref(self, line):
        return f"{self.sheet_no}{line:02d}"

    def prev_ref(self, line):
        return f"{self.sheet_no - 1}{line:02d}"

    def next_ref(self, line):
        return f"{self.sheet_no + 1}{line:02d}"

    def wire(self, line, frm, to):
        """Wire number: sheet and line, then A, B ... for further wires on the same line."""
        n = self._used.get(line, 0)
        self._used[line] = n + 1
        number = self.ref(line) + ("" if n == 0 else chr(ord("A") + n - 1))
        return self._panel.connect(number, frm, to, self.sheet_no)      # stated to the model: the Derived tab is written from it


QUOTE_SHEETS = ("CVR", "TOC", "BOM", "ENC", "SUB", "RACK")


def build(xlsx, names=(), quote=False, results=None):
    """Build the panels named (or every panel with a Drawing Prefix). Returns 0 when every package checks, else 1.
    results, when given a list, gains a dict per panel: what was written and what the checks found (api.py reads it)."""
    xlsx = Path(xlsx)
    wb = openpyxl.load_workbook(xlsx, read_only=True)
    panels = project.panels(wb)
    wb.close()
    todo = list(names) or [p for p, r in panels.items() if project.text(r["Drawing Prefix"])]
    worst = 0
    for p in todo:
        result = {"panel": p, "quote": quote}
        result["status"] = build_panel(xlsx, p, quote, result)
        worst = max(worst, result["status"])
        if results is not None:
            results.append(result)
    return worst


def build_panel(xlsx, panel, quote=False, result=None):
    result = {} if result is None else result
    job, revisions, modules, bom, rack_rows, subplan, errors, pm = read(xlsx, panel)
    result["problems"] = list(errors)
    if errors:
        print(f"{panel}: workbook problems, nothing drawn:")
        for e in errors:
            print("  -", e)
        return 1
    prefix = job["Drawing Prefix"]

    io = []                      # (module, layout, sheet_no, sheet_index, points, first_point_index, first, last)
    next_sheet = {k: 0 for k in LAYOUTS}
    running = {k: 0 for k in LAYOUTS}
    for kind in ("DI", "DO", "AI", "AO"):
        layout = LAYOUTS[kind]
        for m in (m for m in modules if m["kind"] == kind):
            pts = [m["channels"][c] for c in sorted(m["channels"])]
            chunks = [pts[i:i + layout.per_sheet] for i in range(0, len(pts), layout.per_sheet)]
            for i, chunk in enumerate(chunks):
                sheet_no = layout.group * 1000 + next_sheet[kind]
                next_sheet[kind] += 1
                io.append((m, layout, sheet_no, i, chunk, running[kind], i == 0, i == len(chunks) - 1))
            running[kind] += m["points"]

    # 24VDC power distribution: one fused circuit per card; the cards' sources come from here
    io_sheets = {}
    for m, layout, sheet_no, i, chunk, run, is_first, is_last in io:
        key = names.key(m)
        first, last = io_sheets.get(key, (sheet_no, sheet_no))
        io_sheets[key] = (min(first, sheet_no), max(last, sheet_no))
    positions, circuits = power.plan(modules, io_sheets, power.plan_devices(subplan))
    head = next(((panel_layouts.head_label(c), c) for _, c in sorted(rack_rows.first)
                 if library.get(c, "Kind") in ("CONTROLLER", "ADAPTER")), ("RIO", ""))
    xfmr = power_xfmr.applies(bom, modules)      # a 480V box with its own transformer, 24VDC unfused (OEM boxes)
    if xfmr:
        for m in modules:
            m["plus_source"] = m["zero_source"] = power_xfmr.plus_source()
    power_sheets = [] if xfmr else [(str(power.GROUP + k), "24VDC - POWER DISTRIBUTION",
                     lambda sh, k=k: power.draw(sh, k, positions, circuits, head, _rating(bom, "BREAKER", "20A", max)))
                    for k in range(power.sheets(positions) if rack_rows else 0)]     # a box of terminals has no rack and no supply

    # the package, in order: (code, title, draw function)
    card_tags = tsdc.card_tags(subplan, modules) if subplan and subplan.columns else {}
    plan = [("CVR", front.TITLES["CVR"], lambda sh: front.cover(sh, job)),
            ("TOC", front.TITLES["TOC"], None),
            ("SYM", front.TITLES["SYM"], lambda sh: front.fixed(sh, "SYM")),
            ("TAS", front.TITLES["TAS"], lambda sh: front.fixed(sh, "TAS"))]
    if bom:
        plan.append(("BOM", front.TITLES["BOM"], lambda sh: front.bom(sh, bom)))
    # layout and power sheets, in the TAS order; a sheet the generator cannot draw yet is carried
    # from the package named in "Carry From" (if any), in its place
    items = {r["Catalog"]: r["Item"] for r in bom}
    for part, kit in library.included(list(items)).items():     # a kit's handle is ballooned with the kit's item (ASM-001)
        items.setdefault(part, items[kit])
    carried = {}
    extra = []
    if job.get("Carry From"):
        for code, title, page in front.carried_sheets(xlsx.parent / job["Carry From"], prefix):
            carried[code] = (title, page)
    drawn = []
    if subplan and subplan.enclosure and (library.footprint(subplan.enclosure) or library.parts().get(subplan.enclosure, {}).get('Width (in)')):
        drawn.append(("ENC", "ENCLOSURE LAYOUT", lambda sh: enclosure.draw(sh, subplan, items)))
    elif subplan and subplan.enclosure:
        print(f"{panel}: no drawing of {subplan.enclosure} in the library; enclosure sheet carried if there is one")
    if subplan and subplan.backplane:
        rail_lengths = panels.panel_type(head[1]) != "RIO"       # DRW-006: a RIO's rails go unlabelled, as TAS draws them
        drawn.append(("SUB", "SUBPANEL LAYOUT", lambda sh: layout_plan.draw(sh, subplan, items, rail_lengths)))
    panel_layouts.RACK_NO = min(pm.racks(), default=0)       # the rack the sheets draw: its number is in every slot label
    racks = sorted(rack_rows.of)
    if 1 < len(racks) <= 4 and all(panel_layouts.rack_length(rack_rows.of[n]) <= panel_layouts.SHARE for n in racks):
        room = 1000.0 / len(racks)                       # short racks share one sheet, side by side (DRW-035)

        def together(sh):
            for i, n in enumerate(racks):
                panel_layouts.rack(sh, rack_rows.of[n], items, n, place=(112.0 + room * (i + 0.5), room - 60.0))
        drawn.append(("RACK", "PLC RACK LAYOUT", together))
    else:
        for i, n in enumerate(racks):                    # a sheet for each long rack: RACK, RACK2
            drawn.append(("RACK" if i == 0 else f"RACK{i + 1}", "PLC RACK LAYOUT",
                          lambda sh, n=n: panel_layouts.rack(sh, rack_rows.of[n], items, n)))
    if subplan and subplan.columns:
        for k in range(tsdc.sheets_needed(subplan, modules)):
            drawn.append(("TSDC" if k == 0 else f"TSDC{k + 1}", "24VDC - TERMINAL STRIP DETAILS",
                          lambda sh, k=k: tsdc.draw(sh, subplan, modules, items, k)))
    if rack_rows and xfmr:
        breakers = [r for r in bom if library.get(r["Catalog"], "Kind") == "BREAKER"]
        two = [r for r in breakers if "2 POLE" in (r["Description"] or library.get(r["Catalog"], "Description")).upper()]
        one = [r for r in breakers if r not in two]
        amps = lambda rs: _amps(rs[0]["Description"] or library.get(rs[0]["Catalog"], "Description"), "") if rs else ""
        drawn.append((str(power.AC_SHEET), power_xfmr.title(bom),
                      lambda sh: power_xfmr.draw(sh, bom, modules, _supply(bom), (amps(two), amps(one)))))
    elif rack_rows:
        drawn.append((str(power.AC_SHEET), "120VAC - POWER DISTRIBUTION",
                      lambda sh: power.draw_120vac(sh, _supply(bom), _rating(bom, "BREAKER", "10A"))))
    codes = {c for c, _, _ in drawn}
    for code in ("ENC", "SUB", "RACK", "TSDC", str(power.AC_SHEET)):
        if code not in codes and code in carried:
            title, page = carried[code]
            drawn.insert(min(("ENC", "SUB", "RACK", "TSDC", "1000").index(code), len(drawn)),
                         (code, title, lambda sh, page=page: front.stamp(sh, page, front.DRAWING_AREA)))
            print(f"{panel}: {code} carried from {job['Carry From']}")
    for code, (title, page) in carried.items():
        if code not in codes and code not in ("ENC", "SUB", "RACK", "TSDC", str(power.AC_SHEET)):
            extra.append((code, title, lambda sh, page=page: front.stamp(sh, page, front.DRAWING_AREA)))
            print(f"{panel}: {code} carried from {job['Carry From']}")
    plan.extend(drawn + extra)
    plan.extend(power_sheets)
    for entry in io:
        plan.append((str(entry[2]), entry[1].title, entry))
    if subplan and connectors.applies(subplan):       # the receptacles' pins and leads (TAS W245536 REV 3.0 sheet 12)
        conns, devs = connectors.read(openpyxl.load_workbook(xlsx, read_only=True, data_only=True), panel)
        plan.append((str(connectors.SHEET), connectors.TITLE,
                     lambda sh: connectors.draw(sh, subplan, modules, conns, devs)))
    fed = [c for c in circuits.values() if c["kind"] == "STRIP"]
    if len(fed) > 1 and not quote:               # a quote draws no RS485 sheets: a second fed strip (encoders) is placed and counted
        print(f"{panel}: {len(fed)} fused terminal strips need a DIST circuit; sheet {power.MODBUS_SHEET} draws one")
        return 1
    for c in ([] if quote else fed):             # the Modbus devices: RS485 wiring and power, 8000 up (RENA CTB, Civitas University)
        gateway, hub = power.comms(subplan)
        problems = power.rs485_problems(c, gateway, hub)
        if problems:
            print(f"{panel}: nothing drawn, the RS485 sheets cannot be drawn:")
            for e in problems:
                print("  -", e)
            return 1
        total = power.rs485_sheets(c)
        for k in range(total):
            plan.append((str(power.MODBUS_SHEET + k), power.RS485_TITLE,
                         lambda sh, k=k, c=c, g=gateway, h=hub: power.draw_rs485(sh, k, total, c, g, h)))

    if quote:
        plan = [e for e in plan if e[0] in QUOTE_SHEETS or re.fullmatch(r"RACK\d+", e[0])]
    elif len(rack_rows.of) > 1:
        print(f"{panel}: racks {', '.join(map(str, sorted(rack_rows.of)))}: the power and I/O sheets draw one rack per panel "
              "today; build the quote package (--quote)")
        return 1
    entries = [(n + 1, f"{prefix}-{code}", title) for n, (code, title, _) in enumerate(plan)]
    doc = fitz.open()
    for n, (code, title, draw) in enumerate(plan):
        sh = Sheet(doc)
        sh.title_block(job, revisions, title, f"{prefix}-{code}", n + 1, len(plan))
        if code == "TOC":
            front.toc(sh, entries)
        elif isinstance(draw, tuple):
            m, layout, sheet_no, idx, chunk, run, is_first, is_last = draw
            ctx = SheetContext(m, layout, sheet_no, idx, run, pm,
                               card_tags.get(names.key(m)) or tsdc.default_tag(modules, m))
            sh.line_refs(sheet_no)
            for k, pt in enumerate(chunk):
                TYPICALS[pt["Type"]].draw(sh, ctx, pt, k, layout)
            layout.sheet(sh, ctx, chunk, is_first, is_last)
        else:
            draw(sh)
        sh.finish()

    out = package_path(xlsx, job, quote)
    try:
        doc.save(out, garbage=4, deflate=True)
    except Exception as e:
        if "Permission denied" not in str(e):
            raise
        print(f"{out.name} is open in a PDF viewer: close it and build again.")
        return 1
    print(f"{panel}: {len(plan)} sheets -> {out}")
    import bom_export                            # with every package, its BOM as a plain sheet for CAD and inside sales (Matt 2026-12-03)
    sheet = bom_export.export(xlsx, panel, bom)
    if sheet:
        result["bom_sheet"] = str(sheet)
    result.update(package=str(out), sheets=[{"number": n, "drawing": name, "title": title} for n, name, title in entries])
    if quote:                                    # not wired yet: no Derived rows, no ERC; the
        problems = layout_plan.bom_agrees(subplan, rack_rows, bom) if subplan else ["no layout plan"]
        if subplan:                              # and the layout fits: clearances, overlaps, rail (LAY-036, LAY-037)
            problems += [f"LAYOUT {p}" for p in layout_plan.Geometry(subplan).problems]
        print(f"{panel}: quote " + ("READY" if not problems else f"NOT READY, {len(problems)} problems"))
        for e in problems:                       # plan and the BOM must still agree
            print("  -", e)
        result.update(ready=not problems, problems=list(problems))
        panels.record(xlsx, job, modules, rack_rows, subplan, "quote",
                      "quote READY" if not problems else "quote NOT READY", bom, revisions)
        return 1 if problems else 0
    _write_derived(xlsx, panel, [c.row() for c in pm.connections], bom)
    status = erc.check(xlsx, [panel])            # the package is not done until it checks:
    _, found = qc.run(str(out), skip=("wiring",))     # the ERC, then QC against the standards
    errors = [f for f in found if f["level"] == "error"]
    result.update(erc_ready=not status, qc_pass=not errors, findings=found, ready=not status and not errors)
    print(f"{panel} ({out.name}): QC {'PASS' if not errors else 'FAIL'}, {len(errors)} errors, "
          f"{len(found) - len(errors)} warnings")
    for f in sorted(found, key=lambda f: f["level"] != "error"):
        print(f"  - {f['level'].upper()} {f['standard']} {f['sheet']} {f['message']}")
    panels.record(xlsx, job, modules, rack_rows, subplan, "package",
                  f"ERC {'READY' if not status else 'NOT READY'}, QC {'PASS' if not errors else 'FAIL'}", bom, revisions)
    return max(status, 1 if errors else 0)


def _supply(bom):
    """(maker, catalog, rating) of the BOM's 24VDC power supply."""
    for r in bom:
        if library.get(r["Catalog"], "Kind") == "POWER SUPPLY" and r["Catalog"].startswith(("CP", "28")):
            maker = library.get(r["Catalog"], "Mfg") or r["Mfg"]
            return maker, r["Catalog"], _amps(r["Description"], "20A")
    return "", "", ""


def _rating(bom, kind, default, pick=min):
    """Smallest (or with pick=max, largest) rating among the BOM's parts of a kind: CB1 is the
    smaller breaker (10A on the 120VAC), CB2 the larger (20A on the 24VDC)."""
    amps = sorted(_amps(r["Description"], default) for r in bom if library.get(r["Catalog"], "Kind") == kind)
    return pick(amps, key=lambda a: float(a[:-1])) if amps else default


def _amps(text, default):
    """The last rating (10A, 20A) in a BOM description, else the default."""
    found = re.findall(r"(\d+(?:\.\d+)?)A\b", text)
    return f"{found[-1]}A" if found else default


def _write_derived(xlsx, panel, wires, bom):
    try:
        wb = openpyxl.load_workbook(xlsx)
        ws = wb["BOM"]                            # calculated quantities back into the BOM rows
        qty = project.head(ws).index("Qty") + 1
        for r in bom:
            if r["Rule"]:
                ws.cell(row=r["_row"], column=qty, value=r["Qty"])
        project.replace_rows(wb["Derived"], panel,
                             [dict(zip(("Wire", "From", "To", "Sheet"), w)) for w in wires])
        wb.save(xlsx)
    except PermissionError:
        print("Workbook is open in Excel: drawings built, Derived and BOM quantities not refreshed.")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sys.exit(build(args[0], args[1:], quote="--quote" in sys.argv))
