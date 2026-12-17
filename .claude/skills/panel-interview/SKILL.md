---
name: panel-interview
description: Interviews the user about a new panel before any BOM or layout is built, starting from the example panel or past job they name ("another RIO like we did for JH", "a drive panel like Rainmaker with two more drives") or the type of panel they describe. Use when someone asks for a new panel, names an example or a past job to start from, or says "interview me". Hands off to panel-drawings once nothing needed is missing.
---

# Panel interview

The user knows the panel; the agent knows what the tool needs. The interview closes the gap with as few
questions as possible, one at a time, and builds nothing until both agree what the panel is. The user's input
is trusted (GROUNDING, Scope): take the parts, counts and decisions as given, and ask only what the panel cannot
be built without.

## How to ask (Matt's rule for every interview)

"I hate multiple choice menus. Keep asking questions until you have full understanding, one question at a time
waiting for my answer; you may change your next question."

- One open question in plain words, then wait. Never two questions in one message, never a menu of options.
- A recommendation is fine as one sentence after the question ("I'd keep the HUB-485-4 from JH unless you have
  more than four Modbus devices").
- Let each answer reshape the next question; drop questions an answer made moot.
- When you understand, say your reading of the panel once, in a few lines, and get a yes before building.

## 1. Before the first question: find what the tool already knows

Do this quietly; ask nothing the tool can answer.

- **A past job or example named:** `python generator/jobs.py --show <words of its name>` prints that job's BOM
  as TAS drew it, with the lines the library lacks. The worked examples with full workbooks and layouts are in
  `examples\` (`standards/starting-layouts.md` says which to start a layout from). Notes on TAS's sample
  packages, by customer, are in `Samples\notes\`.
- **A type described:** `standards/archetypes.md` names the type and lists what is settled before the BOM;
  `python generator/panels.py --type PLC --di 16 ...` lists built panels most like it.
- **Parts named loosely** ("a DA30", "a 5-port switch"): the Picks tab of `Library/Parts.xlsx` gives TAS's usual
  catalog number; the Parts tab says whether the library can draw it.

If the name matches more than one job (a customer's name finds every job of theirs; `--show` then lists only
their names) or none of the type asked for, your first question is which one they meant: name the candidates in
a sentence with what each is ("Cow Horn was a 5069 PLC panel with a DA30 on solar; RENA CTB also had a DA30D"),
not as a menu. Do not merge two jobs into one starting point without saying so.

Then show the user what you are starting from in a few lines: the example's main parts (controller or adapter,
cards, comms, power, enclosure) and what you take as the same. That summary is the first thing they correct.

## 2. The questions

Ask only what is still open after step 1, the most consequential first, one at a time:

1. What changes from the example: I/O counts (growth included: the tool adds no spare), cards, comms and how
   many Modbus devices, power, HMI, door devices, the enclosure.
2. The decisions the panel type settles before the BOM (`standards/archetypes.md`, "What is settled before the
   BOM"): indoor or outdoor, area classification, cooling, protection, and so on for the type.
3. Anything a required Request field still lacks (the Request tab's Example column lists them) and any part
   with no catalog number and no pick.
4. The job facts for the title block when there will be drawings: customer, facility, job number, panel name.

## 3. Enough to build

Leave the interview when every answer below is yes; otherwise the missing one is the next question.

- Every Request field the panel needs has a value, and every part has a catalog number or a pick.
- You know what is the same as the example and what differs.
- The type's settled-before-the-BOM decisions are answered or plainly do not apply.
- The user has said yes to your one-paragraph reading of the panel.

## 4. Hand off

Write the answers into the workbook (`generator/new_project.py`, then the Request tab), noting in Notes which
example the panel started from and what changed. Then follow `panel-drawings` from stage 1. Questions that come
up later in the layout follow the same rule: one at a time, open, with a recommendation in a sentence.

Out of scope here: bid documents, pricing and proposals. The BOM workbook each build writes is the hand-off to
inside sales.
