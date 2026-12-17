---
name: maker-spec
description: Look up a figure a part's maker publishes (a drive's mounting clearance, a breaker's or contactor's current range, a short-circuit rating, heat loss, wire range, dimensions) with Google's AI mode, then confirm it on the maker's own page before it goes in the part library. Use when the layout or sizing reports a part with no clearance, range or rating, when adding a drive, starter, breaker or power supply to Library/Parts.xlsx or Library/Sizing.xlsx, or when asked for a maker's spec.
---

# Maker spec lookup

A maker's published figure is never guessed and never taken from memory (LAY-037). It is found in two steps:
Google's AI mode says what the figure is and where the maker prints it; the maker's page confirms it. Both
steps run in the user's Chrome (the claude-in-chrome tools) and cost almost nothing.

## 1. Ask Google's AI mode

Open a new tab on

    https://www.google.com/search?udm=50&q=<the question>

Ask one part and one figure at a time, by catalog number or series and size, and ask for the manual page:
"LS Electric LSLV-H100 15kW drive installation clearance above below sides and side by side mounting rule,
with manual page". Wait about 15 seconds, then read the answer as text:

    document.body.innerText

Take from it the figure, the document it names and the page. The answer is a pointer, not a source: it
says so itself when the figure sits in a picture it could not read.

## 2. Confirm on the maker's page

Open the manual it named, at the page it named, in Chrome's PDF viewer (type the page in the page box;
manuals over 10 MB cannot be fetched any other way) and look at the page. Prefer the maker's own site;
a distributor's copy of the maker's manual will do when the maker's link is dead. Read:
- the figure itself, with its unit, and whether it differs by size (which range the part falls in);
- the conditions printed with it (covers removed, a rating limit, derating);
- the document's name, section and page.

If the page does not show the figure, the lookup has failed: say so and ask the user. Do not enter the AI
mode's number on its own.

## 3. Record it

Enter the figure through the library's script for that kind of part (generator/library_motor.py holds the
motor parts: its CLEARANCE table), never by hand in the workbook, with the source in the part's Notes:
"Clearance: LSIS LSLV-H100 user manual, section 1.4, pages 6 to 9 (4 in min above and below, 2 in min
each side)". A condition the tool cannot apply yet (side by side at 0.1 in with vent covers removed) goes in
the Notes in words, and the tool keeps the plain figure. Then run the tests and commit as for any library
change. Close the tab.

## What it is not for

- TAS's own practice (what TAS leaves round a breaker, which part TAS prefers): that comes from the
  samples, the standards and the user.
- Code tables (NEC motor currents, ampacity): those are in Library/Sizing.xlsx with their own sources and
  a TAS engineer's check.
- A part with no published figure: ask the user.
