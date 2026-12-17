# Drawing

How the sheets draw. The wiring itself follows from the connection data; these are the
conventions that turn it into a TAS sheet.

## I/O wiring sheets

### DRW-001 Fuse rating inside the fuse body
Rule. The fuse rating sits inside the fuse body, angled with it.
Source: Matt 2026-11-08 (the samples have it outside; Matt corrected it).

### DRW-002 Field device minus tab mirrors the plus tab
Rule. On an analog field device, the - tab is the + tab mirrored top to bottom, not a copy.
Source: Matt 2026-11-08 (the samples copy it; Matt corrected it).

### DRW-003 Point names beside the card: description, then the PLC alias
Guideline. Each point's name sits beside the card, on the side away from the wiring: the device
description first, then the PLC alias, which is the label with spaces and hyphens as underscores
(LEACHATE POND PUMP 1 / P1_AUTO; POND-RIO PANEL STATUS / POND_RIO_24VDC_OK; PT-1 -> PT_1). A spare
reads SPARE alone. The same on DI, DO, AI and AO sheets.
Seen in: HOFL and JED Rev C finals (Jose, 2026-11-09), every I/O sheet. Earlier TAS packages put
the label first. Source: Matt 2026-11-08; made the reference 2026-11-10.

### DRW-012 Every used point shows its device; a spare shows none
Guideline. Each used point draws its device on its wiring; a spare channel draws its fuse and
terminals only, no device, no field cable, no shield.
- DI: a normally open contact, solid with solid wiring when the device is in the panel, dashed
  with dashed wiring when it is in the field.
- DO: the relay contact runs dashed to an empty device circle (r 18 pt, x 804.7) and dashed on to
  the DO terminal.
- AI: the two-wire transmitter at the left (tabs at x 302.8, circle to their left), dashed to the
  fuse and the AI terminal.
