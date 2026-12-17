---
name: panel-drawings
description: Design TAS control panels and draw their packages with the Drawing Generator - from a short panel request at quote time (point counts, comms, power, HMI) to a BOM, layout and enclosure size; from an I/O list to the full drawing package (power, terminal strips, I/O wiring); and through a CAD department review of the drawings. Use when asked to quote or size a panel, lay one out, start a panel drawing, import an I/O list, generate or revise drawings, or apply redlines or review comments to them.
---

# Panel drawings

Read `AGENTS.md` and `GROUNDING.md` first, and `REFERENCE.md` for setup, the workbook and the commands. This file is
the workflow. Paths are relative to the Drawing Generator folder; `<wb>` is the project workbook.

A project moves through four stages and can start at any of them. Find where it is before doing
anything: does the workbook exist, does the panel have Request rows, Rack and Points, tags on the
points, a Layout plan, a GEN package? Then pick up at the first stage not done.

These stages are how the commands run today. What the tool is for, and the loop it is growing into (specify,
style, complete and fit, approve, draw), is GROUNDING's; where a stage here falls short of it, say so.

## Before the stages: what the user already knows

A new panel starts with the `panel-interview` skill: it finds the example or past job the user names, shows it,
and asks what changes, one question at a time, until the Request can be filled. The rest of this section is what
it draws on.

A panel is usually specified by what TAS has built before and by a few decisions, not by a form.

- **A job named or a BOM pasted.** `python generator/jobs.py --show <words of the job's name>` prints that job's
  BOM as TAS drew it (`Library/Jobs.xlsx`: every sample package, with customer and panel type) and marks the
  lines the library has no row for. Start from its lines; add and take away for this panel, and say which.
  `--missing` lists the parts no job can be laid out with yet.
- **The decisions.** `standards/archetypes.md`, "What is settled before the BOM", lists for a panel type what
  the salesman and the designer settle in conversation (for a drive panel: one panel or two, outdoors, cooling,
  main protection, surge, branch protection, control power, how the controller talks to the drives, safety,
  the door, where the motor leads land). Ask only those the request, the BOM or the similar job leaves open.
- **Where the layout starts.** `standards/starting-layouts.md`: copy the plan of a built panel of the same type
  (`generator/start_layout.py`), change the parts, measure, adjust, then have it reviewed.
- **What the major parts bring.** `standards/assemblies.md` (ASM-001 on): the handle and lugs of a main device,
  branch protection, distribution blocks, motor terminals, control power, grounding, labels. Add what applies and
  name the entry on each line you add.
- A panel of motors and drives with no rack is laid out from the Circuits tab and a Layout plan of areas and
  bolted parts (LAY-023 to LAY-037); `examples/Dorfer/Rainmaker Drive Panel` is the worked trial.

## Stage 0: the workbook

