# Layout

Where parts go on the subpanel, and how big the subpanel needs to be. Drawn from the eight
sample packages; the measurements behind each entry are in `samples.md`.

Samples: HOFL Pond RIO, Tank Farm RIO, Main Pump Panel; JED Pond RIO, Well RIO; SPM PLC panel;
Titan PLC panel (C1D2). The Exxon pump panel is a motor starter panel with no DIN rail rows.

## Sizing

### LAY-001 Spare room is a card or two of growth
Guideline. Leave room on the backplane for one or two more I/O cards: rack slots plus the
terminal blocks, relays and duct those cards bring. That is roughly 20% of DIN rail length.
Pick the smallest stock enclosure and backplane that gives it (Library/Parts.xlsx Stock: the
Hoffman and Saginaw pairs TAS buys; `layout.py --sizes` names it), show Matt the layout, and
adjust from there. A repeat of a board TAS has built keeps that board's layout first (LAY-009).
Why: the I/O list already carries about 20% more I/O than was identified at quote, so the BOM
has growth built in; adding more than a card or two is unlikely. Oversized enclosures are bad.
Source: Matt 2026-11-10.
Varies: growth can go into more horizontal rows, a wider panel (more terminal columns) or a
taller panel (longer terminal rails per column); choose what keeps the panel nearest a standard
size.

### LAY-008 How much room the samples left
Guideline (calibration for LAY-001). On the RIOs the rack had 1.8 to 4.5 in of spare top rail
beside it (two to five cards); Main Pump's rack row had 5.7 in. The terminal columns were uneven:
the busiest column in each panel was nearly full (1.7 in free on Tank Farm, 0.3 in on Main Pump),
while another had 4 to 11 in free. So spare is judged per panel, by where the next card would
go: rack rail for the card, and a column with room for its strip (about 4.3 in for 16 DI, 2.4 in
for 8 analog, 8.5 to 9 in for 16 DO with relays).
Seen in: samples.md, How full.

### LAY-009 Start from what we have built before
Guideline. Before laying out a panel, look for similar panels we have already built (same
customer, same kind of panel: `python generator/panels.py --type RIO --di 32 ...` lists the
record, most similar first) and start from their proven design: enclosure, duct frame, rail
positions, arrangement. Where panels are alike, reusing one layout is often better than
optimising each for space. Depart from it when it does not make sense: the parts do not fit with
growth room, or the panel is different enough to deserve its own layout.
Why: proven elements carry less risk, and the shop builds alike panels faster. Not required:
it is a preference to weigh.
Seen in: four Waste Connections RIOs on two projects, all CSD363012 / CP3630 with identical
ducts and rails, from 4 to 7 cards (HOFL drawn, then copied and modified for JED). Civitas:
four well pad panels and the University main panel on one CP4836 frame, 5 to 9 AI cards, spare
cards drawn and wired. Mutts Cutts drawn twice with only the controller swapped (1769 and
Micro850); JH Newbury on IDEC and ABB in one 36x36 layout.
Order with LAY-001: a board TAS has built before keeps its proven layout and enclosure even when
a smaller stock size would fit; a new board is sized to the smallest stock fit with growth room.
Watch: copied packages carry stale text (titles, BOM counts, slot markers); the generator
recalculates these, so a copy is only a starting plan.
Source: Matt 2026-11-10 (stock pairs and the order with LAY-009: Matt 2026-11-10).

## The duct frame

### LAY-010 Ducts frame every row and column
Guideline. A vertical duct runs the full height at each side; a duct runs across the top; a duct
runs under each horizontal row of parts; a vertical duct runs between neighbouring terminal
columns. No duct along the bottom: terminal rails run down to the bottom edge, where the field
wiring comes in. They and the vertical ducts stop 0.25 in short of it, clear of a bent subpanel's fold
(Matt 2026-11-13, Leonardo SCP on a Hoffman A60P60: "slightly off the backplane on the bottom, it looks weird").
Seen in: all seven DIN rail samples; Civitas, Magnolia, Brookston, Newbury, XTO.
Varies: Exxon frames only its small control area. A panel with no field wiring from below (comms,
RMC) can take a bottom duct and lay its strips in horizontal rows (Cow Horn RMC).

### LAY-019 Rail and duct quantities follow the plan
Rule. The BOM buys one 2 m DIN rail per rail run (each row and each terminal column) and one duct
stick per duct run: two sides, the top, one under each row, one between each pair of columns, by
size. The BOM lines carry Rule LAYOUT, so the build counts them from the plan.
Seen in: HOFL Main Pump (5 rails; 2x4 x2, 3x4 x2, 4x4 x3), the Pond and Well RIOs (3 rails; 2x4 x2,
3x4 x3), Tank Farm Rev C (4 rails; 3x4 x4).

### LAY-011 Duct size follows the wire count
Guideline. 2x4 (2.25 in) is the default across the top and under a rack of up to about 7 cards.
Go to 4x4 under a rack of about 20 cards and between its terminal columns. Between terminal
columns 3x4 is usual; side ducts are 3x4 or 2x4 (the samples differ by customer, not by panel
width). Small panels drop to 1.5x4 across the top.
Seen in: RIOs 3x4 sides, 2x4 top and under the rack (4 to 7 cards), one 3x4 between columns;
Main Pump 4x4 under 20 cards and between columns; SPM (22 in wide) 2x4 sides, 1.5x4 top;
Titan 2x4 sides, 3x4 between columns.
Why: duct fill. Designers size by experience, not calculation; when unsure, take the next size
up under the rack, where every card's wiring passes.

## Rows of parts on a rail

### LAY-002 End clamps hold every block
Rule. A row is blocks of parts butted together; every block starts and ends with an end clamp.
Why: parts slide on the rail without them.
Seen in: every sample with DIN rails.  Source: Matt 2026-11-09.

