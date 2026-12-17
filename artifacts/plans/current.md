# Plan: from a walk-down to a quote, then to drawings

date=2026-11-12  status=direction set by Matt 2026-11-12 in chat; the order and gates below are proposed, not yet approved

GROUNDING says what the tool is for and the loop it runs, and outranks this plan; AGENTS.md says how to use
it. Each numbered step below is an outcome with its gate; the bullets under it are one way there. The work before this plan (the drawing engine, the layout and drawing
standards, the checks, areas and bolted parts, the Circuits tab and sizing tables) carries over. The web app
is parked (`server-app.md`).

## Where it stands against the loop

| Step | Runs today | Missing |
|---|---|---|
| 1 Specify | A plain description of a panel with a rack, through the Request tab | Starting from a named or pasted BOM; a controls BOM and drive list taken as given |
| 2 Style | Three panel types by example (RIO, PLC, Micro800 well panel) | The styles of the other sample jobs, written down with their reference job |
| 3 Complete and fit | Terminals, relays, clamps, rails and ducts counted from the I/O and the layout; rail parts laid out and measured; bolted parts and areas measured (new, thin) | What a designer adds round the major parts of a power panel: protection, disconnect, distribution blocks, grounding, wireway. Most sample parts are not in the library: 199 of the 525 catalog numbers on the 48 sample BOMs (`Library/Jobs.xlsx`) |
| 4 Approve | Changes in chat | An editor |
| 5 Draw | The full package for a PLC or RIO panel; as-builts from an I/O list | One-lines and motor wiring sheets (`2b-design.md`, Stage C) |

## The order

Each step ends at a gate. Real jobs are the test, Rainmaker first: Matt chose its drives and PLC, set the I/O
count and the key decisions (two panels to separate the 480V, Modbus from the controller to the drives, a
safety relay, a fused disconnect on the drive panel), and TAS's designers did the rest.

### 1. How knowledge is recorded, in practice
- A first review of `feedback/log.md` with Matt: 91 corrections so far, DRW-009 named in 10 of them, DRW-022 in
  8, DRW-005, 019, 020 and 024 in 6 each. Which of those are an entry being built up, and which are an entry
  going back and forth.
- The entry behind each BOM line and layout choice named in the output; a customer's profile as the home for
  what one customer wants.
- Guidelines that sit in code as numbers are found and moved to text, or shown to be Rules.
- The `server` branch's layout proposer is taken out; what has no judgment in it (running the commands in one
  go, the BOM export) is kept for chat if Matt wants it.
- **Gate:** Matt reads one job's BOM and can tell, for every line the tool added, which entry it came from.

### 2. The jobs TAS has built, by job
- First look for TAS's AutoCAD Electrical catalog database and footprint lookup beside the `TAS_Panel` library
  on the Engineering SharePoint: the designers' own parts list, with what comes with what and which drawing
  each part has. If it is there it is the source and the sample BOMs are the check.
- Every sample package's BOM stored by job (customer, panel, style, controller, every line and quantity), so a
  job can be named in chat and started from. Where this lives (a workbook per job, one jobs workbook) is the
  first design question, for Matt.
- Each line marked as what the salesman chose or what the designer added. The designer's half is the knowledge.
- Every part gets a library row with a size: its TAS drawing where there is one, datasheet width and height
  where there is not, and a mark for which it is.
- An hour's search for open-source work on panel part selection or layout worth borrowing.
- **Gate:** "another panel like <a sample job>" brings up that job's BOM, and every part on it has a size.

### 3. Complete the BOM and fit it on a backplane, in chat
- From the designers' half of the jobs: assemblies (what comes with a starter, a drive, a main disconnect, a
  24 V system) and the rules that count and size (terminals per point and per motor, taps on a distribution
  block, a disconnect for the total load), each with the jobs it was seen in. Sizing tables stay marked
  unchecked until a TAS engineer has been through them.
- The agent completes the BOM from the major parts and the key decisions, a reason on every added line, a short
  list of what it could not decide and of what similar jobs had that this one does not.
- The agent lays every part out; code measures, checks the rules and names the enclosure that fits. Layout
  for power panels (bolted parts, makers' clearances, 480V and control areas) is where this work goes first.
- Output in the user's project folder: the workbook, the BOM for inside sales, the layout sheets.
- **Gate:** Rainmaker's two panels from Matt's inputs alone. The completed BOM is compared with TAS's line by
  line and the layout with TAS's subpanel sheets; every difference is a gap in the knowledge base, a choice the
  agent can defend, or a slip in the TAS drawing. Then one job nobody has drawn yet, quoted with it.

### 4. Approve
- In chat until step 3 is trusted. Then the editor, designed from `server-app.md` (phase 5 and the teardown of
  other tools) with Matt and Jose.

### 5. Drawings for power panels
- One-lines and motor wiring sheets by panel family (`2b-design.md`, Stage C), from the approved layout.
- **Gate:** Rainmaker's package built, checked by the CAD department.

## Not in this plan
- Pricing: inside sales price the BOM.
- UL 508A as a profile (short-circuit rating, labels): after the loop runs.
- Hosting, sign-in and access for other users: with the editor.