`python generator/new_project.py "<project>\Drawings\<Job> <Name>.xlsx" PANEL [PANEL ...]`
creates it (or adds panels). Panel ids are short and stable: MPP, TANK-RIO. Ask for the Project
fields (customer, facility, job number, logo file beside the workbook) and each panel's Drawing
Prefix (`TAS-<job>-<code>`). If the CAD department has drawn a package for the panel, put it in
`Drawings\TAS Reference\` and name it in Carry From.

## Stage 1: the request, the layout, the quote

The user describes the panel in a few lines. A typical request:

> 16/32/16/8 DI/DO/AI/AO, 8 Modbus devices on Comfront isolators, a DA30, an 8-port switch,
> 120V in, a small UPS with the 24V supply, Rockwell 5069 with a basic processor, Red Lion
> Graphite 7in with sun shade, start button and E-stop on the door.

1. **Fill the Request tab** from it (the Example column shows each field). Point counts already
   include growth: never add spare to them. Map each part the user names to a Pick (`Library/
   Parts.xlsx`, Picks tab) or a catalog number they give you. Ask, in one short message, for every
   required field that is missing and every part with no pick ("Graphite 7in: which catalog?").
   Do not guess catalogs.
2. **Check and apply**: `python generator/request.py "<wb>" PANEL` until it reports nothing
   missing, then `--apply`. It writes the rack (cards in slot order DI, DO, AI, AO; on Micro800 the
   controller's on-board I/O first, then plug-ins in slots 1-5, then 2085 expansion and the end
   cap; for a make the script builds no rack for, or a panel with two controllers, you choose each rack's
   parts and write them in the Request's Racks field, "XBS 251, XAM 912, FPM 611 x3; XBS 251, XAM 912,
   XDC 411": the script writes them as given once they hold the points asked for; a second rack is RACK 1
   on the Layout tab), a SPARE row per channel, and a first BOM: the standard lines, the rack, the picked parts. Terminal blocks
   and relays are Rules from the I/O and the Modbus device count (DRW-020): ask for that count. It refuses a
   panel that already has those rows.
3. **Parts**: every part it lists as not in the library needs a Parts row (Catalog, Mfg,
   Description, Kind, Mounting, and Placement; Power and Requires when they apply, REFERENCE says what
   each holds) with its Width and Height from the datasheet, and a footprint
   when one can be found (see Part drawings below). Look in Parts before asking: Placement and
   Requires already record where a part goes and what comes with it. With a size and no drawing it lays out as a
   box; with neither, `layout.py` stops and names it. A pick with a note it cannot carry
   ("pushbutton (START, green)") is reported: ask for the catalog number.
4. **Layout**, before any wiring. Two things come before a row is written or a sheet drawn:
   - **Name the starting layout, or say there is none.** `standards/starting-layouts.md` (SL-001 on). If one
     matches the panel type, start from it and say which. If none does, tell the user that first: do not invent
     an arrangement and present it as the layout.
   - **Say the layout in words and get a yes.** Two or three sentences the user can picture: what is on each
     row, how many terminal columns and whose terminals are in each, where power and network sit, the duct
     sizes. For example: "Power left and network right on the top row, a row for each pair of controllers, two
     DIN columns with a controller's terminals in each quadrant, 3X4 duct throughout." Draw only after the yes.
     The reasons are the wiring and how the panel is built and serviced; "it fits" is never a reason
     (`layout.py` saying "fits" means only that nothing overlaps). Size the side ducts from the field wire
     (LAY-044: `layout.py` prints it).

   Is this a board TAS has built before? `python generator/panels.py
   --type PLC --di 16 --do 32 --ai 16 --ao 8 [--customer NAME]` lists the record of built panels,
   most similar first, with their enclosures and workbooks. A repeat keeps that board's layout and
   enclosure (LAY-009 before LAY-001): copy its Layout rows. Otherwise find the archetype
   (`standards/archetypes.md`) and the closest panel (`examples/`, `standards/samples.md`) and start
   from its arrangement. Write the plan on the Layout tab
   (format in `generator/layout_plan.py`) by `standards/layout.md`, then measure it:
   `python generator/layout.py "<wb>" PANEL --sizes`. For a new board, take the smallest stock
   enclosure it names with about 20% spare (LAY-001: the Hoffman and Saginaw pairs TAS buys, in
   `Library/Parts.xlsx` Stock); note why in the plan's Notes. Every part the panel buys must be
   placed: on a row, in a column, on the DOOR, INSIDE or on TOP of the enclosure; then add the
   enclosure, backplane and duct lines to the BOM (ducts and DIN rail with Rule LAYOUT: the build
   counts one stick per run, LAY-019). Descriptions left blank come from the library.
   `python generator/layout.py "<wb>" PANEL --bom` adds a line for every part the plan places that the
   BOM lacks. A junction box has no rack and no request: its Layout tab is the whole design and its BOM
   comes this way (`examples/Junction Box Demo/`).
   Then put the BOM in TAS's order and renumber it: `python generator/bom_order.py "<wb>" PANEL` (DRW-034; what
   ships loose goes last). Run it again every time a line is added or removed, before the build: new lines go at the
   end, and the balloons take their numbers from Item (Matt 2026-12-03, Payzone data box).
5. **Quote package**: `python generator/build.py "<wb>" PANEL --quote` writes
   `GEN-<...> QUOTE.pdf` (cover, TOC, BOM, enclosure, subpanel, rack) and says READY only when
   the plan and the BOM agree both ways (a part bought but not placed is neither drawn nor
   powered). Then the layout review (step 6) before the user sees it.
6. **Layout review**: hand the package to a reviewer that did not build it (`layout-qc` agent in
   Claude Code; any agent with `standards/review-layout.md`). It counts every BOM line on the
   drawing, looks for parts drawn as plain boxes, and checks placement and overlaps. Fix every
   finding, rebuild, review again until it finds nothing.
7. **Show the user: a review page, published as an artifact. This is how a panel is shown; a list of file paths
   is not.** Beside the workbook keep `<PANEL> page notes.json` (format in `generator/page.py`: heading, job line,
   revision, what is the user's call, what changed). Then:
   the BOM sheet `<PANEL> BOM.xlsx` (Item, Qty, Description, Part Number, Price left blank: for the CAD department and
   inside sales, Matt 2026-12-03) is written by every build beside the workbook; `bom_export.py "<wb>" PANEL` writes it alone.
   `python generator/page.py "<package>.pdf" "<notes>.json" "<scratchpad>/<name>.html" "<PANEL> BOM.xlsx"`,
   and publish the HTML with the Artifact tool (the same file path every time, so the link stays the same).
   Record what the user has now seen: `python generator/accept.py "<package>.pdf"`. After every later change:
   rebuild, `accept.py --check`, look at each sheet it names, update the notes' revision and "changed", rebuild
   the page, republish, record. Tell the user each sheet that changed. They adjust, you re-plan.

## Stage 2: the I/O list

The controls engineers fill `templates/IO List.xlsx` (a row per point: panel, type, tag, label,
description; slot and channel only when a point must sit on one), or deliver the full list format
of the examples. The panel's own devices go in the list too, with a Device: the E-stop is Tag PB1, Device
E-STOP, on DI channel 0 (DRW-004). Import it: `python generator/import_io_list.py "<I/O list>.xlsx" "<wb>"`.
Each point (tag and label together: one device can have several) takes the next spare channel of
its type and keeps it on every later import; a point that leaves the list goes back to SPARE. If a panel needs more channels than its cards have, nothing is
written for it: add the card (a Rack row, its SPARE Points rows, its strip in the Layout plan),
re-run `layout.py`, then import again. Read every change it prints.

## Stage 3: the package

`python generator/build.py "<wb>" [PANEL ...]` draws the package, refreshes the Derived wire list
and the calculated BOM quantities, runs the ERC (wiring, and the plan against the BOM) and QC
(the package against the standards, `generator/qc.py`). Done means:

- the ERC says READY (two WIRE warnings on sheet 1000 are expected),
- QC says PASS (errors are broken Rules; read every warning, each names the Guideline it
  departs from, and either fix it or say why the panel departs), and
- you have rendered and looked at every sheet the change touched: QC reads labels, point text,
  devices, balloons and the TOC, but not spacing, overlaps or ratings. Render a sheet with
  PyMuPDF (`page.get_pixmap(dpi=...)`, clip to the area) and look, and
- the layout review (`standards/review-layout.md`, the `layout-qc` agent) finds nothing.

When data changes (a card, a point, a part), trace it through every sheet it touches: power (each
card and each gateway has its own fused 24V circuit), terminal strip details, layout, BOM. Never
carry a sheet the change makes wrong; never leave a known error as "TBD".

A variant to compare (a draft with more cards, say) is a new panel id with the same Carry From and
a name that adds a word ("MAIN PUMP PANEL DRAFT"); its package gets that word too. Never edit the
panel it is compared with.

## Stage 4: the human check

Every package is checked by a person in the CAD department for now, either by redlining the GEN
package (PDF markup, or comments in chat) or by drawing the panel themselves and comparing
(`python generator/compare.py "<GEN>.pdf" "<TAS package>.pdf"`, then sheet by sheet by eye).
QC any package first, generated or drawn by hand: `python generator/qc.py "<package>.pdf"`
(`--json` for a program). It needs only the PDF.

For each correction:

1. Log it in `feedback/log.md`: date, package, source, what was wrong, what changed.
2. Decide what it is. A data error (a wrong tag, card, part) is a workbook fix for that project.
   A convention (how TAS labels, places, numbers, wires) is a standard: find the entry it
   belongs to in `standards/`, or add one in the entry format (`standards/README.md`). A
   convention for a part applies to every sheet that shows that part: widen the entry, not just
   the sheet that was marked. Check the TAS packages before writing it: the examples' `TAS
   Reference` folders and `standards/samples.md` in the repo (the sample PDFs themselves are on
   Matt's machine, `Samples/`, not in git).
3. Fix it in the shared code, not as a one-off.
4. Rebuild every package the change can touch, the examples included; ERC READY, QC PASS;
   look at the sheets. If the correction can be checked from the drawing, add the check to
   `generator/qc.py` under the entry's ID, so the next package is checked for it.
5. Name the entry in the log line. Commit and push.

When the human-drawn package and the GEN package differ, neither is right by default: the I/O
list is canon for content, the TAS package for conventions. Report differences to the user in a
few lines, and the errors QC finds in the TAS package too.

## Running backwards

- A BOM from an existing package: `python generator/bom_from_package.py "<package>.pdf" "<wb>" PANEL`.
- An I/O list from an existing drawing is not built yet: read the I/O sheets' point text into
  `templates/IO List.xlsx` by hand or script, and say so.

## Part drawings

Look before settling for a box: the CAD department's ACADE library on the TAS Engineering
SharePoint (`ACADE SUPPORT FILES/Libs/TAS_Panel`), vendor folders and past projects, then the
manufacturer's support site (search maker + product family + "dxf" or "drawings"; one drawing
often covers many part numbers). Binaries come down through a browser, not a mail or files
connector. Save under `Library/<MAKER>/`, run `python generator/lib_convert.py`, add the Parts
row (Footprint, Width, Height, Pitch). A background agent can fetch drawings while you work.

**Search the folder names SharePoint uses, not ours.** Searches that used our names (RED LION,
ALLEN BRADLEY, PHOENIX CONTACT, CISCO) missed drawings TAS already had (the Well Panel's SL-8ES-1 and
G07C0000 were drawn as plain boxes for that reason):

| Our `Library/` folder | `TAS_Panel/` folder |
|---|---|
| RED LION | REDLION |
| ALLEN BRADLEY | AB |
| PHOENIX CONTACT | PHOENIX_CONTACT |
| CISCO | CISCO SYSTEMS |
| HOFFMAN, SAGINAW, MOXA, EATON, BUSSMANN, CITEL, NEMATRON, WEIDMULLER, AMERICAN PRODUCTS, SIGNAL GUYS, TAS | the same name (the drawings fetched so far) |

**Parts sit in subfolders**, so open the maker's folder and look inside each one rather than
searching it flat: `AB/PLC/1756`, `AB/30mm Pushbuttons`, `REDLION/OIT`, `REDLION/ETHERNET`,
`REDLION/CONVERTER`, `HOFFMAN/Industrial Enclosures/...` (an enclosure is several folders deep, for
example `Freestanding Ind Encl/Mild Steel Freestanding Ind Encl/Two-Door w Floor Stands Type 12`). File names are the
catalog number or the family (`1756-MODULE`, `800_SS`, `G07 SERIES_FNT`, `SL-8ES-1_FNT`,
`CP3630_FNT`): try the family if the number is not there, and keep the views (`_FNT` front, `_TOP`,
`_RTSD` or `_SD` side). A family drawing is fine for the family's other parts: say so in the
Parts row's Notes. When nothing is found, write in the row's Notes which folders were searched,
so the next search does not repeat them.

**A drawing's origin is wherever the CAD team put it** (a left edge, the centre, a right edge, a
mounting slot, a point outside the outline), so measure it and never assume. `footprints.py` places
a part by its outline: the layout code, not the drawing, decides where it goes. Check a new
drawing's size (ezdxf bounds) against the row's Width and Height and the maker's dimension; a latch,
tab or flange explains a small difference, anything else is a question for the owner. An enclosure's
drawing includes lifting eyes, stands and feet: its Width and Height are the body.

## Talking to people

Engineers and drafters read your output. Say what changes, on which panel, with part numbers and
where it is wired. A decision for the user is one line and a question. No hedges, no lists of
what you checked.
