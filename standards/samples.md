# Sample subpanels, measured

Evidence for `layout.md`. Measured from the vector line work of each package's SUB sheet with
`python generator/sample_pass.py "<package>.pdf" <pt per inch>`; inches, from the top-left
corner of the duct frame. Rail use counts parts that reach past the rail's edges; "free" is
rail left after the last part. Run new samples the same way and add a row.

| Sample | Backplane | PLC | Rows | Terminal columns | Side / top / under rack / between columns ducts |
|---|---|---|---|---|---|
| JED Pond RIO | CP3630, 28.2 x 34.2 | AENTR + 4 cards | 1: power, rack, switch | 2 | 3x4 / 2x4 / 2x4 / one 3x4 |
| JED Well RIO | CP3630 | AENTR + 4 | 1: power, rack, DA50, switch | 2 | 3x4 / 2x4 / 2x4 / one 3x4 |
| HOFL Pond RIO | CP3630 | AENTR + 4 | 1 | 2 | 3x4 / 2x4 / 2x4 / one 3x4 |
| HOFL Tank Farm RIO | CP3630 | AENTR + 7 | 1 | 2 | 3x4 / 2x4 / 2x4 / one 3x4 |
| HOFL Main Pump Panel | CP6036, 34.2 x 58.2 | L330ER + 20 | 2: power and network; rack | 3 | 3x4 / 2x4 / 4x4 / two 4x4 |
| SPM PLC panel | CP3024, 22.2 x 28.2 | L320ER + 6 | 1: power, rack, switch | 3 | 2x4 / 1.5x4 / 2x4 / two 2x4 |
| Titan PLC panel (C1D2) | 33 x 45 | 1756 chassis, 9 I/O | 2: power and distribution; chassis | 3 | 2x4 / 2x4 / 2x4 / two 3x4 |
| Exxon pump panel | starter panel | none | no DIN rail rows | | 1.5x4 around the control area |

## How full

| Sample | Top rail | Rack row | Terminal columns: used / rail, free at the bottom |
|---|---|---|---|
| JED Pond RIO | 72%; 1.7 in power to rack, 4.5 in rack to switch | (top rail) | 13.2 / 23.1 (9.9 free); 16.4 / 23.1 (6.7 free) |
| JED Well RIO | 84%; 1.4 in, 2.1 in | (top rail) | 12.9 / 22.2 (9.3); 16.4 / 22.2 (5.8) |
| HOFL Pond RIO | 71%; 1.9 in, 4.5 in | (top rail) | 12.9 / 23.1 (10.2); 16.4 / 23.1 (6.7) |
| HOFL Tank Farm RIO | 83%; 1.9 in, 1.8 in | (top rail) | 16.5 / 23.1 (6.6); 21.4 / 23.1 (1.7) |
| HOFL Main Pump Panel | 53%; 12 in between supply and DA50 | 80%, 5.7 in free | 32.5 / 32.8 (0.3); 22.2 / 32.8 (10.6); 29.0 / 32.8 (3.8) |
| SPM PLC panel | 82%; 3.2 in power to rack | (top rail) | 14.7 / 17.2 (2.5); 13.4 / 17.2 (3.8); 5.7 / 17.0 (11.3) |
| Titan PLC panel | 77%; 4.7 in before switch | chassis | 14.6 / 24.4 (9.8); 20.3 / 24.4 (4.1); 17.9 / 19.3 (1.4) |

One card's growth, for scale: a 5069 card is 0.87 in of rack rail; its terminal strip is about
4.3 in of column for 16 DI, 2.4 in for 8 analog, 8.5 to 9 in for 16 DO (relays and terminals).

## Strip order down each column (marker names as drawn)

- **Waste Connections RIOs**: left 24VDC DIST (CB2 on top), R0S1-DI (R0S2-DI on Tank Farm);
  right R0Sn-DO, then AI strips, then AO.
- **Main Pump Panel**: left 24VDC DIST, DI 1-5; middle DI 6, DO 7, DO 8; right AI 9-17, AO 18-20.
- **SPM**: left TS 24V DIST, R0/S1 DI, R0/S2 DI; middle two DO strips (both marked R0/S3 DO on
  the sample, one of them a drafting slip); right AI, AO.
- **Titan**: left three DI; middle safety relay, two DO; right three AI, one AO. 24VDC
  distribution is on the top rail.

## Notes per sample

