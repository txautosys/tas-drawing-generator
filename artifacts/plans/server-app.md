# Plan: the server app (parked 2026-11-12)

Parked by Matt 2026-11-12: the tool is used through chat, the user's folders and Excel until the loop in
`current.md` runs end to end. Phases 0, 1 and 2b stages 1 and 2 are done and in `master`. Phase 3 (a request
form) was built on the `server` branch with code that wrote the layout plan; that code is not wanted (GROUNDING,
Decisions) and the branch is not merged. The editor of step 4 and the corrections of phase 5 are what this plan
is kept for.

date=2026-11-11  status=approved (Matt 2026-11-11); phases 0 and 1 done 2026-11-11; order changed 2026-11-11 (below): phase 2b next

A stand-alone web app for panel quoting and drawings: the generator in this repo behind an API
and a web page, in one container set that runs on Matt's server for development and on a TAS
server for use. IT gets the repo and starts it with one command.

## What it is

| Piece | Choice | Why |
|---|---|---|
| Engine | `generator/` as it is, imported as a package | It works; same input, same PDF |
| API | FastAPI, in `server/` in this repo | One language, the engine is called directly |
| Web page | Server-rendered pages (Jinja + HTMX) | No separate front-end build for IT to run |
| Database | Postgres | The shared library and panel record; two users at once |
| Files | One mounted volume | Footprints, project workbooks, packages, redlined PDFs |
| Agent steps | Claude API, key from the environment | Only where judgment is needed (below) |
| Sign-in | Password in development, Microsoft sign-in at TAS, chosen by a setting | Same code on both servers |
| Run | `docker compose up` (app + Postgres) | Same on the development server and at TAS |

**Three kinds of data.** Knowledge (parts, picks, stock sizes, terminals, footprints, standards,
panel record, prices) has an export and import, so what is built up in development seeds the TAS
copy. Projects (requests, I/O lists, workbooks, packages) stay on the server that made them.
Feedback (redlines, corrections) is rows tied to the part or standard each changed.

**The project workbook stays an Excel file**, one per project on the volume, one writer at a
time. Controls engineers already deliver Excel, and all the engine reads it. Only the shared
library moves to the database. Moving project data too is not planned until something needs it.

