# SETUP — getting the Drawing Generator running on this laptop

For the agent (Claude Code) on a new machine. Do these steps in order, report each result in a line, and stop
at the first that fails with what it printed. About 5 minutes. Nothing here needs a GitHub account, a server
or anything outside this folder.

## 1. What the machine needs

| Need | Check | If missing |
|---|---|---|
| Windows 10 or 11 | the drawings read `C:\Windows\Fonts\tahoma.ttf` | Windows only for now |
| Python 3.12 or later, 64-bit | `python --version` | install from python.org (tick "Add to PATH"), or `winget install Python.Python.3.13` |
| Claude Code | you are running in it | `npm install -g @anthropic-ai/claude-code`, or the desktop app |
| Excel (or any viewer of .xlsx) | | the user edits the project workbooks in it |
| git (optional) | `git --version` | `winget install Git.Git`; only to keep your own history |

Unzip to a short local path such as `C:\TAS\` (the folder becomes `C:\TAS\TAS Drawing Generator`): some example
file names are long and Windows refuses paths over 260 characters. Not a OneDrive "online only" folder: the build
reads and writes many files.

## 2. Install

From the folder that holds this file:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt -r requirements-dev.txt
```

Then start your own history: `git init`, then `git add -A` and `git commit -m "Snapshot as received"` (skip if git is
not installed; AGENTS.md "This copy is a prototype" says why it matters).

Use `.venv\Scripts\python` for every command in this repo (in Git Bash: `.venv/Scripts/python`). The versions
are pinned on purpose: the golden tests compare drawings line for line.

Optional, only for converting a maker's DWG drawing into the part library: LibreDWG 0.14 for Windows (its GitHub
releases page, a plain download), unpacked to `tools\libredwg\`. DXF drawings need nothing extra.

## 3. Prove it works: the demo panel

`examples\Stage 1 Demo\` is a made-up PLC panel (Rockwell 5069, 16 DI, 32 DO, 16 AI, 8 AO) taken from a request
to a full package. Run:

```
.venv\Scripts\python generator\request.py "examples\Stage 1 Demo\Drawings\W000000 Demo.xlsx" PLC
.venv\Scripts\python generator\layout.py  "examples\Stage 1 Demo\Drawings\W000000 Demo.xlsx" PLC --sizes
.venv\Scripts\python generator\build.py   "examples\Stage 1 Demo\Drawings\W000000 Demo.xlsx" PLC --quote
.venv\Scripts\python generator\build.py   "examples\Stage 1 Demo\Drawings\W000000 Demo.xlsx" PLC
```

Expected: the layout says `fits` on a CP3636 subpanel (two LAY-038 warnings are normal for the demo); the quote
build ends `quote READY` (6 sheets); the full build ends `ERC READY` and `QC PASS` (23 sheets). The PDFs and
`PLC BOM.xlsx` land in `examples\Stage 1 Demo\Drawings\`. Open the PDFs and show the user. About 40 seconds.

The builds rewrite the demo workbook (its wire list and BOM quantities). That is expected.

## 4. The test suite (do this once, and after any change to code, templates or library rows)

```
.venv\Scripts\python -m pytest tests -q --basetemp C:\pt
```

About 8 minutes on a laptop: it rebuilds every example and compares each drawing with `tests\golden\`. On a fresh
copy: 77 passed, 4 skipped. Keep `--basetemp` on a short path: each test copies the examples into it, and under the
default Temp folder some example file names pass Windows' 260-character limit (the tests then fail copying, not
drawing). Enabling long paths in Windows (admin) also fixes it. While you work, one job at a time: `-k <job>` (for example `-k W000000`). Run it in the
background and keep working.

## 5. Claude Code pieces that come with the folder

Open Claude Code in this folder (`cd` here, then `claude`). It loads `CLAUDE.md`, which loads `AGENTS.md`.

- Skill `panel-drawings` (`.claude/skills/panel-drawings/`): the whole workflow, stage by stage. It loads itself
  when the user asks to quote, size, lay out or draw a panel.
- Skill `maker-spec`: looks up a figure a maker publishes (clearance, current range, dimensions). Needs the
  Claude in Chrome extension.
- Agent `layout-qc`: reviews a package's layout it did not build. Run it after every quote and full package.
- Agent `part-fetcher`: finds a part's real CAD drawing for the library. Needs the Claude in Chrome extension,
  and for TAS's own CAD library (Engineering SharePoint, `ACADE SUPPORT FILES/Libs/TAS_Panel`) the Microsoft 365
  connector signed in with a TAS account. Without them it can still use drawings the user downloads.

Showing a panel: `generator\page.py` builds one HTML review page (the sheets, the BOM, what changed). In Claude
Code with a claude.ai account it is published with the Artifact tool; otherwise open the HTML file in a browser.

## 6. Start real work

Read `AGENTS.md` (how to work here), `GROUNDING.md` (what the tool is for), `PROGRESS.md` (what works today and
what is open), then the `panel-drawings` skill. Worked examples: `examples\Stage 1 Demo\` first, then
`examples\Waste Connections\` (real panels with the TAS packages they were checked against).

A new panel: `.venv\Scripts\python generator\new_project.py "<project folder>\Drawings\<Job> <Name>.xlsx" <PANEL>`,
then the skill's stage 1. Keep each job's workbook in its own project folder, outside this repo.

## When something fails

- "Permission denied" or "file is open" on a workbook: close it in Excel and run again.
- A part "not in the library": it needs a row in `Library\Parts.xlsx` (skill, stage 1 step 3). Never guess a
  catalog number or size: ask the user.
- `layout.py` stops and names a part: that part has no size; add it to the library.
- A golden test fails on a fresh copy: check the Python and package versions against `requirements.txt` first.
