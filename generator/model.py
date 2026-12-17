"""The panel as data: its devices, the terminals each has, the connections between them.

A device is any tagged part in, on or wired to the panel: a card in a rack (R0S1), a part the Devices
tab names, the field device a point is wired to. Its terminals are the library's (Terminals tab), by
catalog. A connection is one numbered wire between two named ends.

workbook.load fills a Panel from the project workbook; the drawing code states each wire it draws
(Panel.connect) and the Derived tab is written from them. What the plan calls phase 2b grows from
here: circuits, bolted parts and the wiring templates all read and add to this, so that a rule about
a panel is asked of one place (artifacts/plans/2b-design.md).
"""
from dataclasses import dataclass

import library


@dataclass
class Device:
    tag: str
    catalog: str = ""
    kind: str = ""               # the library's Kind for a part; "" for a device with no catalog
    place: str = ""              # RACK, PANEL, FIELD, or the Devices tab's Location
    rack: int | None = None
    slot: int | None = None
    description: str = ""

    def terminals(self):
        """[(kind, channel, name, pin)] of the part, as the library lists them; [] when it lists none."""
        return library.terminals_of(self.catalog) if self.catalog else []


@dataclass
class Connection:
    wire: str
    frm: str
    to: str
    sheet: int

    def row(self):
        return self.wire, self.frm, self.to, self.sheet


class Panel:
    def __init__(self, panel):
        self.panel = panel
        self.devices = {}        # tag -> Device, in the order first met
        self.connections = []

    def add(self, tag, **facts):
        """The device with this tag, made if new. Facts already known are kept: the Rack and Devices tabs
        are read before the points, so a point's tag never overwrites what they say."""
        d = self.devices.get(tag)
        if d is None:
            d = self.devices[tag] = Device(tag)
        for k, v in facts.items():
            if v not in ("", None) and getattr(d, k) in ("", None):
                setattr(d, k, v)
        return d

    def connect(self, wire, frm, to, sheet):
        self.connections.append(Connection(wire, frm, to, sheet))
        return wire

    def rack(self, n=0):
        """The parts of rack n, in slot order."""
        return sorted((d for d in self.devices.values() if d.place == "RACK" and d.rack == n), key=lambda d: d.slot)

    def racks(self):
        return sorted({d.rack for d in self.devices.values() if d.place == "RACK"})


class Racks(list):
    """[(slot, catalog)] of every rack part in the panel, as the Rack tab lists them; .of[n] holds rack n's own
    rows and .first the lowest rack's (the one the 24VDC sheet and the panel's type are read from). A panel
    with two controllers has two racks (a Nexicon pump panel: one station each)."""

    def __init__(self):
        super().__init__()
        self.of = {}

    def add(self, rack, slot, catalog):
        self.append((slot, catalog))
        self.of.setdefault(rack, []).append((slot, catalog))

    @property
    def first(self):
        return self.of[min(self.of)] if self.of else []
