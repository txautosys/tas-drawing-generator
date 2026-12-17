# GROUNDING — Drawing Generator

This page is where the project is going and why. It is not a list of what works today: `PROGRESS.md` is.
It outranks every plan. `artifacts/plans/current.md` serves this page; a plan step that works against the
purpose or the principles here is not built, and the agent who sees it stops and tells Matt.
How an agent works from this page is in `AGENTS.md`. How the code and the library are laid out is in
`REFERENCE.md`.

## Purpose

TAS (Texas Automation Systems) designs and builds control panels. It wins panel work when it can quote
fast and build fast, and today both wait on a designer: after a plant walk-down the salesman knows the
major parts, but a complete BOM and a panel that is known to fit take days of someone's experience.

This tool is to capture that experience so it is not re-spent on every job. The user says what they
already know, in plain words or with a pasted BOM: the drives, the PLC, the I/O count, the key decisions.
An agent completes the BOM as TAS's designers would and lays every part out on a backplane, from a
knowledge base built out of TAS's own jobs and drawings, with its reason for each choice. The layout is
what sets the enclosure size, so the quote is a complete BOM and a backplane layout that shows it fits.
After the job is won the approved layout becomes the drawing package in the TAS format, and the
as-builts when the I/O list arrives.

It is a tool for TAS's people, not a replacement for them: every panel is reviewed, and a designer
checks a finished draft in minutes where they built it in hours. No AutoCAD in the loop: the output is
a PDF package in the TAS format.

## Scope

Matt 2026-12-04: "I am trying to get to a point where someone can input the type of drawing they want or name an
example panel and have this tool build the BOM and layout based on their input. I am trusting they can provide the
input correctly."

- **In:** the BOM and the layout, and the drawings that follow from them. The user names the kind of panel and its
  major parts, or names an example panel or past job to start from and says what changes; the tool completes the
  BOM, lays it out, sizes the enclosure and draws the package.
- **The user's input is trusted.** Take the parts, counts and decisions as given. Ask only for what the panel
  cannot be built without (a required field left blank, a part with no catalog number or no size), not to
  second-guess what was given.
- **Out:** reading bid documents and specs, scrubbing them for requirements, customer questions, pricing,
  worksheets and proposals. TAS quotes its own way, outside this tool; the BOM workbook each build writes is
  the hand-off to inside sales.
- It is a work in progress: the scope grows from real panels, one at a time.

## Principles

- **Judgment is the agent's; code checks and draws.** The agent fills the project workbook (parts,
  layout, reasons, questions); scripts measure, check and draw what it says. Layout, part choice,
  enclosure choice and reading redlines are never written into code. "The judgement is really the only
  thing that makes this work" (Matt 2026-11-12, after code that chose a layout by fixed rules was built
  and turned down).
- **The knowledge is TAS's and is written down** in this repo: parts, what goes with what, rules and
  guidelines, each with who said it and the job it came from.
- **It gets better by being used.** A gap or a correction on a real job goes back into the knowledge
  base, so the person specifying a panel needs to know less each time.

## The loop

What a panel goes through, as it is meant to work (Matt 2026-11-12). `PROGRESS.md` says which steps run today.

| Step | Who | What happens |
|---|---|---|
| 1 Specify | the user, in chat | Three ways in: an example panel or a past job named ("another panel like HOFL's Pond RIO, with 8 more AI"), or its BOM pasted, to add to and take from; a controls BOM and drive list the user has made, to build the rest of the panel around; or a plain description of the type of panel and its major parts. The user's input is taken as given (Scope); the agent asks only what it cannot build without |
| 2 Style | the agent proposes, the user picks | Enclosure type and panel style, from the styles in TAS's jobs, naming the closest one |
| 3 Complete and fit | the agent; code measures | The rest of the BOM (protection, distribution, terminals, wireway, grounding) with a reason per line, and every part on a backplane. A part with no library drawing is placed as a box of its datasheet size; a part with no size stops the layout and is asked for. The layout sets the enclosure |
| 4 Approve | the user | Changes in chat; an editor later. Steps 1 to 4 are the quote: the BOM for inside sales and the layout that shows it fits |
| 5 Draw | code | The drawing package from the approved layout; the as-builts once the controls engineers' I/O list is in |

A project lives in the user's own folders: `<Customer>\<Panel>\Drawings\<Job> <Name>.xlsx`, with what is
built beside it.

## How knowledge is recorded

So that a preference does not pass for a fact, and nothing shapes a panel unseen (Matt 2026-11-12):

- **One home, and it is a file a person can read**: `standards/` and `Library/`. Nothing that changes an
  output lives only in an agent's memory or as a number in code.
