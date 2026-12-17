"""Stage 2: update a project workbook from an I/O list: panels, devices, racks and points.

    python generator/import_io_list.py <io list.xlsx> <project workbook.xlsx>

Two formats, told apart by their sheets:

The TAS I/O list (templates/IO List.xlsx, one "IO List" sheet): a row per point, Panel, Type
(DI DO AI AO), Tag, Label, Description, Signal (the typical, blank for the default), Device (a
device mounted and drawn in the panel: E-STOP, PB, LIGHT-RED, LIGHT-AMBER, HORN; blank for a field
device), and Slot and Channel only when the point must sit on a given channel. The rack comes from stage 1 (request.py)
or the Rack tab. A point is its tag and label together (one device has several points); each
keeps the channel it already has, and new points take the next spare channel of their type in
slot order. A panel whose list needs more channels than its cards have
is not written: add cards first. Points that leave the list go back to SPARE. Devices gain any
new tag.

The controls engineers' full list (the HOFL/JED format: Summary, Device List, IO Cards and one
sheet per panel, with slots): canon for panels, field devices, the card in each slot, and per
channel the tag, label and description. Kept from the workbook: everything typed by hand, which
the list does not carry (panel names and drawing prefixes, Type when already set, Device, Fuse,
Notes, device catalogs), and rows added by hand ahead of the list.

Both print what changed.
"""
import re
import sys
from pathlib import Path

import openpyxl
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).parent))
import library  # noqa: E402
import project  # noqa: E402
from project import rows, text  # noqa: E402
from typicals import TYPICALS  # noqa: E402

DEFAULT_TYPE = {"DI": "DI-DRY", "DO": "DO-RELAY", "AI": "AI-2W", "AO": "AO-2W"}


def _table(ws, first):
    """Rows under the header row whose first cell is `first`, as dicts, until a blank first cell."""
    out, head = [], None
    for r in ws.iter_rows(values_only=True):
        if head is None:
            if r and text(r[0]) == first:
                head = [text(h) for h in r]
            continue
        if not r or text(r[0]) == "":
            if out:
                break
            continue
        out.append(dict(zip(head, r)))
    return out


