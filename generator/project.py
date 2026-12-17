"""The project workbook: one per project, every panel in it.

Panel-level tabs carry the panel id (as the I/O list names it: MPP, TF-RIO, POND-RIO) in a
Panel column. The device tag is the cross-reference key; a reference to another panel's
device is written PANEL:TAG (MPP:ESW1). Columns are found by header, so a tab can grow new
columns without breaking anything that reads it.
"""
import openpyxl
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

TABS = {
    "Project": ["Field", "Value"],
    "Panels": ["Panel", "Name", "Drawing Prefix", "Carry From", "Notes"],
    "Request": ["Panel", "Field", "Value", "Example"],
    "Revisions": ["Panel", "Rev", "Date", "Engineer", "Description", "Approved"],
    "Devices": ["Panel", "Tag", "Location", "Catalog", "Type", "Description", "Notes"],
    "Rack": ["Panel", "Rack", "Slot", "Catalog"],
    "Points": ["Panel", "Slot", "Channel", "Type", "Tag", "Label", "Description", "Device", "Fuse", "Notes"],
    "Circuits": ["Panel", "Tag", "Template", "Description", "Load", "Volts", "Parts", "Notes"],
    "Connections": ["Panel", "From", "To", "Cable", "Wire", "Gauge", "Color", "Notes"],
    "Layout": ["Panel", "Area", "Place", "Group", "Parts", "Joined", "Align", "Notes"],
    "BOM": ["Panel", "Item", "Qty", "Rule", "Mfg", "Catalog", "Description"],
    "Derived": ["Panel", "Wire", "From", "To", "Sheet"],
}
WIDTHS = {"Field": 16, "Value": 60, "Name": 24, "Drawing Prefix": 24, "Carry From": 70, "Notes": 30,
          "Description": 40, "Label": 22, "Catalog": 22, "Mfg": 18, "Type": 14, "Location": 10,
          "From": 18, "To": 18, "Place": 12, "Group": 18, "Parts": 34, "Joined": 8, "Align": 8, "Example": 60, "+24V Source": 11, "0V Source": 10, "Module Power": 12}
PROJECT_FIELDS = ["Customer", "Facility", "Job Number", "Customer No", "Status", "Logo", "I/O List"]
DERIVED_NOTE = "Calculated by the generator. Edits here are overwritten."


def text(v):
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v).strip()


def head(ws):
    return [text(c.value) for c in ws[1]]


def cell(ws, row, column):
    """'Rack!E7': where to look, for messages."""
    return f"{ws.title}!{get_column_letter(head(ws).index(column) + 1)}{row}"


def rows(ws, panel=None):
    """Rows as dicts keyed by header (blank cells ""), with "_row"; only one panel's when given."""
    names = head(ws)
    out = []
    for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if all(text(v) == "" for v in r):
            continue
        d = {h: ("" if v is None else v) for h, v in zip(names, r) if h}
        for h in names:
            d.setdefault(h, "")
        if panel is not None and text(d.get("Panel")) != panel:
            continue
        d["_row"] = i
        out.append(d)
    return out


def replace_rows(ws, panel, new):
    """Replace one panel's rows with new ones (dicts keyed by header); other panels' rows stay."""
    names = head(ws)
    for r in reversed(rows(ws, panel)):
        ws.delete_rows(r["_row"])
    for d in new:
        ws.append([dict(d, Panel=panel).get(h, None) if h else None for h in names])


def style(ws):
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="D9E1F2")
        ws.column_dimensions[c.column_letter].width = WIDTHS.get(text(c.value), 9)
    ws.freeze_panes = "A2"


def new(path):
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for name, columns in TABS.items():
        ws = wb.create_sheet(name)
        ws.append(columns + ([DERIVED_NOTE] if name == "Derived" else []))
        style(ws)
    for f in PROJECT_FIELDS:
        wb["Project"].append([f, None])
    wb.save(path)
    return wb


def ensure_tabs(wb):
    """Add any tab the format has gained since the workbook was made."""
    for name, columns in TABS.items():
        if name not in wb.sheetnames:
            ws = wb.create_sheet(name, index=list(TABS).index(name))
            ws.append(columns)
            style(ws)


def panels(wb):
    return {text(r["Panel"]): r for r in rows(wb["Panels"])}
