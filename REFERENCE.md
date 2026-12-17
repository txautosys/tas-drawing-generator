# REFERENCE — Drawing Generator

How the code, the library and the project workbook are laid out: read it when you work on them. What the project is for is in `GROUNDING.md`.

## Setup

- Windows (the Tahoma font is read from `C:/Windows/Fonts/tahoma.ttf`), Python 3.12 or later,
  `pip install -r requirements.txt`.
- Only for adding part footprints: LibreDWG 0.14 (from its GitHub releases) unpacked to
  `tools/libredwg/` (not in git), used by `generator/lib_convert.py`.
- Close a workbook in Excel before a command writes it (build, import, request --apply); the
  commands say so when it is open.
- Building an example rewrites its workbook (Derived wire list, BOM quantities). Commit an example
  only when you meant to change it: compare the workbook's values with the committed one (the file
  changes on every save even when nothing in it did) and `git checkout` it when they are equal.

## Where things are

| | |
|---|---|
| `GROUNDING.md` | What the project is for, its principles, the loop, how knowledge is recorded, people and terms, decisions |
| `AGENTS.md` | Where to start; how an agent works here |
| `PROGRESS.md` | Where the framework stands: Now (state, next, waiting on), then a dated entry per session |
| `.claude/skills/panel-drawings/SKILL.md` | The workflow, stage by stage |
| `.claude/skills/maker-spec/SKILL.md` | Looking up a figure a maker publishes (a drive's clearance, a current range) and confirming it before it enters the library |
| `standards/` | How TAS lays out and draws, as ID'd guidelines and rules (LAY-, DRW-), profiles (C1D2), archetypes, typicals, the sample measurements behind them |
| `feedback/log.md` | Every correction, and the standard it changed |
| `templates/IO List.xlsx` | The stage 2 worksheet for controls engineers |
| `Library/Parts.xlsx` | Parts tab: one row per catalog number (make, kind, footprint, size, pitch; open columns for ratings, clearances). Parts with on-board I/O (Micro800) carry Onboard I/O ("DI 28, DO 20") and Plug-in slots. More columns hold what the code reads about a part, below. Picks tab: the usual part per need and the standard lines of a panel, by Platform (5069, MICRO800). Stock tab: the enclosure and backplane pairs TAS buys |
| `Library/Terminals.xlsx` | Terminal names and pins per catalog, kind and channel, and the commons each part shares (DRW-021); a part with no rows keeps generic numbering. Kinds RS485 OUT (the gateway's pair), RS485 IN, RS485 PORT and RS485 PWR (the hub's) name the RS485 sheets' terminals (DRW-028); the build refuses a gateway or hub with none. `Library/notes/` holds the sources Kind POWER: a controller's or adapter's 24V inputs, one row each in the order the 24VDC sheet feeds them (MOD PWR, SA PWR; 24VDC); a rack head without them is refused. |
| `Library/Sizing.xlsx` | The tables `generator/design.py` sizes from: Sizing (code tables and rules: motor full-load amps, ampacity, the 125% conductor rule) and Ranges (protectors and contactors by current). Every row names its source and has a Checked cell for the TAS engineer who verified it; blank means unchecked, and every answer worked out from it says so. First entry by `generator/library_sizing.py` (2026-11-11), which never overwrites |
| `Library/Templates.xlsx` | Circuit templates: Templates (name, what, renderer, where seen) and Template Parts (the devices a circuit has: role, tag pattern MCP{n}, and a catalog or `SIZED <KIND> [<FAMILY>]`). First entry by `generator/library_templates.py` from the SPM PCC: MOTOR-ATL, MOTOR-VFD |
| `Library/Panels.xlsx` | The record of every panel built here (type, points, enclosure, backplane, spare, workbook, Drawn: the date of its latest revision), written by the build; `panels.py` looks it up |
| `Library/Jobs.xlsx` | The BOMs of the jobs TAS has built, read from the sample packages' BOM sheets by `generator/jobs.py`: Jobs (one row a BOM; Customer, Panel type and Notes are filled by hand and kept), Lines (every line, with whether the library has the part), Parts (every catalog number and the jobs it is on, worked out on each run). Where a job is started from when it is named in chat. Proposed 2026-11-12: Matt has not yet said this is where job BOMs live Also reads TAS BOM exports (`Samples/boms/BOM_*.xls`, out of git: they carry prices), one job a panel group, prices left out |
| `Library/<MAKER>/` | Footprints, DWG with the converted DXF (a drawing's Clearance layer is kept as the part's clearance, not drawn) |
| `examples/Stage 1 Demo/` | A made-up request (W000000) taken through stage 1 and 2: Request tab, layout plan, quote, a small I/O list |
| `examples/Junction Box Demo/`, `examples/Nexicon Demo/` | Made-up quote packages, each made by its `make.py`: a box of terminals with no rack (W000001), and a pump station panel on two Xylem Nexicon controllers (W000002: the Request's Racks field, RACK 1 on the Layout tab, modules on a backplane) |
| `examples/Waste Connections/` | Worked example: HOFL (W258138) and JED (W269979), workbooks, I/O lists, the TAS packages |
| `Samples/` | TAS packages measured for the standards; not in git (notes on each in `Samples/notes/`, in git) |
| `generator/` | The code; each file's docstring says what it does. `settings.py`: where it reads the library, footprints, standards and title font (environment variables, for a server). `api.py`: the commands as functions that return data |
| `server/` | The web app (FastAPI) over the generator: `app.py`, `web/` (pages), `knowledge.py` (workbooks into the database, the knowledge file). `compose.yaml` and `Dockerfile` run it with Postgres; `generator/store.py` and `schema.sql` are the library in the database |
| `tests/` | Golden tests: every example and TAS reference package through the commands, compared with `tests/golden/` |
| `artifacts/plans/current.md` | The plan: the loop above, in the order it is being built |
| `artifacts/plans/server-app.md`, `2b-design.md` | The web app's plan, parked 2026-11-12 (the editor of step 4 comes back to it), and the design of the flexible engine and its wiring sheets |

### Parts columns the code reads

| Column | Holds | Read by |
|---|---|---|
| Mounting | what the part physically attaches to: RAIL, PANEL, DOOR, ENCLOSURE, ENCLOSURE TOP, ENCLOSURE BOTTOM (through the box's bottom: no layout zone yet, Placement NONE), PLUGIN, ACCESSORY | `panel_layouts.on_rail`, `request.py` (PLUGIN) |
| Power | `24V FUSED`: its own fused circuit on the 24V DIST strip (DRW-009). `DO`: fed from its DO point (stack light, horn, pilot light). Blank: not powered, or powered otherwise (controller, adapter and cards have their own positions) | `power.devices` |
| Placement | where the layout plan may put the part and how it is drawn: comma-separated places, the usual one first; each a zone with optional modifiers. Zones: `RACK` (rack row, slot order), `PLUGIN` (in a controller slot, no rail), `ROW` (horizontal rail; `EDGE`: stands on edge), `COLUMN` (vertical rail; `STRIP`: down the rail in a terminal strip, `CENTRED`: centred on the column with several side by side, LAY-020, `TURNED`: turned onto the rail), `DOOR`, `INSIDE`, `TOP`, `BACKPLANE`, `ENCLOSURE`, `NONE` (the plan never places it: it rides on a placed part, is counted from the I/O or cut to length). Blank: not recorded; a part the plan places must have one | `layout_plan.read` (reports a Layout cell that puts a part where its Placement does not allow), `layout_plan.bom_agrees` (NONE), `panel_layouts` (EDGE, CENTRED) |
| Requires | what must come with the part: catalog numbers or Picks Needs, comma-separated. The Rack tab's parts' Requires are applied by `request.py --apply` (an END CAP goes once, last in the rack; anything else is a BOM line after the rack's); the rack drawing reads the RTB a part requires. Others (the E-stop's guard) are for people and checks to read. The per-device Modbus 3214366 and 3214360 follow the Request's Modbus count, not a part: they stay a BOM Rule | `request.apply`, `panel_layouts.rack` |
| Includes | parts that come inside this part's own catalog number, comma-separated (the 194R-C30-1753-PYS1 kit: "194R-PY, 194R-S1"). Placed and drawn (the handle on the door, ballooned with the kit's item), never a BOM line of their own (ASM-001) | `library.included`, `layout_plan.bom_agrees`, `build` |
| Clearance (in) | Clear space the part needs beyond its outline. One number is the room below (the SignalFire gateway's antenna jack: 1.0), or the sides written out: `ABOVE 1.0 BELOW 1.0` where its top connectors are wired too (LAY-021), `ABOVE 4 BELOW 4 LEFT 2 RIGHT 2` for a drive's or a PC's spacing. LEFT and RIGHT are recorded and not yet used by the layout (nothing is placed on the backplane off a rail yet) | `library.clearance` (above, below), `library.clearances` (all four), `panel_layouts._strip_block` |
| Heat (W) | Watts the part gives off inside the enclosure, from the maker's data. Optional column (add it when the first part needs it); recorded for enclosure cooling, not yet used | `library.heat` |
| Plug-in bays (in) | A controller's bay for each plug-in slot on its drawing: the first bay's `x0 y0 x1 y1` in inches from the drawing origin, then the pitch to the next (the Micro850's: `2.18 -1.23 3.43 1.21 1.25`); the plug-in balloons sit over them (DRW-019, DRW-022) | `library.plugin_bays`, `panel_layouts._balloons` and `rack` |
| Label | `BELOW`: the face has no room for make and catalog (2085-OF4, 2085-ECR): the label goes on one line under the rack with a leader (DRW-005). On a controller or adapter, where on its face: `TURNED x y` (turned, x in from its left edge, y up from the rail, inches: 5069-AENTR) or `ACROSS x` (across, centred x in: 5069-L330ER). Blank: on the face, centred | `panel_layouts._module_text` |
| Last used, Used in | written by the build, never typed. Used in: the jobs and panels whose BOM has the part ("W258138 MPP; W269979 POND-RIO"). Last used: the latest drawing date among them. A panel's drawing date is its latest Revisions row, not the day of the build, so rebuilding changes nothing; a panel with no Revisions row has no date, so it appears in Used in only. A Project tab row `Demo` = `yes` marks a made-up example (Stage 1 Demo): it counts as no use | `panels.record_use` |

A live project keeps its workbook beside its drawings: `<project>\Drawings\<Job> <Name>.xlsx`, the
TAS packages in `Drawings\TAS Reference\`, I/O lists in `<project>\IO List\`. The examples are a
snapshot of real TAS projects.

## The project workbook

One per project, every panel in it. Rows carry the panel id (MPP, POND-RIO); the device tag is
the cross-reference key, another panel's device written PANEL:TAG. Columns are read by header.

| Tab | Holds | Written by |
|---|---|---|
| Project | customer, facility, job number, status, logo, I/O list source; `Demo` = `yes` on a made-up example, so its parts are not counted as used | hand |
| Panels | id, title-block name, Drawing Prefix, Carry From, notes | new_project, hand |
| Request | stage 1 form: a row per field per panel | the agent with the user |
| Revisions | the title-block revision rows | hand |
| Devices | field and panel devices by tag | importer, hand |
| Rack | controller or adapter in slot 0, cards after; a panel with two controllers has racks 0 and 1 (quote package only: the power and I/O sheets draw one rack). Field Terminals (optional): the terminals the controller's points share, named as an OEM drawing numbers them, "+24=TB1 35, 0V=TB1 36, COM=TB1 32" (`build.SheetContext.shared`) | request.py, importer, hand |
| Points | one row per channel: typical, tag, label, description, drawn device, fuse. Terminal (optional): the field terminal as the customer's drawing numbers it ("TB1 6"), NONE for a spare with no terminal; blank draws the card strip's DI0, DO0 (`build.SheetContext.field`) | request.py (spares), importer |
| Circuits | one row per load: Tag (M5), Template (MOTOR-ATL), Description, Load (10 HP), Volts, Parts (a part chosen in place of the template's) | `circuits.py`: each becomes its devices by its library template, sized by `design.py`; BOM lines with Rule CIRCUITS count them. Not drawn yet (plan phase 2b stage 3) |
| Connections | the leads of a receptacle on the bottom view that is not a photo eye: To the receptacle's tag with its pin ("FIRE REL 1"), From the terminal ("TB1 14", GND, blank when not used), Color, Notes what it carries. Drawn on the 9000 Connector Details sheet | `connectors.py` |
| Layout | the layout plan: backplane, ducts, rows of parts, terminal columns, door and inside parts; areas cut from the backplane (AREA, with an Area column on the other rows) and parts bolted to it (MOUNT, packed with their library clearance or placed at x, y); format in `generator/layout_plan.py` | the agent, by `standards/layout.md` INNER rows are a surface behind or on the door and its devices (LAY-042) |
| BOM | items; a Rule column calculates quantities from the I/O (DI, DO, AI, AO, IO_MODULES, DIST, RACK), the layout (LAYOUT) or the circuits (CIRCUITS) | request.py, bom_from_package, hand |
| Derived | wire list | the build (do not edit) |

## Commands

```
python generator/new_project.py "<workbook>.xlsx" PANEL [PANEL ...]     # start a workbook, or add panels
python generator/request.py "<workbook>.xlsx" PANEL [--apply]           # stage 1: check the request, write rack, spares, BOM
python generator/import_io_list.py "<I/O list>.xlsx" "<workbook>.xlsx"  # stage 2: tags onto channels
python generator/circuits.py "<workbook>.xlsx" PANEL [--apply]          # what each Circuits row comes to and why; --apply adds its BOM lines
python generator/start_layout.py "<workbook>.xlsx" PANEL --from "<source>.xlsx" SRC  # copy a built panel's plan to start from (standards/starting-layouts.md)
python generator/layout.py "<workbook>.xlsx" PANEL [--sizes]            # measure the layout plan, size the backplane
python generator/layout.py "<workbook>.xlsx" PANEL --bom                # add a BOM line for every part the plan places that the BOM lacks
python generator/bom_order.py "<workbook>.xlsx" PANEL                      # the BOM in TAS's group order, renumbered (DRW-034)
python generator/bom_export.py "<workbook>.xlsx" PANEL                     # "<PANEL> BOM.xlsx" beside the workbook (every build writes it too): Item, Qty, Description, Part Number, Price blank; ship-loose under a SHIP LOOSE heading
python generator/build.py "<workbook>.xlsx" [PANEL ...] [--quote]       # draw the package, then the ERC
python generator/accept.py "<package>.pdf" [--check]                     # record a package the user has seen; after a change, which sheets differ
python generator/page.py "<package>.pdf" "<notes>.json" "<out>.html" ["<PANEL> BOM.xlsx"]       # the review page: every sheet in the package's order, notes from the JSON beside the workbook
python generator/erc.py "<workbook>.xlsx" [PANEL ...]                   # check a package on its own
python generator/qc.py "<package>.pdf" [--json]                          # QC any package against the standards
python generator/panels.py [--type RIO] [--di N --do N --ai N --ao N] [--customer X]   # panels built like this one
python generator/bom_from_package.py "<package>.pdf" "<workbook>.xlsx" PANEL   # seed a BOM from a TAS package
python generator/jobs.py "<folder of TAS packages>"        # every package's BOMs into Library/Jobs.xlsx
python generator/jobs.py --show <words of a job's name>    # that job's BOM, the lines the library lacks marked
python generator/jobs.py --missing 40                      # parts the library lacks, the most used first
python generator/compare.py "<generated>.pdf" "<TAS package>.pdf"       # ink overlap, sheet by sheet
python generator/sample_pass.py "Samples/<package>.pdf" <pt per inch>   # measure a sample subpanel
python generator/lib_convert.py                                         # convert new footprint DWGs
python generator/bom_from_eplan.py <schematic.pdf> [out.xlsx]              # a customer's EPLAN parts list, as drawn (CNV-001)
```

## What the build draws, and what the ERC does not see

The build draws, in order: cover, TOC, SYM and TAS (fixed sheets from `generator/assets/sheets/`),
BOM, ENC (when the enclosure has footprints), SUB (from the Layout plan), RACK, TSDC, 1000 and 2000
power (one fused 24V circuit per card and per part whose Power is 24V FUSED, DRW-009), then the I/O sheets, then
8000 up, the RS-485 wiring of the Modbus devices (the gateway's pair to the hub, the hub's ports to each device's A and B, and each device's fused power from the DIST strip; four devices to a sheet, DRW-028) when the plan has a MODBUS PWR strip. A sheet it
cannot draw comes from the Carry From package. Parts without a footprint draw as a box of their
library size; balloons are BOM item numbers.

The ERC reads the PDF: references both ways, wire numbers against sheet and line, fuse tags unique
and matching the TSDC with the same rating, relay tags, one 24V circuit per card; and the workbook: every BOM part is in
the library and placed by the layout plan, every placed part is on the BOM. It does **not** check what the layout
sheets say (labels, scale), fuse or breaker sizing, or whether a part fits its space:
look at those sheets. (The supply's output wires on sheet 1000 are numbered 100012 and 100012A, on their own
line; the TAS sheet numbers them 100010 and 100010A on line 12, which QC reports as a warning on the TAS packages.)

QC (`qc.py`) needs only the PDF, so it checks the CAD department's packages as well as ours. Each
check enforces one standards entry and reports under its ID; a broken Rule is an error, a
departure from a Guideline a warning, read from the entry itself. It checks: the title block on
every sheet (DRW-015: prefix, sheet n of N, job number, customer lines, revisions, status), the
TOC against the sheets (DRW-018), balloons and card quantities against the BOM (DRW-019), balloons clear of
ducts, parts and the backplane edge and level with their own part (DRW-022; the generator embeds a balloon map in
the package, `balloon-map.json`, for that check), tags spelled alike on every sheet and one per strip (DRW-023),
no text overprinted on a wiring sheet and no line through a word on the I/O sheets, strip details and the SUB sheet's duct names and rail lengths (DRW-024), leaders of balloons and of the OF4/ECR labels ending on their part's ink and a leader balloon level with no other item's part where a clear level place was free (DRW-022), something under FOR: on the cover (DRW-026), no part overlapping another
on the subpanel (LAY-022), an RS485 sheet for a panel with Modbus devices (DRW-028), marker names that fit their carriers (LAY-004), strip details that draw the SUB sheet's blocks, every part ballooned (DRW-025),
the title block's sheet number, OF and total apart (DRW-015), point
text (DRW-003), a device on every used point and none on a spare (DRW-012), rack labels on RACK
and SUB and slot labels on each I/O sheet (DRW-005), strip names (LAY-015), and the ERC's wiring
checks (DRW-008 to DRW-010, plus one wire one gauge and no floating bus, DRW-008 and DRW-027). The build runs it after the ERC. On the Rev C TAS packages it finds
the slips the review found by hand (stale TOC rows, a balloon 8 with no BOM item, balloons 40 and 41 with no item,
a stray slot label, fuses listed but not drawn); every generated package passes.

## Footprints

`Library\<MAKER>\<part>_<view>.dwg` (FNT front, TOP, RTSD right side) with the converted `.dxf`
beside it, copied from the CAD department's ACADE library on the TAS Engineering SharePoint
(`ACADE SUPPORT FILES\Libs\TAS_Panel`, same file names), else the maker's site; then a Parts row
with Footprint, size and Pitch. Not in the library yet: 5069 RTB kits (drawn on the module), the
US-EMP 44X7 nameplate, the Signal Guys PTE-AF stack light, and the Picks marked "not in the
library yet". ACADE drawings carry tick lines and attribute definitions to filter out.
A drive (and any part whose maker publishes a mounting clearance) also gets its Clearance (in) from the maker's
installation manual, the manual and page in Notes, before it is laid out: the layout refuses a drive without one
(LAY-037; the `maker-spec` skill is how it is looked up). The SharePoint connector lists these drawings but cannot read a DWG: each is downloaded through Chrome
(`<file url>?download=1`) and copied in. The connector's content search does not find a DWG; its folder search by
part number does (`sharepoint_folder_search` name `1734-AENTR` returns `1734-AENTR.dwg`).
TAS's ACADE catalog is beside the drawings, in `ACADE SUPPORT FILES\Catalogs`: `default_cat.mdb` (the part catalog,
25,871 rows; it has 346 of the 523 catalog numbers on the sample BOMs) and `footprint_lookup.mdb` (catalog number to
drawing, 3,366 rows, 161 with wildcards). Read 2026-11-13 with the 64-bit Access ODBC driver from PowerShell
(`System.Data.Odbc`). The lookup is copied to `Library/ACADE footprint lookup.csv`: look a part up there for the
path of its TAS drawing before going to a maker. The catalog's assembly lists are hardly used (81 rows, the vendor's
own), so what goes with what is not in it: `standards/assemblies.md` stays the source.
A drawing's origin is wherever the CAD team put it (a left edge, the centre, a right edge, a mounting slot, outside the
outline), so `footprints.py` places every part by its outline: a rail part by its start edge along the rail with its
origin on the rail, a terminal hanging from its top (but a terminal stood on edge on a row takes its drawing's x = 0 as the rail's centre line: a view cut from a maker's sheet is moved so its rail is at x = 0, Phoenix PT and D-ST terminals being symmetric about it; Matt 2026-11-17, AESI), a door part by its centre, the backplane centred on its size, an
enclosure by its body (the views add lifting eyes, stands and feet). SharePoint's folder names differ from `Library/`'s
(REDLION, AB, PHOENIX_CONTACT, CISCO SYSTEMS) and parts sit in subfolders: the skill's "Part drawings" says where to look.

## Repo

This copy is a snapshot of TAS's development repo, without its history. Sample packages stay out (`Samples/` is ignored except the notes); the worked
examples are in, with their TAS packages; generated GEN packages are not (they rebuild in
seconds).

## Proof

JED Pond RIO's eight I/O sheets rebuilt from the workbook land 96-99% of the TAS sheet's ink. All
five Waste Connections panels were generated from Luke's lists and compared with Jose's Rev C
packages: cards and enclosures match except where the list changed after the TAS drawing.

## Gotchas

- PyMuPDF 1.27.2 writes `lineJoin` unformatted into the content stream: never pass it.
- PyMuPDF `Shape.finish` closes paths by default: pass `closePath=False` for wires.
- Text drawn before a part's white wipe is flushed is hidden under it: draw labels after
  `sh.flush()` (the SUB sheet collects them for that reason).
- Insert the sheet fonts before stamping the frame, or "tah" resolves to the frame's copy.
- Hyphens in inserted text extract as U+2010 / U+00AD; normalise before searching text.
