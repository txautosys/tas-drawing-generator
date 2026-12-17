# PROGRESS — Drawing Generator

Where the tool stands. Read `## Now` at the start of a session; rewrite it and add a dated entry at the end (a few
lines: what moved, what is open). This copy is a snapshot of TAS's development repo taken 2026-12-04 (from commit
8949732 of 2026-12-03), without its history; the entries below start there.

## Now

**What runs.** All four stages run end to end on Windows: request to quote (`request.py`, `layout.py`,
`build.py --quote`), I/O list import (`import_io_list.py`), the full package with ERC and QC (`build.py`), and QC of
any package (`qc.py`), with `compare.py` against a hand-drawn package and `bom_from_package.py` /
`bom_from_eplan.py` for BOMs from existing drawings. Every example builds and passes the golden tests. Platforms:
Rockwell 5069 CompactLogix and Micro800; other makes (Siemens, Elmo, Moxa ioLogik, Fuji drives) as a Layout plan of
bolted parts. Review page: `page.py` with `accept.py` to record what the user has seen and `--check` after a change.

**How a real panel goes today.** The `panel-drawings` skill: name the starting layout
(`standards/starting-layouts.md`) or say there is none, say the layout in words and get the user's yes, write the
Layout tab, measure, `bom_order.py`, quote build, `layout-qc` review, review page. The workbook is the job's record:
change its cells, never regenerate it.

**Open.**
- QC layer 2: check the package against its inputs (every I/O point on its sheet and channel, the BOM sheet against
  the workbook, drawn counts against quantities).
- Read PDF redlines (Bluebeam/Acrobat markups) into proposed workbook or standards changes.
- An I/O list from an existing drawing (the reverse of stage 2).
- Motor wiring sheets for drive panels; typicals beyond the four in `standards/typicals.md`; 1769 and other platforms.
  RS-485 devices are drawn for a gateway and hub whose terminals `Library/Terminals.xlsx` names; DA30 and DA50 need
  their terminal rows first.
- Parts that still lay out as boxes: see `python generator/jobs.py --missing` and the Picks marked "not in the
  library yet".
- The web app (`server/`, `artifacts/plans/server-app.md`) is parked.

**Known gaps** (found 2026-12-04 by fresh agents working only from this copy; fix them as your work needs):
- **`generator/jobs.py "<folder>"` replaces `Library/Jobs.xlsx`'s Jobs and Lines tabs with that one folder's jobs.**
  The packages the other jobs came from are not in this copy, so loading a new folder as documented erases them.
  Until it merges, copy `Jobs.xlsx` first, or change `write()` to keep the jobs it was not given.
- **No procedure for teaching the tool a new panel type.** The pieces exist (`standards/archetypes.md`,
  `assemblies.md`, `starting-layouts.md` "No source yet", the entry format in `standards/README.md`, the library,
  an example workbook, goldens) but nothing says the order. Write it down the first time you do it.
- **The power sheet is 120 VAC only.** `build.py` draws "120VAC - POWER DISTRIBUTION" for any panel with a rack;
  a DC or solar panel needs a new sheet in code. `standards/archetypes.md` calls solar a type and
  `standards/README.md` calls solar/DC a profile; nothing in the code switches a profile on.
- **The quote and request goldens are listed by job number** in `tests/conftest.py` (`jobs()`): add a new example
  there to have it tested.
- **`Library/Panels.xlsx` is the record of built panels; every build writes its panel there**, including test jobs.
  Its Workbook column names files on the author's machine; `panels.py` knows PLC and RIO types only. Copy a Layout
  plan from an example's workbook instead.
- **The enclosure `layout.py` recommends ignores the Request's material** (it offered stainless for a steel request)
  and its "% spare" is DIN rail overall: a backplane can show 26% and have room for no more strips. Choose the
  enclosure yourself from the measured rows and LAY-001's "a card or two".
- **The SL-001 source panels (HOFL RIOs) have no ground bars**, so a copied plan breaks LAY-046 until GBK10s are added.
- **Counts the Request does not explain:** terminal blocks and relays follow the card's channels, not the points
  asked for (DRW-020: 8 DO on a 16-channel card gets 16); a copied plan's 24 V distribution count comes from its
  source panel and must be recounted.
- **No Pick yet for a small (5-port) switch; `request.py` accepts a raw catalog number without checking it.**
- **The Drawing Prefix code** (`TAS-<job>-<code>`: PLCPNL, PONDRIO, WELLRIO in the examples) has no written rule.
- Things referred to that are not in this copy: the sample PDF packages (`Samples/` keeps their notes) and TAS's
  CAD library on the Engineering SharePoint (reached through the Microsoft 365 connector). References to TAS's quote
  process (`Library/Estimating/`, the scrub brief, worksheets, proposals) are out of scope here: skip them.

**Waiting on TAS people.** A TAS engineer to check the sizing tables; Jose's review of the proposed guidelines
(LAY-023 to LAY-036, DRW-029 to DRW-032) and his choice of 480 V wire label form (DRW-030); approval of the Picks
(the "basic processor", an unmanaged 8-port switch, the Graphite 7 in HMI catalog) and the C1D2 profile proposals.
