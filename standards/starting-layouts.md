# Starting layouts

A layout is not drawn from a blank tab. The agent picks the plan of a panel TAS has built that is the same
type, copies it, changes the parts, measures, and adjusts by judgment; then a reviewer that did not build it
checks it against `review-layout.md`. Code copies, measures and draws; it chooses nothing.

    python generator/start_layout.py "<workbook>.xlsx" PANEL --from "<source workbook>.xlsx" SOURCE_PANEL
    python generator/layout.py "<workbook>.xlsx" PANEL --sizes

The first command lists the parts the copied plan names that the new panel's BOM lacks: those cells are what
to change. A correction a reviewer makes to a layout of a type is made to that type's source plan too, or
written under its heading here, so the next panel of the type starts from it.

Every entry is a Guideline, proposed 2026-11-13, pending Jose. The rules behind them are in `layout.md`.

## Which plan to start from

| Type | Start from (workbook, panel) | Subpanel there |
|---|---|---|
| PLC panel, 5069 rack | `examples/Waste Connections/HOFL/Drawings/W258138 HOFL.xlsx`, MPP | CP6036 |
| RIO panel, 5069 | the same workbook, POND-RIO (TF-RIO, WELL-RIO for more cards) | CP3630 |
| Small PLC panel, Micro800 | `examples/Exxon East TX/Well Panel/Drawings/W269211 Well Panel.xlsx`, WELL-PNL | as there |
| Junction box | `examples/Junction Box Demo/Drawings/W000001 Junction Box Demo.xlsx`, JB1 | as there |
| Drive panel, several drives | `examples/Dorfer/Rainmaker Drive Panel/Drawings/W268709 Rainmaker.xlsx`, DRIVE | SCE-60BFP42 |
| Starters and drives with a PLC | `examples/SPM/PCC/Drawings/W234546 SPM PCC.xlsx`, PCC | A72P72 |
| Drives with a small PLC (mixed) | Rainmaker's DRIVE, changed as SL-003 says | 44 x 56 in |

No source yet: a single large drive on blocks (EnLink, stock 15 and 25 HP), a starter-only panel (Pioneer
Stingray), a solar or battery panel, a servo panel built for real. Start those from the nearest type and say so.

### SL-001 A PLC or RIO panel: power and network on the top row, the rack under it, strips in columns below
Guideline. Row 1: incoming 120 VAC with its breaker, the 24 V supply joined to it, then gateway, switch and
remote access at the right. Row 2: the rack alone. Columns under the rack, one a kind of I/O in rack order: 24 V
distribution and the DI strips, the DO relays and terminals, the analogue strips. Duct at the sides, on top,
under each row and between columns; the duct under the rack is the widest.
What changes from job to job: the number of columns (one a kind of I/O until a column is full), the duct sizes
(LAY-011), the subpanel (the smallest stock one with about 20% spare, LAY-001).
Seen in: HOFL MPP and its three RIOs, JED.

### SL-002 A drive panel: a bay for the drives, the main above the control side, rows by voltage going down
Guideline. Areas: DRIVES at the left, as wide as the drives side by side with their side clearance and as tall
as the subpanel; MAIN at the top of what is left (main breaker, distribution block); CONTROL the rest. In
CONTROL, row 1 is the branch protection and surge, row 2 the 24 V supply with its distribution and the drives'
control terminals, the last row the motor terminals, with no duct under them (LAY-027). A 4 in duct stands
between the bay and the control side. Each drive is set by x, y so that the maker's clearance is clear above
and below (LAY-037); two tiers of drives share the clearance between them.
What changes: the bay's width; one tier or two; whether the motor leads land on terminals at all.
Seen in: Rainmaker.

### SL-003 Drives with a small PLC (mixed): the drive panel's areas, with the controller on the supply's row
Guideline. As SL-002, and: the controller and its I/O modules stand on the row with the 24 V supply and the
switch; the I/O terminals take the last row and the output relays a column under it. Servo drives take their
motor and feedback cables directly, so there is no motor terminal row. A transformer stands in the drive bay
under the drives, clear of their clearance, when the MAIN area has no room.
What changes: everything about the drives until their family is settled.
Seen in: one trial only, Leonardo ILCP (2026-11-13, placeholder parts; 44 x 56 in). Its reviewer-visible faults
are the things to fix first on the next: balloons had no clear space under the main breaker, and the relay
column stood in mid-panel under three rows.

### SL-004 Starters and drives with a PLC: control at the left, the main beside it, drives above the branches
Guideline. Four areas: CONTROL a column at the left, laid out as SL-001; MAIN beside it (main switch,
distribution blocks, ground lug); DRIVES across the top of what is left; BRANCH the rest, the starters in
columns: protector, contactor, motor terminals, a column a group of motors.
What changes: the number of branch columns; whether the drives need the top bay.
Seen in: SPM PCC.

### SL-005 Several controllers in one tall panel: a row each pair, two DIN columns, a controller a quadrant
Guideline. One section, no areas. Top row: power at the left with the 24 VDC distribution beside the supply, network at the right. Then a row for each pair of
controllers. Under the rows, two columns of DIN rail, each controller's terminals in the quadrant on its own
side: the upper row's controllers in the top halves, the lower row's in the bottom halves. 3X4 duct on every run.
Space for a future controller is laid out the same way (LAY-043).
What changes: the number of controller rows.
Seen in: Axia Ranchland Auto Sensory panel (2026-11-13, 32 x 78 in), as Matt laid it out: "power to the left" and the network at the right of the top row, "next row plc, next row PLC 2 row, two columns of din rail running 3X4 panduit everywhere";
"each controller gets a quadrant".