def read_list(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    summary = {text(r[0]): r[1] for r in wb["Summary"].iter_rows(values_only=True) if r and r[0]}
    panels = {text(r["Panel"]): text(r["Description"]) for r in _table(wb["Summary"], "Panel")}
    devices = [r for r in _table(wb["Device List"], "Rev") if text(r.get("Device Tag"))]
    cards = [r for r in _table(wb["IO Cards"], "Panel")       # Modbus gateways have no rack slot
             if text(r.get("Catalog #")) and text(r.get("Slot"))]
    points = {}
    for panel in panels:
        if panel not in wb.sheetnames:
            continue
        sheet = list(wb[panel].iter_rows(values_only=True))
        i = next(i for i, r in enumerate(sheet) if r and "Rack" in r and "Ch" in r)
        col = {text(h): n for n, h in enumerate(sheet[i]) if text(h)}
        for r in sheet[i + 1:]:
            if not r or text(r[col["Rack"]]) == "" or text(r[col["Slot"]]) == "":
                continue                                    # Modbus rows have no rack/slot
            tag = text(r[col["Device Tag"]])
            spare = tag.upper() == "SPARE"
            points[(panel, int(text(r[col["Slot"]])), int(text(r[col["Ch"]])))] = {
                "kind": text(r[col["Type"]]), "Tag": "" if spare else tag,
                "Label": "SPARE" if spare else text(r[col["Label"]]),
                "Description": "" if spare else text(r[col["Description"]])}
    return summary, panels, devices, cards, points


def main(io_list, workbook):
    if "IO List" in openpyxl.load_workbook(io_list, read_only=True).sheetnames:
        return main_simple(io_list, workbook)
    summary, panels, devices, cards, points = read_list(io_list)
    wb = openpyxl.load_workbook(workbook)
    changes = []

    # Panels: the list's panels; name and drawing prefix are typed here
    ws = wb["Panels"]
    have = project.panels(wb)
    for panel, desc in panels.items():
        if panel not in have:
            ws.append([panel, desc.upper()])
            changes.append(f"Panels: added {panel} ({desc})")

    # Devices: the list's devices; Catalog, Location, Notes and hand-added devices kept
    ws = wb["Devices"]
    old = {(text(r["Panel"]), text(r["Tag"])): r for r in rows(ws)}
    listed = set()
    for d in devices:
        key = (text(d["Panel"]), text(d["Device Tag"]))
        listed.add(key)
        o = old.get(key)
        new = {"Type": text(d.get("Device Type")), "Description": text(d.get("Description"))}
        if o is None:
            ws.append([key[0], key[1], "FIELD", None, new["Type"], new["Description"], None])
            changes.append(f"Devices: added {key[0]}:{key[1]} ({new['Description']})")
        else:
            for h, v in new.items():
                if text(o[h]) != v:
                    ws.cell(row=o["_row"], column=project.head(ws).index(h) + 1, value=v)
                    changes.append(f"Devices {key[0]}:{key[1]}: {h} '{text(o[h])}' -> '{v}'")
    for key in sorted(set(old) - listed):
        if text(old[key]["Location"]) == "FIELD" and not text(old[key]["Notes"]):
            changes.append(f"Devices {key[0]}:{key[1]}: not in the I/O list (kept; remove it or note why)")

    # Rack: the card in each slot
    ws = wb["Rack"]
    old = {(text(r["Panel"]), int(r["Slot"])): r for r in rows(ws)}
    for c in cards:
        key = (text(c["Panel"]), int(c["Slot"]))
        cat = text(c["Catalog #"])
        o = old.get(key)
        if o is None:
            ws.append([key[0], int(c["Rack"]), key[1], cat])
            changes.append(f"Rack {key[0]} slot {key[1]}: added {cat}")
        elif text(o["Catalog"]) != cat:
            ws.cell(row=o["_row"], column=project.head(ws).index("Catalog") + 1, value=cat)
            changes.append(f"Rack {key[0]} slot {key[1]}: {text(o['Catalog'])} -> {cat}")

    # Points: rebuilt per panel from the list, hand columns kept
    ws = wb["Points"]
    columns = project.TABS["Points"][1:]
    for panel in panels:
        old = {(int(r["Slot"]), int(r["Channel"])): r for r in rows(ws, panel)}
        listed = {(s, ch): p for (pn, s, ch), p in points.items() if pn == panel}
        if not listed and not old:
            continue
        slots = {s for s, _ in listed}
        new_rows = []
        for (slot, ch), p in sorted(listed.items()):
            o = old.get((slot, ch), {})
            typ = text(o.get("Type")) or DEFAULT_TYPE.get(p["kind"], "")
            if typ in TYPICALS and TYPICALS[typ].KIND != p["kind"]:
                typ = DEFAULT_TYPE[p["kind"]]
            device = text(o.get("Device"))
            tag = text(o.get("Tag")) if device else p["Tag"]   # a drawn device keeps its own tag (PB1)
            label, desc = p["Label"], p["Description"]
            if device and label == "SPARE":                    # added by hand ahead of the list
                label, desc = text(o.get("Label")), text(o.get("Description"))
            new = dict(zip(columns, [slot, ch, typ, tag, label, desc, device, text(o.get("Fuse")),
                                     text(o.get("Notes"))]))
            if o and any(text(o.get(h)) != text(new[h]) for h in columns):
                changes.append(f"Points {panel} slot {slot} ch {ch}: " + ", ".join(
                    f"{h} '{text(o.get(h))}' -> '{text(new[h])}'" for h in columns if text(o.get(h)) != text(new[h])))
            new_rows.append(new)
        for key in sorted(set(old) - set(listed)):
            if key[0] not in slots:                            # card added by hand, not in the list yet
                new_rows.append({h: old[key][h] for h in columns})
            else:
                changes.append(f"Points {panel} slot {key[0]} ch {key[1]}: not in the I/O list, removed")
        project.replace_rows(ws, panel, new_rows)
    ws.data_validations.dataValidation = []
    dv = DataValidation(type="list", formula1='"' + ",".join(TYPICALS) + '"', allow_blank=False)
    ws.add_data_validation(dv)
    letter = openpyxl.utils.get_column_letter(project.head(ws).index("Type") + 1)
    dv.add(f"{letter}2:{letter}{ws.max_row}")

    # Project: which list it came from
    date = summary.get("Date")
    source = (f"{Path(io_list).name} Rev {summary.get('Revision', '?')} {date:%m/%d/%Y}"
              if hasattr(date, "strftime") else Path(io_list).name)
    ws = wb["Project"]
    for r in ws.iter_rows(min_row=2):
        if r[0].value == "I/O List":
            r[1].value = source
            break
    else:
        ws.append(["I/O List", source])

    wb.save(workbook)
    print(f"{len(points)} points, {len(devices)} devices, {len(cards)} rack slots from {source}")
    for c in changes:
        print("  -", c)
    if not changes:
        print("  no changes")


def main_simple(io_list, workbook):
    listed = [r for r in rows(openpyxl.load_workbook(io_list, data_only=True)["IO List"]) if text(r["Tag"])]
    wb = openpyxl.load_workbook(workbook)
    ws, changes, problems = wb["Points"], [], []
    for panel in dict.fromkeys(text(r["Panel"]) for r in listed):
        pts = rows(ws, panel)
        kinds = {}                                         # slot -> its kinds: a card's, or a controller's on-board I/O
        for r in rows(wb["Rack"], panel):                  # (Micro800: DI and DO both in slot 0, channels from 0 each)
            k = library.get(text(r["Catalog"]), "Kind")
            onboard = re.findall(r"(DI|DO|AI|AO)\s*\d+", library.get(text(r["Catalog"]), "Onboard I/O"))
            kinds[int(r["Slot"])] = [k] if k in DEFAULT_TYPE else onboard

        def kind_of(p):                                    # a Points row's kind: its typical's, else its slot's only kind
            t = text(p["Type"])
            ks = kinds.get(int(p["Slot"]), [])
            return TYPICALS[t].KIND if t in TYPICALS else (ks[0] if len(ks) == 1 else "")
        at = {(int(p["Slot"]), int(p["Channel"]), kind_of(p)): p for p in pts}
        def key(r):                                        # one device has several points: the
            return text(r["Tag"]), text(r["Label"]).upper()    # tag and the label name a point
        where, taken = {}, set()                           # point -> (slot, ch)
        mine = [r for r in listed if text(r["Panel"]) == panel]
        seen = set()
        for r in mine:
            if key(r) in seen:
                problems.append(f"{panel} {text(r['Tag'])} {text(r['Label'])}: listed twice (give each point its own label)")
            seen.add(key(r))
        for r in mine:                                     # a channel given in the list
            if text(r["Slot"]) and text(r["Channel"]):
                where[key(r)] = (int(r["Slot"]), int(r["Channel"]), text(r["Type"]).upper())
        taken |= set(where.values())
        want = {key(r): text(r["Type"]).upper() for r in mine}
        for sc, p in at.items():                           # a point keeps the channel it has
            k = key(p)
            if k in want and k not in where and sc not in taken and sc[2] == want[k]:
                where[k] = sc
                taken.add(sc)
        free = {k: [sc for sc in sorted(at) if sc[2] == k and sc not in taken] for k in DEFAULT_TYPE}
        for r in mine:
            t, k = text(r["Tag"]), text(r["Type"]).upper()
            if key(r) in where:
                continue
            if k not in free:
                problems.append(f"{panel} {t}: type '{k}' (use DI, DO, AI, AO)")
            elif not free[k]:
                problems.append(f"{panel} {t}: no spare {k} channel left: add a {k} card")
            else:
                where[key(r)] = free[k].pop(0)
        if problems:
            continue
        by_place = {sc: r for r in mine for k, sc in where.items() if key(r) == k}
        new_rows = []
        for sc in at:                                      # the tab's order: DI rows, then DO ...
            p, r = at[sc], by_place.get(sc)
            k = sc[2]
            if r:
                new = {"Slot": sc[0], "Channel": sc[1], "Type": text(r["Signal"]) or text(p["Type"]) or DEFAULT_TYPE[k],
                       "Tag": text(r["Tag"]), "Label": text(r["Label"]), "Description": text(r["Description"]),
                       "Device": text(r.get("Device")).upper() or text(p["Device"]), "Fuse": text(p["Fuse"]),
                       "Notes": text(r["Notes"]) or text(p["Notes"])}
            elif text(p["Tag"]):
                new = {"Slot": sc[0], "Channel": sc[1], "Type": DEFAULT_TYPE.get(k, text(p["Type"])), "Label": "SPARE"}
                changes.append(f"Points {panel} slot {sc[0]} ch {sc[1]}: {text(p['Tag'])} not in the list, back to SPARE")
            else:
                new = {h: p[h] for h in project.TABS["Points"][1:]}
            if r and key(p) != key(new):
                changes.append(f"Points {panel} slot {sc[0]} ch {sc[1]}: {new['Tag']} ({new['Label']})")
            new_rows.append(new)
        project.replace_rows(ws, panel, new_rows)
        devs = {text(d["Tag"]) for d in rows(wb["Devices"], panel)}
        for r in mine:                           # a drawn panel device (E-STOP, PB, LIGHT, HORN) is in the panel
            if text(r["Tag"]) not in devs:
                where = "PANEL" if text(r.get("Device")) else "FIELD"
                wb["Devices"].append([panel, text(r["Tag"]), where, None, None, text(r["Description"]), None])
                devs.add(text(r["Tag"]))
    for p in problems:
        print("  -", p)
    if problems:
        print("panels with problems were not written")
    wb.save(workbook)
    print(f"{len(listed)} tagged points from {Path(io_list).name}")
    for c in changes:
        print("  -", c)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
