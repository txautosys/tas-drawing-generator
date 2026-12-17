"""Read and check one panel of a project workbook. Every problem is reported by tab and cell;
nothing is drawn until the panel is clean."""
import math
import re
from pathlib import Path

import openpyxl

import circuits
import library
import layout_plan
import model
import names
import power
from layouts import LAYOUTS
from project import cell, panels, rows, text
from typicals import TYPICALS


ONBOARD_TITLE = {"DI": "EMBEDDED DIGITAL INPUTS", "DO": "EMBEDDED RELAY OUTPUTS",
                 "AI": "EMBEDDED ANALOG INPUTS", "AO": "EMBEDDED ANALOG OUTPUTS"}



def field_terminals(v):
    """Rack tab Field Terminals: the terminals a controller's points share, named as the customer's drawing numbers
    them ("+24=TB1 35, 0V=TB1 36, COM=TB1 32"): {"+24": "TB1 35", ...}. Blank: the generator's own names."""
    out = {}
    for item in re.split(r"\s*,\s*", text(v)):
        if "=" in item:
            k, t = (x.strip() for x in item.split("=", 1))
            out[k.upper()] = t
    return out


def package_path(xlsx, job, quote=False):
    """Where the generated package goes: beside the workbook, named GEN- and the TAS package's file
    name (the panel's Carry From), so the two sit side by side; GEN-<Drawing Prefix>.pdf when
    there is no TAS package. A variant panel on the same TAS package (MAIN PUMP PANEL DRAFT) adds
    the words its name adds."""
    if not job.get("Carry From"):
        return Path(xlsx).parent / f"GEN-{job['Drawing Prefix']}{' QUOTE' if quote else ''}.pdf"
    stem = Path(job["Carry From"]).stem
    extra = [w for w in job["Panel"].split() if w.upper() not in stem.upper().split()]
    return Path(xlsx).parent / f"GEN-{' '.join([stem] + extra + (['QUOTE'] if quote else []))}.pdf"    # a variant adds its words (DRAFT)


def load(path, panel):
    """job, revisions, modules, bom, rack_rows, plan, errors of one panel (read() adds its model)."""
    return read(path, panel)[:7]


