# TAS Drawing Generator — what is on this drive

For the agent (Claude Code) setting this up, and for the person who handed it over.

## What it is

`TAS Drawing Generator 2026-12-04.zip` is a **prototype** tool from Texas Automation Systems for one task: **panel
BOMs and layouts**. From a few lines about a control panel (point counts, controller, comms, power, HMI) it
completes the BOM, lays every part out on a backplane, picks the enclosure it fits in, and writes a quote package
PDF plus a simple BOM workbook for inside sales to price. For Rockwell 5069 and Micro800 panels it can also draw the
full wiring package from an I/O list, and it can QC any package PDF.

It is a work in progress, not production software. Quoting (pricing, worksheets, proposals) is not part of it.
The agent using it is expected to adapt it and improve it; known gaps are listed inside.

## What the zip contains

| Folder or file | What it is |
|---|---|
| `README.md` | What the tool does and its limits, in one page |
| `SETUP.md` | Getting it running on a Windows laptop, step by step, with the expected results |
| `AGENTS.md`, `CLAUDE.md` | How an agent works here; read "This copy is a prototype, and it is yours" first |
| `GROUNDING.md` | What the tool is for and the principles to keep |
| `PROGRESS.md` | What works today, what is open, the known gaps |
| `.claude\` | Three skills (`panel-interview`: starts every new panel; `panel-drawings`: the workflow; `maker-spec`) and two agents (`layout-qc`, `part-fetcher`) that Claude Code loads by itself |
| `generator\` | The Python scripts that measure, check and draw |
| `standards\`, `feedback\` | TAS's layout and drawing rules (LAY-, DRW-) and every correction behind them |
| `Library\` | The part library: footprints from maker and TAS CAD drawings, stock enclosures, terminal pinouts |
| `examples\` | Worked panels with their workbooks (and, for Waste Connections, the hand-drawn TAS packages) |
| `tests\` | Golden tests: every example rebuilt and compared |

## Steps

1. Copy the zip to the laptop and unzip it to a **short path**, for example `C:\TAS\`, giving
   `C:\TAS\TAS Drawing Generator\`. Some file names are long; a deep folder breaks Windows' 260-character limit.
2. Open Claude Code in that folder and say: **"set this up on my laptop"**. The agent follows `SETUP.md`: Python
   3.12+, a local environment, the demo panel, the test suite. About 15 minutes including the tests.
3. Then ask for a panel the way you would ask a designer: the kind of panel, or an example or past job to start
   from, and what is different ("another RIO panel on 5069 I/O with a DA30 like we used for JH"). The agent
   shows what it is starting from and interviews you, one question at a time, before it builds the BOM and layout.

Needs: Windows 10 or 11, Python 3.12 or later, Claude Code. No GitHub account, server or internet service.
Optional: the Claude in Chrome extension and the Microsoft 365 connector, for finding part drawings automatically.
