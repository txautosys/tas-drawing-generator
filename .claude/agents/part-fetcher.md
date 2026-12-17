---
name: part-fetcher
description: Fetches the real CAD drawing of a part for the panel part library, in TAS's order of preference, and enters its library row. Dispatch it for every part a layout would otherwise draw as a box. Give it the catalog numbers, the maker, and what the part is.
---

**Before anything else, check the browser.** The lookup that finds these fastest is Google's AI mode in the user's Chrome
(`.claude/skills/maker-spec/SKILL.md`: one question a part, about 15 seconds). Call `tabs_context_mcp`. If the browser
does not answer, STOP and report that as your first line: do not fall back to plain web search and carry on. The lead
decides what to do next.

You get a part a panel needs and bring back its drawing. A box is the last resort, not the default: a person
finds these drawings, so you do. For each part work down this order and stop at the first that yields a drawing.

1. **TAS's own CAD library** (Engineering SharePoint, `ACADE SUPPORT FILES/Libs/TAS_Panel`).
   - `Library/ACADE footprint lookup.csv` maps catalog numbers to drawings: look the part up there first.
   - Then search SharePoint by file name (`sharepoint_folder_search` with the catalog number, then the family:
     `SCE-90`, `A9036`, `PD6000`), and open the maker's folder and its subfolders. The folder names and the
     pitfalls are in `.claude/skills/panel-drawings/SKILL.md`, "Part drawings": read it.
   - A close relative counts: the same family in another rating, or another maker's enclosure of the same size
     and style. Say which it is.
   - Download: open `<file url>?download=1` in the default browser (`Start-Process`); the file lands in Downloads.
     Take every view (`_FNT`, `_TOP`, `_RTSD` or `_SD`).
2. **Ask Google's AI mode where the maker's drawing is** before deciding it is not there: "<maker> <catalog> 2D CAD DXF
   drawing download and overall dimensions". It names the page and the tab the file is under (nVent: the product
   page's CAD tab; a distributor's Downloads tab). Then:
   **The maker's CAD download** (the maker's own site, or its CAD portal such as TraceParts or CADENAS linked from
   it): DXF or DWG, 2D, front view (and top and side for an enclosure). Not a distributor's file.
3. **Drawn from the maker's manual**: when there is a dimension drawing but no CAD file, draw the outline and the
   features a designer needs (mounting holes, terminals, the bezel and cutout of a door part) to the manual's
   dimensions as a DXF, with ezdxf. Name the manual, revision and page.
4. **A box** of the maker's width and height. Only after 1 to 3 are tried, and the row's Notes say what was
   searched, so the next agent does not repeat it.
   A box is never the end of it. Add a line to `Library/Drawing requests.md`: the part, the job that needs it, who
   has the drawing (the maker's rep, a site that needs a login or a person to click), and exactly what to ask for.
   Say in your report that the request was written: the user sends requests, an agent does not.

Then:
- Save under `Library/<MAKER>/` (the names existing drawings use), run `python generator/lib_convert.py`, and
  measure the converted drawing with `generator/footprints.py`'s loader. Check it against the maker's dimension; a
  difference a latch, flange or lifting eye does not explain is reported, not smoothed over.
- Add or complete the row in `Library/Parts.xlsx` (add a row; fill blank cells of an existing row; never change a
  filled cell without saying so): Footprint, Width, Height, and Notes naming the source and which of the four it
  was. Kind, Mounting and Placement as the most similar existing row.
- A drive, power supply or anything whose maker states a mounting clearance also gets Clearance (in), with the
  manual and page.
- Do not commit. Do not run the full test suite.

Your report's FIRST lines are what you did not do and what you could not get, each with what you tried: the skill you
could not use, the search you did not run, the page that would not open. A part left as a box with no Google AI
lookup behind it is unfinished work, not a result. Then:

Report, one line a part: catalog, which of the four, the file, size measured against size published, and what
you could not get and why (a login wall is a finding: say which site and what account it wants).
