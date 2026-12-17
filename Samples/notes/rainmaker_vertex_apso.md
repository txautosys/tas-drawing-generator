## W268709 Rainmaker V3 DRIVE PANEL.pdf
- Customer / site / panel / job no: Dorfer (title block "DORFER", logo reads DOERFER Companies), RAINMAKER V3, DRIVE PANEL; TAS job W268709; drawing names TAS-W268709-DRIVEPNL-xxx; Rev A 01/30/2026 issued for approval, Rev B 02/16/2026 issued for as-built; engineer CI, approved JR. 13 sheets.
- Function: 480VAC drive panel for four motors: M1 PUMP 1 and M2 PUMP 2 (30HP, 40FLA) and M3 FAN 1 and M4 FAN 2 (20HP, 27FLA), each on its own VFD; it also feeds 24VDC to the main PLC panel. No PLC or I/O inside: run, reset, speed and status come from the "MAIN PLC" panel (sheets 2001-2002).
- Archetype: starter/VFD.
- Platform: no controller. Drives: VFD1, VFD2 Fuji FRN030F1S-4U (FRENIC-Eco, 30HP; BOM item 6, x2); VFD3, VFD4 Fuji FRN0035G2S-4GU (FRENIC-MEGA G2, 20HP; item 12, x2). Each drive is on the main PLC's RS-485 COM1 as well as hardwired.
- Enclosure / backplane: Saginaw SCE-42EL6012WFALP, a two-door 60 W x 42 H x 12 D enclosure (the BOM description is garbled: "42x"x60"x12""); SCE-60BFP42 subpanel 56 x 38 (SUB dimensioned 55 15/16 x 37 15/16). The RACK sheet is a 3D model of the enclosure on a timber stand with a roof (one dimension, 72). Not hazardous: no class notes, no rated parts.
- Power: 480VAC 3-phase, "480VAC, 150A, FROM CUSTOMER", through DISC1 (Schneider BDL36150, PowerPact B 150A 3P breaker used as the disconnect, door handle Square D S29338) to PDB2 (AB 1492-PD3163). Branches: MCP1-MCP4 to the drives; SU1 surge (Phoenix 2910386 VAL-US-480, "200KA AIC"); CB3-1 (1489-M3D010, 3P 1A) to PWS1 (AB 1606-XLS480E-3, 480VAC 3-phase in, 24VDC 20A out). 24VDC goes to CB-PLC (1489-M1C150, 1P 15A) "TO PLC PANEL" and to the 24V DIST strip, which has 8 fused 3214366 2A positions FU2000-FU2007 (FU2000 is the fan, FU2001-FU2007 are spare). There is no 120VAC anywhere.
- Sheet set: CVR TOC SYM TAS BOM RACK ENC SUB TSDC 0000 2000 2001 2002. Titles: 0000 "480VAC - POWER DISTRIBUTION"; 2000 "24VDC SAFETY RELAY" (it holds the 24V distribution, see slips); 2001 and 2002 "24VDC - VFD CONTROL". No 1000 sheet and no I/O sheets.
- Wire numbering: sheet + line, with a letter for each device the conductor has passed. The power branch for VFD1 is 000034, then 000034A between MCP1 and VFD1, then 000034B from VFD1 to the motor. Others: surge leg 000015 and 000019A; supply 000083, 000083A, and its outputs 000083B (+24V) and 000085B (0V). The 2000 buses keep the supply's numbers 000083B and 000085B, as DRW-008 wants. Control wires: 200012, 200012A and 200012B around the fan; 200105 to 200143 for VFD1; 200150 up for VFD2. Each wire carries gauge and colour: 6AWG:BRN, 8AWG:ORG, 12AWG:YEL, 14AWG:GRN, 18AWG:BLU, 18AWG:WHT/BLU, 18AWG:ORG. Device tags: DISC1, PDB2, SU1, MCP1-4, VFD1-4, M1-4, PWS1, CB3-1, CB-PLC, TS1 (thermostat), FAN1, GND1, GNDLUG1. Terminal strips: TS:INCOMMING (GND), TS:SURGE, TS:M1-TS:M4 (T1, T2, T3, GND), TS:24V DIST, PLC (0V, GND). Drive interface terminals use function names (PLC, EN1, FWD, COM, FRST, SPST, SPFB, 24V, RUN, OLFB, 485+, 485-) under group headings.
- Layout (SUB, k = 13.53 pt/in from the 55 15/16 width; the 37 15/16 height checks; sample_pass run): two areas split by a vertical 4x4 duct at x 28.4-32.7 in, running the full height.
  - Drive area (left, 28.4 in wide). VFD1 and VFD2 are bolted to the bare backplane at the top, with no duct above or beside them and 1.7 in between. They are about 9.9 x 16 in, matching the 250 x 400 mm FRENIC-Eco frame. A 1.5x2 duct runs under them, about 0.6 in below the drive feet. Below that is a duct-framed bay (2x4 top, 1.5x2 left side, 1.5x2 and 2x4 at the bottom) holding VFD3 and VFD4, about 8.9 x 11.4 in each and about 0.7 in apart. Beside VFD3 and VFD4 are two 7.0 in rails of motor terminals, marked VFD1/VFD2 (upper) and VFD3/VFD4 (lower), with a 2x4 duct between them.
  - Power area (right, x 32.7-53.6). Top cell: GNDLUG1 with an "INCOMING POWER" marker, DISC1 and PDB2 bolted to the backplane, and the handle mechanism. Breaker rail (18.9 in, 92% used): PWS-CB, MCP1-MCP4, SRG1, with GND1 (GBK10) off the rail at its left end. Ducts: 2x4, then a 2x4 butted to a 1.5x2. Bottom rail (20.9 in, 78% used, 4.3 in free): PWS1, the 24V DIST block, CB-PLC with its 0V and GND terminals under "24VDC TO PLC", and four VFD control blocks (VFD1-VFD4, each 6 double-level UT 4-L/L). There is a 2x4 duct along the bottom.
  - Leader callouts name each area: MAIN DISCONNECT, PANEL DISTRIBUTION, DC POWER SUPPLY BREAKER, MOTOR CIRCUIT PROTECTION, DC DISTRIBUTION, PLC POWER, VFD CONTROLS.
  - Cut lengths are written on ducts and rails: 20.94", 26.75", 28.50", 37.94" (the vertical 4x4), 7.03".
  - Clearances: none drawn or noted around any drive.
- Point wiring typicals: no I/O cards in this panel. Every signal is a drive-interface point (see Analog). The fault feedback is new: the drives' NC fault contacts are chained in series into one PLC input.
- Agrees with our standards: DRW-001 (the 2A rating sits inside the fuse body on 2000); DRW-008 (sheet and line numbers, A/B suffixes, a bus keeps its source number); DRW-006 (lengths labelled); LAY-002 and LAY-004 (clamps; markers INCOMING POWER, 24V DIST, 24VDC TO PLC, VFD1-VFD4); DRW-019 in part (drives, breakers, ducts, supply ballooned on SUB).
- Departs from our standards:
  - LAY-010: bottom ducts in both areas, and the 30HP drives sit outside the duct frame.
  - LAY-019: the BOM buys 5 rails (0801733) where 4 rail runs are drawn.
  - DRW-023: tags differ between sheets. The surge suppressor is SU1 on 0000 and SRG1 on SUB. The supply breaker is CB3-1 on 0000 and PWS-CB on SUB. The thermostat is tagged TS1, while the SYM legend uses TS for terminal strip and TAS for temperature switch.
  - DRW-015: "10OF 13" to "13OF 13" run together on 0000-2002.
- Notable design choices: disconnect, PDB and drives are bolted to the backplane, with DIN rail only for breakers, supply and terminals. Drive interface terminals are double-level, pairing each signal with its common. The fan is switched by a thermostat from a 24V DIST fuse. 24VDC for another panel leaves on its own breaker. The motor terminal strips sit beside the drives and are sized to the conductor (UT 35, UT 35-PE).
- Drafting slips:
  - 2002 labels VFD3 and VFD4 "FRN020F1S-4U MEGA G2", where the BOM and 0000 say FRN0035G2S-4GU.
  - The BOM calls FRN030F1S-4U "MEGA G2"; it is a FRENIC-Eco (F1), as 2001 says.
  - The VFD1 and VFD2 footprints on SUB carry tiny "VFD1 5HP" and "VFD2 5HP" text.
  - "ANALOG VFD1 COM" is printed on terminal 11 of VFD2, VFD3 and VFD4.
  - "FLT STAUS" on 2002.
  - The fault group is "FAULT FEEDBACK" on 2001 and "E-STOP VFDn" on 2002.
  - Sheet 2000 is titled "24VDC SAFETY RELAY", and its notes ("jump terminals 3 and 4 ... 7 and 8 for testing ... replaced with additional E-stops") describe a safety relay that is not in this panel.
  - TSDC balloon 23 has no BOM item; the BOM skips from 22 to 24.
  - The RACK sheet's title is "PLC RACK LAYOUT", but it shows a 3D model of the stand.
  - The drive boxes on 0000 have an unwired GND terminal: the drive's PE is not drawn.
  - The STATUS terminals (24V, RUN, 24V, OLFB) on 2001 and 2002 are not on the SUB or TSDC control blocks, whose 6 double-level terminals carry only PLC/EN1, FWD/COM, FRST/COM, SPST/COM, SPFB/COM and 485+/485-.
  - The left half of 2000 ends "to 200046", but the right half starts "from 200045".
  - Spelling: "INCOMMING", "SUPRESSOR".

### Power and motor circuits (W268709)
- Incoming (0000 lines 1-12): "480VAC, 150A, FROM CUSTOMER" arrives dashed, in three phases, and the ground goes to TS:INCOMMING GND. Then DISC1 (3-pole switch symbol, 150A, BDL36150), then "(2) 4AWG:BRN / ORG / YEL", meaning two parallel 4AWG conductors per phase, to PDB2. PDB2 is annotated "(1) 2 - 600KCMIL, (6) 14 - 2AWG"; the BOM's 1492-PD3163 says "(1) #6-400 KCMIL", so the two disagree.
- Surge (lines 15-19): PDB2 to SU1 L1-L3 in 14AWG BRN/ORG/YEL (000015, 000017, 000019), SU1 ground 000019A 14AWG:GRN to TS:SURGE GND. There is no breaker ahead of SU1.
- VFD branch, one per drive (VFD1 at 0000 lines 34-38; VFD2-VFD4 at 50-54, 61-65, 72-76):
  - Devices in order: PDB2, then MCPn (3-pole breaker drawn in a box, each pole an arc and a thermal loop, pins L1-L3/T1-T3, rating under the box), then VFDn (box with L1, L2, L3 on the left, T1, T2, T3 and GND on the right, maker, catalog, "VARIABLE FREQUENCY DRIVE", HP inside), then TS:Mn T1, T2, T3 and GND, then a dashed field cable to motor Mn. The motor is a circle with its HP inside ("30 HP"), and beside it the tag, service, "3Ø 40FLA" and "480V".
  - Ratings: MCP1 and MCP2 are 1489-M3D630 (D-curve, 3P, 63A) for the 30HP drives; MCP3 and MCP4 are 1489-M3D400 (40A) for the 20HP drives.
  - Conductors: 6AWG for the 30HP branches, 8AWG for the 20HP, in BRN/ORG/YEL by phase, numbered as under Wire numbering.
  - No line reactor, output filter, contactor or bypass.
  - Under each drive box is a cross-reference to its control sheet: 200104, 200149, 200204, 200249.
- Supply (0000 lines 83-89): bus, then CB3-1 (three ganged arcs, 1A), then PWS1 L1, L2, L3, in 12AWG BRN/ORG/YEL (000083, 000083A ...). The supply ground is GND1 "EQUIPMENT", drawn as a chassis ground with a double bar, wire GND 14AWG:GRN. Outputs: 000083B 12AWG:BLU "+24VDC" and 000085B 12AWG:WHT/BLU "0V", "to 200001".
- 24VDC (2000): "PLC 24VDC POWER" CB-PLC 15A goes dashed "TO PLC PANEL", with PLC 0V and PLC GND terminals. FU2000 2A feeds TS1 (NO temperature switch), then FAN1 (+24VDC/0V), back to TS:24V DIST 0. FU2001-FU2007 are SPARE, with 0V terminals 1-7.
- Control tie-in, drawn on 2001 and 2002, two drives per sheet:
  - Run: relay contacts CR1-CR4 (11-14) in the main PLC drive FWD; the drive's own CM returns to R0/S2 terminals 2-5 and 10-13 in the main PLC.
  - Reset: CR9-CR12 drive X1 (FLT RESET). The cross-references for run and reset are 500106/500110, 500114/500118, 500122/500126 and 500130/500134, on the PLC panel's 5001 sheet, which is not in this package.
  - A bracket labelled "3X RESET" spans the run and reset rungs; its meaning is not stated.
  - There is no HOA, no STO or safety wiring, no E-stop and no Ethernet.
  - Speed reference, fault, status and RS-485 are under Analog.

### Analog and other input kinds (W268709)
- Speed reference into the drive: "4-20MA SP SET" lands on drive terminal FM1 and "ANALOG VFDn COM" on terminal 11 (wires 200121 and 200127, 18AWG:BLU and WHT/BLU), through the SPST and COM terminals. On FRENIC terminal maps FM1 is an analog output and C1 is the current input, so this pin assignment should be checked against the Fuji manual.
- Speed feedback out of the drive: "4-20MA SP FDBK" from FMA, sharing common 11 (200125), through SPFB and COM to the PLC. The drive sources this loop, so it is not loop-powered: a self-powered output into a PLC analog input.
- No fuse, no shield and no GND terminal on either analog pair.
- Status: the drive's transistor outputs Y1 (RUNNING FDBK) and Y2 (SPARE DO, terminal OLFB) with common CMY. The PLC's 24V comes in on the STATUS "24V" terminals and goes out on RUN and OLFB: sourcing 24V through a drive output to a PLC DI.
- Fault: FU4015 1A (R0/S0 in the main PLC) feeds VFD1 30C. VFD1 30B goes "to 200150", which is VFD2 30C, and so on through VFD3 and VFD4. VFD4 30B returns to R0/S0 terminal 16. The four NC alarm contacts in series make one PLC input. These wires are 18AWG:ORG, which marks a circuit powered from another panel.
- Modbus/RS-485: the main PLC's "COM1 A" and "COM1 B" go to every drive's DX+ and DX- through 485+ and 485- terminals (200141 BLU, 200143 WHT/BLU): a multidrop bus. No shield, termination resistor or GND/SC conductor is drawn.

### Symbols the generator cannot draw (W268709, seen rendered)
- 3-pole disconnect switch (0000, DISC1): three open blades slanting from the circles, joined by a dashed mechanical link.
- 3-pole motor circuit breaker in a box (0000, MCP1): per pole an arc between two circles followed by a thermal loop; L1-L3 and T1-T3 at the corners; rating under the box.
- 3-pole breaker, plain (0000, CB3-1): three arcs ganged by a dashed vertical link.
- Power distribution block (0000, PDB2): a long box with three screw terminals and its capacity text.
- Surge suppressor box (0000, SU1): screws L1-L3 on the left and a ground screw on the right, "200KA AIC" inside.
- VFD power box (0000): screws L1-L3 and T1-T3 plus GND, the catalog inside, a cross-reference below.
- VFD control box (2001): a tall narrow box with screws down its left edge, each labelled with function (+24VDC, FLT STATUS, RUN FWD) and the maker's pin (30C, 30B, FWD, X1, CM, FM1, FMA, 11, CMY, Y1, Y2, DX+, DX-); maker, catalog, series and tag above it.
- 3-phase motor (0000): a circle with the HP inside, the tag and data beside it, and a ground lead.
- Chassis/equipment ground (0000, GND1): a short vertical double bar, different from the earth glyph.
- Temperature switch, NO (2000, TS1): a switch blade with a hooked actuator below.
- Fan (2000, FAN1; SYM "FAN"): a circle with three curved blades.
- Off-sheet cable break (2000): an S-curve ending a dashed wire to another panel.
- Boundary box for devices in another panel (2001): dashed, titled "LOCATED IN MAIN PLC" and underlined.
- Note bracket (2001): "3X RESET".
- The SYM sheet is the TAS legend. Of its symbols, symbols.py lacks the circuit breaker (3P), fused disconnect, disconnect switch, 3-phase motor, thermal overload, NC contact, timer contacts, limit, pressure, temperature, flow, level, proximity and foot switches, solenoid, heater, fan, resistor, diode, potentiometer, battery, plug/jack and the selector switches.

### Sheet set and tags (W268709)
- New sheet codes: 0000 (the SYM legend's "00xx HV WIRING DIAGRAM SHEETS") for 480V; 2001 and 2002 for drive control, two drives per sheet, one per half, each with its own line range (200101-200145 | 200146-200190). The drive's power circuit is on 0000; its control is half a 2000-series sheet; they are linked by cross-reference.
- The TSDC sheet holds only the 24V blocks ("DC DISTRIBUTION", "VFD CONTROLS"). The motor and power terminals (UT 35) have no detail.
- Tags: VFDn, Mn (with service name, e.g. PUMP 1), MCPn (breakers protecting drives; CB is kept for the others), TS:Mn for motor terminals, DISCn, PDBn, SUn, PWSn. There are no overloads or contactors.
- The SYM legend (identical to the other TAS packages) has no MCP, PDB or VFD designation: it lists DR (drive), MS (motor starter), OL, DISC, SU, CB.

## Rainmaker drive panel: what was decided before the BOM (Matt 2026-11-12)

What Matt and his designer settled in conversation before the designer completed the BOM. None of it can be
read from the drawings; each brought parts with it.
- Matt chose the drives and the PLC and set the I/O count. Two panels, to keep the 480 V apart from the PLC.
- The controller talks Modbus to the drives.
- Main protection: Matt asked for a fused disconnect, was quoted a circuit breaker, and went with it (BDL36150
  150 A and its door handle S29338; no fuses).
- A surge suppressor on the mains: the designer's advice (2910386).
- The panel is outdoors: fan shroud kits added (HH09MS61004 x2).
- Cooling fans, so a thermostat (ATEMNOF with HF0924514 and HG0900504).
- The 24 V supply is in the drive panel and feeds 24 VDC to the PLC panel (1606-XLS480E-3).
- The UPS and the safety relay are in the PLC panel (Matt 2026-11-12), which is not among the samples. Sheet
  2000's title "SAFETY RELAY" on this panel is from a template.
- The two 30 HP drives stand about 0.5 in under the top of the subpanel, where Fuji asks 3.9 in above: a
  judgment call on this job and not ideal (Matt 2026-11-12). It is not a precedent; LAY-037 stands.

A completion written from Matt's inputs alone, before reading the BOM, matched 15 of the 34 lines by judgment
and missed these: they were decisions, not knowledge. The tool has to ask what the designer asked.

## W258193 RAINMAKER CONTROLS AND PROGRAMMING.pdf
- Customer / site / panel / job no: Dorfer, RAINMAKER, "VFD AND PLC PANEL". The title block job is W258193, but every drawing name is TAS-W258192-VFDPNL-xxx (W258192: a job-number slip). Revs: A 10/31/2025 Preliminary (JR, approved MS); B 11/20/2025 and C 12/15/2025 issued for approval; D 12/17/2025 issued for construction; E 12/30/2025 and F 02/09/2026 as-built (GDH, CI). 13 sheets.
- Relation to V3: this is the same drive panel, issued first. W268709 (V3) is a copy of it, sheet for sheet: the same 13-sheet set, BOM, layout, wiring and wire numbers. A text and line-work diff of all 13 pages shows only these changes:
  - MCP1 and MCP2: 1489-M3D600 "60A" here, 1489-M3D630 63A on V3 (BOM item 35, 0000, SUB). 63A is a standard 1489-M rating and 60A is not, as far as I know, so V3 reads as a correction. Check.
  - 2001 drive callouts: "FRN020F1S-4U MEGA G2" here; "FRN030F1S-4U ECO F1" on V3, which matches the BOM. 2002 is still stale on both.
  - TOC row 6: "3D MODEL" here (its RACK title block has no sheet title); V3 reads "PLC RACK LAYOUT".
  - Title, panel name and revision block.
- Despite "VFD AND PLC PANEL" there is no PLC in it. The PLC is the separate "MAIN PLC" panel, whose sheets (4000 and 5001 references) are not among the samples.
- Function, archetype, platform, enclosure, power, sheet set, wire numbering, layout, typicals, symbols: as W268709 above.
- What crosses between the drive panel and the main PLC panel (both packages, sheets 2000-2002):
  - 24VDC out on CB-PLC 15A, with PLC 0V and PLC GND terminals.
  - From the PLC: run relay contacts CR1-CR4 and reset contacts CR9-CR12, with returns to R0/S2 terminals 2-5 and 10-13.
  - Fault: an NC chain from R0/S0 FU4015 back to R0/S0 terminal 16.
  - 4-20mA speed setpoint in and speed feedback out per drive.
  - RUN and OLFB status per drive, powered from the PLC's 24V.
  - RS-485 from COM1 A/B to all four drives.
  - The PLC-side devices are drawn in the dashed "LOCATED IN MAIN PLC" box with their cross-references. Which controller it is (R0/S0 with a DI fuse FU4015 and a COM1 port) is not stated.
- Agrees and departs: as W268709. The extra slip here is W258192 in every drawing name against job W258193.

## 1 - VERTEX REF - 7.5HP DUAL WITH BYPASS AND ADDED 2HP FLATTENED.pdf
- Who drew it: TAS. The frame is an older TAS one (TAS logo; "PROPRIETARY NOTICE ... TEXAS AUTOMATION SYSTEMS"; "DESIGNED/ENGINEERED FOR"; a red "ISSUED FOR APPROVAL" stamp); engineer and approver GMB; Rev A 8-2023 "ISSUE FOR DESIGNED REVIEW", Rev B 8-2023 "ISSUED FOR APPROVAL". The job number and drawing names are template placeholders (*w*, *job number*). Four sheets are named TAS-DUALVFDPNL-*w*-xxx. Ten are named TAS-25HP-VFDPNL-*w*-xxx, carried over from a TAS "SQD ATV630 - VFD PANEL STD N3R" template (sheet 4's title block still reads that, customer "?name?"). Three pages show no drawing name in the extracted text. So it is a TAS reference design in GMB's 2023 conventions, not the current CAD department's (ACADE frame, BOM, TOC, SYM). "Flattened" means the text extracts with garbled glyphs (&KZ͗) in places.
- Customer / site / panel / job no: Vertex Refrigeration ("Licensed to Chill" logo). Sheet 2: "BASED ON HEB STANDARDS AND PANEL REQUIRED BOM AND MEETING - 11-3-23", so the end client is HEB. No job number.
- Function: "POWER FLEX 525 BASED DUAL 7.5HP VFD PANEL WITH DUAL BYPASS' AND 2HP CONDENSOR PUMP MMS CONTACTOR". It runs two 7.5HP condenser fans, each on a VFD with an across-the-line bypass, and a 2HP condenser pump across the line. Run commands come at 120V from a customer panel; status contacts go back to it.
- Archetype: starter/VFD.
- Platform: no PLC. Two AB PowerFlex 525 7.5HP drives (catalog not printed), DIN-mounted (sheet 14). Contactors MMS1/MM2 (VFD isolation), MMS3/MM4 (bypass) and MMS5 (pump), overloads OL1-OL3, ice-cube relays RELAY1A, RELAY1B, RELAY2A, RELAY2B, RLY3-RLY14, and a Saginaw thermostat (SCE-TEMNO).
- Enclosure: sheet 4 is Saginaw's own OEM drawing of SCE-42EL3610LP (42 x 36 x 10 in, "9.79 usable depth", "SUBPANEL NOT INCLUDED"), carried from the 25HP template. Whether this panel uses it is not stated. Sheet 2 front view: exhaust fan and hood on the side, "COOLING VENT AND HOOD" low on the door, "DISCONNECT SIDE MOUNTED". Not hazardous.
- Power: "460/480V FEED BY OTHERS 460/480 3PH 60HZ" goes to TS:1 L1, L2, L3, G (UT-35, 3EA). Then the side-mounted disconnect switch (65 AMP), then TS:CB'S, which is 6 UT-35 jumpered in pairs per pole: "1ST TB WILL FEED BOTH 7.5HP VFD CIRCUITS AND THE ASSOCIATED BYPASSES, 2ND TB WILL FEED TRANSFORMER AND 3HP MMS CONTACTOR"; the motor is 2HP. Branch breakers CB2-CB6 are 3P (20A drives and bypasses, 15A pump). The CPT is 500VA 460/120VAC, with CB7 5A 2P on the primary and CB8 10A on the secondary. CB9 2A feeds the enclosure fan through the thermostat. TS:110VAC distributes 120V, "24 POINTS OF 110V & 24 POINTS OF NEUT". An "*OPTIONAL* LIGHTNING/SURGE" device is drawn dashed on L1-L3.
- Sheet set (17 pages, no TOC, BOM or SYM):
  - 1 CVR.
  - 2 PROP LAY "PROPOSED LAYOUT OPTION 2 - RECOMMENDED", front and internal views; "TAS USING THIS DESIGN".
  - 3 PROP LAY "PROPOSED LAYOUT", an earlier column layout.
  - 4 ENCL1, the OEM sheet.
  - 5 VFD1 PILOT, 6 VFD2 PILOT, 7 PMP PILOT: door-device engraving per motor.
  - 8 TSD1&2: field terminals, "TOP LEFT ROW".
  - 9 TSD3: E-stop and safety terminals.
  - 10 TSD5: breakers and 110V distribution.
  - 11 TSD2: fan 1 relays.
  - 12 TSD3: fan 2 relays. The name is repeated.
  - 13 TSD4: pump relays.
  - 14 TSD5: drives, contactors and overloads. The name is repeated.
  - 15 1000 "ENCLOSURE PANEL 480V AND 110V".
  - 16 1001 "110V CONTROLS CONTINUED".
  - 17 2000 "VFD control".
- Wire numbering: two schemes.
  - Power conductors are named by branch, IEC style, with no sheet number: 1L1-1L3 (disconnect line side), 2L1 (load side), 5L1 (feeder to CB2), 6L1 (CB2 to VFD#1), 1T1 (VFD to isolation contactor), 2T1 (to the motor), 7L1, 3T1, 4T1 (bypass), 13L1, 14L1, 7T1, 8T1 (pump).
  - Control wires use sheet + line plus a letter per device passed, with N for the neutral side: 100102, 100102B, 100102C, 100102N; 100034, 100034 B, 100034 C, 100034N; 200004 S1, 200004 S1B, 200004 S1C (number plus function).
  - Gauge and colour are written "18AWG RED". The 480V wires are all "BLK" with the phase tape colour noted under them (PURP, BRWN, YELL). The sheet note reads "WIRE COLOR BLACK - LINE VOLTAGE, RED - 120VAC SWITCHED, WHITE - NEUTRAL, GREEN - GROUND, BLUE - 24VDC +, WHITE/BLUE - 24VDC -".
  - Terminals are TS:n plus a running TBnn (TB1-TB58), with UPPER/LOWER levels named.
- Layout (sheets 2-3, 14; no scale, so sample_pass was not run). Option 2 has four horizontal rows: field terminal row at the top, breakers, then drives with contactors, overloads and the transformer, then relays and terminals. Sheet 2 gives the reasons: "RECOMMENDED DUE TO 480V VOLTAGE SEPARATION" and "ALL FIELD TERMINATIONS PENETRATING AND LANDING TOP TB ROW". Sheet 3 is the alternative: five vertical columns (field TBs, breakers, drives, relays).
- Door (sheets 2, 5-7): per fan a legend plate "CONDENSER FAN #n", a 2-position "M1 - 7.5HP VFD BYPASS" selector, a "VFD RESET" pushbutton, and RUNNING (G) and FAULTED (A) pilot lights; the pump has RUNNING and FAULTED only; panel E STOP and POWER OK (R).
- Point wiring typicals: none of our four. All control is 120VAC relay logic plus drive I/O (see Analog).
- Agrees with our standards: line numbers in the margin of each half and sheet + line control wire numbers (DRW-017, DRW-008 for control); door devices per LAY-018 in spirit.
- Departs from our standards: DRW-008 for power (function names, not sheet + line); DRW-011 and DRW-018 (no TOC, BOM or SYM; duplicate sheet names); DRW-015 (old frame, placeholders); every catalog number is missing (no BOM).
- Notable design choices:
  - Isolation contactor on each drive output, so "NO VOLTAGE WILL BE SEEN AT VFD T-LEADS" in bypass.
  - Bypass interlocked electrically. The selector energises RLY3 (RLY8). RLY3's NC contact is in series with the isolation contactor MMS1 (MMS2), and its NO contact energises the bypass contactor MMS3 (MMS4). No mechanical interlock is drawn.
  - E-stop drops RELAY1A and RELAY1B, whose contacts open drive S1 and S2 (the PowerFlex 525 safe-torque-off inputs, on the drive's own 24V+) and the isolation contactor coils.
  - As drawn, the bypass contactor coils MMS3 and MMS4 are fed through RELAY3/RELAY8 only, not through the E-stop relays, so E-stop would not drop a motor running in bypass. This is inferred from 1001 lines 100106-100112 and should be confirmed.
  - The pump has no HOA ("REMOTE RUN COMMAND CONTROLLED ONLY").
- Drafting slips:
  - 7T1-7T3 and 8T1-8T3 are used twice, on bypass 2 and on the pump (1000).
  - Contactor tags mix MMS1, MM2, MMS3, MM4 and MMS5.
  - TSD5 (sheet 10) names the breakers against sheet 1000: CB3 "FAN #2 BRKR" (1000: fan 1 bypass), CB4 "FAN #1mms3" (1000: VFD2).
  - 1000 says "CONTINUED ON SHEET 1001 LINE 100108", but 1001 starts at 100101 and says "FROM SHEET 1000 LINE 100045".
  - A note says "3HP MMS CONTACTOR" for the 2HP pump.
  - Duplicate sheet names TSD3 and TSD5.
  - "JUMPERD", "BEED", "RECIEVE", "CONDENSOR".

### Power and motor circuits (Vertex)
- Incoming: TS:1 (UT-35), then the 3-pole side-mounted disconnect (65 AMP; three arcs), then TS:CB'S, with phases jumpered across two UT-35 each. Feeders 8AWG BLK at the disconnect; 10AWG BLK from TS:CB'S to the drive and bypass breakers.
- VFD branch with bypass (fan 1, 1000 lines 1-9; fan 2, lines 10-18):
  - Drive path: CB2 (20_AMPS, 3P), 6L1-6L3 12AWG, then VFD#1 (drawn as a picture of a PowerFlex 525 with L1-L3 and T1-T3 ticks), 1T1-1T3, then MMS1 "VFD1 ISOLATE" (three NO contacts in a box, pins (L1)/(T1)), 2T1-2T3, then TS:1 T1-T3 (UT-6), then motor M1 "7.5HP 11A_FLA 3_PH 460V", "MOTOR LEADS BY OTHERS".
  - Bypass path: CB3 20A (from jumpers marked 5L1B-5L3B), 7L1, then MMS3 (3-pole contactor), 3T1, then OL1 (3-pole thermal overload in a box), 4T1, joining the motor terminals.
  - No reactor or filter.
  - Ground: no motor ground terminal is drawn at TS:1 for M1-M3.
- Across-the-line starter (pump, lines 20-23): CB6 15A 3P, 13L1 12AWG, then 14L1 14AWG, then MMS5 contactor, 7T1, then OL3, 8T1, then TS:1 T1-T3, then M3 "2HP 3.4A_FLA 460V".
- CPT (lines 12-27): 3L1 and 3L3 12AWG through CB7 (5_AMP, 2P), then 4L1 and 4L3 to the transformer: "PRI HV SIDE 460VAC" (pins 2 and 5), "500VA", "120VAC SEC LV SIDE". The secondary goes through CB8 10A to the 110V bus (100026 LINE 14AWG BLK, 100026 NEUT 14AWG WHT). Secondary bonded: GND 14AWG GRN to TS:CB'S GND1.
- Fan (line 29): CB9 2A, 100029 16AWG RED, then the SCE-TEMNO TSTAT (C to N/O), then FAN (L, N, G), with neutral to NEUT2 and ground to GND2.
- 120V control (1000 lines 32-42 and 1001):
  - POWER OK pilot light.
  - E-stop: ESTOP_PB (N/C contact), then TB16, then RELAY1A and RELAY1B (4P), jumpered.
  - Per fan: the selector energises VFDn_BYPASS relay RLY3/RLY8 (4P), which gates the isolation and bypass contactor coils (above).
  - Drive relay outputs (R1/R2 fault, R5/R6 run) energise FLT and RUN relays; the OL 95-96 and starter 13-14 auxiliaries energise status relays; those relays' contacts drive the door pilot lights and the outgoing status contacts.
  - Remote run: customer 110V "LINE", REMOTE RUN COMMAND, then RLY2A and RLY2B coils (TS:2 TB1), to customer "NEUT".
- Drive control (2000), per PowerFlex 525:
  - 24V+ through TS3 terminals and RELAY1A contacts 11-14 and 21-24 to S1 "SAFETY1" and S2 "SAFETY2".
  - 01 and 11 jumpered ("DO NOT REMOVE JUMPER FROM 11 AND 01").
  - PIN2 FWD START through a relay contact; PIN5 FLT RESET through the door RESET_PB.
  - AI1 and PIN14 from TS2 TB2 UPPER/LOWER.
  - AO1 and PIN14 to VFD2 AI1.
  - The notes block per drive records parameters: "AI1 PINS 14/15 IS CONFIGURED FOR 4-20mA CURRENT", "JUMPER J10 SET TO 4-20".

### Analog and other input kinds (Vertex)
- 4-20mA speed reference from the customer: "1 ANALOG IN FOR SPEED SET POINT" lands on TS2 TB2 (UPPER SIG, LOWER COMM; wires 200021SIG 18AWG RED and 200022COMM 18AWG BLK) and goes to VFD1 AI1 and pin 14. The source is externally powered, so this is a 4-wire/self-powered input on a 2-level terminal, unfused.
- Follower: VFD1 AO1 (200025SIG) to VFD2 AI1 (200066SIG), with commons 200024COMM and 200067COMM on pin 14 ("PIN 14 HAS 2 WIRES - 1 FOR AI COM AND 1 FOR AO COM").
- Shields: "ANALOG WIRE TO BE SHIELDED 2 CONDUCTOR #16 OR #18 MIN. SHIELD WILL LAND IN THIS PANEL ON THE SHLD OF THE TB'S USED" (sheet 8). No shield is drawn on the schematic.
- Incoming 120VAC commands: remote run from the customer's 110V into relay coils. This is foreign voltage, but drawn RED like the panel's own 120V.
- Outgoing status: dry relay contacts (11-14) on TS2 UPPER/LOWER pairs: "ESTOP", "VFD1 RUN", "VFD1 FLT", "VFD2 RUN", "VFD2 FLT", "PUMP RUN", "PUMP FLT" (1001 lines 100169-100188).
- No Modbus, Ethernet, RTD or thermocouple.

### Symbols the generator cannot draw (Vertex, seen rendered)
- VFD as a product picture on the schematic (1000, VFD#1), with L1-L3 and T1-T3 ticks.
- 3-pole contactor in a box (1000, MMS1): three NO contact pairs with (L1)/(T1) pin text.
- 3-pole thermal overload in a box (1000, OL1): three heater loops between circles.
- Overload auxiliary contact NC 95-96 in a box labelled "7.5HP OL1" (1001 line 100124).
- Starter auxiliary NO 13-14 in a box (1001, "7.5HP MMS3").
- NC relay contact (1001, "RELAY3 N/C CNTCT1", a slashed pair). symbols.py has contact_no only.
- Relay coil with its tag inside the circle (1001, RLY3; TAS draws the tag above).
- Control transformer (1000): primary and secondary coils with a core line, pin numbers, voltages and VA.
- 2-position selector with OX/XO truth table (1001, VFD1/BYPASS1).
- NC mushroom pushbutton (1000, ESTOP_PB "N/C_CONTACT"); NO pushbutton (2000, RESET_PB). symbols.py has an NO E-stop and an NO PB.
- Thermostat NO (1000, SCE-TEMNO). Fan with L, N, G pins (1000).
- Pilot light with the colour word inside (RED, GRN, AMB) and A1/A2 pins (1000 and 1001).
- Green "lightning" ground glyph; optional surge arrester (three ground glyphs on L1-L3, 1000).
- Jumper ellipse on grouped wires; cloud note boxes.

### Layout and sheets (Vertex)
- Drives on DIN rail in a row with their isolation contactors beside them, and bypass contactor-plus-overload starters ("7.5HP FAN", "2HP PUMP") alongside (sheet 14).
- Breakers on their own row; the transformer at the row end; field terminals at the top row (option 2), where the conduit enters.
- No dimensions or clearances. No duct sizes; ducts are drawn as gaps between rows.
- Door devices have their own engraving sheets per motor (VFDn PILOT, PMP PILOT). Terminal strip details are split by area, with a "THIS SHEET PERTAINS TO EXTERNAL / FIELD" or "INTERNAL PANEL WIRING" line.

## TAS-APSO1276-RIOPNL-23-10-2025.pdf
- Customer / site / panel / job no: Advanced Process Solutions LLC (APSO, logo in the title block); site and panel "CCLF LTP", "RIO-1". The title block's "JOB No." is blank; APSO1276 in the drawing names is the customer's number. No TAS W number anywhere. Drawn by SS, approved JR; Rev A 10/20/2025 issued for approval; marked AS-BUILT. 21 sheets.
- Function: a small 120VAC remote I/O panel on POINT I/O, for level switches and transmitters and a submersible pump: pump run command, plus running and overload status from a starter elsewhere. No drives or starters inside.
- Archetype: RIO.
- Platform: 1734-AENT (R0/S0), with S1-S2 1734-IE4C, S3-S4 1734-OE4C (all spare), S5-S7 1734-IB4, S8-S9 1734-OW4 (relay outputs); 9 1734-TOP bases plus 1734-RTB. 1794-PS13 (Flex 120VAC to 24VDC 1.3A) is tagged PLC PW:1. Antaira LNX-500A 5-port switch (ENET:1).
- Enclosure / backplane: Hoffman A302408LP-ND, 30 x 24 x 8 continuous-hinge Type 4; A30P24 subpanel, 27 x 21. The ENC sheet dimensions width and height but not depth. Not hazardous.
- Power: 120VAC from the customer, then CB1 (1489-M1C200, 20A). Branches:
  - CB2 (1492-SPM1C150, 15A) to RECPT1, a Weidmuller 6720005430 DIN-rail NEMA 5-15R.
  - CB3 (1492-SPM1C050, 5A) to PWS1, a Mean Well SDR-240-24 (24V 10A).
  - Straight off the bus after CB1, with no branch protection: SU:1 Citel DS40-120 surge; CR:PF (Schneider RPM22F7, 120VAC coil) power-fail relay, whose 11/14 contacts go "to XXXXX"; and PLC PW:1 (1794-PS13).
  - 24VDC: FU1 (10A) to UPS:1, a Mean Well DR-UPS40 with Battery +/- (wires 5, 7). Then FU2 to the +24V and COM bus; FU3 to the AENT; FU4 to ENET:1.
  - Fuses are Woertz 30935/24 terminals with Bussmann MDL-10-R (10A); the BOM buys 12 of each, which also covers the AI loops (FU5-FU12).
- Sheet set: CVR TOC SYM TAS BOM ENC SUB RACK TSLV COM 1000 2000 4000-4002 5000-5001 6000-6001 7000-7001. One sheet per 4-point card. New codes: TSLV ("120VAC - TERMINAL STRIP DETAILS", which in fact holds AC, DC and all I/O strips) and COM ("COMMUNICATION DIAGRAM": AENT, CAT 5, ENET:1, with a cable legend for Ethernet dashed, fiber optic and misc. comm. cable).
- Wire numbering: sheet + line with A for the 0V or neutral side: 100008, 100008A, 200013A, 400006, 500010A. Fuses run FU1 up across the panel (FU1-FU4 distribution, FU5-FU12 AI). Relays CR:1-CR:8 and CR:PF. Tags with a colon: SU:1, UPS:1, ENET:1, PLC PW:1. Strips TS:120VAC, TS:24VDC DIST, TB:DI, TB:DO, TB:AI, TB:AO. Field terminals numbered by kind in hundreds: 100-103 (DI), 200-203 (AI), 300-307 (DO contacts), 400-403 (AO). Point labels R0S5DI0, R0S1AI0 and R00S08CH00 (two forms in one package). The frame differs: the title block is a vertical strip on the right with the APSO logo, and the sheets are not rotated.
- Layout (SUB, k = 21.75 pt/in from the A30P24 21.0 x 27.0 in outline; sample_pass found ducts only):
  - Ducts: 2x4 sides; 1.5x4 across the top, between rows and along the bottom.
  - Three horizontal rows, 7.0, 7.3 and 5.8 in between ducts:
    - Row 1: CB1 and L/N terminals, SU:1, CR-PF, CB3, RECPT1, CB2, PWS1, UPS, the DC distribution block (FU1-FU4, +24V/COM).
    - Row 2: PS13, AENT and 9 cards, CR1-CR4, ENET:1 standing on edge at the right end.
    - Row 3: strips TB-AI (FU5-FU12 with WTF3 3-level), TB-AO, TB-DI, TB-DO in a row, then CR5-CR8.
  - No terminal columns: a horizontal strip row like Cow Horn RMC.
- Point wiring typicals not in our four:
  - DO via relay output card and interposing relay with a dry contact (5000). The 1734-OW4 channel's A terminal takes +24V; B goes to TB:DO and the CR:n coil A1, with A2 to 0V. The relay's 11-14 contact passes dry, dashed, to field terminals 300/301.
  - DI from motor-starter auxiliaries ("Motor Contactor P-0331" running and overload trip) as dry contacts. This is our DI-DRY.
  - AI-2W with a GND terminal per channel for the shield and the module's C terminals tied to 0V. The fuses carry no rating on the sheet (BOM: 10A).
- Agrees with our standards: DRW-008 (sheet + line, A on the return); DRW-005 (ALLEN BRADLEY and catalog on each card face, slot labels R0/S1-R0/S9 on RACK); LAY-005 (power left, rack, network right); the TAS SYM legend, identical to Rainmaker's.
- Departs from our standards:
  - LAY-010 and LAY-013: bottom duct, horizontal strip row, no terminal columns.
  - LAY-019: the BOM buys 4 F2X4WH6 (item 29), but the SUB draws 2 2x4 and 4 1.5x4 ducts, balloon 29 sitting on the 1.5x4 ones.
  - DRW-001: no rating on the AI fuses.
  - DRW-009: 10A fuses throughout, one fuse for the whole DI/DO/AI/AO field bus (FU2), and the power supplies off the AC bus unprotected; our default is a fused circuit per card at 1A DI and 1/4A AI.
  - DRW-015 and DRW-026: customer frame, blank TAS job number.
  - DRW-018: the TOC and the SUB title block call the SUB "ENCLOSURE LAYOUT".
- Notable design choices: POINT I/O with a Flex 120V supply; a DC UPS on the field 24V; a 120V power-fail relay; a duplex receptacle on DIN rail; relays on both the rack row and the strip row.
- Drafting slips:
  - CR:PF contacts go "to XXXXX".
  - PLC PW:1 is used for both the 1794-PS13 (1000) and the 1734-AENT (2000). The AENT's feed reads both FU3 and "from 100045", while 1000 sends the PS13 output "to 200011".
  - On 5000, CR:4 sits on output 2 and CR:3 on output 3.
  - 7000 ends "to 700001" (it should run to 7001, 700101).
  - TSLV is titled 120VAC but holds DC and I/O strips.

### Power and motor circuits (APSO)
- No 480 or 240V. The 120VAC circuits are listed under Power above:
  - Main breaker, then the L and N terminals and a 10-terminal GND bar.
  - Branch breakers: receptacle 15A, supply 5A.
  - Surge, power-fail relay and Flex supply on the unbranched bus.
  - 16AWG BLK, WHT and GND throughout, except 100004 12AWG BLK from CB1.
- Control tie-in to a motor: DO R0/S8 CH0 "Pump (Submersible ON/OFF)" drives CR:1, whose dry contact goes to field terminals 300/301 (to a starter elsewhere). DI R0/S5 IN1 "Pump Running" and IN2 "Pump Overload Trip" come from "Motor Contactor P-0331" contacts.

### Analog and other input kinds (APSO)
- AI: 2-wire loop-powered only. Transmitters are radar, pressure and ultrasonic level (LIT-0351, LIT-0301, LIT-1010, LIT-1011, LIT-0923, LIT-0925). +24V goes through FUn to the transmitter +, - to terminal 200, then to IN-n. Each channel has a GND terminal (shield). 1734-IE4C terminals: C (4, 5) to 0V, GND (6, 7).
- AO: 1734-OE4C, all spare; OUT0-OUT3 to TB:AO 400-403; C (4, 5) to 0V; V (6, 7) from +24V.
- No HART, RTD, thermocouple, pulse or serial.
- Ethernet: the AENT to the switch by CAT 5 on the COM sheet.

### Symbols the generator cannot draw (APSO, seen rendered)
- Relay as a box with A1, A2, 11, 14 screws and maker/catalog inside (5000, CR:1; 1000, CR:PF), not coil-and-contact.
- Duplex receptacle pictorial with H, N, GND (1000, RECPT1).
- Surge protector box with an L/N screw, a GND screw and the device glyph on top (1000, SU:1).
- DC UPS box with Battery +/- leads (2000, UPS:1).
- Ground bar: a vertical box of 10 screws (1000, GND).
- Card with paired A/B terminals per channel (5000, 1734-OW4 "Out 0A / Out 0B").
- Terminal with an attached ground glyph, "GND‖" (6000, a per-channel shield terminal).
- Fuse terminal with no rating text (6000). Ours always prints one.

## Across these packages
- The Rainmaker pair are one design. W258193 (Oct 2025 to Feb 2026, rev F as-built) is the first build. W268709 (V3, Jan-Feb 2026) is a sheet-for-sheet copy that corrects MCP1/MCP2 to 63A and the VFD1/VFD2 callouts on 2001. Neither contains the PLC: both are the drive half of a two-panel system, and everything crossing to the "MAIN PLC" is drawn inside a dashed boundary box with cross-references into the PLC package. This supports LAY-009 (reuse a built panel) and shows a stale-text risk in copies: VFD3/VFD4 on 2002 are wrong in both.
- Vertex is TAS too, but an older (2023, GMB) template-driven style. Power is named by branch (1L1, 2T1), control by sheet + line, there is no BOM, and logic is 120V relays. Use it for circuit content (bypass, starter, CPT, door devices), not for drafting conventions.
- APSO is a TAS package in a customer's frame, on POINT I/O with 120VAC and a DC UPS. It adds the TSLV and COM sheet codes and a dry-contact DO typical; it has no drives.
- Shared conventions:
  - Sheet + line wire numbers with a letter per device the wire passes (000034, A, B on Rainmaker; 100102, B, C, N on Vertex). Our generator only uses A for 0V.
  - Gauge and colour on every wire.
  - The TAS SYM legend (Rainmaker, APSO), which already lists the breaker, disconnect, 3-phase motor, overload and fan.
  - Field motors and devices drawn dashed.
  - Motor terminals T1, T2, T3 (and GND) on a strip per motor.
  - One breaker per motor branch.
- Differences:
  - 480V conductor colours: BRN/ORG/YEL wire (Rainmaker, the SYM wiring key) vs black with phase tape PURP/BRWN/YELL (Vertex).
  - Drive branch protection: a D-curve 1489-M MCB tagged MCP (Rainmaker) vs a 3P breaker tagged CB (Vertex).
  - Drive control: 24V from the PLC panel (Rainmaker) vs the drive's internal 24V plus 120V relays (Vertex).
  - Layout: drives bolted to the backplane in their own duct-framed area (Rainmaker, 20-30HP) vs DIN-rail drives (Vertex, 7.5HP).
- Candidate standards (proposed, not yet IDs):
  - High-voltage power is sheet 0000 ("480VAC - POWER DISTRIBUTION", the 00xx series in the SYM legend). A conductor keeps its sheet + line number and gains a letter each time it passes a device: 000034 line side, 000034A after MCP1, 000034B drive to motor.
  - One VFD branch per drive: a 3-pole branch breaker (MCPn, 1489-M D-curve sized to the drive), then VFDn (box: L1-L3, T1-T3, GND, catalog, HP), then a motor terminal strip TS:Mn (T1, T2, T3, GND on UT 35/UT 35-PE), then the motor Mn (a circle with HP inside; service, phase, FLA and voltage beside it), field cable dashed. Under each drive box goes a cross-reference to its control sheet.
  - Drive control on 2001 up, two drives per sheet, one per half. The drive is a tall box with the maker's pin and its function at each screw. Interface terminals are grouped by function under a heading (FAULT FEEDBACK, FROM PLC, ANALOG, STATUS, RS-485), on double-level terminals pairing each signal with its common, and the SUB and TSDC name each drive's block by its tag (VFDn).
  - Devices that live in another panel are drawn inside a dashed box titled "LOCATED IN <panel>" with their tags and cross-references. Wires powered from that other panel are ORG.
  - Drive fault contacts (NC) chain in series into one PLC input, fed from a fused PLC output. Each drive also gets run and reset by relay contact, a 4-20mA setpoint in and feedback out, and RS-485 multidrop.
  - Layout of a drive panel: a drive area and a power area split by a full-height 4x4 duct. The disconnect, PDB and drives are bolted to the backplane; the breakers are on a rail with the ground bar at its end; the supply, 24V DIST and drive control blocks are on a rail below; motor terminals sit beside their drives. Leader callouts name each area (MAIN DISCONNECT, PANEL DISTRIBUTION, MOTOR CIRCUIT PROTECTION, DC DISTRIBUTION, VFD CONTROLS).
  - Door of a 480V panel: the disconnect handle with a "480 VOLTS" label and an arc-flash sign above it (Rainmaker ENC). Cooling: filter fan low on one side, exhaust grille high on the other, the fan switched by an NO thermostat from a 24V DIST fuse (or a 2A 120V breaker, Vertex).
  - Field terminals on the top row where conduit enters, with 480V kept apart from control (Vertex option 2: "480V voltage separation"). Ask Matt whether this is the TAS rule for starter/VFD panels or Vertex/HEB-specific.
  - Bypass: an isolation contactor on the drive output, and a bypass contactor plus overload joined at the motor terminals, interlocked by the selector relay's NC/NO contacts. Draw the E-stop into the bypass coil path; Vertex does not, which needs confirming.
  - Duct and rail cut lengths labelled on a drive panel's SUB (Rainmaker), as DRW-006 does for PLC panels.
- Drafting slips worth an ERC/QC check:
  - The same device tagged differently on power and layout sheets (SU1/SRG1, CB3-1/PWS-CB, PLC PW:1 on two devices).
  - Wire names reused within a sheet (Vertex 7T1-8T3).
  - Drive catalogs disagreeing between BOM, power sheet and control sheet (Rainmaker 2002).
  - Balloons with no BOM item (Rainmaker 23).
  - Unresolved "to XXXXX" (APSO).
  - Sheet titles and notes left from a template (Rainmaker 2000 "SAFETY RELAY", APSO TSLV).
  - A job number differing from drawing names (W258193 vs W258192).
  - Terminals on the schematic absent from the strip details (Rainmaker STATUS).
- Circuit templates the tool needs to draw these panels, most needed first:
  1. VFD branch: 3P breaker or MCP, then drive (power terminals), then motor terminal strip, then motor. Parameters: breaker catalog and rating, drive catalog and HP, conductor gauge and phase colours, motor tag, service, HP and FLA. Optional slots for a line reactor and an output filter or isolation contactor (none seen in Rainmaker; Vertex has the contactor).
  2. Drive control interface, data-driven from a terminal map per drive catalog (Fuji FRENIC: 30A/B/C, FWD, X1, CM, FM1, FMA, 11, CMY, Y1, Y2, DX+, DX-; PowerFlex 525: 01, 11, 02, 05, S1, S2, S+24V, AI 14/15, AO, R1/R2/R5/R6). Point kinds: run/reset by relay contact, fault NC chain, 4-20mA in, 4-20mA out, transistor status to DI, RS-485 multidrop, STO via E-stop relay.
  3. Main incoming: dashed feed by others, ground lug, disconnect (3P switch or breaker plus door handle), then PDB or jumpered distribution terminals, then branch buses continued sheet to sheet.
  4. 480V-input 24VDC supply on a 3P breaker, with a 24V DIST strip (fused positions, the 24V-out-to-another-panel breaker, the thermostat fan). It reuses our 2000 sheet, with a different source.
  5. Across-the-line starter: 3P breaker, contactor, overload, motor terminals, with the coil rung and the OL 95-96 and contactor 13-14 status contacts.
  6. VFD with bypass: items 1 and 5 combined at the motor terminals, plus the isolation contactor and selector/relay interlock rungs.
  7. Control power transformer: 2P primary breaker, CPT with VA, secondary breaker, bonded secondary, 120V distribution strip.
  8. 120VAC relay control rungs: E-stop relay (NC E-stop, 4P relay), pilot lights, selector, pushbuttons, remote-run relay from foreign voltage.
  9. Surge suppressor branch (3-phase and 1-phase).
  10. DO relay-output card to interposing relay with a dry contact (APSO); DC UPS with battery (APSO; also RENA).
- Symbol work in priority order: 3P breaker or MCP (boxed, thermal-magnetic), 3P disconnect, drive box (power and control views), 3-phase motor, 3P contactor, 3P overload with 95-96/13-14 auxiliaries, NC contact, CPT, PDB, surge box, fan, thermostat, chassis ground, selector switch, NC E-stop, pilot light with colour word, relay as a box, receptacle, "located in" boundary box.