def read(path, panel):
    path = Path(path)
    wb = openpyxl.load_workbook(path, data_only=True)
    errors = []
    job = {text(r["Field"]): text(r["Value"]) for r in rows(wb["Project"])}
    p = panels(wb).get(panel)
    if not p:
        return job, [], [], [], [], None, [f"Panels: no panel '{panel}'"], model.Panel(panel)
    job.update({"Panel Id": panel, "Panel": text(p["Name"]), "Drawing Prefix": text(p["Drawing Prefix"]),
                "Carry From": text(p["Carry From"])})
    revisions = [{k: text(v) for k, v in r.items() if k not in ("_row", "Panel")}
                 for r in rows(wb["Revisions"], panel)]
    for need in ("Customer", "Facility", "Panel", "Job Number", "Drawing Prefix", "Status"):
        if not job.get(need):
            errors.append(f"{'Panels' if need in ('Panel', 'Drawing Prefix') else 'Project'}: "
                          f"'{need}' is empty for {panel}")
    if job.get("Logo"):
        logo = path.parent / job["Logo"]
        if logo.exists():
            job["Logo"] = logo
        else:
            errors.append(f"Project: logo file '{job['Logo']}' not found beside the workbook")

    parts = library.parts()
    pm = model.Panel(panel)                     # the same panel as devices (model.py); the lists below are what draws today
    ws = wb["Rack"]
    modules = {}
    rack_catalogs, rack_rows = [], model.Racks()
    for r in rows(ws, panel):
        cat = text(r["Catalog"])
        rack_catalogs.append(cat)
        rack_rows.add(int(r["Rack"]), int(r["Slot"]), cat)
        part = parts.get(cat)
        if not part:
            errors.append(f"{cell(ws, r['_row'], 'Catalog')}: '{cat}' is not in the part library")
            continue
        kind = text(part["Kind"])
        slot = int(r["Slot"])
        if kind in ("CONTROLLER", "ADAPTER") and not library.chassis(cat) and not 1 <= len(library.power_inputs(cat)) <= 2:
            errors.append(f"{cell(ws, r['_row'], 'Catalog')}: {cat} has no 24V inputs in Library/Terminals.xlsx (Kind POWER, "
                          "one row per input as its manual names them; the 24VDC sheet feeds one or two)")
        pm.add(f"R{int(r['Rack'])}S{slot}", catalog=cat, kind=kind, place="RACK", rack=int(r["Rack"]), slot=slot,
               description=text(part["Description"]))
        # I/O on the part itself: a card ("DI", 16 points), or a controller with on-board I/O
        # (Micro800: Onboard I/O "DI 28, DO 20"); an adapter or a 5069 controller has none
        onboard = [(k, int(n)) for k, n in re.findall(r"(DI|DO|AI|AO)\s*(\d+)", text(part.get("Onboard I/O")))]
        ios = [(kind, int(part["Points"]))] if kind in LAYOUTS else onboard
        for k, n in ios:
            modules[(int(r["Rack"]), slot, k)] = {
                "rack": int(r["Rack"]), "slot": slot, "catalog": cat, "kind": k,
                "mfg": text(part["Mfg"]), "points": n, "onboard": kind not in LAYOUTS,
                "title": text(part["Title"]) if kind in LAYOUTS else ONBOARD_TITLE[k],
                "plus_source": "", "zero_source": "", "module_power": "",   # from the power sheet (power.py)
                "row": r["_row"], "channels": {},
                "field_terminals": field_terminals(r.get("Field Terminals")),
            }

    # where each device is: a tag equal to the panel id is the panel itself (its status points);
    # a Devices row whose Location is not FIELD is in the panel too (DRW-012 draws them solid)
    in_panel = {panel} | {text(d["Tag"]) for d in rows(wb["Devices"], panel)
                          if text(d["Location"]) and text(d["Location"]).upper() != "FIELD"}
    for d in rows(wb["Devices"], panel):
        if text(d["Tag"]):
            cat = text(d["Catalog"])
            pm.add(text(d["Tag"]), catalog=cat, kind=text((parts.get(cat) or {}).get("Kind")) or text(d["Type"]),
                   place=text(d["Location"]).upper(), description=text(d["Description"]))
    ws = wb["Points"]
    for r in rows(ws, panel):
        row = r["_row"]
        slot = int(r["Slot"]) if text(r["Slot"]) else None
        rack = int(r["Rack"]) if text(r.get("Rack")) else (min(pm.racks()) if pm.racks() else 0)     # a Rack column, where the panel has two
        typ = text(r["Type"]).upper()
        kinds = [k for (n, s, k) in modules if (n, s) == (rack, slot)]
        k = TYPICALS[typ].KIND if typ in TYPICALS else (kinds[0] if len(kinds) == 1 else None)
        m = modules.get((rack, slot, k)) or (modules.get((rack, slot, kinds[0])) if len(kinds) == 1 else None)
        if not m:
            errors.append(f"{cell(ws, row, 'Slot')}: rack {rack} slot {slot} has no " + (f"{k} " if k else "")
                          + "I/O on the Rack tab")
            continue
        ch = int(r["Channel"])
        pt = {"Channel": ch, "Type": typ, "Tag": text(r["Tag"]), "Label": text(r["Label"]),
              "Description": text(r["Description"]),
              "Device": text(r["Device"]).upper(), "Fuse": text(r["Fuse"]), "_row": row,
              "Terminal": text(r.get("Terminal")),
              "In Panel": text(r["Tag"]) in in_panel}
        if not 0 <= ch < m["points"]:
            errors.append(f"{cell(ws, row, 'Channel')}: channel {ch} is outside {m['catalog']} (0-{m['points'] - 1})")
        elif ch in m["channels"]:
            errors.append(f"{cell(ws, row, 'Channel')}: slot {slot} channel {ch} is listed twice")
        elif typ not in TYPICALS:
            errors.append(f"{cell(ws, row, 'Type')}: unknown type '{typ}' (known: {', '.join(TYPICALS)})")
        elif TYPICALS[typ].KIND != m["kind"]:
            errors.append(f"{cell(ws, row, 'Type')}: {typ} does not fit a {m['kind']} module ({m['catalog']})")
        elif pt["Device"] not in TYPICALS[typ].DEVICES:
            errors.append(f"{cell(ws, row, 'Device')}: {typ} has no device '{pt['Device']}'")
        else:
            m["channels"][ch] = pt
            if pt["Tag"] and pt["Tag"] != panel:        # the device the point is wired to
                pm.add(pt["Tag"], place="PANEL" if pt["In Panel"] else "FIELD", description=pt["Description"])

    for m in modules.values():
        missing = [c for c in range(m["points"]) if c not in m["channels"]]
        if missing:
            errors.append(f"Points: {panel} slot {m['slot']} ({m['catalog']}) has no row for channel(s) {missing}")

    order = {"DI": 0, "DO": 1, "AI": 2, "AO": 3}
    mods = [modules[key] for key in sorted(modules, key=lambda key: (key[0], key[1], order[key[2]]))]
    plan = None
    try:
        plan = layout_plan.read(wb, panel, mods, rack_rows)
    except (ValueError, KeyError) as e:
        errors.append(str(e))
    req = {text(r["Field"]): text(r["Value"]) for r in rows(wb["Request"], panel)} if "Request" in wb.sheetnames else {}
    modbus = int(req["Modbus devices"]) if req.get("Modbus devices", "").isdigit() else 0
    found, problems = circuits.read(wb, panel)           # the Circuits tab: each load's parts, by its template
    errors += problems
    for c in found:
        for role, tag, catalog, qty in c["parts"]:
            pm.add(tag, catalog=catalog, kind=role, place="PANEL", description=c["description"])
        pm.add(c["tag"], kind="LOAD", place="FIELD", description=c["description"])
    bom = _bom(wb["BOM"], panel, modules, rack_catalogs, plan, errors, modbus, circuits.counts(found))
    return job, revisions, mods, bom, rack_rows, plan, errors, pm