**Code and agent.** Code does everything that must repeat: rack, BOM rules, the first layout
plan for a known panel type, sizing, drawing, checks, where a redline points. The agent reads
free text (a request in an email, a redline's comment), handles a panel no type fits, and
proposes; a person approves. An agent's output is always rows a person can read, never a drawing.

## Working rules while it is built (Matt 2026-11-11)

**The chat tool keeps working.** Matt goes on quoting and drawing live projects with an agent
and the commands in this folder while the server is built. So:
- Server work happens on the `server` branch in its own working copy
  (`.claude/worktrees/server`), never in this folder. `master` is what the chat tool runs.
- The command lines keep their names, arguments, printed output and exit codes. A phase merges
  to `master` only when its gate passes and the golden tests say every example is unchanged.
- `Library/Parts.xlsx`, `Terminals.xlsx` and `Panels.xlsx` stay the master copy of the library
  until Matt says to cut over. From phase 1 the server loads them (one way, repeatable); it does
  not write back. Cut-over, when the app's parts page becomes the place to edit, is a decision
  for Matt after phase 3, and from then the chat tool reads the server's library.
- Fixes made on `master` for live work (standards, checks, library) are merged into `server`
  at the start of every session there.

**Hosting for now.** A development server behind a sign-in proxy; the name and route are set when phase 3
has something to show. The TAS server is phase 6, from the same compose file.

**Who does the work.** One lead agent (Fable) does anything where the parts must agree: the
engine, the data model, the API, each gate. It hands off only work that is separate and checkable
by a test or a gate: the container and server deployment, importers, pages built to a written
spec, running the checker over the samples, the tool teardown. Sonnet for mechanical work to a
spec, Opus where judgment is needed (reviewing findings, design). Nothing an agent returns is
merged before the lead has run the golden tests on it.

## Phases

Each ends at a gate. A phase is not started before the gate of the one before it.

**Order (Matt 2026-11-11).** A good, flexible drawing generator first; the pages on the server next;
the checker page and everything Bluebeam after that. Phases keep their numbers and run in this order:
0 and 1 (done), **2b** any kind of panel (first what a BOM, layout and enclosure size need, then wiring
sheets by panel family), **3** the request form, **4** projects, **2** the checker page, **5**
corrections, **6** hand to IT. Until phase 2 the CAD department runs the check through chat, as now.
Pricing is not in this plan: the tool hands a good BOM to inside sales, who price it as today; getting
prices is its own later project. The price table from phase 1 stays, unused.

### 0. The engine runs anywhere, and proves it
- Commands become functions that return data (findings, paths, messages); the command lines stay
  as thin wrappers.
- Paths and the title font come from settings. Tahoma is mounted from a Windows machine, not put
  in the repo.
- Golden tests: every example package is rebuilt and compared with a stored copy (text and line
  work per page); the checks run on the TAS reference packages with stored expected findings.
- **Gate:** in the container, on Linux, all example packages build identical to today's and the
  tests pass. **Passed 2026-11-11** (Linux container, 29 tests). Not done here, moved to where it is needed:
  the commands still print their reports (api.py returns the lines with the facts beside them;
  structured ERC results come with the project page, phase 4).

### 1. The library in the database
- Tables for parts, picks, stock pairs, terminals, the panel record, and prices (vendor, price,
  date, source). Clearance becomes four sides plus heat output, ready for drives and PCs.
- `library.py` reads the database; an importer loads today's `Parts.xlsx`, `Terminals.xlsx` and
  `Panels.xlsx`; export and import of the whole knowledge set as one file.
- A parts page: search, edit, see where a part was used, parts with no footprint or no size.
- **Gate:** packages build identical from the database; an export loaded into an empty copy
  builds them too. **Passed 2026-11-11** (Windows and Linux; 63 tests). The parts page edits
  parts only once the database is the master copy (the cut-over); until then it reads, and prices
  are entered there.

### 2. The checker (what the CAD department asked for; runs after phase 4)
- Started 2026-11-11 with a run over nine sample packages, then put back: the checker is tuned on the
  Waste Connections packages. On the SPM motor panels about nine findings in ten were false alarms
  (point text wording, leader and dimension lines read as overprinting, cross-reference lists read as
  wires, a TOC layout it cannot number); it reads the TAS frame only (APSO is on a customer's frame);
  and of 12 slips a reviewer found on the SPM PCC it caught 4. Missed, and checkable: a tag or a rating
  that differs between sheets. The lists are in `Samples/notes/` (2026-11-11 reviews).
- Upload any package PDF, get the findings on a page and as a copy of the PDF with each finding
  written as a markup at its place, so it opens in Bluebeam like a reviewer's redline.
- The checks that need the generator's embedded map are marked as such and skipped on
  hand-drawn packages.
- Run it over all 45 sample packages and go through the findings with Jose: each is a real slip,
  a customer's convention (a profile), or a false alarm to fix.
- **Gate:** Jose agrees the findings on five packages he picks are worth reading. IT can host
  the app from here on.

### 2b. Any kind of panel (added, Matt 2026-11-11)
The engine knows one thing today: a PLC card with points, each wiring type hand-written with fixed
positions. Every job TAS builds must fit: a VFD panel, a motor starter panel, a junction box, a
temperature controller, a controller that is not Allen-Bradley. So the engine is rebuilt around
three generic things, and a new kind of panel becomes data, not code.
- **Devices with terminals.** Any part (drive, starter, controller, relay, terminal block) is a
  library row with named terminals; a PLC card is one case. More than one controller or rack in a
  panel.
- **Connections between terminals.** The workbook's Connections tab is read. Today's four I/O
  typicals become templates that expand into connections; the result on the sheet is unchanged.
- **Where a part mounts.** Rail, bolted to the backplane with its four-side clearance and heat
  (already in the library), or door. This brings backplane-mounted parts in from "Later".
- **Circuit templates as data**: a motor starter branch, a VFD branch, a temperature loop, each
  analog input type TAS draws. Sheet sets per panel family. What to build first comes from the
  sample packages with drives and starters (review of 2026-11-11, `Samples/notes/`).
- Quoting gets general first (BOM, layout, enclosure size need parts and placement only). Wiring
  sheets come one panel family at a time; no promise of drawing an arbitrary circuit with no
  template.
- **Gate:** the five examples build identical through the new model; and three new panels go from
  a request to a quote package with BOM, layout and enclosure size: the Xylem Nexicon pump panel,
  a motor starter or VFD panel taken from a TAS sample, and a junction box. Wiring sheets for one
  of the three.
- Status 2026-11-12: stages 1 and 2 merged; the three quote packages are built (`examples/SPM/PCC`,
  `examples/Nexicon Demo`, `examples/Junction Box Demo`). Left: stage 3, the wiring sheets (2b-design.md).

### 3. The request form
- A request form (the Request tab's fields) with the picks as choices; paste a customer's email
  and the agent fills the form for the user to correct.
- Code writes the first layout plan for the known panel types (36x30 RIO, CP4836 PLC panel,
  Micro800 well panel, and the families phase 2b adds) from type and counts, starting from the closest built panel. The agent
  plans only what no type fits, and says why in the plan's notes.
- Output: the quote package PDF (BOM, layout, enclosure size). No prices: inside sales price the BOM.
- **Gate:** the Stage 1 Demo and the Exxon Well Panel quotes come out of the form with no agent
  step, and the same form twice gives the same PDF.

### 4. Projects and the full package
- A project page: panels, upload an I/O list, see what the import changed, build, download,
  revisions. One build at a time per project.
- **Gate:** the Waste Connections examples go from their I/O lists to full packages through the
  page, READY and PASS.

### 5. Corrections: one record, several ways in
A correction is one record whatever made it: package and revision, sheet, the place or the
object it points at, what was said (typed text, or pen strokes), who, when. Everything after
that is shared: code finds the object, the agent sorts it (data fix for this project, or a
convention) and proposes the change, a person accepts or rejects, the package is rebuilt, and
the correction keeps its answer. A new way in is a new reader, not a new workflow.

- The build embeds a map of every drawn object: its place on the sheet, its workbook row, its
  standard. Every way in resolves against it.
- **5a. Chat.** Beside the package in the app: say what should change; click an object on the
  sheet to point at it. The reply is the proposed change, never a silent edit. Built first: it
  needs no file format and is how every correction so far has been made.
- **5b. Marked-up PDF, from anything.** Upload a PDF marked in Bluebeam, Acrobat, an iPad or a
  reMarkable. Markups stored as PDF annotations (Bluebeam, Acrobat) are read by code: place,
  text, author, status, and the answer is written back as the markup's status. Pen marks drawn
  into the page (reMarkable, some tablet apps) are found by comparing the page with the one
  that was issued, and the agent reads the handwriting.
- **5c. Markup in the app.** Open a sheet in the browser and mark it with a pen or finger
  (Surface, iPad): ink, text notes, a cloud round an area. Saved as corrections directly, and
  downloadable as a marked PDF. A reMarkable has no browser to speak of, so it comes in by 5b.
- **5d. Direct edits.** Because the app knows what every line is, a tap on a part offers what
  can be done to it: swap it for another from the library, move it, delete it, add one beside
  it; drag a strip to another column; change a point's tag, device or fuse. The rules run as
  the edit is made (fit, spare rail, a power circuit for every card, a place for every BOM
  line), and every sheet that shows the part follows. An edit is a correction record like the
  rest, with a name and a date, and the same accept step when the editor is a reviewer and not
  the panel's owner. Built one action at a time, in the order the feedback rows show reviewers
  need them. Design comes from the teardown below, before any of it is built.
- Feedback rows by part and standard, so the standards that draw the most corrections show.
- **Gate:** the same correction made three ways (chat, a Bluebeam PDF, pen in the app) gives
  the same proposal, and one real package marked by the CAD department goes round the loop.
- Needs from Matt before 5b: one marked PDF from each tool TAS will use (Bluebeam from Jose's
  team; a reMarkable or iPad export if those are wanted), to see how each stores its marks.

### 6. Hand to IT
- README (start, settings, backup and restore, update), Microsoft sign-in tested, the knowledge
  export from Matt's server loaded at TAS.
- Roles with the sign-in: who may load a knowledge file or edit the library, who only reads.
- **Gate:** IT starts it from the repo without help.

## What a world-class tool looks like

Nobody ships exactly this (a panel markup tool that edits the data behind the drawing), but
each part of it has been built and refined by someone. What to take from each, from their own
published material (2026-11-11 search; none used hands-on yet):

| Tool | What it is | What to take |
|---|---|---|
| Bluebeam Revu | PDF markup for construction | A tool chest of saved, shared markups so every reviewer marks the same way; a list of every markup on the package with author and status, to sort and filter; live sessions where several people mark one set; reviewers join free |
| EPLAN eVIEW | Browser review of EPLAN projects | Redlines with a status workflow (draft, review, done) that engineering works through; only the author edits their mark; private notes kept apart from change requests; an offline view |
| WAGO Smart Designer, Weidmüller Configurator | Browser terminal-strip builders | Drag a block onto a rail and it assembles itself; missing end plates and clamps flagged as you go; BOM out; share a configuration by link |
| Siemens Capital X Panel Designer (was Electra Cloud) | Electrical CAD in a browser | Proof that the whole job runs in a browser with nothing installed, several people in one drawing, wires made when a symbol is placed |
| EPLAN Smart Mounting / Smart Wiring | Browser guide for the shop, on a tablet | The same data walks the builder through rails, ducts and parts step by step, and the builder sends a comment on a part back to engineering: the shop is a source of corrections too |
| Flux | Browser circuit-board design | Comments pinned to parts of the design; the AI assistant lives in the comments panel, so asking it and asking a colleague are one place; checks run all the time, not on a button |

What they agree on, and so what this tool does:
- **A mark belongs to a thing, not a spot on a page.** It survives a rebuild that moves the
  thing.
- **Every mark has an owner and a status**, and one list shows them all. Review is working the
  list to empty.
- **Standard marks.** Reviewers pick from a shared set (wrong part, wrong tag, move, add,
  question) before they reach for a free pen.
- **Checks run as you edit**, beside the thing that broke.
- **Nothing to install; a link opens the sheet** at the mark, on a tablet as well as a desk.
- **The assistant sits where the comments are.**

Where this tool can go past them: their marks are still notes for someone to act on (Bluebeam,
eVIEW) or edits with no review trail (the configurators). Here the mark and the edit are one
record, checked against TAS's own standards, and each one teaches the standards.

**Teardown before 5c and 5d are designed.** Use each of these on a real task (most have a free
tier or trial: eVIEW Free, the WAGO and Weidmüller configurators, Capital X, Flux) and sit with
Jose's team marking a package in Bluebeam. Record for each: how many taps a common correction
takes, what the pen does, how the list of marks works, what annoyed. The result is a short
design note in `artifacts/`, with screen sketches, that Matt and Jose approve before code.

## Later, not in this plan
- Pricing, as its own project: more than a price table (Matt 2026-11-11: "more complex and different
  than you probably are thinking"); to be scoped with Matt before anything is designed. QuoteForge is
  the earlier attempt, archived.
- NetSuite as a source of parts and prices and a place to send a BOM.
- DXF output, or data AutoCAD Electrical can import, for production packages.

## Risks
- Handwriting on a drawing is read by the agent, so a handwritten correction is always shown
  back as typed text for the person to confirm before anything changes.
- The checker is tuned on one customer's packages; phase 2's sample run is where that shows.
- Title blocks without Tahoma look different; mounting the font avoids the question.
- Layout plans written by code cover three panel types at first; everything else still needs
  the agent and a reviewer.