- **Two levels.** A **Rule** is physical or required (parts cannot overlap, a contactor carries its
  motor's current) and has its reason. A **Guideline** is the default the agent follows unless the job gives
  a reason, saying so when it departs. An opinion does not become a Rule by being repeated.
- **A correction is acted on at once.** The entry is added or changed and the panels are rebuilt. A wrong
  standard makes drawing mistakes, and those get corrected.
- **Every change is a line in `feedback/log.md`**: the date, the job, who said it, what changed, the entry.
  That log is the list of recent additions, for review.
- **An entry that keeps changing is flagged, not changed again.** Before changing an entry, read its lines
  in the log. One that is going back to something it said before, or between two or three options, is a
  judgment or a preference, not a mistake: it goes to Matt for review. It then says the options and when
  each applies, or it moves to a customer's profile (DIN rail isolators on the analog rails for one customer;
  another may not care).
- **Nothing applies silently.** Each line the tool adds to a BOM and each layout choice names the entry
  behind it; where there is none, it says the choice is the agent's own.
- **Departing is cheap and recorded**: one line with the reason.
- **Code checks Rules only.** A Guideline is text the agent reads, never an `if`.

The entry format is in `standards/README.md`.

## People and terms

- **Matt** (Matt Schedler): business development manager, owner of this framework and its
  standards. Decides anything a guideline leaves open.
- **Controls engineers** write the I/O list (Luke wrote the HOFL and JED lists in the examples).
- **CAD department** draws TAS packages by hand in AutoCAD Electrical and reviews generated ones
  (Jose, the design manager, issued the examples' TAS packages; the title blocks name BJ as
  engineer and JR as approver).
- **Package**: the PDF drawing set for one panel. **TAS package**: drawn by the CAD department.
  **GEN package**: generated here, named `GEN-` + the TAS package's file name so the two sort
  together.
- **Sheet codes**: CVR cover, TOC contents, SYM symbols, TAS guidelines, BOM, ENC enclosure
  layout, SUB subpanel (backplane) layout, RACK PLC rack, TSDC 24VDC terminal strip details,
  1000 120VAC power, 2000 24VDC power, 4000 DI, 5000 DO, 6000 AI, 7000 AO wiring, 8000 RS485 wiring (hub, devices and their power).
- **Drawing Prefix**: `TAS-<job number>-<panel code>` (TAS-W258138-PLCPNL); every sheet is
  `<prefix>-<sheet code>`.
- **PLC panel** holds the controller; **RIO** (remote I/O) panel holds an EtherNet/IP adapter
  (5069-AENTR) and cards. **Rack**: controller or adapter plus cards on a DIN rail.
- **Concept subpanel**: Hoffman's CP series backplanes (CP4836 = 48 x 36 in). **Enclosure**:
  Hoffman CSD series (CSD483612 = 48 x 36 x 12 in).
- **Typical**: one way of wiring one point (DI-DRY, DO-RELAY, AI-2W, AO-2W), `generator/typicals/`.
- **Pick**: TAS's usual part for a need ("DI card", "E-stop"), `Library/Parts.xlsx` Picks tab.
- **ERC**: electrical rules check, `generator/erc.py`, reads the finished PDF and the workbook.
- **QC**: `generator/qc.py`, checks any package against the standards from the PDF alone.
- **ACADE**: AutoCAD Electrical; the CAD department's footprint library is ACADE drawings.
- **Carry From**: a TAS package whose sheets the generator cannot draw yet are carried into the
  GEN package unchanged.

## Decisions

- Excel is the source of truth; only facts are typed. Wire numbers, fuse and terminal tags and
  cross-references are calculated (Matt 2026-11-08).
- The I/O list is canon for content; TAS packages are the lens for conventions, above all layout
  (2026-11-10).
- Layout comes before wiring: lay parts out, then size the backplane. Spare room is a card or two
  of growth, about 20% of DIN rail, shown to the user to adjust; the I/O counts already include
  growth, so no further spare is added (2026-11-10).
- One workbook per project, so panels can reference each other; a shared part library with open
  columns; standards with profiles (C1D2, UL 508A, customer) (2026-11-10).
- Staged inputs as worksheets the user or the agent fills (Request, I/O list) (2026-11-10).
- When a part's TAS CAD library drawing disagrees with a BOM description or a sample note, the
  drawing governs: read it before asking (Matt 2026-11-11, the AM-2X6-GB ground bar).
- TAS is a UL 508A shop. UL design goes into the tool as a profile for the panel families that have
  templates, after the flexible-engine phase; until then each power part's short-circuit rating is
  recorded in the library (Matt 2026-11-11).
- Sizing is code, from tables with their sources, shown in the build report and open to a person's
  override. Common parts come before exact fits: one size that meets every circuit's limits, not a
  different rating per circuit (Matt 2026-11-11).
- Pricing is not this tool's job: it hands a good BOM to inside sales. Pricing is its own later
  project (Matt 2026-11-11).
- A workflow that runs end to end comes before tuning any part of it. Chat, the user's folders and Excel are
  the interface until then; the web app is parked (Matt 2026-11-12).