def _bom(ws, panel, modules, rack_catalogs, plan, errors, modbus=0, in_circuits=None):
    """BOM tab: typed lines, plus a Rule for parts whose count follows from the I/O."""
    count = {k: sum(m["points"] for m in modules.values() if m["kind"] == k) for k in ("DI", "DO", "AI", "AO")}
    count["IO_MODULES"] = len(modules)
    count["DIST"] = power.positions_needed(list(modules.values()), len(power.plan_devices(plan)))  # 24V DIST fused terminals
    count["MODBUS"] = modbus                    # Modbus devices from the Request (fused power + a pass-through each)
    lines = rows(ws, panel)
    layout = layout_plan.counts(plan) if plan else None     # LAYOUT counts what the plan draws
    out, used = [], set()
    for r in lines:
        cat, rule = text(r["Catalog"]), text(r["Rule"]).upper()
        qty = r["Qty"]
        if rule and not (layout is None and "LAYOUT" in rule):
            names = dict(count, RACK=rack_catalogs.count(cat), LAYOUT=layout[cat] if layout else 0,
                         CIRCUITS=(in_circuits or {}).get(cat, 0))
            try:
                qty = math.ceil(eval(rule, {"__builtins__": {}}, names))     # DO * 1.1 -> whole relays
            except Exception:
                errors.append(f"{cell(ws, r['_row'], 'Rule')}: rule '{rule}' "
                              "(use DI, DO, AI, AO, MODBUS, IO_MODULES, DIST, RACK, LAYOUT, CIRCUITS, + - * /)")
                continue
        item = int(r["Item"]) if text(r["Item"]) else None
        if item is not None:
            if item in used:
                errors.append(f"{cell(ws, r['_row'], 'Item')}: item {item} is used twice")
            used.add(item)
        out.append({"Item": item, "Qty": int(qty or 0), "Rule": rule,      # blank make or description:
                    "Mfg": text(r["Mfg"]) or library.get(cat, "Mfg"),     # the library's
                    "Catalog": cat, "Description": text(r["Description"]) or library.get(cat, "Description"),
                    "_row": r["_row"]})
    nxt = max([r["Item"] for r in out if r["Item"]] or [0]) + 1
    for r in out:
        if r["Item"] is None:
            r["Item"], nxt = nxt, nxt + 1
    return [r for r in out if r["Qty"] > 0]