- **Waste Connections RIOs** (two projects, four panels) share one template: same enclosure,
  same duct frame, same rail positions, from 4 to 7 cards. Tank Farm's 7 cards leave about two
  cards of rack rail and 1.7 in at the bottom of its fuller column.
- **Main Pump Panel**: 20 cards put the rack on its own row, a 4x4 duct under it and 4x4 ducts
  between three terminal columns. The DI column is full; the 12 in of spare top rail is where the
  growth room is.
- **SPM, Main Pump and Titan** label each DIN rail's length on the sheet (17.17", 27.69");
  the Waste Connections RIOs do not.
- **Titan** (Class 1 Div 2): I/O on isolated DIN rail bonded to ISOGND1 (drawing note), a ground
  bar beside the chassis, terminal strip markers prefixed TS:, and leader callouts naming each
  area (120VAC DIST, RACK 0, DIGITAL INPUTS, ISOLATED DINRAIL). The starting point for a C1D2
  profile.
- **Exxon** is a motor starter panel: disconnect, starter and fuse blocks mount on the backplane
  in their own area; a small duct-framed control area holds a transformer, a power supply and one
  terminal strip. One sample of this kind; nothing generalised from it yet.

## Second batch (2026-11-10)

Thirty more packages and four project inputs, reviewed in eight groups; notes per package in
`Samples/notes/` (in git; the packages are not). Types are in `archetypes.md`.

| Group | Packages | What they add |
|---|---|---|
| Civitas | 4 well pad panels, University main panel, Holly rack | one CP4836 template for 5 to 9 AI cards; split rack with an AENTR; shared 24V fuses; RS-485 hubs |
| 3R Operating | RENA CTB and its rev B excerpt, Mutts Cutts on 1769 and on Micro850 | 60x48 CTB with layout on the BOM sheet; platform swap in one layout; 40-position 24V strip |
| Cow Horn, JH Operating | solar skid (wiring and mechanical), RMC comms panel, Newbury on IDEC and on ABB | solar/battery power; non-AB platforms; comms panel with horizontal strips |
| Hazardous area | ECU005 skid (C1D2), Arkema MSA (Micro800) | C1D2 by rated parts; Ex relays; TAS-SKID drawing names |
| Small panels | Coldstream GC rev D and V2, QDos box, LyondellBasell gas cart | analyzer, purge and cart panels; short sheet sets; three ways of meeting C1D2 |
| XTO, Exxon | XTO OK Solar (2023), XTO ETX skids, Exxon Ardmore, rack sheet | brick controllers; function-named wires (older); field connectors; RACK as a frame |
| Magnolia, Brookston | SWD retrofit main panel and ticketing panel, Jordan Pad CTB and UPS | retrofit drawn as new; UPS panel; RS-485 hub |
| Project inputs | Jawbone West P&IDs, cause and effect, instrument list; a parts quote; a site photo | how a customer's instrument list and C&E become the I/O list |

Drafting slips seen in the batch, for the ERC to catch: job number differs between drawing name,
title block and TOC (ECU, Ardmore, Brookston UPS); stale titles from a copied template (Coldstream
BOM titled SUBPANEL LAYOUT, Civitas SUB titles, 120VAC on a solar sheet); BOM counts not matching
the drawing (Civitas, Cow Horn, QDos, Brookston); slot numbers differing between RACK, strip
details and I/O sheets (Magnolia S8/S9, Civitas 6012); references to sheets that do not exist
(Civitas University FROM 0430); TOC rows not matching sheet names (ECU).

## HOFL and JED finals (Rev C, 2026-11-09)

Jose's final packages replace the earlier HOFL and JED samples: HOFL Main Pump, Tank Farm RIO,
Pond RIO, Well RIO; JED Pond RIO, Well RIO, Main Pump. Against the generated packages (from
Luke's I/O list): same cards and enclosures on HOFL Main Pump, HOFL Well RIO and JED Pond. HOFL
Tank Farm is 48x36 with one top row (power, 14-card rack, switch) and three columns: it has no
DA50 gateway, which the I/O list adds for Tank Farm Modbus. HOFL Pond has 4 cards (the I/O list's
fifth DI card for the pond valves is not in), JED Pond has no stack light, horn or silence button.
ERC on the finals: the stray 401121 on the 120VAC sheet and FU2035 for FU2011 on the strip
details in all of them; HOFL Well RIO strip details list AO fuses with no AO card; JED Main Pump
repeats FU6032-FU6039 on the AI sheets of cards 5 to 9; JED Well RIO numbers a wire 500206 on
sheet 5000.
