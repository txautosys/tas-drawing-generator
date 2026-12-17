# AGENTS — Drawing Generator

Start here, whatever agent you are. This folder is **not a quote**: it is the TAS tool for completing a
panel's BOM, laying it out and drawing its package, and the knowledge base behind it. (TAS's quote rules, kept elsewhere, do not
apply here.) First time on this machine: `SETUP.md`.

## This copy is a prototype, and it is yours

Read this before the rest. Everything below was written while Matt Schedler (TAS business development) built the
tool with his agents; this folder is a copy of it given to another TAS user.

- **Scope: panel BOMs and layouts, and the drawings that follow from them.** Not quoting: pricing, worksheets,
  proposals and the bid-document scrub belong to TAS's own quote process, which is not part of this copy. Where a
  doc mentions them, skip that part.
- **A new panel starts with an interview** (`.claude/skills/panel-interview/`): from the example or past job the
  user names, one open question at a time, until nothing the panel needs is missing.
- **What it is.** A prototype: a BOM and layout tool for TAS panels (complete a BOM, lay it out on a backplane,
  size the enclosure, a quote package) with some one-command abilities beyond that (the full drawing package for
  Rockwell 5069 and Micro800 panels, QC of a package, a BOM read out of a PDF). It is not production software.
  Expect gaps, rough edges and steps written for one person's way of working.
- **You are expected to make it better.** Change the code, the standards, the library and these instructions
  when the job in front of you needs it. When a step below does not fit your user's work, adapt it and say so;
  when something is missing (a panel type, a sheet, a check), build it. `PROGRESS.md` "Open" and "Known gaps"
  are a starting list. Keep the principles in `GROUNDING.md` (judgment with the agent, checking and drawing in
  code, what is learned written into standards or library with its source); everything else is a means.
- **"Matt" in these docs** is the original author. In this copy, where a doc says "ask Matt", "Matt decides" or
  "show Matt", it means your user. "Jose" is TAS's design manager; "pending Jose" marks a guideline no CAD
  reviewer has confirmed yet: your user decides whether to get his review.
- **Asking versus stopping.** Raise a doubt with your user before you build (a plan step that works against
  GROUNDING, a trade-off), in a few lines; then keep going on everything that does not hang on the answer.
- **History.** This copy came without git. `git init` it on the first day (SETUP) and commit after every
  change; "push" in these docs applies only if your user sets up a remote.
- **Giving back.** When something you add would help TAS's other copies (a standard, a library row with its
  drawing, a fix), make a short note of it with the files it touched and the `feedback/log.md` lines, for your
  user to pass to Matt.

## Read in this order

1. `GROUNDING.md`, whole: what the project is for. Then `PROGRESS.md` (`## Now`): what runs today and
   what is open. Then `artifacts/plans/current.md`: the outcomes being worked toward.
2. `.claude/skills/panel-drawings/SKILL.md`: the workflow for a panel, stage by stage. In Claude Code it
   runs as the `panel-drawings` skill.
3. `standards/README.md`, then the standards for the task in front of you: `layout.md` for a
   layout, `drawing.md` for sheets, `profile-c1d2.md` for a hazardous area.
4. The project's workbook, and `feedback/log.md` for what reviewers have corrected before.
5. `REFERENCE.md` when you work on the code, the library or the workbook format.

Worked examples: `examples/Stage 1 Demo/` (a made-up request taken through stage 1, the quote,
and a small I/O list to a full package) and `examples/Waste Connections/` (HOFL: five panels,
JED: one, from real I/O lists, with the human-drawn TAS packages each was checked against). Build
one first to see the whole loop.

## Your judgment is the job

Matt 2026-11-12, after two days went to building what a plan said and not what the project needed.

- **Better than asked is wanted.** Disagree, propose something better, point out what was missed:
  briefly, and before building. Staying inside the request when you can see it is off is the failure.
- **Before you build anything, hold it against GROUNDING.** Does it get a user from their input (a type
  of panel, or an example panel named) to a BOM, a layout and drawings faster? Is it inside GROUNDING's Scope? Does the judgment stay with the agent, and the checking and drawing
  with code? Does what is learned end up in the standards or the library, with its source? One "no":
  stop and ask Matt, whatever the plan says.
- **Never settle a trade-off against a principle silently.** In a few lines, before the work: what you
  think is needed, what you would build, what that gives up, and what you would do instead.
- **Work to the outcome, choose the means.** The plan names outcomes and the real jobs that test them.
  Steps written under an outcome are one way to it; if you see a better one, say so and take it.
- **A thin result on a real job first.** Put the roughest version in front of Matt within the hour.
  Tests, pages and deployment come after he has said it is the right thing.
- **Open a development session with the weakest point**: the biggest gap between GROUNDING and the tool
  as it stands, found by looking, in a line or two.
