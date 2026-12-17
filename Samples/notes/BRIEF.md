# Brief: review TAS sample drawing packages

TAS (Texas Automation Systems) builds industrial control panels. We are building a process that
lays out and draws TAS panel packages from an I/O list and BOM, guided by standards learned from
TAS's own drawings. You are reviewing sample packages (PDFs) to extend that knowledge.

Project: the Drawing Generator folder
Read first (quickly): GROUNDING.md, standards/layout.md, standards/drawing.md, standards/samples.md.
Samples: its Samples\ folder  (you review and report: do not edit the samples,
standards, code or library, and do not move or delete anything).

How to read a package:
- Python 3 with PyMuPDF (import fitz) is installed. Text: page.get_text(). Most sheets are rotated 270;
  to view or measure in sheet coordinates, copy one page and remove the rotation:
    src=fitz.open(path); d=fitz.open(); d.insert_pdf(src,from_page=i,to_page=i); pg=d[0]; pg.remove_rotation()
- Render a page to PNG and look at it with your Read tool: pg.get_pixmap(dpi=70).save(png) for an overview,
  clip=fitz.Rect(...) at 150-220 dpi to zoom. Save PNGs only under the scratchpad folder given below.
- The drawing name in the title block (e.g. TAS-W258138-PONDRIO-SUB) gives each sheet's code; the last match
  on a page is its own name (the TOC lists all names).
- A BOM sheet lists Item, Qty, Mfg, Catalog, Description.
- Subpanel (SUB) sheets: measure the layout with
    python generator/sample_pass.py "Samples/<package>.pdf" <points per inch> [sheet number]
  points per inch = a known dimension's drawn length / its value (e.g. the subpanel width dimension, or a
  rail-length label like 17.17"), or a DIN rail's drawn width / 1.40. Say which k you used.
  The tool can misread non-rail rectangles; sanity-check against the image.

Write your notes to the file named in your task, one section per package, in this form (terse, facts only,
no padding; ~40-70 lines per package):

## <package file name>
- Customer / site / panel / job no:
- Function: what the panel does (1-2 lines)
- Archetype: one of RIO, main PLC panel, well pad PLC, CTB/facility PLC, skid control, analyzer/GC,
  power/UPS, comms/RMC, starter/VFD, junction box, other (say what)
- Platform: controller/adapter and I/O (cards by slot with counts), other smart devices (gateways, radios, HMI)
- Enclosure / backplane: catalogs and sizes; mounting; hazardous-area class and how it shows (C1D2: rated parts,
  purge, isolation, notes on the sheets)
- Power: incoming (120VAC, 24VDC, 12VDC solar/battery, UPS), breakers, supplies, distribution
- Sheet set: codes and titles, compact (e.g. CVR TOC SYM TAS BOM ENC SUB RACK TSDC 1000 2000 4000-4003 ...)
- Wire numbering: scheme (sheet+line like 200019 / rack-slot like R0S1... / other) with 3 real examples;
  fuse, relay, terminal and device tag schemes with examples
- Layout (SUB): rows, terminal columns, duct sizes, where the rack/controller/power/network sit, strip order,
  spare; sample_pass numbers if you ran it
- Point wiring typicals: each way an I/O point is wired that is NOT one of DI dry contact (fused 24V to
  contact to input), DO via interposing relay to field terminal, 2-wire loop-powered AI, 2-wire AO. Describe briefly.
- Agrees with our standards: cite LAY-/DRW- ids
- Departs from our standards: cite ids and say how
- Notable design choices, and any drafting errors you can see

End the file with "## Across these packages": patterns shared by the group, differences, and anything that should
become or change a guideline. Then reply with: the notes file path and your 3-5 most important findings (short).
