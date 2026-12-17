# Design: any kind of panel (plan phase 2b)

date=2026-11-11  status=approved (Matt 2026-11-11)

## The idea

Today the tool knows one thing: a PLC card with points. A motor starter, a drive, a second
controller or a junction box has nowhere to go, because what a panel is made of is written in the
code. This design moves that knowledge into data. The engine is rebuilt around four plain things:

- **A device**: any tagged part in or on the panel. A PLC card is one kind; so are a drive, a
  contactor, a terminal, a pilot light.
- **A terminal**: a named screw on a device, from the library (L1, T1, A1, 13, IN 0+).
- **A connection**: a wire from one terminal to another, with its number, gauge and colour.
- **A place**: where a device mounts: on a rail, bolted to the backplane, on the door.

A **circuit template** is a recipe that turns one line of the workbook ("M5, 10 HP, across the
line") into the devices, connections and BOM lines of that circuit. Templates are data in the
library. This is where the CAD team's knowledge goes.

**One design module, used three ways** (Matt 2026-11-11). The rules that design a panel (sizing
tables, common parts, clearances, what a template needs) live in one place and serve:
- designing a new panel: the rules produce the parts and sizes;
- checking an existing one: the same rules are run against what was drawn, and a difference is a
  finding ("M5 is 14 A; MCP5 is set 20 A, the table gives 16 A");
- quoting: the same result, stopped at BOM, layout and enclosure size.
So a rule is written once, as a function that answers "what should this be", never inside a
drawing routine or a checker.

What stays the same: the project is still an Excel workbook, the output is still the same PDF
package, the same checks run, and the five examples must build exactly as they do today.

## What it will and will not do

Will:
- Lay out, size and list (BOM) any panel whose parts are in the library, whatever they are.
- Draw wiring sheets for the circuit kinds that have a template. First: across-the-line starter,
  drive branch, universal analog input, self-powered analog input, plus the four drawn today.
- Hold more than one controller or rack in a panel (the Nexicon panel has three).
- Draw a junction box from a list of terminals and connections, with no template.

Will not:
- Draw a circuit nobody has written a template for. It reports the circuit as not drawn; it does
  not improvise a schematic.
- Guess a size. It sizes from tables (below); a load the tables do not cover is reported, not
  estimated.
- UL 508A design as a whole (the panel's short-circuit rating, spacings, markings). TAS is a UL
  shop and this goes in, as a profile, for the panel families that have templates: after this
  phase (Matt 2026-11-11). This phase records what it will need: each power part's short-circuit
  rating, which the makers publish with the part.
- Read a customer's frame or produce DXF. Unchanged.

## How it is built: three stages, each one merged only when its gate passes

### Stage A. The model, underneath, with nothing visible changed

The new model is built from the workbook as it is today, and the existing drawing code is fed
from it.
- `generator/model.py`: Panel, Device, Terminal, Connection. `workbook.load` fills it from the
  Rack, Points, Devices and Layout tabs.
- The four typicals keep drawing exactly as now, and also state the connections they draw (fuse
  to device, device to terminal, terminal to card). The Derived tab and the ERC are then fed from
  the model's connections, not from each typical's private bookkeeping.
- More than one rack: the Rack tab already has a Rack column; the code stops assuming rack 0.
  Strip names come from the rack and slot (R1S3-DI), not from a fixed pattern.
- Platform facts leave the code: which part heads a rack, its power terminals, its label. Today
  these are `if` statements on "5069" and "2080" in six files; they become library columns and
  Terminals rows. A new controller family is then library rows.
- **Gate:** all golden tests identical (packages, printed reports, Derived and BOM rows), in both
  library modes. No workbook changes.

### Stage B. Any part, anywhere: BOM, layout, enclosure size

This is what a quote needs. No new wiring sheets yet.
- **Areas on the backplane.** A Layout row `AREA` cuts the backplane into named rectangles, in
  order: "CONTROL, left 22 in", "POWER, the rest", with the duct between them. Rows and columns
  then belong to an area ("CONTROL: ROW 1"). A workbook with no AREA rows has one area, which is
  today's layout.
- **Bolted parts.** A Layout row `MOUNT` places a part on the backplane inside an area, at a
  stated position or packed left to right. The library already holds each part's size, its
  clearance on four sides and its heat. Overlap and clearance are physical, so they are Rules:
  the build fails on them. Duct colour and label per area (grey "(480VAC)", LAY-023).
- **Loads.** A new `Circuits` tab, one row per circuit: Panel, Tag (M5), Template (MOTOR-ATL),
  Description, Load (10 HP, 14 A), Volts, Parts (to override the template's picks), Notes. In
  stage B a circuit gives devices and BOM lines only.
- **Templates in the library.** Three new library tabs, loaded to the database and carried in the
  knowledge file like the rest:
  - Templates: name, what it is, which renderer draws it, the sample it was taken from.
  - Template Parts: the devices a circuit needs, each by role (protector, contactor, field
    strip), with the tag pattern (MCP{n}, MC{n}, TS:M{n}: DRW-029) and the part: a Pick, or
    "sized" (taken from the sizing tables for the circuit's load).
  - Template Wires: the connections between roles, by terminal name, with gauge and colour.
- **Sizing, from tables** (Matt 2026-11-11). Sizing a motor branch is lookups and fixed rules, so
  code does it, the same way every time:
  - full-load current from the NEC motor table, by HP and voltage (or the nameplate FLA when the
    Circuits row gives one);
  - conductors at 125% of it, from the ampacity table;
  - protector, contactor and drive from the maker's selection tables for that current.
  The tables are library tabs (Sizing: table, key, value, source document and page), entered from
  the code book and the makers' catalogs and checked once by a TAS engineer. Every sized part
  carries the rule and the numbers that gave it, printed in the build report, so a reviewer can
  check it. A person can override any result on the Circuits row; the override is kept and shown.
- **Common parts before exact fits** (Matt 2026-11-11). A panel should not carry a 2 A, a 2.2 A, a
  2.8 A and a 3 A breaker where one 3 A part serves them all. After sizing each circuit the build
  looks across the panel: where a part of a kind has a minimum and a larger size already in the
  panel (or TAS's usual size, from Picks) still meets every limit on that circuit, the circuit
  takes the common part. The limits are both ends: at or above the minimum, and not above the
  most the circuit allows (a protector's setting range must still include the motor's current; a
  wire's protection must not exceed its ampacity). The report says which circuits were moved to a
  common part and from what.
- **Short-circuit rating per part.** A new library column on every power part, from the maker's
  data. Not used for a calculation in this phase; the UL profile will use it.
- **The request.** The Request tab gains "Controllers" (catalog and count, any make) and
  "Loads" (a list: "2 x 30 HP VFD, 5 x 10 HP starter"). `request.py` writes Rack and Circuits
  rows from them. The point-count fields stay.
- **Heat.** The build adds up the heat of the parts and prints it with the enclosure size. It
  does not choose a cooler.
- **Gate:** the sizes the build gives the SPM PCC's 14 motors are compared with what TAS built,
  each difference explained. And three panels go from a Request to a quote package (cover, BOM, enclosure, subpanel):
  the Xylem Nexicon pump panel; the SPM PCC, whose subpanel is compared with TAS's own SUB sheet
  (every part present, fits on 68 x 68); a junction box. The five examples still identical.

### Stage C. Wiring sheets, one family at a time

- **Symbols** in `symbols.py`: three-pole protector, contactor poles, coil and auxiliary contact,
  drive box, motor circle, three-pole disconnect, distribution block, current transformer,
  surge suppressor, twisted pair with shield, 3- and 4-wire transmitter. Each part names its
  symbol in a library column. A new symbol is code; everything else is data.
- **Three renderers**, in code, that draw any template of their shape:
  - the I/O point chain (field device, fuse, terminal, card), which is today's I/O sheet;
  - the power branch (bus, devices in order, field strip, load), three lines at a time, four
    branches to a half sheet, as SPM 0000 and Rainmaker 0000;
  - the terminal list (a strip's terminals and what lands on each), for junction boxes and for
    Connections rows no template made.
- **Templates written:** MOTOR-ATL and MOTOR-VFD (with their control side: the coil on a DO relay
  contact, the auxiliary contact as an in-panel DI, speed on an AO), AI-UNIVERSAL, AI-SELF. The
  control side reuses the existing DO, DI and AO sheets: the device drawn at the point is the
  coil or the drive's terminal, taken from the circuit.
- **Numbering:** DRW-030 for power wires; DRW-032 cross-reference lists under drives and coils.
- **The four old typicals** move from code to template data only if the renderer then draws them
  identically. If not, they stay as code; nothing depends on moving them.
- **Gate:** the SPM PCC is rebuilt from a workbook: its 480V sheets and I/O sheets are compared
  with TAS's by a reviewer that did not build it, the ERC says READY and QC says PASS. A junction
  box and the Nexicon panel get their wiring sheets. The five examples still identical.

## Who decides what

- **Code:** expands templates, numbers wires, places and measures, checks fit, clearance, BOM
  against drawing, every terminal used once.
- **Agent:** reads a request in free text and proposes Circuits rows and the areas of an unusual
  panel; says which loads have no template. Its output is workbook rows a person reads.
- **Person:** approves picks and the sizing tables once, overrides a size where the job needs it,
  accepts the layout.

## What it costs in data

The engine work is the smaller half. Each new panel family needs library rows before it draws:
- every part with size, mounting, clearance and a footprint drawing. The SPM PCC has about 60
  parts the library lacks (protectors, contactors, drives, the 1200 A disconnect, distribution
  blocks). Footprints come from the TAS CAD library where it has them; I read it before asking.
- terminals for every device that is wired (Terminals tab), from the maker's manual;
- the sizing tables: the NEC motor current and ampacity tables, and each maker's selection
  tables for the protectors, contactors and drives TAS uses (Rockwell first; SPM gives a worked
  set to check them against);
- a short-circuit rating for every power part.

**The tool keeps its own copy of the parts it uses** (Matt 2026-11-12). Every drawing, check and quote reads
the tool's library folder and nothing else, so it works when SharePoint does not. The TAS CAD library
(`ACADE SUPPORT FILES\Libs\TAS_Panel`, 4.7 GB, and `TAS_Symbols`, 55 MB, on the Engineering site) is only
where new drawings come from:
- a part's drawing is copied into the tool's library the first time a panel uses it, and stays;
- the symbols are copied whole and refreshed as a set;
- a refresh copies what is new or changed, and says so and carries on when the source cannot be reached;
- one setting, "keep a local copy of reference parts", on by default: a line in the settings now, a
  checkbox on the app's setup page when it has one;
- on the server the copy lives in the app's own storage.
The source is a folder on disk when one is given (Matt downloads the two folders; his access is read only
and cannot sync), else one drawing at a time through the SharePoint connector.

## Risks

- **Identical output while the inside changes.** Stage A touches the path every package takes.
  The golden tests are what make this safe; stage A adds no feature so any difference is a bug.
- **Template data turning into a drawing language.** Held off by the three renderers: a template
  says which devices and which terminals, a renderer decides where lines go. A circuit that fits
  none of the three shapes is a new renderer, written when a real job needs it.
- **Areas and bolted parts** are the least proven part: every sample so far was laid out by
  hand in the Layout tab. Stage B's gate on the SPM subpanel is where this shows.
- **Vertex-style control ladders** (120V relay logic, bypass interlocks) fit none of the three
  renderers. Out of this phase; one 2023 sample is not enough to template from.

## Needed from Matt

- A TAS engineer to check the sizing tables once they are entered.

- Done 2026-11-12: the Nexicon module sizes, from Xylem's installation guides (`generator/library_nexicon.py`).
  Their terminals are still to enter (Library/Terminals.xlsx) before a Nexicon panel's wiring sheets, stage C.
- Jose's choice between the two 480V wire label forms (DRW-030), before stage C.
- Access to the TAS CAD library blocks for motor parts if they are not in what was already copied.
