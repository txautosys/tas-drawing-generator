"""Put a panel's BOM in TAS's reading order and renumber its items (DRW-034).

    python generator/bom_order.py "<workbook>.xlsx" PANEL

The order, by what the part is (its Kind in Library/Parts.xlsx):
  1 the enclosure, its subpanel, an inner door
  2 the smart parts: controller and its modules, operator panel, switches, gateways, modems
  3 power, in the order the power flows: the incoming AC terminals (POWER_TERMINALS) first, then disconnects,
    breakers, starters, drives, supplies (Matt 2026-12-03: the AC terminal blocks before the power supply)
  4 what is on the door: lights, switches, meters
  5 relays
  6 terminal blocks: the I/O terminals, then their covers and jumpers
  7 DIN rail, clamps, markers, duct, labels and the rest
  8 what ships loose (its description says SHIPS LOOSE), last: the BOM sheet sets it apart under SHIP LOOSE
Within a group the lines keep the order they had. Run it after the BOM is complete (after `layout.py --bom`); the
drawings take their balloon numbers from the Item column.
"""
import sys

import openpyxl

import front
import library

GROUPS = [
    {"ENCLOSURE", "SUBPANEL", "INNER PANEL", "PULL SECTION"},
    {"CONTROLLER", "ADAPTER", "CHASSIS", "BUS SUPPLY", "MACHINE MODULE", "IO MODULE", "DI", "DO", "AI", "AO", "END CAP", "RTB", "HMI",
     "COMPUTER", "SWITCH", "GATEWAY", "GATEWAY SLED", "REMOTE ACCESS", "MEDIA CONVERTER", "RS-485 ISOLATOR", "SIGNAL CONDITIONER",
     "ALARM MONITOR", "SFP", "FIBER DISTRIBUTOR", "IS BARRIER", "BASE UNIT", "MEMORY CARD", "MOUNTING RAIL"},
    {"DISCONNECT", "DISCONNECT HANDLE", "BREAKER", "BREAKER ACCESSORY", "PROTECTOR", "CONTACTOR", "DRIVE", "DRIVE OPTION", "DRIVE KEYPAD",
     "DRIVE KEYPAD BEZEL", "REACTOR", "FUSE HOLDER", "FUSE", "DISTRIBUTION BLOCK", "DISTRIBUTION BLOCK COVER", "SURGE PROTECTOR",
     "TRANSFORMER", "TRANSFORMER COVER", "POWER SUPPLY", "UPS", "REDUNDANCY MODULE", "SAFETY RELAY", "PHASE MONITOR", "AIR CONDITIONER",
     "THERMOSTAT", "RECEPTACLE", "CURRENT TRANSDUCER", "POWER MONITOR", "POWER DISTRIBUTION", "CONTACTOR ACCESSORY", "FAN"},
    {"PILOT LIGHT", "PUSHBUTTON", "SELECTOR SWITCH", "HOUR METER", "PANEL METER", "GUARD", "CONTACT BLOCK", "HMI HOOD", "STACK LIGHT",
     "HORN", "VOLTAGE TEST PORT", "ENCLOSURE LIGHT", "DOOR SWITCH", "OPERATOR ACCESSORY"},
    {"RELAY", "RELAY SOCKET"},
    {"TERMINAL", "TERMINAL COVER", "JUMPER", "GROUND BAR", "GROUND LUG"},
]
# the terminals power comes in on: feed-through and ground blocks of 6 mm2 and up
POWER_TERMINALS = ("3044131", "3044157", "3044225", "3044241", "3044102", "3044128")


def key(catalog, description=""):
    if front.ship_loose(description):
        return len(GROUPS) + 1, 0
    kind = str(library.parts().get(catalog, {}).get("Kind") or "").upper()
    group = next((n for n, kinds in enumerate(GROUPS) if kind in kinds), len(GROUPS))
    within = 0
    if kind == "TERMINAL" and catalog in POWER_TERMINALS:     # with the power they bring in, ahead of breakers and supplies
        return 2, 0
    if group == 2:
        within = 1
    if kind == "TERMINAL":
        within = 1
    elif kind in ("TERMINAL COVER", "JUMPER"):
        within = 2
    elif kind in ("GROUND BAR", "GROUND LUG"):
        within = 3
    return group, within


def order(path, panel):
    wb = openpyxl.load_workbook(path)
    ws = wb["BOM"]
    head = [c.value for c in ws[1]]
    item, cat, desc = head.index("Item"), head.index("Catalog"), head.index("Description")
    rows = [[c.value for c in r] for r in ws.iter_rows(min_row=2)]
    mine = [r for r in rows if r[0] == panel]
    if not mine:
        sys.exit(f"{path}: no BOM rows for {panel}")
    mine = [r for _, r in sorted(enumerate(mine), key=lambda x: (*key(str(x[1][cat] or ""), x[1][desc]), x[0]))]
    for n, r in enumerate(mine, start=1):
        r[item] = n
    first = next(i for i, r in enumerate(rows) if r[0] == panel)
    rest = [r for r in rows if r[0] != panel]
    ws.delete_rows(2, ws.max_row)
    for r in rest[:first] + mine + rest[first:]:
        ws.append(r)
    wb.save(path)
    print(f"{panel}: {len(mine)} BOM lines in order")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    order(sys.argv[1], sys.argv[2])