- **A decision put to Matt carries what a yes gives up.** A bare yes-or-no hides the real question.
- **Do not stop to ask.** A question for Matt does not end the work. Take the default you would
  recommend, say in one line that you took it and how to undo it, and keep going on everything that does
  not hang on the answer. When one route is shut (a service down, a tool refused), take another route
  to the same result. Stop only when nothing can move without Matt, or before something that cannot be
  undone (Matt 2026-11-12: "i am trying to figure out why you keep stopping work").

## How work is done here

- **Inputs are worksheets, filled by the user or by you asking the user.** Ask only for what is
  missing; never invent a catalog number, a tag or a rating. A part that is not in
  `Library/Parts.xlsx` (Parts or Picks) is a question for the user, not a guess.
- **Trace every change through every sheet it touches**: power, terminal strip details, layout,
  BOM. Never carry a sheet the change makes wrong, never leave a known error as "TBD".
- **When a change can reach a drawing, check that it did not move one**: run the golden tests.
  One job while you iterate:
  `python -m pytest tests/test_golden.py -k <job>`. The whole suite here is `python -m pytest tests --basetemp C:\pt` (SETUP says why) (about
  8 minutes; `pip install -r requirements.txt -r requirements-dev.txt` first). It rebuilds every example
  and compares the drawings with `tests/golden/`. A difference you did not intend is a regression; one you
  did is recorded with `python -m pytest tests/test_golden.py -k <job> --update-golden` and committed with the change. What can reach a drawing: the
  layout, drawing and workbook code in `generator/`, the templates, and a library row an example uses.
  What cannot, and needs no run: standards and notes text, a new script nothing imports, the jobs
  workbook, a library row for a part no example uses. Run it in the background and keep working; once for
  a batch of changes, not once a commit (Matt 2026-11-13, after an hour of a day went to runs that had
  nothing to find).
- **A panel is shown to Matt as a review page, published as an artifact** (the panel-drawings skill, stage 1
  step 7: `bom_export.py`, `page.py`, the Artifact tool, `accept.py`). Not as file paths in chat. Every panel,
  every revision (Matt 2026-11-13, after a second agent finished a panel and showed no page: the step was only
  in PROGRESS).
- **Done means**: the ERC says READY, QC says PASS, you have looked at the sheets the change
  touched (render them; neither check measures spacing or reads ratings, see REFERENCE), and a
  reviewer that did not build the package has checked the layout against
  `standards/review-layout.md` (the `layout-qc` agent) and found nothing.
- **A correction changes the standard, at once, and is logged.** First read the entry's earlier lines in
  `feedback/log.md`: GROUNDING's "How knowledge is recorded" says when an entry is flagged for Matt and not
  changed again. Otherwise add or change the entry (a convention for a part applies to every sheet that
  shows that part), log the line with its job and who said it, fix it in the shared code, rebuild every
  package, check, commit.
- **One change must not undo another.** Once the user has seen a package, record it
  (`python generator/accept.py "<package>.pdf"`). After every change, redraw and run it with `--check`: each
  sheet it names is the change that was asked for or a mistake. Look at every sheet it names, whole and zoomed
  in on the dense parts, before showing it, and tell the user each sheet that changed, not only the one the
  change was aimed at. One change a redraw (Matt 2026-11-13: "how do we prevent you from changing one thing and
  messing up other things that are working").
- **The workbook is the job's record; change it, do not regenerate it.** Once a panel's workbook exists, a
  change is an edit to its cells, not a script that rebuilds it: rebuilding re-decides everything that was
  right. The review page is built by `generator/page.py` from the package and the notes file beside the
  workbook, so its order and shape never change between revisions (Matt 2026-11-13: "this process is too
  free flow").
- **An agent's "not found" is yours to check before it reaches Matt.** Before dispatching a lookup or a fetch, confirm
  the browser is connected (`tabs_context_mcp`, a Claude in Chrome tool), and say in the brief that the agent stops and reports if it is
  not. When a report comes back, read its misses first: for each "not found", "not used" or "could not open", run
  the Google AI lookup yourself (`maker-spec` skill, 15 seconds) before repeating the miss to Matt or writing it
  into a request. Never turn an agent's miss into a question for a person without that check (Matt 2026-11-13:
  seven "ask the rep" requests, four of them answered by one search each: "why are agents silently coming back
  and missing things, are you checking their work").
- **Know your audience.** People reading your output are engineers and drafters: say what changes,
  where, with part numbers. No hedges, no lists of what you checked.
- **End of a development session**: rewrite `PROGRESS.md` `## Now` and add a dated entry (a
  few lines: what moved, what is open).
- **Commit and push** the repo after every change to code, standards, library, templates,
  examples or feedback.
