# TAS Drawing Generator

A Texas Automation Systems tool, worked through Claude Code, that takes a control panel from a few lines of
"what we know" to a quote BOM with a layout that fits, and later to a full drawing package in the TAS format.
No AutoCAD: the output is PDF packages and Excel BOMs.

**A prototype.** It does BOMs and layouts well enough to quote from, and some drawing work in one command; it is
not production software. The agent working with it is expected to adapt it and make it better (`AGENTS.md`).

**Asking for a panel:** name the kind of panel or an example to start from, in your own words ("another RIO
panel on 5069 I/O with a DA30 like we used for JH"). The agent finds the example, shows you what it is starting
from, and interviews you one question at a time about what changes before it builds the BOM and layout.

**First time:** open Claude Code in this folder and say *"set this up on my laptop"*. The agent follows
`SETUP.md` (about 5 minutes) and builds the demo panel to prove it works.

## What it does

| Stage | You give it | You get |
|---|---|---|
| 1. Quote | The panel in plain words or a pasted BOM: point counts, controller, comms, power, HMI, door devices, the decisions you already made | A completed BOM (the lines a TAS designer would add round the major parts), every part laid out on a backplane, the smallest stock enclosure it fits with spare, and a quote package PDF: cover, contents, BOM, enclosure (with holes and hubs), subpanel layout, rack. A `BOM.xlsx` for inside sales to price. |
| 2. I/O list | The controls engineers' I/O list (`templates\IO List.xlsx`) | Every point on a card and channel, kept stable across re-imports |
| 3. Package | The approved layout plus the I/O | The full drawing package: power distribution, terminal strips, I/O wiring, RS-485, BOM, with an electrical rule check (ERC) and a QC pass against TAS's standards |
| 4. Review | Any package PDF, generated or drawn by hand | A QC report; a comparison against a human-drawn package; a BOM read back out of a PDF |

What it knows:
- **Standards** (`standards\`): how TAS lays out and draws, as numbered rules (LAY-, DRW-) learned from TAS's own
  packages, with the source of each, plus hazardous-area (C1D2) rules, panel archetypes and typical circuits.
- **Part library** (`Library\`): a few hundred parts with their real footprints from maker and TAS CAD drawings
  (Rockwell, Siemens, Phoenix Contact, Hoffman, Saginaw, Red Lion, Moxa, PULS and more), stock enclosure and
  backplane pairs, terminal pinouts, and the BOM of every sample job.
- **Corrections** (`feedback\log.md`): every reviewer correction and the standard it changed.

Panels it has done: Rockwell 5069 CompactLogix and Micro800 PLC panels, remote I/O panels (including Moxa ioLogik
data boxes), drive panels, starters, junction boxes, Siemens and other makes from a customer's design. Worked
examples are in `examples\`.

## What it needs from you

- Decisions, not guesses: a part that is not in the library is a question for you, and the agent will ask.
- Review: every layout is checked by a second agent (`layout-qc`) and then by you or the CAD department.
- Excel closed on a workbook while a command writes it.

## Limits today

- Windows only. Packages are PDF, not editable CAD.
- The web app in `server\` is parked; the tool runs in Claude Code.
- Finding a part's CAD drawing automatically needs the Claude in Chrome extension, and for TAS's CAD library the
  Microsoft 365 connector. Without them, download the drawing and the agent adds it.
- The sample PDF packages the standards were measured from are not included; their notes are (`Samples\notes\`).

## Where to read more

`AGENTS.md` how an agent works here · `GROUNDING.md` purpose and principles · `PROGRESS.md` what works and what
is open · `REFERENCE.md` the code, library and workbook format · `.claude\skills\panel-drawings\SKILL.md` the
workflow.
