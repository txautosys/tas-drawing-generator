# Layout review: the QC agent's checklist

The ERC and `qc.py` check what code can read. This review covers what they can't: whether the
layout shows what the panel buys, drawn the way TAS draws it. The reviewer is an agent that did
not build the package (in Claude Code, the `layout-qc` agent). It runs before any package reaches
a person: after stage 1 (the quote package) and after stage 3 (the full package).

The reviewer reads and reports. It changes nothing. The builder fixes, rebuilds and runs the
review again until the reviewer finds nothing.

## Inputs

- The package PDF: the SUB, ENC, RACK, BOM and TOC sheets. Render each one with PyMuPDF
  (`generator/qc.py` `read()` gives pages with `.code`) at 100 dpi or more, clipped where detail
  matters, and look at it.
- The workbook: Request, Rack, Layout (the plan and its Notes) and BOM tabs.
- `Library/Parts.xlsx` (Parts, Picks) and `Library/<MAKER>/`.
- These standards: `layout.md`, `drawing.md` (DRW-005, DRW-019, DRW-020), `profile-c1d2.md` when
  the area is classified.

## Checks

Assume the layout is wrong until it has been counted.

1. **Count every BOM line on the drawing.** `layout_plan.bom_agrees` counts every part the plan draws; the
   reviewer counts what the sheet shows against it. For each line, count what the SUB sheet draws and
   compare it with the BOM quantity. Terminals are counted strip by strip, and their count follows
   DRW-020: per DI point a fused 3214366; per AI and AO point a 3214321; per DO point a relay
   2966171 (x1.1, rounded up) and a UT 4-MTD 3046184; per Modbus device a fused 3214366 for its
   power and a 3214360 pass-through; the 24V DIST strip as drawn. A part bought but not drawn, or
   drawn but not bought, is an error.
2. **No plain boxes where a drawing exists.** A part drawn as a bare rectangle has no footprint in
   the library. Look for it in `Library/<MAKER>/`, then on the TAS CAD library on SharePoint
   (`ACADE SUPPORT FILES/Libs/TAS_Panel/<FOLDER>`) under the folder names SharePoint uses, which
   differ from ours: REDLION (our RED LION), AB (ALLEN BRADLEY), PHOENIX_CONTACT (PHOENIX CONTACT),
   CISCO SYSTEMS (CISCO); the others match. Parts sit in subfolders (`AB/PLC/1756`,
   `AB/30mm Pushbuttons`, `REDLION/OIT`, `REDLION/ETHERNET`, `REDLION/CONVERTER`,
   `HOFFMAN/Industrial Enclosures/...`): open the maker's folder and each subfolder, and try the
   family name (`1756-MODULE`, `800_SS`) when the catalog number is not there. A search by our folder
   name that found nothing is not a search. A box passes only when the Parts row's Notes say which
   folders were searched and found no drawing. Each drawing drawn also sits where its box did, inside
   its rail or column and clear of ducts, parts and balloons, at the sheet's scale.
3. **Placement follows the standards.** The rack row (LAY-002 to LAY-006). The comms strip and
   RS-485 hubs at the foot of the analog column (LAY-017). Devices centred in their column, and
   several of one device side by side (LAY-020). Door, inside and top parts (LAY-018). Read the
   Placement column of `Library/Parts.xlsx` for every part on the layout: where the library says it
   goes (RACK, ROW, COLUMN, DOOR, INSIDE, TOP) and how it is drawn (CENTRED, TURNED, EDGE, STRIP). The
   build rejects a plan that puts a part where its Placement does not allow, so a mismatch here is
   a drawing that departs from its plan or a Placement that is wrong for the part: report it. Any
   departure from a guideline needs a reason in the plan's Notes.
4. **Nothing overlaps.** No part touches a duct, another part or the backplane edge, and a lead has room
   below its jack (LAY-021). Balloons are checked by `qc.py` (DRW-022: clear of line work, level with their own part or a leader ending on its lines); part overlap by LAY-022. No column runs past its rail. The spare
   matches LAY-001, or the Notes give the reason.
5. **Every strip and module is named.** Each strip has its marker (strip name), with end clamps at
   the ends of each block (LAY-015). Rack modules carry make and catalog on the SUB sheet as well
   as the RACK sheet, and the plug-ins are listed under the rack on both (DRW-005), readable, over no part's
   terminals. A tag reads the same on every sheet (DRW-023, checked by `qc.py`). Every part has a balloon with the right BOM item number, except the terminal strip marker carriers, which are ballooned on the strip details and not on the SUB sheet, as TAS does (DRW-019).
6. **The sheets agree with each other.** The RACK sheet and the rack on the SUB sheet show the
   same modules. Door parts on the ENC sheet are on the BOM. The TOC matches the sheets.
7. **The request is met.** Every part on the Request tab, and every part the user named, is on
   the BOM and on the drawing.

## Report

A list of findings, worst first. Each finding gives the sheet, what is wrong, the standard it
breaks, and the evidence ("SUB, MODBUS strip: 6 x 3214360 drawn, no fused 3214366; the BOM has
48 3214366 = DI 28 + DIST 16 + Modbus 6, and the drawing has 42"). Leave out what passed. If
nothing is wrong, say "no findings" and list the sheets reviewed.

## When a finding repeats

If the review finds something code could have caught, the builder adds that check to
`generator/qc.py` or the ERC, under the standard's ID. The review stays for what code can't
see.