- AO: the two-wire device at the right on dashed wiring with the shields, as before. The module's OUT- commons (a bus at
  x 417.7, tied to each OUT- screw) and the AO- returns (a bus at x 604.9, tied to each AO terminal) are one net: on the card's
  first sheet a wire at line 7 (the first AO terminal's line) runs across from the commons bus to the returns bus, numbered
  700007 and labelled 18AWG:BLK (TAS JED Pond RIO 7000 draws 700007 from OUT0- to the AO bus; the JED Main Pump 7000 does the
  same). The generator drew the two buses with nothing between them, so neither reached a terminal at both ends (DRW-027).
 In the panel means a drawn device (E-STOP, PB: their own symbols and wire numbers), a tag
equal to the panel id (the panel's own status points: 24VDC OK, door open), or a Devices row whose
Location is not FIELD. The contact's left plate lines up with the E-stop's left terminal.
Seen in: HOFL and JED Rev C finals (all I/O sheets). Made the reference 2026-11-10. AO tie wire: fourth layout-qc review of the
Well Panel, 2026-11-10 (full package; the Well Panel and every generated AO sheet had it). The Rev C AO
devices are labelled T1, T2 ... in sequence; we write the device tag instead (Matt 2026-11-10).

### DRW-018 The TOC lists every sheet as drawn
Rule. Row n of the TOC carries sheet n's drawing name, every sheet has a row, and no row names a
sheet the package does not have.
Seen in: every TAS package; slips in ECU005 (TOC rows not matching sheet names) and the JED Main
Pump Rev C (sheet numbers repeated). Checked by generator/qc.py.

### DRW-019 The BOM matches the drawing
Rule. Every balloon number on the ENC, SUB and RACK sheets is a BOM item, and the BOM quantity of
each I/O card equals the cards drawn on the I/O sheets. Not every item is ballooned: TAS packages
balloon the larger parts.
Every part the plan draws counts the same way: for each BOM line whose part the layout plan draws (terminals,
relays, clamps, markers, rails, ducts, breakers, parts on the rows and in the rack, plug-ins, door, inside and
top parts, the backplane and enclosure), the count drawn equals the BOM quantity. One exception is
documented: relays, DO x 1.1 rounded up, the 10% spares loose and undrawn (DRW-020). The ERC and the quote
check report a mismatch as "COUNT <catalog>: BOM item n buys q (rule), the SUB sheet draws d"
(layout_plan.bom_agrees). Well Panel slips: 6 Modbus fused 3214366 bought, not drawn; 3 UT 6 3044131 bought,
2 drawn (the third is the 24VDC 0V incoming terminal under CB2, which TAS draws and buys and the plan had left
off the SUB sheet). A part the plan does not draw (Placement NONE: the terminal cover) is not counted.
The DIN rail (0801733) is ballooned on the SUB sheet, once, on the longest stretch of rail with no part on it (layout_plan.bare_rail;
all four TAS HOFL SUBs balloon it: Tank Farm 18, Pond RIO 29, Well RIO 19, Main Pump 20). A Micro800 plug-in card (2080-IF4) is
ballooned on each of its bays in the controller, on RACK and on SUB, one balloon a card as the TAS RACK sheets balloon every card
and Arkema's SUB balloons each plug-in (Parts column Plug-in bays (in) gives each bay on the controller's drawing; a plug-in
with no bay data stops the build).
Balloons on the SUB sheet follow TAS's: the terminal strip marker carriers (0803122) are ballooned on the strip details
(TSDC, DRW-025), not on the SUB sheet. Of the 16 TAS packages with a marker item and a SUB sheet, 13 leave it unballooned (the
seven Waste Connections packages, Newbury IDEC and ABB, ECU005, Magnolia, XTO ETX, Ardmore, Brookston); only the two 3R Mutts
Cutts sheets and QDos balloon it, with every other item on the sheet. A reviewer does not flag a marker with no balloon on SUB,
and QC does not (fourth layout-qc review of the Well Panel, 2026-11-10: the 16 marker carriers, item 6, ballooned on TSDC only).
Seen in: slips in Civitas, Cow Horn, QDos and Brookston (BOM counts not matching the drawing).
Source of the rail and plug-in balloons: fifth layout-qc review of the Well Panel, 2026-11-11.
Checked by generator/qc.py (cards) and layout_plan.bom_agrees (parts placed by the layout).

### DRW-016 A bus fed from a later sheet reads "from" at the bottom
Guideline. A bus continued across sheets reads "to" where it leaves and "from" where it arrives,
in the direction it is fed. The DO terminals' jumper reaches 0V on the card's last sheet, so the
earlier sheet's bottom reads "from 500101" and the next sheet's top "to 500044".
Seen in: every Rev C DO card that runs to two sheets.

### DRW-017 Line numbers in the margin of each half
Rule (the TAS frame). Line numbers are right-aligned at x 43.3 pt, and at 633.7 pt for the right
half of a two-column sheet (1000, 2000).
Seen in: every TAS power sheet.

### DRW-004 E-stop on the first input
Guideline. The panel's E-stop pushbutton (PB1) is wired to channel 0 of the first DI card, its
left terminal at x 318.6 pt, in line with the field contacts (Rev C finals).
Seen in: HOFL Pond RIO, Tank Farm RIO, Main Pump Panel; JED Pond RIO.
Varies: RENA CTB on DI 7, Cow Horn on DI 15; ABB Newbury has none. Follow the I/O list.
Today set by hand in Points (Device E-STOP, Tag PB1).

### DRW-021 Terminals as the maker prints them; commons on a bus
Rule. Each I/O terminal carries the maker's name and pin for that channel (I-00 on TB1-2,
CI-0 on B2, CO-0 on pin 1), from `Library/Terminals.xlsx`; a part with no rows there keeps the
generic numbering. A part whose points share commons (Micro800 on-board DI COM0-3, relay CM0-9)
draws each common under the last channel it serves, tied to one vertical bus: DI commons to 0V
on the right, relay commons to +24V on the left, entering at line 01 from the power sheet and
carrying on from sheet to sheet like any bus (DRW-016). On-board I/O draws on its own sheets
titled EMBEDDED DIGITAL INPUTS / EMBEDDED RELAY OUTPUTS, slot 0.
The maker's pin text under a screw (TB1-2, B5) is longer than the 5069's digit: it stays inside the card's box
(Layout.pin_text keeps it clear of both edges), never across the card's edge, and a channel's name (CI-1) sits clear of
a bus that runs past it (the AI sheets' COM tie bus at x 850; the names then sit left of it). QC reads the I/O sheets
for a line through a word (DRW-024).
Seen in: Micro850 installation instructions 2080-IN008C (terminal figure), 2080-UM004F (2080-IF4),
2085-IN006G (2085-OF4); Exxon East TX Well Panel, 2026-11-10. Notes in Library/notes/micro850.md. The TAS Arkema
Micro800 sheets draw a wider card with the names inside it and short pins (3, 4, B2) under the screws: no pin text
crosses a line there.
Source: third layout-qc review of the Well Panel, 2026-11-10 (card edge through TB1-2 to TB3-16 on 4000-4003 and
the last character of TB1-1, TB1-8, TB1-15; TB2-3 to TB2-15 on 5000, TB4-1, TB4-12; the COM bus through CI-1 to CI-3 on 6000-6004).

## Rack and layout sheets

### DRW-005 Card faces carry make and catalog, wherever the rack is drawn
Guideline. Cards, controller and adapter carry "ALLEN BRADLEY" over the catalog number on the
face; the slot (R0/S1, the adapter RIO, a controller R0/S0) sits above. This holds on every sheet
that draws the rack, the SUB sheet as well as RACK, at the sheet's scale; on the SUB sheet the
rack takes one balloon (the controller's or adapter's item) and the labels identify the cards.
Seen in: every rack sample (cards, Main Pump and SPM controllers); the HOFL Main Pump and Pond SUB
sheets label every module. The adapter's label was added at Matt's request 2026-11-09; the samples
leave its face blank. The SUB sheet was missed until Matt 2026-11-10 ("the i/o cards and plc /
eth network adapter ... not labled"): a convention for a part applies to every view of it.
Plug-in modules (Micro800 2080-IF4) sit in the controller's face, not on the rail: they are listed
under the rack instead of drawn as a card, on every sheet that draws the rack (RACK and SUB): one line
per run of slots with one catalog ("R0/S1 to R0/S5  PLUG-IN  2080-IF4"). QC checks both sheets.
A module whose face has no room for the two lines (2085-OF4: terminal block; 2085-ECR: slots) keeps its slot
above and carries its make and catalog on one line under the rack with a leader down from the module, one
line lower for each such part, ahead of the plug-in list; every such line reads make then catalog
("ALLEN BRADLEY 2085-ECR" as well as "ALLEN BRADLEY 2085-OF4"). Which parts is the Label column of
`Library/Parts.xlsx` (BELOW); a part without one is labelled on its face. A label on a face with line work (the
Micro800 controller's plug-in covers) sits where the face is clear, across or turned to read upward, never across
the cover lines (panel_layouts._clear_label, RACK and SUB alike).
Source: layout-qc review of the Well Panel, 2026-11-10 (the labels ran over the OF4's terminal block and the
end cap's slot; the plug-ins were missing from the SUB sheet); second layout-qc review of the Well Panel,
2026-11-10 (the end cap's line had no make; the controller's label ran through the plug-in cover lines).

### DRW-006 Rail lengths on the subpanel sheet of a PLC panel, not of a RIO
Guideline. Label each DIN rail's length on the subpanel sheet of a PLC or main panel (17.17", 27.69"), so the shop cuts
rail from the drawing; a RIO's sheet carries none. The generator writes every rail's drawn length ("21.84"" for a row, the
clear width between the side ducts less the rail ends; "21.04"" for a column) in the CAD font at 4.86 pt, as TAS does: above
the left end of a row's rail, beside the top of a column's, on the nearest place clear of line work (layout_plan.rail_label;
balloons keep off it, and DRW-024 checks it). A panel is a RIO when its rack opens with an adapter (panels.panel_type, the Type
of Library/Panels.xlsx), a PLC panel when it opens with a controller; build passes it to layout_plan.draw.
Seen in: labelled, the PLC and main panels with a SUB sheet: HOFL and JED Main Pump Panel, SPM, Titan, ECU005, Brookston Jordon
Pad, XTO ETX 5 Skids, QDos, the Exxon stock pump panels. Not labelled, the RIOs: HOFL Tank Farm, Pond and Well RIO, JED Pond and
Well RIO (SUB sheets, one template, no rail length on any of them). Varies: 3R Mutts Cutts, Exxon Ardmore, Magnolia, Civitas,
RENA CTB and Newbury are PLC-type panels that do not label (their layout is on the BOM sheet, or a short sheet set), so the
PLC default is the majority of the packages with a SUB sheet, not every package. Source: fourth layout-qc review of the Well
Panel, 2026-11-10 (no rail length on the Well Panel's SUB, a PLC panel); the RIOs corrected the same day (the build had
labelled every SUB, the five Waste Connections RIOs include none).

## Enclosure sheet

### DRW-007 Three views, door parts in place
Guideline. The enclosure layout sheet shows the top view above the front view and the right
side view beside it, each titled and dimensioned (width, height, depth). The E-stop sits centred
on the door with its guard and an "E-STOP" nameplate above; the enclosure light shows hidden
(dashed) at the top centre and the door switch at the top right; balloons carry BOM items.
The views are the closed door, as TAS draws them: what the maker's drawing carries in a HIDDEN linetype (the subpanel's studs, the
print pocket, hinges and hardware behind the door) is drawn dashed (footprints.Footprint.hidden, draw(hidden_dashed=True)), not
solid, so a see-through sales view reads as a door; the Saginaw SCE-36EL3010LPLG_FNT and the Hoffman CSD drawings carry the
linetype on their entities and nothing is edited by hand. The depth dimension on the side view spans the body, front face to back
(Footprint.body, which picks the two long lines D apart where the door stands proud of the body), as TAS Pond RIO ENC's does,
not the door's face to the studs.
Seen in: HOFL Tank Farm RIO, Main Pump Panel, Pond RIO; JED Pond and Well RIO (ENC sheets).
Source: fifth layout-qc review of the Well Panel, 2026-11-11 (the depth dimension 10 ran 739.4 to 846.6 pt on a body 752.9 to 859.3;
the Saginaw front view drew the six subpanel studs and the print pocket solid).

## Wire numbers and power

### DRW-008 Wires are numbered by sheet and line
Rule (the TAS default; every package with power or I/O sheets uses it). A wire's number is the sheet and line it starts on (200019: sheet 2000, line 19); further
wires on the same line take A, B... A circuit's 0V takes its +24V number with A (200029A). A wire
carried onto another sheet keeps its number, beside a "from" reference; every "to" points at the
sheet and line that points back. A bus continued from another sheet keeps the number it has there: the two buses
sheet 2000 sends "to 800001" are 200079 and 200079A, and sheet 8000 labels them so (it said 800006A and 800006);
the ERC reports a bus whose number is not a wire of the sheet its "from" names. A wire keeps its gauge as well as its number:
the labels on 2000 and 8000 both read 200079 18AWG:BLU (8000 said 12AWG, the gauge of the 200006 main buses, for a wire
that is an 18AWG branch of the DIST strip), and the ERC reports one number drawn with two gauges (GAUGE). The supply's output wires on
sheet 1000 run on line 12, so they are 100012 and 100012A (the TAS sheet numbers them 100010 and 100010A on line
12, a slip, and the warning every package used to carry).
The gauge check flags TAS slips: JED Pond RIO reads 200022 and 200024 (and their A) 14AWG on 2000 and 18AWG on 5000 and 5001;
Civitas University reads 200029 18AWG:BLU on 5000 and 5001 where 2000 labels 200029 18AWG:WHT/BLU.
Seen in: every sample with wiring sheets; 2000's own right half keeps the left half's 200006A and 200006. Varies: small power, UPS and older panels name wires by
function (PS LINE, UPS BATT OUT +; XTO OK Solar 2023) while keeping sheet+line margins. Rack/slot
appears only as point addresses (R00:S01:CH00), not as wire numbers.

### DRW-009 Every card gets its own 24V DIST circuit
Guideline, the default (Matt 2026-11-10). Why: a fault on one card's field wiring opens only that
card's fuse; the controller and adapter keep their own positions (0 and 1) so a field fault cannot
take down the controller or a remote rack; a blown fuse points at one card; one fuse can be pulled
to work on one card. Never put controller or adapter power on a fuse shared with field wiring.
CB2 feeds the TS:24V DIST fused terminals: positions 0 and 1 for the adapter or controller
(MOD PWR, SA PWR), then one fused circuit per I/O card in slot order: DI +24V; DO module power
(LA+/LA-) and +24V with 0V; AI +24V with its 0V return to the last channel's IN-; AO none. Then
one per powered device the panel carries, wherever it is placed (gateway, protocol converter,
switch, RS-485 hub, HMI, remote access, signal conditioner), drawn on the power sheet beside its
fuse (Matt 2026-11-10: "any device powered gets a fuse"; the TAS finals draw none). A strip of fused terminals
fed from the DIST strip, the Modbus power strip (MODBUS PWR, one fused 3214366 per device), takes one DIST
position of its own, drawn on the power sheet like a card circuit: +24V and 0V "to 800001". The RS485 sheets (8000 up, DRW-028)
draw each device's own fuse (FU8000 up, 1/4A) from that circuit to its terminal and its 0V back, as the RENA
CTB does (a 24V DIST circuit, FU11, goes "to 800001"; its sheet 8000 has a 1/4A fuse per device on TS: 485-1)
and the Civitas University panel (FU10 and FU11 feed the two RS-485 buses, FU800x per device). The strip
counts in the DIST positions needed. Which parts
those are is the Power column of `Library/Parts.xlsx`: `24V FUSED` gets a circuit of its own;
`DO` (a stack light, horn or pilot light) is fed from its DO point; blank is not powered, or
powered otherwise. A new powered part needs its Power filled in. A powered device is tagged on the power sheet by its Layout group
name (ESW, GATEWAY, RS-485), the HMI "HMI" (the power sheets of Civitas East Well Pad 1, sheet 10, and Cow Horn
Solar Skid and RIO, sheet 11; power.DEVICE_TAGS), not its catalog number, which is on the box. The rest are spare, at least two; positions come in strips of 16. Sources are calculated from this,
never typed. The DI and AI +24V wires (and the DO field +24V) branch from the bus side of the
24V DIST fuse: intentional, the points are fused on the device side (1A per DI point, 1/4A per AI
point; Matt 2026-11-10). DO field outputs go through the interposing relay (PLC-RSC 24DC/21) to
an unfused UT 4-MTD feed-through terminal, one per output, protected by CB2: the TAS standard
(all five Waste Connections panels; Matt 2026-11-10: go by what TAS does).
Varies: Civitas pads and University, Cow Horn: a fuse feeds a device (controller MOD/SA PWR,
adapter, switch, HMI, radio) and one card from its output; fuses numbered FU1 up (Civitas), or
shared across cards on a 12-position strip (Cow Horn). RENA CTB: one 40-position strip of 2A
fuses, a fuse per device. Ardmore fuses AO at 1/4A in series. DO variant (Civitas, RENA): the
relay contact feeds the field device and a UT 4-MTD per point is its 0V return. When cards change, the power sheets, the strip details and the BOM change with them.
Seen in: HOFL Pond RIO, Main Pump Panel; JED Pond RIO (2000 sheets). Source: Matt 2026-11-10.

### DRW-010 Relay tags run on across DO cards
Rule (the prefix varies by customer: CR on Waste Connections and the Civitas pads, RLY on Civitas
University and RENA; keep one per package). Interposing relays are numbered across the panel's DO cards (CR0 to CR15, then CR16...), as
the fuses are, so no tag repeats.

### DRW-022 A balloon sits in clear space
Rule. A balloon overlaps no line work: no duct, part outline, backplane edge, rail or other balloon, and sits
inside no part or duct, except a duct's own balloon, which sits in that duct as TAS draws it. A balloon labelling
the backplane sits beside it. The SUB sheet places its balloons last, on the finished sheet, each at the nearest
clear place to where its part asks for it (panel_layouts.place_balloons); QC reads every SUB and RACK sheet with
the same test (balloons.Ink). A balloon also sits level with its own part: beside it with its centre between the
part's top and bottom (parts down a column), or above it with its centre between its sides (parts along a rail), a
few balloon widths away at most, and level with no part of another BOM item, so reading across from a balloon never
lands on the next part. Where a part has no such clear place (a UT 6 terminal between a wide breaker and a duct, at
a scale where the terminal is smaller than the balloon) the balloon takes the nearest clear place with a leader line
to the part, as TAS leaders do on the strip details; the smallest parts choose their places first. The SUB sheet's
queue knows each balloon's part outline and every part drawn; the generator embeds them in the package
(balloon-map.json) and `qc.balloon_level` checks every balloon against them (a package without the map, the CAD
department's, is not checked).
A leader ends ON its part's drawn lines, not on the box round them (balloons.part_ink: the part's hairline strokes, as
opposed to the rail behind it or a duct), so it never stops in clear space short of the part; QC reads the part's ink from
the page and fails a leader that ends further than 0.6 pt from it. Where a leader is used, the place chosen is first one
level with no other BOM item's part: a balloon whose centre lies within another part's span (edge to edge, no slack) is level with
it (balloons.lone_place searches for the clear place; the SUB sheet's CB2 balloon sat 0.06 pt outside the 24VDC DIST marker's span
under a 0.3 pt slack and read level with it), and `qc.balloon_level` fails a leader balloon level with another item's part when
such a place was free within the search from where it was asked for (the build embeds the asked place, the backplane's bounds and
the reserved text). A plug-in card's balloon sits over its bay and may be level with the controller it rides in (host). The leader of a make-and-catalog label under the rack (the 2085-OF4 and 2085-ECR,
DRW-005) starts the same way, on the lowest drawn line of its module near the module's middle (panel_layouts._ink_foot:
the OF4's lowest lines are its feet), and `qc.leader_ends` fails one that ends further than 0.6 pt from its module's ink or
has no line drawn from it.
Every part of the rack registers its own outline under its own item (the
modules butt and their bus connectors overlap: they are the rack's), and the rack's one balloon, the controller's or
adapter's item, goes over that controller or adapter, not over the next module or the end cap; in a dense row with no
clear place over the controller (HOFL Main Pump, 1/8" scale, 4.6 pt under the duct) it takes the rack's end with a leader
to the rack, as the TAS sheets put the rack's balloon at its end.
Seen in: the Well Panel SUB, where balloons sat in the side duct (the hub's), on a mounting hole (the
backplane's), over the top duct and the supply's tab (items 12 and 8), on CB1's body (item 7) and touching the
duct edge (items 3, 4 and 14). Source: layout-qc review of the Well Panel, 2026-11-10; second review, 2026-11-10
(top of column 1: 3, the fused terminals', level with CB2; 11, CB2's, level with the marker; 7, the UT 6's, beside
the fused terminals: read by position, CB2 was item 3); third review, 2026-11-10 (15 over the 2085-ECR, not the controller,
because the OF4 and ECR outlines were filed under item 15; leaders of 19 and 12 ending in clear space at a bounding-box
corner; 19 level with the RS-485 strip's clamp and marker, items 5 and 6).
Fifth review, 2026-11-11 (balloon 11, CB2's, level with the 24VDC DIST marker, item 6, with a clear place level with no other
part free at about (509.7, 285); the build now places it at (509.7, 290.8)).
Fourth review, 2026-11-10 (the OF4's label leader a 1.9 pt stub 2.1 pt short of the module on SUB, and 17 pt short and left of the
module's lower box on RACK).

### DRW-023 A tag is spelled the same on every sheet
Rule. A strip or device tag reads the same everywhere it appears: the supply is PWS1 (the SYM tag legend and
sheet 1000; the TAS SUB sheets' marker "PSW1" is a slip), and a strip tag on a power sheet (1000, 2000, 8000) is
the strip details' own TS: tag (TS:120VAC DIST, TS:24V DIST, TS:MODBUS PWR). The incoming ground terminal is on
the 120VAC strip with L and N (TS:120VAC DIST on 1000, INCOMING 120VAC on the SUB sheet, the 120VAC stack of the
strip details): the TAS 1000 sheets print "24V DIST" beside it, a template slip. A strip tag names one strip: the strip details never carry one tag on two strips. A card's strip is TS:R0S<slot>
(TS:R0S1; TS:R0S1-R0S5 for butted strips of one kind), and where one slot has two strips (the Micro800's on-board
DI and DO, both slot 0, marked R0S0-DI and R0S0-DO on the SUB sheet) the tag adds the kind, TS:R0S0DI and
TS:R0S0DO (the Arkema MSA, the Micro800 sample, tags its DI strip TS:R0S0DI and its AI strips TS:R0S1AI; the DO tag
follows). A breaker tag on a power sheet (CB1, CB2) is on the strip details. QC reports a tag written two
ways (letters transposed), a power-sheet strip tag the strip details do not carry, one strip tag on two strips, and a
breaker the strip details leave out.
A Modbus device's 0V terminal on sheet 8000 is named as the strip details name it (MB1 to MB6, not 1 to 6).
The I/O wiring sheets carry the strip's tag too: the text over a card's fuses and terminals (4.9 pt, not the module's own R0/S4 over
its box, which is its slot) is the strip details' tag for that card, TS:R0S0DI over the Micro800's DI sheets, TS:R0S0DO over its DO
sheets, TS:R0S1-R0S5 where the card's strip is butted to four others (the Arkema Micro800 sample prints TS:R0S0DI on its sheet 4000,
the RENA CTB TS:R0S10-AO and the Civitas University TS:R0S1DI on theirs; the build takes the tag from the strip details,
tsdc.card_tags). QC reports one that is not a strip tag of the strip details (a package with no strip details has nothing to compare).
The check flags the HOFL and JED Rev C finals, whose I/O sheets print R0/S1 over the fuses where their strip details print TS:R0S1.
Seen in: every TAS HOFL and JED SUB sheet (PSW1) and 1000 sheet ("24V DIST" on the GND terminal); the Well
Panel before 2026-11-10. Source: layout-qc review of the Well Panel, 2026-11-10; second review, 2026-11-10
(TS:R0S0 on both the DI and the DO strip); third review, 2026-11-10 (8000 numbered the MB terminals 1 to 6); fourth review,
2026-11-10, full package (4000-4003 and 5000-5002 printed R0/S0 over the terminals where the strip details say TS:R0S0DI and TS:R0S0DO).

### DRW-024 Nothing is printed over anything else on a wiring sheet
Rule. On the power sheets (1000, 2000, 8000) no two pieces of text overlap and no box (a device, the supply) has
its edge through a piece of text: a tag sits clear above its box, as the controller's does (power._device), and a
bus's vertical wire number and gauge start below its "+24VDC" or "0V" label (power._bus_label; the I/O sheets' buses share
the rule, symbols.below_head). On the I/O wiring sheets and the strip details no two words overlap and no line runs through
a word: a maker's pin label across the card's edge, a name across a bus, a relay's tag across its centre line (the CR tags sit
inside the relay's cell). On the subpanel sheet the duct names (WIREWAY 2X4) and the rail lengths (DRW-006) have no line through
them (the backplane's mounting holes, a rail, a part) and no word over them: a duct's name sits at the middle of its duct,
else at the nearest place along it clear of the backplane's ink (layout_plan.draw), and the balloons keep off both. The TAS 1000
and 2000 sheets are clean. Checked by `qc.text_overlap`.
Seen in: the Well Panel 2000 (ESW, GATEWAY, RS-485 and G07C0000 on the device boxes' top edges; "0V" over
"12AWG:WHT/BLU" at the bus heads) and 8000 (the device tags on the box edge). Source: second layout-qc review of the
Well Panel, 2026-11-10; third review, 2026-11-10 (the I/O sheets: the +24VDC head over the "18AWG:BLU" gauge on 4000-4003;
the pin and name lines under DRW-021; the strip details' CR0 to CR19); fourth review, 2026-11-10 (the SUB's side ducts: the backplane's mid-height mounting
hole drawn through "AY" of "WIREWAY 2X4"). The check flags slips on the TAS packages: the text
"FORTNET" hidden under the INCOMING 120VAC marker of every TAS TSDC sheet, and "ZERO" over the fuse rating and the AO0
label on JED Main Pump 7000.

### DRW-025 The strip details draw each strip as the SUB sheet builds it
Rule. The strip details show every part of a strip, ballooned: the breaker drawn as on the SUB sheet with its tag
and rating (CB1 under the INCOMING 120VAC marker above the L, N, GND terminals; CB2 under the 24VDC DIST marker),
the UT 6 terminal "1" under CB2, a clamp closing it, then the 16 fused terminals. The HOFL and JED Pond RIO strip
details (sheet 9) draw them so; the Well Panel drew only the fused terminals and L, N, GND. Checked in part by
DRW-023 (a breaker tag on a power sheet is on the strip details).
The strip details also draw the same blocks as the SUB sheet: a column block is one stack, its strips butted between two end
clamps with a marker over each (the Modbus block, fused MODBUS PWR over the pass-through MODBUS, is one stack of two strips under
the title MODBUS POWER, A, B, GND and a TS: tag line per strip, not two stacks of four clamps), plus the clamp that closes a breaker's
run; the 120VAC stack has the INCOMING 120VAC group's two clamps. Every kind of part in a stack is ballooned, as the TAS Pond RIO
sheet does: the end clamp (item 5), the marker carrier (6), the breaker, each run of terminals (L and N, then the ground terminal
UT 6-PE, each its own balloon; the relays and the MTD terminals of a DO strip each). Checked by `qc.tsdc_strips` against the
strip blocks the SUB sheet embeds (clamps, markers, names, every part kind ballooned).
Seen in: HOFL and JED Pond RIO TSDC. Source: second layout-qc review of the Well Panel, 2026-11-10; third review, 2026-11-10
(TSDC2 drew the Modbus strips as two blocks, 4 clamps against the SUB's 2, 17 clamps in all against 15; no balloon on the
ground terminal, the end clamps or the markers).

## Motor and 480V sheets

Proposed 2026-11-11 from the sample review of the first packages with drives and starters
(`Samples/notes/w234546_pcc_rio.md`, `w234546_pts.md`, `rainmaker_vertex_apso.md`); pending Jose. The
generator draws none of this yet (plan phase 2b).

### DRW-029 One number names every part of a motor branch
Guideline (proposed, pending Jose). A motor's number is carried by everything in its branch: protector
MCP5, contactor MC5 or drive VFD5, field strip TS:M5 (T1, T2, T3, GND), motor M5. Drives take their motor's
number, so drive tags may skip (VFD3, VFD4 with no VFD1). The branch is drawn left to right on the 480V
sheets (0000 up), four to a half sheet, the motor a circle with its HP inside and its service, voltage and
FLC beside it; no motor or drive gets a sheet of its own.
Why: a tag read anywhere (BOM, SUB, wiring, the shop's marker) gives the motor without a lookup.
Seen in: SPM PCC 0000-0002 (MCP1-14, MC1-14, VFD3, VFD4), SPM PTS1 and PTS2 0000-0001 (VFD2, VFD3, VFD6),
Rainmaker 0000 (MCP1-4, VFD1-4, TS:M1-M4). Source: sample review 2026-11-11.
Varies: Vertex (2023, another engineer's template) names by function (VFD1_CNCT, MMS3) and conductors by branch (1L1, 2T1).

### DRW-030 480V wires keep the sheet and line number, a letter after each device
Guideline (proposed, pending Jose). A power conductor is numbered as DRW-008 numbers every wire: the sheet
and line it starts on, then A after the first device it passes and B after the next (000034 into MCP1,
000034A into VFD1, 000034B to TS:M1). Gauge and colour are on the wire: BRN, ORG, YEL for L1, L2, L3.
Why: one numbering for the whole package; the letter says which side of which device a wire is on.
Seen in: Rainmaker 0000 (000034 / 000034A / 000034B, "6AWG:BRN" under the number); SPM PCC 0000.
Varies, for Jose to settle: SPM puts phase and colour in front of the number (L1-BRN-000037, then
L1-BRN-000037A, then T1-BRN-000037 on the load side) with the gauge alone below; Rainmaker writes the number
alone with gauge and colour below. SPM sheets print BRW for BRN on the line side: a slip.

### DRW-031 An analog input strip that takes any transmitter
Guideline (proposed, pending Jose). Where a card's transmitters are not all 2-wire loop-powered, every
channel of its strip gets five positions: a 1/4A loop fuse, the signal terminal, a shield GND, a 1A
device-power fuse and a 0V terminal. A 2-wire device uses the first two and the shield; a 3-wire device
(S, +, -) takes signal on the signal terminal and power from the 1A fuse and 0V; a 4-wire device (S+, P+, S-,
P-) the same with S- to 0V. The pair to the card is drawn twisted, with the shield drawn at both ends.
Why: the device kind can change late, or not be known at quote time, without rewiring the strip.
Seen in: SPM PCC 6000-6003 (TS:R0S5: T1 and T8 2-wire, T10 3-wire, T12 4-wire on one card), SPM PTS1 and
PTS2 6000-6003. Source: sample review 2026-11-11.
Varies: the PLC-only samples fuse the loop alone (AI-2W). SPM RIO lands a self-powered signal on the
fused terminal with its return to 0V (6003, 6009).

### DRW-032 A drive lists the lines its control wiring is on
Guideline (proposed, pending Jose). Under a drive's box on the 480V sheet, the sheet-and-line numbers of
every place its control terminals are drawn (run command, status, fault, speed reference, feedback). A
contactor's coil lists the lines of its poles and auxiliary contact the same way.
Why: the drive is drawn once for power and in pieces across the DI, DO, AI and AO sheets; the list is the
only way from one to the others.
Seen in: SPM PCC 0000 (VFD3: 400329, 400413, 500221, 600325, 700126), Rainmaker 0000 (VFD1: 200104).
Source: sample review 2026-11-11.

## Cover sheet

### DRW-026 The cover names who the package is for
Guideline. Under "FOR:" the cover carries the customer's logo (the Project tab's Logo, a file beside the workbook, the one the
title block carries). With no logo file the cover prints the customer's name there (Project Customer) in the cover's own
lines: Tahoma 19.81 pt, centred, a line on from "FOR:" at the cover's 36 pt step (front.cover). The generator never adds a logo
file, and "FOR:" is never left blank. Every TAS cover has a logo under FOR:, and the RENA CTB cover also prints the customer's
name below it. Checked by `qc.cover_for` on the rendered page (nothing but white under FOR: is a warning); every TAS cover in
Samples/ and examples/ passes.
Seen in: every TAS package. Source: fourth layout-qc review of the Well Panel, 2026-11-10 (the Project tab's Logo is empty and
FOR: had nothing under it).

## Sheet sets

### DRW-027 A bus reaches a terminal at both ends
Rule. Every vertical bus on a DI, AI or AO wiring sheet reaches the module's screws and the field terminals, or leaves the
sheet by an arrow: a bus that is tied to nothing is not wired. Followed from sheet to sheet (a bus that ends in an arrow "to" the next
sheet and begins there "from" this one is one bus), the whole run holds an arrow to another part of the drawing (a "from 200029"
source, a wire's own arrow) or both a module screw and a terminal, fuse or box on the field side. The AO typical's OUT- commons bus and
AO- returns bus were each tied only to their own side until the wire at line 7 joined them (DRW-012). The ERC reports a bus
that fails (NET, erc.floating_nets: nets from the sheet's lines, where an end touches a line or a junction dot sits on two, and the
symbols the lines end on). A DO sheet ends in a relay coil, not a field terminal, and the power sheets feed positions: neither is read.
Seen in: every generated AO sheet before 2026-11-10 (HOFL, JED, Well Panel and the Demo; TAS JED Pond RIO and Main Pump 7000 wire it);
no TAS package among the samples fails it. Source: fourth layout-qc review of the Well Panel, 2026-11-10 (full package, sheet 7000).

### DRW-028 The RS-485 devices have RS485 wiring sheets
Rule (every TAS package with RS-485 devices on a PLC panel draws them: RENA CTB 8000-8008 "RS485 WIRING DIAGRAM", Civitas
University 8000-8001 "RS485 COMFRONT MODULE WIRING DIAGRAM", Magnolia SWD 8000-8002, Cow Horn 8000 "RS485-1 MODULE WIRING
DIAGRAM"; the TOC legend's 80xx sheets are "RS 485 MODULES"). A panel with Modbus devices (strips TS:MODBUS PWR and TS:MODBUS on the
strip details) has its RS485 sheets, numbered 8000 up, in the TOC like any sheet. TAS draws one hub per sheet with up to four devices,
the devices' power on the same sheet; the generator does the same, so 8000 is no longer a separate power sheet:
- the gateway's RS-485 terminals to the hub's input (the RENA CTB draws the DA30 as a box at the top left with its pair going to the
  hub's A+ and B-), on the hub's first sheet, numbered by their lines (800010, 800013), 18AWG WHT;
- the hub's box, maker and catalog over it, with the real terminal names of the part (HUB-485-8: RS485+ and RS485- in, A1+ B1- to
  A8+ B8- out: Library/Terminals.xlsx, Kinds RS485 IN and RS485 PORT, from the TAS CAD library drawing; the gateway's MODBUS A and
  MODBUS B from the SignalFire manual: Library/notes/rs485.md), its ports in device order, four to a sheet, the box broken at the
  foot of one sheet and the top of the next as a card is (6 devices on a HUB-485-8: 8000 has ports 1-4, 8001 ports 5-6);
- per device a block of 8 lines: its fused terminal (FU8000 up, 1/4A, TS:MODBUS PWR) from the +24VDC bus and its 0V terminal (MB1 ...,
  the name TSDC2 uses) from the 0V bus, then the TS:MODBUS terminals A, B and GND, the port's A and B wires (800010A, 800013A: a second
  wire on a line takes A) landing on A and B, and the field device as four tabs P+, P-, S+, S- inside one circle, all field wiring dashed;
- the DIST circuit's two buses from sheet 2000 ("from 200079"), carried from sheet to sheet with their number and gauge
  (200079 18AWG:BLU, 200079A 18AWG:WHT/BLU: DRW-008), the 0V one arriving to the right of the +24VDC as the RENA CTB draws them.
Devices stay MB1 to MBn until an I/O list names them. The hub's own 9-60VDC and GND1 are not drawn here: its circuit is on sheet 2000
with the other devices (DRW-009). A plan with a MODBUS strip but no gateway or hub, or one whose terminals the library does not name,
is refused by the build with what is missing; it never guesses a terminal. `qc.rs485_sheets` checks that a package whose strip
details list a MODBUS or 485 strip has an 80xx or RS485-titled sheet, and that every MBn of the strip details is drawn on one.
Seen in: the samples above; XTO ETX 5 Skids draws no hub (a block of fused terminals and an RS-485 block in two columns).
Source: fourth layout-qc review of the Well Panel, 2026-11-10 (full package: no RS-485 signal wiring anywhere).

### DRW-011 The sheet set follows the panel type
Guideline. A PLC or RIO panel gets the full set (CVR TOC SYM TAS BOM ENC SUB RACK TSDC 1000 2000,
I/O sheets); small panels (analyzer, UPS, comms, brick I/O) get CVR [TOC SYM TAS] BOM ENC SUB and
one power or wiring sheet; front matter is optional per customer (Coldstream drops it). See
`archetypes.md`. RACK is a PLC rack sheet on a PLC panel and a physical frame elsewhere (Ardmore,
JH skid racks): never infer one from the other.
Seen in: the 30 packages in Samples/.

### DRW-013 A long TOC carries on in a second column
Rule (the TAS format). Past 44 rows the TOC table continues on the right half of the same sheet,
header repeated, above the drawing-number legend; never a second TOC sheet.
Seen in: JED Main Pump Panel (56 sheets). Source: Matt 2026-11-10 (the HOFL draft's TOC overflowed).

### DRW-014 A long BOM carries on at the top right
Rule (the TAS format). Past 57 items the BOM continues in a narrower table at the top right of the
same sheet, header repeated; text shrinks to its cell rather than run past it. More than two columns
stops the build.
Seen in: ECU005 (64 items, 59 + 5). Source: Matt 2026-11-10.

## Title block

### DRW-015 Title block text in italic, revisions from the package
Rule (the TAS frame). Customer, facility, panel name, sheet title, sheet number, drawing name and
status are italic; the frame's own labels (SCALE, SHEET No., DRAWING NAME) are upright. Revision
rows and status are the panel's (Revisions tab, Project Status): when a TAS package exists, the
GEN package carries the same revisions, so the two compare sheet for sheet.
The sheet number, the frame's OF and the total keep a gap between them ("7 OF 26", not "7OF 26": the frame prints OF at
x 1006.6 to 1016.3, the number ends clear of it on the left and the total starts clear on the right), and a scale
written in the SCALE cell (the SUB sheet's) is centred in it, off the cell's border. The TAS sheets leave the SCALE cell
blank. QC checks both (qc.title_block).
Seen in: every TAS package. The generator's slant had the wrong sign until 2026-11-10 (Matt: the
generated drawings did not match Jose's conventions). Two TAS sheets run a two-digit number into OF (HOFL Main Pump
7005 "44OF", JED Main Pump 2000 "11OF"): a TAS slip, QC reports it on those packages.
Source: third layout-qc review of the Well Panel, 2026-11-10 ("26OF 26" on every sheet; the scale text on the cell border).

## BOM

### DRW-020 Terminal block and relay quantities follow the I/O
Why the I/O and not the device (Matt 2026-11-13): every PLC point gets its terminal, spares included,
because a sensor or an output may be added later. A device (a drive, a feedback box) has only the wires it
needs landed, straight on its own connectors: a drive has many connections the control scheme never uses,
and they get no terminal blocks. A customer's drawing that strips a device's connections is not counted.
Rule (Matt's terminal block sheet, sent to JH 2026-10-30). Per panel: fused 2-layer 3214366 =
DI + 24V power positions + Modbus devices; 3-layer 3214321 = AI + AO; Modbus pass-through 3214360
= Modbus devices; relays 2966171 = DO x 1.1, rounded up; UT 4-MTD 3046184 = DO; incoming power one
2907566, two UT 6, one UT 6-PE, and one more
UT 6 for the 24VDC 0V incoming terminal under CB2 (terminal "1": the TAS HOFL and JED SUB sheets draw it in the
24VDC DIST block and their BOMs buy 3 UT 6). The BOM lines carry these as Rules (Library/Parts.xlsx Picks), so
the build calculates them; the Modbus count is a Request field. The 24V power positions are the
DIST strip the drawing draws (DRW-009, strips of 16), where the quick quote sheet takes a typed
count; end clamps and markers are counted from the layout (LAY-019) where the sheet takes 10 each.
A Modbus device takes both: its own fused 3214366 (24V power, 0V beside it) and a 3214360 (A, B,
shield). The Modbus strip draws them as two butted strips in one column, the fused block
"MODBUS PWR" then the pass-through block "MODBUS", one terminal of each per device; the 3214366
count drawn is DI + DIST + Modbus, never DI + DIST alone. Each strip has its own tag, balloon and detail on the
strip details sheet: MODBUS PWR (TS:MODBUS PWR) a fuse rating, FU8000 up and 0V per device, MODBUS (TS:MODBUS) the
A, B and GND terminals of each device; both name the device (MB1 ...), and so does sheet 8000 (MB1 to MB6, not "MODBUS DEVICE 1").
Seen in: JH Greenwich quote W2610445 (Terminal Blocks.xlsx); XTO ETX 5 Skids "2 WELL PANEL-MODBUS"
(W2610253, SUB): a block of 15 fused 3214366 (24VDC DIST, FU1-FU15, 0V beside each) and a separate
RS-485 block of 15 3214360 (A, B, GND), BOM 15 and 15; RENA CTB (TS:485-1): a fuse and 0VDC per
device with its A/B/GND.

### DRW-033 Fuse sizes, wire and numbering as TAS draws them
Guideline (proposed, pending Jose). From the wiring sheets of 36 packages
(`Samples/notes/measured_2026-11-13.md`, W1 to W6):
- Fuses: 1 A a digital input (20 packages), 1/4 A an analogue loop, input (19) or output (12); outputs unfused
  (21). PLC or adapter power on two 5 A (8) or 2 A (5).
- 120 VAC breaker ahead of the 24 V supply: 10 A (11) or 5 A (6). The 24 V supply is 20 A on 14.
- Wire: digital inputs 18 AWG brown (19), outputs 18 AWG tan (18), analogue 18 AWG white, 24 VDC 18 AWG blue
  with a white/blue return, 120 VAC black, white and green.
- Wire numbers are six digits, sheet then line (about 30). Strips are TS: and a name; I/O strips by rack and
  slot. Fuses are FU and the four-digit sheet number; breakers and supplies number from 1, relays from 0.
To check with Jose: the symbol key says 16 AWG and a gray 24 V return where the sheets draw 18 AWG and
white/blue; Titan's wiring sheets draw 1 A and 1/4 A where its strip details and BOM show 63 mA.

### DRW-034 The BOM reads in groups, the enclosure first and the hardware last
Guideline. The order of the lines: the enclosure, its subpanel and an inner door; then the smart parts
(controller and its modules, operator panel, switches, gateways, modems); then power in the order it flows: the
incoming-power terminals, then disconnects, breakers, motor starters, drives, supplies (Matt 2026-12-03: "you have the
power supply above the terminal blocks for ac, switch the bom order"); then what is on the door; relays; the I/O
terminal blocks; DIN rail, clamps, markers, duct and labels; and last what ships
loose (its description says SHIPS LOOSE), set apart on the BOM sheet by a blank line and a SHIP LOOSE heading
(Matt 2026-12-03, Payzone data box: "ship loose should be at the bottom perhaps with a gap in the table").
Why: Matt 2026-11-13: "I like to order my BOM by groups, enclosure and false front first, then the smart parts
... breakers, motor starters, lower in the list is terminal blocks ... the TBs that deal with incoming power
first, then the I/O TBs toward the bottom, then DIN and others".
Source: `generator/bom_order.py`, run after the BOM is complete; the groups are by the part's Kind.

### DRW-035 Short racks share one rack sheet; the subpanel is drawn at the largest scale that fills the sheet
Guideline. Up to four racks of 12 in or less are drawn side by side on one PLC RACK LAYOUT sheet; a longer rack keeps
a sheet of its own. The subpanel's scale is the largest of 1/4, 3/16, 1/8, 7/64, 3/32, 5/64 and 1/16 in to the inch
that fits the sheet: the finer steps below 1/8 keep a tall panel from being drawn a quarter smaller than the sheet allows.
Why: Matt 2026-11-13, Axia Ranchland: "the xylem racks do not need to be on three pages"; the subpanel "looks 20%
too small you have space below the panel".
Source: `build.build_panel`, `panel_layouts.rack`, `layout_plan.SCALES`.

### DRW-036 The subpanel sheet may name its major groups in words, and then balloons only the minor parts
Guideline (optional, by panel). A few words beside the backplane with a leader to the group: 120VAC DIST, RACK 0,
DIGITAL INPUTS, COMMUNICATIONS. The words stand above their group and the leader slopes down to a small arrowhead
that stops in open space beside the group, not on the part (Matt 2026-11-13: level lines "are difficult to look at").
No two leaders cross: where they would, their words trade places down the margin (Matt 2026-11-14, of the Axia
sheet: "some of the labels had arrow lines that crossed one another"). A panel with parts drawn as plain boxes names
them this way too (Leonardo LMCP1 and SCP).
Major groups only, two short lines at the most, nothing a reader of the sheet
already sees. On a sheet with these, the racks they name and the terminal strips carry no balloon; the one-off
parts (supply, breakers, switch, ducts, rail, backplane) keep theirs. On the Layout tab each is a `CALLOUT` row:
what it points at, the words, LEFT or RIGHT.
Seen in: Titan Williams W269309 SUB sheet (ten callouts, 7.3 pt, leaders from both margins; balloons on the ground
bar, ducts, backplane and a few parts only).
Why: Matt 2026-11-13: "we need the option for a short verbal description for the backplane layout like titan, major
groups only like titan not too overqualified"; "some of the minor components have a bubble so a combination".
Source: `layout_plan._callouts`, `panel_layouts.MUTE`.

### DRW-037 A box with receptacles has a connector details sheet; an OEM box keeps the customer's terminal numbers
Guideline. A panel with receptacles on its bottom view (LAY-049) gets a CONNECTOR DETAILS sheet, 9000, after the I/O
sheets: each receptacle with its pins, the lead colour and what it carries, the terminal each lead lands on, the
+24VDC and 0V terminals as buses, the enclosure wall and the field device. A photo eye's pins come from its point
(1 BRN +24VDC, 2 not used, 3 BLU 0V, 4 BLK signal); any other receptacle's from the Connections tab. Where the
customer's drawing numbers one field strip (TB1 1 to 37), the I/O sheets print those numbers (Points Terminal, Rack
Field Terminals), not the card strip's DI0, and a spare with no terminal on the customer's strip draws none.
Seen in: TAS W245536 AESI Door Controller REV 3.0 (Jose, 4/25/24) sheet 12 TURCK CONNECTOR DETAILS and sheets 4001A
to 5001B (TB1 numbers on every field terminal).
Why: AESI is an OEM; the field installers wire to the TB1 numbers on the REV 3.0 drawings (Matt 2026-11-17: "did you
duplicate how we use terminal blocks on the original drawing to aid in field wiring?").
Source: `connectors.py`, `build.SheetContext.field`, `build.SheetContext.shared`.

### DRW-038 A part is never drawn as a box when TAS's CAD library has its drawing or its family's
Rule. Before a part is drawn as a plain box of its Width and Height, it is looked up in `Library/ACADE footprint
lookup.csv`: its exact catalog row, then the wildcard family rows (161 of them: `1489-M3*` serves every 3-pole 1489-M
rating, one drawing for many SKUs). If either names a drawing, the build refuses the box and names the drawing to fetch
(REFERENCE, Footprints: Chrome `?download=1`, `Library/<MAKER>/`, the Parts row's Footprint). Only a part with no TAS
drawing goes on to the maker's site, and only one with neither is drawn as a box, its sources named in Notes.
Why: Matt 2026-11-18 on the Ranchland booster drive panel: "sloppy work on the AB circuit breaker, why is it a box, and
why not download the family model; the same drawing is applicable for many SKUs." The 1489-M3D010 was a box while the
lookup's 1489-M3* row named TAS's 1489-M 3 POLE_DYFNT.
Source: `library.tas_drawing`, `panel_layouts._fp`.