### LAY-003 A clamp closes a run of terminals
Guideline. Inside a block, a clamp also closes a run of terminal blocks before the next group
(after CB1's L, N, GND terminals and before the 24VDC supply). Down a column the same rule closes the
24VDC DIST block's breaker run: end clamp, marker, CB2, the 0V incoming terminal (UT 6, "1" on sheet 2000),
clamp, the 16 fused terminals, end clamp. The Well Panel drew CB2 above its marker and no clamp before the
fused terminals until 2026-11-10; the extra clamp is counted (BOM item 5, Rule LAYOUT).
Seen in: HOFL and JED Pond RIO, Well RIO, Tank Farm RIO (SUB sheets, the 24VDC DIST block).
Varies: Titan puts groups straight after terminals with no clamp between.

### LAY-004 A marker names each group
Guideline. Each group in a block starts with a marker carrier naming it: INCOMING 120VAC, PWS1,
ESW, DA50, TOSIBOX. The PLC rack has none; its slots are labelled above the modules. The marker comes
first, ahead of the group's breaker (INCOMING 120VAC then CB1; 24VDC DIST then CB2), in rows and in columns.
A name fits its carrier: written at the usual size (3.5 pt at 1/4") when it does, shrunk until it has 1 pt clear at each end
when it does not (INCOMING 120VAC is 35.8 pt at 3.5 pt on a 33.4 pt carrier; TAS writes it at 3.04 pt on the Pond RIO sheet).
QC checks it against the name and carrier boxes the generator embeds (qc.marker_labels).
Seen in: all Waste Connections samples, SPM ("24VDC INCOMING", "ETHERNET SWITCH"). The supply's tag is PWS1,
as on the wiring sheets and the SYM legend (DRW-023); the TAS SUB sheets' "PSW1" is a slip.
Source: third layout-qc review of the Well Panel, 2026-11-10 (the marker text ran past its carrier).

### LAY-005 Power left, rack next, network right
Guideline. Left to right on the top rail: incoming power (CB1 and its terminals) with the 24VDC
supply, the PLC rack a short gap after it, then the network gear (radio or gateway, switch,
remote access) at the right end.
Why: power enters at the top left; the rack sits central to the I/O below it.
Seen in: all Waste Connections samples, SPM.
Varies: Titan puts 120VAC and 24VDC distribution on the top rail and the rack on its own row. A gateway that
does not fit the right end (rail left after the switch, row height with its antenna jack) goes at the foot of a
terminal column with room; the plan's Notes say why (Well Panel: 1.2 in free, the gateway's block needs 2.8 in).
There it is turned a quarter, its long side across the column (LAY-020).

### LAY-006 Spare rail where the rack grows
Guideline. Leave the spare rail between the rack and the network gear.
Why: a new card goes on the end of the rack.
Seen in: HOFL and JED Pond RIO, Tank Farm RIO, Well RIO.

### LAY-007 A long rack gets its own rail
Guideline. When the rack will not share the top rail with power and network, give it its own
rail between ducts, under the power row.
Seen in: Main Pump Panel (20 slots), Titan (ControlLogix chassis).

### LAY-016 Or split the rack with an adapter
Guideline. Instead of its own row, a long rack can be split on the same row: a 5069-AENTR on a
second DIN segment carries the next cards, slot numbers running on (R0/S9 after the adapter), the
adapter on the switch.
Seen in: Civitas East Pad 1 and the West pads (9 or more cards on a CP4836).

### LAY-012 Row height
Guideline. A row holding 5069 modules gets about 7 in between its ducts (modules are 5.8 in
tall), so the part bodies clear the ducts by 0.5 to 1 in for wiring; a row of terminals, breakers
and supplies gets about 6 in. The rail sits central in the row.
Seen in: RIOs and SPM 7.0 to 7.1 in; Main Pump 8.8 in (power) and 8.2 in (rack); Titan 6.0 in.

## Terminal columns

### LAY-013 One rail per column, below the rows
Guideline. Under the horizontal rows the panel is divided into terminal columns by vertical
ducts, one DIN rail centred in each, running from the duct above to the bottom edge. Two columns
on a 28 in wide panel, three on 33 to 34 in; a narrow panel can take three narrower columns
(SPM: 4.1 to 4.7 in between ducts on 22 in).
Seen in: all DIN rail samples.

### LAY-014 Strips run in slot order, DI left to analog right
Guideline. Strips go top down, columns left to right, in rack slot order: the 24VDC
distribution strip first (its breaker CB2 on top, 16 fused terminals), then DI, DO, AI, AO. When a
column fills, carry on at the top of the next. With two columns, DI stays left and DO, AI and AO
share the right; with three, roughly DI | DO | analog.
Why: field wiring for a card lands in one place, near its card, and signal types stay apart.
Seen in: every DIN rail sample (Main Pump: the sixth DI strip heads the DO column).
Varies: Titan puts its 24VDC distribution on the top rail and a safety relay ahead of the DO strips.

### LAY-015 Strips of a kind butt into one block
Guideline. Down a column, strips of the same kind butt together as one block: end clamp, then
for each strip a marker naming it and its terminals, end clamp. No clamps between strips of the
same kind; a new kind (or the 24VDC distribution strip) starts a new block, a little apart (0.2 to
0.6 in). DO strips put the 16 relays first, then the 16 field terminals. Spare collects at the
bottom of each column. A card added later butts onto its kind's block: about 4.3 in for 16 DI,
2.4 in for 8 analog.
Seen in: HOFL Tank Farm left column (R0S1-DI and R0S2-DI butted, a marker between); Main Pump
(DI strips at 4.3 in, AI at 2.35 in); the RIOs' right columns (DO, AI, AO as separate blocks).
Marker names vary by customer: R0S1-DI (Waste Connections), R0/S1 DI (SPM), TS:R0S7 DI (Titan),
R0:S1-DI (Civitas); non-AB platforms by type (DI-1, AI-3). The generator writes only R0S<slot>-<kind>
on rack 0 today; another customer's format is a code change, so ask before promising it. Late cards land under their kind's
block (RENA rev B).

### LAY-017 Comms strips at the foot of the analog column, or their own
Guideline. RS-485 isolators or hubs and their fused strips go at the foot of the analog column, or
in a column of their own on a large panel.
The Modbus terminals are one strip, "MODBUS", alternating per device: a fused 3214366 for the device's
24 V, then a 3214360 pass-through for its A, B and GND, so each device lands power and signal in one spot
(Matt 2026-12-02, Payzone data box: "for each point we have a fused power dist block and we alternate that
between the modbus A/B signals ... ease of wiring"). Counts as before: one of each per device (DRW-020).
In the plan: Parts "3214366, 3214360, 3214366, 3214360 ..." once per device; the SUB sheet balloons each
catalog once. The same for any field device that takes power and a signal pair, such as encoders (ENCODER TB: fused power, then A+, B+, 0V per encoder, Matt 2026-12-02). The tool alternates any strip other than a card's or 24VDC DIST that holds equal counts of the two, and merges a MODBUS PWR strip butted to its pass-through strip (layout_plan.modbus_alternating). The hub goes above it, its outputs landing on the strip below it. (Until 2026-12-02 this
rule said two strips, all the fused MODBUS PWR butted to all the pass-throughs: that was wrong.) Different kinds, but one block when the column is short
of rail: the XTO ETX 5 Skids Modbus panel draws them as two blocks with their own clamps, one in each of two columns.
Seen in: RENA CTB (own column; per device fuse, 0VDC, A, B, GND). On its BOM sheet (sheet 6) the column opens
with the stacked hubs (QTY 3 STACKED, item I) and the terminal blocks (V fused, X pass-through) hang below
them. Civitas University (BOM sheet, middle column): hub, its RS-485-1 strips, the second hub, its strips. XTO ETX
5 Skids (W2610253, SUB): no hub in the panel, the two blocks in two columns under the DA30. No sample puts a hub
below its strips; LAY-017 said "below" until the Well Panel review, which found the drawing (hub above) matching
the samples.
Varies: Civitas University (top of the middle column).
The hub's outputs and each device's terminals are drawn on the RS485 sheets (DRW-028); the SUB sheet only places them.

### LAY-020 Devices in a column: centred, several side by side
Guideline. A device at the foot of a terminal column (RS-485 hub, switch) is centred on the
column; two or more of one device sit side by side across it, taking one device's length of the
column, when they fit its width. Fewer, larger devices before more: one 8-port RS-485 hub
(HUB-485-8) for 5 to 8 serial devices rather than two 4-port.
Source: Matt 2026-11-10 ("you stack hubs"; "they make an 8 port version also"), Exxon East TX
Well Panel. CommFront lists its hubs as stackable.
Data: a part drawn this way has COLUMN CENTRED in the Placement column of `Library/Parts.xlsx`
(gateways, RS-485 hubs, switches, remote access, signal conditioners); the drawing reads it. A
CommFront hub is drawn as its library drawing is, 4.98 in wide across the column.
The SignalFire DIN gateway always mounts perpendicular to its DIN rail: upright on a row, and on a column's vertical
rail turned a quarter, its 6.0 in across the column and its 1.6 in down the rail, the antenna jack toward the duct
beside it. Never with its long side down the rail (Matt 2026-11-19, Well Panel: "item 18 is the wrong orientation it
always mount perpendicular to the din rail"). Data: Placement ROW, COLUMN TURNED on GWDINV2-RS485; a gateway alone
in a column group is a device, not a breaker heading a strip (layout_plan).

### LAY-021 Room for a lead beyond a connector
Guideline. A part with a connector that takes a lead leaves clear rail beyond that connector's face before the next block: 1.0 in
unless the maker gives more. The faces are the wired ones: the SignalFire gateway's SMA antenna jack on its bottom edge always
(below), and its top plug, the local I/O terminal blocks (Ain, Dout, Din and the output module port, screws up), only on a job
that wires them (none on the Well Panel, which uses the gateway's RS-485 and power: both are 2-position blocks on the face, MODBUS A
and B, 6-36VDC and GND, whose leads run to the ducts). Data: the part's Clearance (in) column in `Library/Parts.xlsx`: one number is
the room below (GWDINV2-RS485: 1.0), or the faces written out, "ABOVE 1.0 BELOW 1.0", for a part whose top connectors are wired
(library.clearance; the strip drawing adds each beyond the part).
Why: the antenna lead needs room to leave the jack and bend; a jack touching the end clamp has none. A plug nobody wires needs none.
Source: layout-qc review of the Well Panel, 2026-11-10; fifth review, 2026-11-11 (the gateway's top plug butted the GATEWAY marker:
the SignalFire DIN Gateway v2 RS485 manual 960-0097-01 Rev 1.5 p5 and the datasheet DINGATEWAYDS 10.10.24 show it is the local I/O
blocks, unwired here). No SignalFire clearance figure was found (the datasheet and drawing 965-0009-01 give the 6.0 in height with the
jack); 1.0 in is a straight SMA plug and the cable's bend, a default for Matt to adjust.

### LAY-022 Parts on a rail butt: none overlaps another
Rule. No two parts drawn on the subpanel overlap, one on top of the other: an end clamp butts the part beside it and does not run
under it. The exception is the PLC rack, whose modules butt at their pitch with their bus connectors overlapping, as the modules
do. A part is placed by its outline: a drawing that puts its origin inside the part (the 2080-L50E-48QWB's latch sticks out 0.142 in
left of its origin, from which its pitches are measured) is shifted by the lip, so the clamp before it touches the outline and the
pitches along the rail stay as the library has them (panel_layouts._block). Checked by `qc.part_overlap` against the outlines the
generator embeds (a rack module is flagged "rack": two of those may overlap).
Why: parts that overlap cannot be mounted; the screw of a clamp under a controller is cut off.
Source: third layout-qc review of the Well Panel, 2026-11-10 (the end clamp left of the controller overlapped it by 2.55 pt).

## Areas of a panel

A backplane is cut into areas (the Layout tab's AREA rows). Each area is of a kind and follows the guidelines
of its kind; a custom panel is several kinds on one backplane. The kinds seen so far: CONTROL (supplies, rack,
I/O strips: LAY-001 to LAY-022), 480V (LAY-023, LAY-025 to LAY-027, LAY-030), DRIVE BAY (LAY-027, LAY-028) and
I.S. (LAY-031). LAY-035 says what gives when the areas do not fit. LAY-024 to LAY-034 are proposed 2026-11-12 from the drive panel samples
(`Samples/notes/drive_panels.md`) and wait for Jose. The agent proposes the areas and says which guideline it
bent; `layout_plan.py` measures the proposal and refuses what does not fit.

### LAY-023 The 480V area is its own, behind its own duct
Guideline (proposed 2026-11-11, pending Jose; the Layout tab's AREA and MOUNT rows lay it out, grey ducts and area
leaders are not drawn yet). On a
panel with motors, the control parts (supplies, rack, I/O strips) keep their own duct-framed area and the
480V parts another, a full-height duct between them. Ducts that carry 480V are grey and labelled "(480VAC)",
all others white, said in a drawing note; a narrow white duct beside a 480V one carries the 24V coil wiring.
Drives, the main disconnect and the distribution blocks bolt to the backplane; protectors and contactors
sit on rail in columns in motor order, the motor field strips TS:Mn in a column beside them. Leaders name
each area on the SUB sheet.
Why: separation of power and signal wiring, and a shop that can see which duct is which.
Seen in: SPM PCC SUB (68 x 68: control third at the left, notes 1 and 2), SPM PTS1 and PTS2 SUB, Rainmaker
SUB (a 4x4 duct between a drive area and a power area). Source: sample review 2026-11-11.
Varies: no sample draws or notes a clearance round a drive (SPM PCC drives measure about 1 in apart); the
maker's clearance is in the part's library row and is the tool's to apply.

### LAY-024 Name the areas before placing a part
Guideline (proposed, pending Jose). From the request, list the kinds of area the panel needs and give each a
side and a width before any part is placed: a CONTROL area when there is a rack or I/O; a 480V area when there
is a disconnect or a motor branch; a DRIVE BAY for each group of large drives (LAY-027); an I.S. area when
there are barriers. A panel with one drive and no rack is a 480V area and a bay, or a bay alone (LAY-028).
Why: each kind has its own ducts and its own order of parts; choosing them first is what makes a combined
panel a sum of known layouts and not a new invention.
Seen in: Landfill SUB (control and 480V), 15 HP and 25 HP stock VFD SUB (bay and 480V with the
control rails under it), RRC 3 VFD layout (control, 120 VAC row, 480V), Rainmaker SUB (bay and power), SPM PCC
SUB. Source: sample review 2026-11-12; Matt 2026-11-12 (a custom panel combines several layouts, each
following its own guidelines in the area it occupies).

### LAY-025 480V at the right, control at the left, a full-height duct between
Guideline (proposed, pending Jose). The 480V area takes the side of the door handle, the right on a
left-hinged door, so the disconnect sits behind its handle; the control area takes the left. A 2x4 duct (4x4
on the largest) runs the full height between them and belongs to neither. On a two-door enclosure the
480V area is behind one door with the disconnect handle and the control area behind the other with the HMI.
Widths seen: 15.5 to 16.1 in for a 480V area with a 40 to 60 A disconnect and drives to 10 HP; 21 in with
a 150 A disconnect and four protectors.
Why: the disconnect's shaft or cable fixes where it can go; everything 480V gathers by it so the 480V
wiring stays short and on one side of one duct.
Seen in: WM (2x4 at about 24 in of 44; disconnect on the right door, HMI on the left), 15 HP and 25 HP (2x4 at
16 5/16 of 33), RRC (right column), Rainmaker (4x4), SPM PCC (control third at the left), EnLink 60 HP
(disconnect at the right, by the flange).
Varies: the side is a request choice (Matt 2026-11-12: "480 on the left side of the panel with a through-door
disconnect"); with a right-hinged door or a left flange the areas swap.

### LAY-026 A 480V area follows the circuit from the top down
Guideline (proposed, pending Jose). Top cell: the main disconnect, with the distribution block beside or
under it and the control transformer beside it, all bolted to the backplane. Next a rail of branch protection
in motor order (protectors, or breakers, the transformer's and the air conditioner's breakers at its start).
Next the drives or starters, in motor order (LAY-027). At the bottom a rail of motor terminals TS:Mn in motor
order from the left, the incoming power terminals at its right end. A duct runs between each cell and the
next.
Why: the wiring then runs one way, each conductor a short drop into the next cell, and the field cables
land together at the bottom where the conduits enter.
Seen in: WM (disconnect and blocks; breaker and two protectors; two drives; M1, M2 and INCOMING POWER), RRC
(disconnect and block; CB4, CB1 to CB3; three drives; three motor groups), 15 HP and 25 HP (transformer and
disconnect; its breaker and PDB2), Rainmaker (disconnect and PDB2; breaker rail).
Varies: with many branches the cells become columns, side by side in the same order: SPM PCC stands 13
protectors, 12 contactors and 14 motor strips on three vertical rails about 44 in long, left to right, each
device turned onto its rail and level with its motor's row, a grey duct between the columns (a Layout
COLUMN of parts with Placement COLUMN TURNED). Vertex lands every field cable on a top row, where its
conduits enter; the field rail goes on the side the conduits enter and the order above reverses with it. Rainmaker puts each motor's terminals beside
its drive in the bay.

### LAY-027 Small drives in the 480V column, large drives in a bay of their own
Guideline (proposed, pending Jose). Drives to 10 HP sit in the 480V area as one cell, side by side in motor
order, between the protection rail and the motor terminals. Drives of 15 HP and more take a DRIVE BAY: a bare
piece of backplane the full height of the panel, no duct through it, the drive at the top and under it the
incoming block and the motor block side by side, a ground lug beside each. Between 10 and 15 HP no sample
decides: go by whether the drive and its clearance fit the cell.
Why: a large drive's conductors (6 AWG and larger in the samples) do not go in duct, its heat needs the
clear space above and below, and its motor cable lands straight under it.
Seen in: WM (two 10 HP in the column, about 5 in apart), RRC (three 1 HP side by side); 15 HP and 25 HP stock
VFD (bay 16 5/16 in wide), EnLink 60 HP.
Varies: SPM PCC stands its drives about 1 in apart in a framed area; no sample draws or notes a clearance, so
the spacing is the maker's, from the part's library row. Rainmaker (W268709 rev B sheet 8, as built) is not a bare
bay: a section 28.46 in wide holds two rows of drives, the two 30 HP at the top 1.6 in apart with a 1.5X2 duct
under them, a 2X4 over the two 20 HP and a 1.5X2 under them, a 1.5X2 down the left of the 20 HP and a 2X4 across
the foot; each motor's terminals (UT 35, three and a PE) stand on two short rails beside the 20 HP drives with a
2X4 between the rails (corrected 2026-11-18: this entry had said "no duct through it" of Rainmaker, and the
2026-11-12 trial drew the bay bare).

### LAY-028 A single large drive: reactors under it, in at one side and out at the other
Guideline (proposed, pending Jose; one sample). A panel that is one large drive has no duct frame. The drive
hangs at the top centre, the fused disconnect beside it on the handle side. Under the drive the line reactor
at the left and the load reactor at the right; under those the incoming block at the left and the drive
output block at the right, a ground lug beside each. The only duct is a vertical one beside the drive for its
control wiring, to a short rail of control terminals. Leaders name each part and give the incoming wire size.
Why: the power path is a loop down one side and up, with no crossing, and the incoming and motor cables
enter at the bottom on opposite sides.
Seen in: EnLink 60 HP SUB (72 x 33.75).

### LAY-029 Voltage steps down from the top
Guideline (proposed, pending Jose). Where one area holds more than one voltage, the rails run from the
highest at the top to the lowest at the bottom: 480 VAC, then 120 VAC distribution, then the 24 V supply and
its distribution, then control and field terminals and relays. On a panel with a rack the 120 VAC and 24 V
row is the top row of the control area and the I/O strips are at its bottom.
Why: each supply feeds the row below it, and the low-level field wiring stays furthest from the 480V cell.
Seen in: 15 HP and 25 HP (transformer and disconnect; 480 VAC block; 120 VAC and control terminals; status
terminals and relays), RRC (120 VAC row; 24 VDC distribution; rack; I/O strips), WM (120 VAC and supply row;
controller; terminal columns).

### LAY-030 Grey duct for 480V and 120 VAC, white for 24 V, and a legend
Guideline (proposed, pending Jose). Widens LAY-023's duct colours: the ducts of a 480V area and of a 120 VAC
row are grey, those of 24 V and signal wiring white, and the SUB sheet says which is which in a note or a
legend. Where a drive's control wiring must cross the 480V area it gets its own narrow white duct beside the
grey one. Ducts between the cells of a 480V area can be shallow (1.5x1 seen), since few conductors cross them.
Why: as LAY-023.
Seen in: RRC (legend "HIGH VOLTAGE WIREWAY" and "LOW VOLTAGE WIREWAY"; a 1x2 white duct under the drives
over a 2x4 grey one), WM (1.5x1 grey between the 480V cells, white in the control area), SPM PCC.
Varies: the 15 HP, 25 HP and Rainmaker sheets do not say a colour.

### LAY-031 Intrinsically safe barriers get an area and a duct of their own
Guideline (proposed, pending Jose; one sample). Barriers sit on their own rail in an I.S. area at the foot
of the control area, away from the 480V area. The duct that carries their field side is labelled "(I.S.)"
and carries nothing else, or a shared duct is split with a divider, said in a drawing note.
Why: I.S. field wiring must be kept apart from every other circuit.
Seen in: WM SUB (ISB1 and ISB2 in 1x4 "(I.S.)" ducts at the bottom left; note 1 gives the divider
alternative).

### LAY-032 Cooling on the side wall away from the disconnect, sized from a heat table
Guideline (proposed, pending Jose). An air conditioner or fan goes on the side wall opposite the disconnect
handle, the left on these panels. The 480V sheet carries a heat table (each part, its watts, the total in
watts and BTU/hr) that the unit is chosen from, and a 120 VAC load table when a transformer feeds the
panel's 120 VAC. The unit's own breaker is in the 480V area when the unit is 480 VAC.
Why: the handle side wall is taken by the flange or shaft, and the table shows the reviewer why the unit
is the size it is.
Seen in: WM (0000: 966.5 W, 3,366 BTU/hr against a 4,000 BTU/hr unit; 3,628 VA of 5,000), EnLink 60 HP
(6,000 BTU/hr unit on the left wall, its 5 A breaker under the disconnect), RRC (2,000 BTU/hr unit, left).
Varies: only WM draws the tables.

### LAY-033 The door of a drive panel
Guideline (proposed, pending Jose). Widens LAY-018 for a panel with a drive. The disconnect handle is at the
upper right. The drive's keypad is on the door at eye height, under a padlocking hood or behind a hinged
access panel outdoors. The operators sit in one row below it: hand-off-auto, E-stop, reset, fault light,
running light. Voltage and arc-flash labels go at the lower right. On two doors the HMI and operators are on
the control door and the handle on the 480V door.
Seen in: 15 HP and 25 HP ENC, EnLink 60 HP ENC (hood), WM ENC (two doors), RRC ENCL (handle upper right,
E-stop centre).

### LAY-034 Lay out for the largest size of the family
Guideline (proposed, pending Jose). When a panel may be built in more than one size of the same drive
family, the bay, the enclosure and the positions are those of the largest, and the smaller sizes use the
same layout with their own drive in the same place.
Why: one subpanel, one set of cutouts and one drawing set for the family; a job that grows a size does not
need a new layout.
Seen in: 15 HP and 25 HP stock VFD (the same SCE-42P36 layout, the 25 HP "rolled from stock drawing set").
Source: Matt 2026-11-12 (Rainmaker began with 20 HP drives and had to be redesigned to fit 30 HP ones).

### LAY-036 Bolted parts stand an inch apart
Guideline (proposed 2026-11-12, pending Jose). A part bolted to the backplane keeps the clear space its maker
asks (the library's Clearance; for a drive that is required, LAY-037), and never less than 1 in to the next bolted part and to the edge of its
area, so its tag and its wiring have room. A plan that places a part by "x, y" may put it closer, down to
the maker's clearance. Wire bending space at a breaker's or block's lugs is larger than this and is not
worked out yet: TAS leaves about 3 in above the SPM main breaker and 6 in between it and the block below.
Why: parts packed edge to edge cannot be wired or labelled.
Seen in: SPM PCC SUB (drives about 1 in apart), Rainmaker SUB (1.7 in), WM (about 5 in). Source: the first
trial layout of the SPM power side, 2026-11-12, where parts with no recorded clearance butted.

### LAY-037 A drive's clearance is the maker's, read and recorded
Rule (Matt 2026-11-12). A drive's maker publishes the clear space it needs above, below and beside it, and
the conditions for standing drives side by side. Before a drive is laid out, that figure is read from the
maker's installation manual and entered in the part's library row (Clearance (in): "ABOVE 4 BELOW 4 LEFT 2
RIGHT 2"), with the manual and page in Notes (the `maker-spec` skill). The layout refuses a drive whose row has none; LAY-036's inch
is never used in its place. The same holds for any part whose maker publishes a mounting clearance (soft
starters, power supplies that derate when crowded) as each is added.
Why: the figure exists and the drive overheats without it; a guess that looks tidy on the sheet is worse
than a refusal.
Source: Matt 2026-11-12 ("they have published clearance specs, we do not need to guess: that should be part
of our workflow"), after the SPM trial stood two LS drives on the 1 in default.
A sample that shows less is not a precedent: the Rainmaker SUB stands its two 30 HP Fuji drives about 0.5 in
under the top of the subpanel where Fuji asks 3.9 in, "a judgement call, not ideal" (Matt 2026-11-12).

### LAY-035 When it does not fit, the next enclosure up comes first
Guideline. A layout that follows its areas' guidelines and does not fit goes to the next stock enclosure and
backplane that holds it (LAY-001's smallest that fits, with its spare room, still applies: one size up, not
more). Only when a bigger enclosure is ruled out (the customer's space, a stock design, cost Matt has
weighed) are the guidelines bent, each one named with its reason and shown to Matt: narrower ducts, less
spare, a part moved out of its area. Clearances, overlap and a part outside the backplane are rules and are
never what gives.
Why: a bigger box costs little beside a panel the shop cannot wire or a drive that runs hot; the other
compromises are judgment and belong in the conversation about that panel.
Source: Matt 2026-11-12 ("bigger enclosure for now, then we start with the other compromises").

## On and in the enclosure

### LAY-018 Door, inside, top
Guideline. Operator devices go on the door (E-stop at the centre with its nameplate above,
other pushbuttons beside it); the enclosure light hung from the inside top, its brackets against it as TAS draws it, one a
door on two doors (ASM-025), the door switch at the top
right inside; stack light and horn on top of the enclosure, stack light left and horn right.
Every part on the BOM is placed somewhere in the plan (the ERC checks it), in a place its
Placement allows (the build checks it).
Seen in: HOFL Main Pump and both Pond RIO Rev C enclosure sheets. Source: Matt 2026-11-10 (JED
Pond: horn top right, stack light top left, horn silence on the front).

### LAY-038 A column of terminals stands in a channel about 7 in wide
Guideline. TAS draws a column of UT 4 strips (3.3 to 3.65 in across) in a channel
6.1 to 8.2 in wide between its ducts, which leaves 1.5 to 2.25 in from the terminal ends to the duct on each
side; the left gap is usually the larger by 0.3 to 0.7 in. Lay a column out to that. Under 1.5 in a side the
layout warns with the figure, and the agent either widens the channel (a narrower duct elsewhere, one column
fewer, the next subpanel up) or writes in the plan's Notes why this panel is tighter. Nothing is refused short
of the strips overlapping the duct, which is the only Rule here.
Why: a wire has to turn into the terminal. Matt 2026-11-13, on the Ranchland layout: "you have no room between
the edges of the terminal blocks and the panduit".
Seen in (measured 2026-11-13 from the SUB sheets, 28 channels): HOFL Main Pump and Tank Farm RIO, JED Main Pump,
Titan, Brookston, Ricky Bobby, Mutts Cutts, the Civitas pads: channels 6.1 to 8.2 in, gaps median 2.05 left and
1.60 right. HOFL and JED Pond and Well RIOs and Exxon Ardmore: one column in a 9.2 to 10.7 in channel, gaps 2 to
3.9 in.
Varies: SPM RD stands 3.65 in strips between 2X4 ducts in 4.1 to 4.7 in channels, 0.15 to 0.75 in a side, the
tightest by far; JED Main Pump's last channel leaves 0.55 in on one side.
Source: `layout_plan.COL_SIDE` (where the warning starts); the measurements are in the session's measuring pass, to go into
`samples.md`.

### LAY-039 Door devices sit in legend plates on a grid, grouped by what they control
Guideline (proposed, pending Jose). Each 30 mm operator or light has a square legend plate, 2.25 in, with its
legend in small letters at the top of the plate, one or two lines. Devices stand on a grid of 3 in (4 in where
the door has room), a column a pump or function; groups are set apart by a wider gap. The screen is centred side
to side above them, a main nameplate (11 x 5 in where the customer has one) with it, and an emergency stop on the
screen's centreline below. A customer's door elevation governs over all of this.
Seen in (measured 2026-11-13): plate 2.25 in on SPM PCC, PTS1, PTS2, stock 15 and 25 HP, Titan; pitch 3.00 in on
SPM PCC, PTS1, PTS2, Titan, 4.00 in on SPM RIO and the stock drives; screen centred within 0.3 in on 15 packages;
e-stop centred on 14 and under the screen on its centreline on 9; nameplate 11 x 5 on 5. Seventeen packages have
one e-stop and no other operator.
Varies: margins to the door edge and the screen's distance from the top of the door (2.2 to 13.8 in) share no
value. Ranchland (Axia) follows the engineer's sheet 44, not this grid.
Why: Matt 2026-11-13: the tool's wide two-line nameplates "do not match Titan or other panels". The first
version of this entry (2.1 in plates on a 2.6 in grid) was read off one look at Titan and was tighter than
any package measured.
Source: `enclosure.PLATE`; `Samples/notes/measured_2026-11-13.md`, items 8 to 11.

### LAY-040 On a floor-standing panel the screen's centre is at eye height, about 62 in above the floor
Guideline (proposed, pending Jose). Unless the customer's drawing gives a height. Operators and lights stand
below the screen, none lower than 24 in above the floor.
Why: Matt 2026-11-13: "hmi needs to be at eye level".
On a wall-mount panel with the screen alone on the door, its centre is on the door's 1/3 line from the top, not the
middle, and outdoors it has an HMI hood over it (Matt 2026-11-19, Well Panel 36 x 30: "touch screen on the front
needs to go up to the 1/3 line not the 1/2 line and we need a shade aid or cover over it"). Drawn: G07C0000 with
THD-1013 on one centre, Align "15, 12".
Source: weak, and to be checked against TAS's own door sheets (the measuring pass): no standard found states a
screen height; average standing eye height about 62 in (Control Design, 2016); 61 to 65 in for a door HMI's
centre in one trade blog; the 0.6 m floor for hand-operated devices is quoted from NFPA 79 and IEC 60204-1 in
secondary sources only. Ranchland's sheet 44 gives 62.5 in.

### LAY-041 What 47 measured packages agree on
Guideline (proposed, pending Jose). Each line is what TAS's designers drew, with how many of the measured
packages show it (`Samples/notes/measured_2026-11-13.md`); lay out to it unless the job gives a reason.
- The outer ducts run to the subpanel's edge: no margin (38 packages).
- The first part on a rail stands against the left duct, within 0.1 in (30); the last against the right (24).
- A row is 7 to 8 in from the duct above to the duct below (21); its tallest part 5.7 to 6.9 in on a rack or
  I/O row (16).
- Ducts under and between rows are 2 in (22). Side ducts are 2 in (17) or 3 in (14): 3 in on the panels with
  the most I/O (HOFL, Civitas, JED, Magnolia Main).
- A column of terminals stands in a 6 to 8 in channel (16): LAY-038.
Not agreed, so judged per panel: spare rail (none to 78%), the gap between groups on a rail, and the clear
space round bolted parts (no value shared by more than two packages; a drive's is its maker's, LAY-037).

### LAY-042 An inner surface carries devices the outer door closes over
Guideline (proposed, pending Jose). Where operator devices are to be behind a door, they mount on an inner
surface, and the enclosure sheet shows it: a full inner door or swing-out panel (the front view is drawn with
the outer door removed and says so), or a hinged cover on the door over a few devices. On the Layout tab the
surface is a row `INNER | <catalog> | | | x, y` (its top-left corner on the enclosure's front; blank centres it)
and its devices are `INNER` rows placed as `DOOR` rows are. Anything on the outer door itself stays a `DOOR` row.
Seen in: Ranchland (Axia) sheet 44, a full inner door ("outer door removed for clarity"; standard on water plant
panels); TAS stock 15 HP and 25 HP drive panels, a 12 x 12 hinged access panel (SCE-HA1212) over the drive keypad
and speed pot.
Why: Matt 2026-11-13: "everything is mounted to the door not the sub panel"; "so you are telling me that a sub
door is a special case". It is one more surface, like the subpanel and the door.
Source: `layout_plan.Plan.inner`, `enclosure.draw`.

### LAY-043 Space kept for growth is drawn as the parts it would hold, hatched, and lettered FUTURE
Guideline (proposed, pending Jose). Where the contract names growth (a second tank, a spare feeder), the layout
keeps room for it where it would land, and shows it: the parts it would take are placed like any others under a
light hatched box with the one word FUTURE, carry no balloon, and are not on the BOM. On the Layout tab it is a
ROW group or COLUMN strip whose Group begins `FUTURE`, listing those parts. List the parts the growth would really take, or copy a like group's (a future controller's terminals are a copy of a built controller's strips, joined): a made-up block of one terminal type looks contrived (Matt 2026-11-13). The parts set the size; no box is
sized by hand. Nothing more is lettered on it and the quote does not explain it.
Why: Matt 2026-11-13, Axia Ranchland: the growth the drawings name lands on the booster controller, the one with
no room. "future is enough and it is just a box, you could just draw a slightly hatched box over the future
parts"; "i dont like designing a tool for sizing a box".
Source: `layout_plan.future`, `layout_plan.draw`.

### LAY-044 Side ducts are sized from the field wire the I/O brings
Guideline (proposed, pending Jose). Before the ducts are chosen, count the field wire: two conductors a discrete
point, a shielded pair an analogue point. `layout.py` prints the sum against the side duct and warns when the wire,
all leaving by one side, is over 30% of the duct's opening; the answer is a wider side duct, or the wire split
between sides, said in the plan's Notes. The figures are an estimate, not TAS's: 0.012 sq in a conductor, 0.05 a
shielded pair, and 30% chosen so that the Axia panel (87 points) warns on 2X4 and passes on 3X4, as Matt judged it.
Why: Matt 2026-11-13, Axia Ranchland: "really concerned with all the wire going through the 2x4 wireway we
probably need 3X4". The agent had chosen the duct by what fitted the backplane and never counted the wire.
Source: `layout_plan.duct_fill`.
Checked against the examples 2026-11-13: it warns on three TAS-built panels (HOFL Main Pump Panel among them, about 7 sq in against a 3X4), so the 30% or the wire sizes are too cautious for TAS practice. Jose to set them.

### LAY-045 The 24 VDC distribution carries 10 to 20% spare positions
Guideline. Count the fused positions in use, add 10% at the least, and round up to a whole strip of 16. Space
marked FUTURE is not counted as a load.
Why: Matt 2026-11-13: "we always add spare distribution 10-20%". The tool had added two positions whatever the count
(7% on the Axia panel).
Source: `power.positions_needed`, `power.plan_devices`.

### LAY-046 Ground bars stand upright: one at the incoming power, one at the foot of the analog column
Guideline. The equipment ground bar (Eaton GBK10, ASM-009) is bolted to the backplane standing on end, at the
left end of the row the incoming power lands on, the rail starting after it (Layout MOUNT, Align `LEFT END OF ROW
n`). A panel with analog I/O has a second one beside the analog column's rail at its foot, for the shield drains
(Align `FOOT OF COLUMN n`); the analog strips are the last in that column (LAY-014), so they end by it. A panel
with no analog I/O has the one bar. In an area plan the row or column is the area's own.
Why: Matt 2026-11-14 ("ground bars usually go near the incoming power and they are bolted to the backplane near
the incoming power, and usually one near our analog inputs"), after the tool drew two bars flat across an empty
rail on the Leonardo SCP.
Seen in: Rainmaker (GND1 off the rail at the left end of the breaker rail, by INCOMING POWER), Magnolia main (GND
beside INCOMING 120VAC on the top rail), SPM PCC (GND1 on the supply row); at the foot of the analog column:
Ricky Bobby (beside the rail at the foot, under the AI/AO strips), Cow Horn IDEC and XIO, Magnolia XIO, 3R.
Source: `layout_plan.STANDS`, `upright`; `Samples/notes/` for each job named.

### LAY-047 A built board or an unusual group is pinned where it is, not re-flowed
Guideline. When the panel repeats a board TAS has built, or one group sits somewhere the rows-and-columns flow
cannot put it, the plan pins it: `RAIL n` gives a row's rail (centre line and ends, inches from the backplane's
top-left), a row block's Align `AT u` where it starts, and `DUCT` with Group `AT n` a duct exactly where it is
(Align `u0, v0, u1, v1`), and a `MOUNT` with Align `AT u, v` (`AT u, v, UPRIGHT` for a ground bar) a bolted part
with its top-left corner there; its clearance is still measured, to its area's edges and to the pinned ducts. Positions are measured off the TAS SUB sheet (a vector sheet, or a picture at its own
scale) and the plan's note says so. Anything not pinned flows by the other entries. Code still refuses overlaps,
parts off a rail and a BOM that disagrees with the plan; the spacing guidelines are not checked on a pinned row,
so the layout review (`review-layout.md`) carries it.
Why: Matt 2026-11-17 ("not all of our panels follow a cookie cutter ... a way to replicate an existing panel or
redline a standard panel with unusual placement"), after the flow could not reproduce Jose's 400 mm AESI board.
Seen in: AESI door controller W245536 REV 3.0 sheet 3 (Jose), both panels of `C:\tas\Customers\AESI\Door Controller\Drawings`.
Rainmaker drive panel W268709 rev B sheet 8 (all 13 ducts, five rails, the drives, disconnect, distribution block,
lug and bar), `examples/Dorfer/Rainmaker Drive Panel` (Matt 2026-11-18: "use the tas as built drawing as a template").
Source: `layout_plan.read` (RAIL, AT, NO CLAMPS), `block_starts`, `_pinned_need`; Matt 2026-11-17.

### LAY-048 A compact OEM box: no growth, tight spacing
Guideline. A box TAS builds as a part of a customer's own product (an OEM box: AESI's door controller) keeps no
spare rail or room for growth: it is what it is in the field. Use the smallest duct that carries the wires (1X3),
markers only where a strip needs a name, no end clamps on a block of latched devices (Align `NO CLAMPS`: supply,
breakers and controller butted), and bolted parts as close as their makers allow. Usually pinned (LAY-047) to the
board as built. LAY-001's 20% spare and LAY-036's 1 in round bolted parts do not apply.
Why: Matt 2026-11-17 ("this panel is unique for tas because AESI is an oem and this box is for their product, so
in the field we do not need to worry about expandability").
Seen in: AESI door controller W245536 REV 3.0 (Rittal WM161608NC, 400 x 400 mm).
Source: Matt 2026-11-17; Jose's sheet 3.

### LAY-049 Connectors through the bottom are drawn on a bottom view
Guideline. Receptacles, connectors and glands through the enclosure's bottom are placed with Layout `BOTTOM`
(Parts Placement BOTTOM), Align `u, w`: inches from the left end and back from the door, and drawn on a bottom view
under the front view of the ENC sheet (the top view turned over, door side up), one balloon per catalog. Their
names go on the placard details, not on the view.
Why: Matt 2026-11-17 ("add the receptacles"), from Jose's AESI W245536 sheet 2 BOTTOM VIEW.
Seen in: AESI door controller W245536 REV 3.0 sheet 2.
Source: `layout_plan.read` (BOTTOM), `enclosure.draw`; Matt 2026-11-17.

A compact pinned board (LAY-048) is drawn at 1/2 in = 1 in, else 3/8, when it fits the sheet, as Jose draws the AESI board, and its balloons may stand up to
1.6 in round the plate; terminal balloons along a long row keep two levels (Matt 2026-11-17, AESI).

### LAY-050 A part in a side wall is drawn in the wall's plane: face on the side view, profile through the wall
Rule. A filter fan, an exhaust grille or an air conditioner set in a side wall's cutout is drawn twice on the ENC
sheet. On the side view of that wall (a LEFT SIDE VIEW is added for the left wall) its outside face, its TAS front
view (_FNT), centred front to back at its height. On the front view its profile (_SD) with the mounting face on
the wall line: what stands outside the enclosure (the louvered cover, the filter housing, the air conditioner's
body) solid and facing out on both walls, what goes through the cutout (the fan body, flush against the inside of
the wall, the grille's filter frame) dashed, behind the closed door. TAS's side views put x = 0 on the wall's
outside face, outside at x < 0, so the code reads which part is inside from the drawing; a right-wall part is
mirrored. Applies to every wall-mount fan, grille and air conditioner on any job.
Why: Matt 2026-11-18 on the Ranchland booster drive enclosure rev 14: "fan placement and filter placement are on
the wrong plane; the fan cover only has the wrong face to the panel, and the fan itself I believe mounts flush to
the inside of the panel." The profile had been drawn whole outside the wall, the right-wall grille not mirrored.
Hoffman's HF/HG instructions: the fan or grille is pushed into the cutout from outside until it latches.
Source: `enclosure._wall_profile`, `enclosure.draw`; TAS CAD library HOFFMAN HF09 and HG09 SERIES_FNT and _SD,
G28 ..._SD (x = 0 the flange face in all three).

### LAY-051 A fan may stand in another part's air clearance; between them only a mechanical gap
Rule. A part set through a side wall (LAY-050) is checked against the bolted parts by the body it puts inside: it keeps
LAY-036's 1 in from each, and stays out of their clear space above and below (a drive's inlet and outlet). A part
whose job is to move or pass air (Kind FAN, GRILLE, AIR CONDITIONER) may stand in another part's clear space beside it:
that space is kept for air, and the fan is the air source, not an obstruction. The two clearances do not stack.
Why: Matt 2026-11-18 on the Ranchland booster drive panel: "the fan clearance is only needed for mechanical, not
airflow, since it is the airflow provider."
Source: `layout_plan.Geometry._wall_parts` (depth not modelled, so it errs safe); `AIR_MOVERS`.

### LAY-052 A thermostat stands high in the enclosure, never on a bottom rail
Guideline. A temperature switch that starts cooling on rising temperature (Hoffman ATEMNOF and its like) senses
the warm air, which is at the top of the enclosure: it goes on a short rail of its own in the upper part of the
subpanel, by a duct for its two wires, outside every drive's clear space (LAY-037) and, where there is another
place, not straight over a drive's exhaust, which would run the fan on one drive's heat. It is never put on a
bottom rail or at the end of a field terminal row because there was rail free there.
Why: Matt 2026-11-19, Rainmaker V3 reorder (DRIVE-G2 rev 2 had it on a short rail at the bottom right with the
surge protector): it "does no good on the bottom of the panel".
Seen in: Rainmaker W268709 rev B sheet 8, on a 3 in rail of its own in the top right, 9.28 in down a 37.94 in
subpanel, beside PDB2; the exhaust grille is high on the left wall and the filter fan low on the right (sheet 7).
Source: Matt 2026-11-19.
