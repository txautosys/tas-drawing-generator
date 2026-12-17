# Coldstream and small non-PLC panels

PNGs: scratchpad\notes\img_coldstream\ (W256724_n, W2610242_n, W269467_n, W269320_n, n = page).
sample_pass.py not run: no PLC rail layout to measure; dimensions taken from the sheet text.

## W256724 Coldstream GC Panel REV D AS BUILT.pdf
- Customer / site / panel / job no: Coldstream Energy, GC (gas chromatograph) enclosure, W256724. Rev A 03/03/2025 ... D "issued for as built" dated 06/23/2026 (Rev C is 06/20/2025, so D's year is probably a typo for 2025). Eng JR, approved JP (D: JN).
- Function: shelter and sample/carrier/cal gas conditioning for an ABB NGC 8206 natural gas chromatograph, with a small side junction box that powers the GC and its heater and carries the Ethernet switch.
- Archetype: analyzer/GC (C1D2 by Matt).
- Platform: no PLC, no I/O cards. ABB NGC 8206 is the only smart device (COMM 1 and COMM 2 RS-485 to field strips TS:J8 and TS:J10, 2 DI, 2 DO to TS:J2, all dashed to the customer). Red Lion SL-5ES-1 5-port unmanaged switch ETH1 on 24VDC.
- Enclosure / backplane: main Saginaw SCE-60EL3624LPPL 60x36x24 free-standing, with floor kit SCE-FK1224 (12 in stand) and subpanel SCE-60P36 (57x33x0.88). Gas parts mounted on the subpanel and door-side: tubing, 2 gauges (0-30 psi, rev C "updated PG to 30PSI"), 2 King 7100 flowmeters, 2 Genie 38M filter/coalescers, 4-outlet Grainger manifold, 3 ball and 2 needle valves, Airgas changeover on the left side, 2 carrier cylinders chained outside, cal-gas canister inside at bottom. Junction box (JB): Saginaw SCE-20EL1610LP 20x16x10 3R/4/12/13 carbon steel with SCE-20P16 subpanel 17x13, bolted to the right side of the main enclosure (sheets SUB and SUB1).
- Hazardous area (C1D2): see the C1D2 section below.
- Power: 120VAC from customer into 120VAC DIST strip (6 pts). CB1 5A, CB2 5A (Phoenix 2907194 hydraulic-magnetic, "C1D2" in the BOM text). CB1 > SS2 NGC POWER selector > NGC (and, through a thermostat "TEMP SW" set point, HTR1 Intertec 400W 120V heater). CB2 > SS1 HEATER selector > PWS1 PULS CP5.241 (24VDC 5A) which feeds 5 fused 1A terminals FU2000-FU2004 (0-4 on TS:24VDC DIST) > NGC1 (FU2000), ETH1 (FU2001), FU2002-2004 spare.
- Sheet set (7): CVR ENC ENC1 SUB BOM SUB1 1000. Titles: Cover; Enclosure Layout (60x36x24 views); Enclosure Layout (JB 20x16x10 views); Subpanel Layout (gas panel, with letter balloons A-AF to the BOM); BOM (title reads "SUBPANEL LAYOUT", a copy slip); Electrical Junction BOM (JB subpanel layout plus its own BOM, items 1-15); 1000 Power Distribution. No TOC, SYM or TAS sheets. Page size 17x11 (1224x792 pt).
- Wire numbering: sheet+line as on PLC panels, but the 1000 sheet carries the 24VDC as well. 100007 (14AWG BLK), 100022 (18AWG BLU, FU2000 to NGC1), 100015A (18AWG WHT/BLU 0V). Suffix letters on the same node: 100007A/B/C, 100012A-D. Colours: 120VAC 14AWG BLK/WHT/GRN, 24VDC 18AWG BLU and WHT/BLU, ground GRN. Fuses FU2000-FU2004 (2000-series though on sheet 1000, tag follows the 24VDC voltage group). Breakers CB1-2, selectors SS1-2, supply PWS1, heater HTR1, switch ETH1, GC NGC1. Terminal strips named TS:120VAC DIST, TS:24VDC DIST, TS:HEATER POWER, TS:NGC POWER, TS:J2/J8/J10 (terminal numbers 1..n).
- Layout (JB subpanel, 17x13 in a 1.5x4 duct frame, wireway on all four sides): two DIN rails. Top rail left to right: 120VAC DIST strip (6 pts), HEATER strip, CB1, CB2 side by side, PULS supply, Red Lion switch at the right end. Bottom rail: 24VDC DIST fused strip (5), COMM strip, DI/DO strip (8), then UT6 pairs for NGC power and heater power. Roughly 4 in of free rail, no rail length labelled. Gas panel: no DIN or terminals; parts are placed along tube runs; cal canister at bottom; vent/bypass/stream bulkheads on the right side (dimensions 3.25 / 5.39 / 4.50 / 3.41 / 9.13 / 14.25 given).
- Point wiring typicals: none of the PLC typicals. NGC DI/DO and RS-485 are terminated on field strips with no field devices shown (dashed to customer). Selector switches switch the AC load directly, no relay.
- Agrees with standards: DRW sheet+line wire number scheme and title block; TS: strip-prefix naming; 1.5x4 wireway frame and DIN row layout (LAY-, see Titan C1D2 sample).
- Departs: no TOC/SYM/TAS sheets; JB has no rail length label; 1000 sheet used for 24VDC and I/O-style GC ports; the main subpanel is a plumbing layout, not an electrical one.
- Drafting errors: BOM sheet titled SUBPANEL LAYOUT; Rev D date year; BOM F (63-1008S-02B-30, 2) and AD (same part, 2) listed twice, 4 gauges total; "APPPROVAL" in the Rev C text; item N, Z and AA references wrap across views.

### What C1D2 changes in Rev D (drawings and parts)
The drawings carry no area-classification note, no purge note, no T-code note. C1D2 shows up only as part selection and in two BOM descriptions:
- Parts rated, not wrapped: breakers CB1/CB2 (Phoenix 2907194, BOM says "C1D2"), selector switches (C3 Controls HSSO2 "hazardous area selector switch, 30mm, Type 4X"), heater (Intertec Varitherm CPA 400 T3: T3 temp class) with thermostat kit TS20, enclosure-mounted conduit seals EYS216 (Group B rated) and hubs ST2, LBY25 elbows. The selectors sit on the JB door because the JB is general purpose carbon steel with no purge or XP rating.
- Switching in the field: the two selectors are in series with the NGC and heater feeds, so the operator never opens the JB in the area. No relays or non-rated contactors in the JB; PULS and terminals are ordinary DIN parts.
- Conduit: two entries on the JB right side, each hub + LBY + EYS seal (4 ST2 hubs, 2 LBY25, 2 EYS216), heat-shrink entry seal TPKES-4 for cables through the cabinet wall.
- Cylinders, tubing and valves are stainless Swagelok (not a C1D2 item).
- So in Rev D, C1D2 = rated switches/breakers/heater, sealed conduit, hazardous-rated field devices; the controller (NGC) is itself listed hardware. Unrated: PULS, Red Lion, UT terminals, fuse terminals.

## W2610242 Coldstream GC Panel V2 - IFA REV A.pdf
- Customer / site / panel / job no: Coldstream Energy, "GC Panel V2", W2610242. Rev A 09/24/2026 issued for approval; eng CI, approved JR. 4 sheets.
- Function: same GC as Rev D, repackaged in a smaller cabinet with no JB.
- Archetype: analyzer/GC (C1D2 by Matt).
- Platform: ABB NGC drawn as an explosion-proof round housing with "SCREEN DISPLAY" label; no electrical parts in the BOM besides the thermostat kit.
- Enclosure / backplane: Hoffman A722424FSG free-standing 72x24x24 type 12 (cabinet 72.06 high, 24.06 deep, 26.84 over latch, lifting eyes 3.25 from top). Subpanel Hoffman CP3024 28.20x22.20 (painted steel Concept). Saginaw SCE-HA1814 hinged access enclosure 18x14x1.5 (item 8) on the rear for the GC window. Calibration canister and changeover as before.
- Power: none shown. No supply, breaker, fuse, switch, heater or terminals in the BOM; Intertec thermostat TS 40 (50A, 277V, "Class I") listed but no heater.
- Sheet set (4): CVR BOM ENC SUB. Order is BOM before ENC. No TOC SYM TAS, no ENC1, SUB1, no 1000 sheet.
- Wire numbering: none (no wiring sheet).
- Layout (SUB): left side view (carrier cylinders, changeover) + front (gas subpanel mid-cabinet, GC on top) + right + rear views; balloons are BOM item numbers 1-27 (Rev D used letters). Stream 1/2, sample vent, sample bypass bulkheads on the rear.
- Agrees: title block, BOM first-sheet pattern, numeric balloon-to-BOM links (DRW).
- Departs: BOM subtitle "SUBPANEL LAYOUT" repeated from Rev D.
- Drafting errors: job number cell is overprinted by the drawing-name text ("W2610242 Coldstream - GC Panel V2" spills into the JOB NUMBER box on every sheet); BOM sheet titled SUBPANEL LAYOUT; "All White background" leftover note on the SUB sheet; mixed case in BOM descriptions (items 1-17 mixed, 18+ upper).

### Rev D to V2: what changed
| Item | Rev D (W256724) | V2 (W2610242) |
|---|---|---|
| Sheets | 7: CVR ENC ENC1 SUB BOM SUB1 1000 | 4: CVR BOM ENC SUB |
| Enclosure | Saginaw 60x36x24 + 12 in floor kit, subpanel 57x33 | Hoffman 72x24x24 free-standing, subpanel CP3024 28.2x22.2 |
| Electrical | JB 20x16x10, PULS 24VDC, 2 breakers, Red Lion switch, strips, FU2000-2004 | none |
| Heater | Intertec Varitherm 400W T3 + TS20 thermostat | thermostat TS40 only |
| Switches | 2 C3 hazardous selectors | none |
| Gauges | 4x 0-30 psi (Ashcroft 63-1008S) | 4x 0-60 psi (2 Ashcroft + 2 Reotemp PM25C) |
| Flowmeter | King 7100 11A | King 7100 07A |
| Filters/manifold | 2 Genie 38M filters, Grainger 4-outlet manifold | deleted |
| Conduit | 4 ST2 3/4 hubs, 2 LBY25, 2 EYS216 | 2 ST1 1/2 hubs, 2 EYS216, 1/2 x 12 nipple, 2 TPKES-4 |
| Fittings | SS-400-61 x7, SS-600-61 x1, SS-400-9 x3, SS-400-1-4 x7, SS-4-TA x4 | x5, x3, x5, x6, x2; tee SS-400-3 deleted |
| GC window | none | SCE-HA1814 hinged access enclosure |
| Balloons | letters A-AF | numbers 1-27 |
Same in both: Swagelok regulator canister, changeover, 2 flowmeters, 3 ball + 2 needle valves, 2 check valves, 2 SS-400-3-4TTF, 2 stream bulkheads, 4 SS-100-1-4, 4 SS-100-R-4.
Reading: V2 is IFA, not as built, so the electrical may be added later or deliberately omitted; I did not assume which. Rev D's 30 psi gauge change is reversed (60 psi). The JB, its power supply and switch are the whole C1D2 content of Rev D, and V2 removes it.

## W269467 QDos Power_Control Box Reorder.pdf
- Customer / site / panel / job no: Techstar (customer), PO#2100030990, job W269467, "QDOS POWER CONTROL BOX", reorder. Rev A 06/04/2026 issued for approval, eng CI, approved JR. Panel code ANLPNL (analyzer panel).
- Function: purged control box for a customer-supplied Watson-Marlow QDos metering pump (shown on SUB): 120VAC in, purge controller, solenoid, GFCI receptacle for the pump/computer.
- Archetype: power/control box with purge, other (hazardous-area pump box); not PLC.
- Platform: no PLC. Pepperl+Fuchs 7500 control unit (7500-01-AA-STD-UNV-PNO, P1 min 0.12" wc, P4 max 5" wc) with 5500 manifold (5500-MAN-CDUL-120VAC), EPV-7500-SS-01 vent (break pressure 0.8"), solenoid SV1 from the purge unit, AB 1492-REC15 receptacle (BOM says standard duplex, drawing says GFCI "computer use only").
- Enclosure / backplane: Saginaw SCE-24EL2416SSLP 24x24x16 304L SS 4/4X/12, window kit SCE-PWK1711NFSS 19.5x13.5, subpanel SCE-24P24GALV 21x21, wall mount. 15.79 in usable depth.
- Hazardous area: Type Z-style purge (pressurised enclosure so general purpose parts and receptacle are inside), Appleton EDSC175F1A disconnect "Series 1 C1D2" outside the box on a conduit run, EYS216 seal + LBY25 elbow + ST2 Myers hub, vent on top right. Notes on sheet 4 mention Div 2 only in generic conduit text (LFME in GP and C1D2 areas).
- Power: 120VAC from customer to Appleton disconnect to CB1 AB 1489-M1C100 10A, then FU1000 (purge), FU1001 (receptacle), FU1002 (spare), all 2A. N and GND on TS:120VAC INCOMING; TS:120VAC DIST 0,1,2 + GND; TS:SOLENOID SV1, N(-), GND.
- Sheet set (8): CVR TOC SYM TAS BOM ENC SUB 1000. Titles: Cover, Table of Contents, Symbols and Designations, TAS Project Guidelines, Bill of Materials, Enclosure Layout (3 views, 24x24x16), Subpanel Layout, 120VAC - Power Distribution. So a full house-standard front matter on a single-rail box.
- Wire numbering: sheet+line 100007 (14AWG BLK), 100007A (WHT), 100009 (GRN), 100012-A, 100004 (16AWG BLK, CB1), 100004A (16AWG WHT). Fuses FU1000-FU1002 (1000 series, 120VAC), CB1, REC1, TS:120VAC DIST/INCOMING/SOLENOID. Colour code table on SYM: 14AWG BLK/WHT/GRN for 120VAC.
- Layout (SUB): subpanel 21x21 with wireway 1x4 (BOM F1X4 duct) on four sides of ONE DIN rail (18.41 in label) along the top: CB1, strips, GFCI receptacle on the rail, strips, then about 4 in free rail. Lower half of subpanel is open for the pump and the 5500 manifold (left side, bottom); purge control unit 7500 on the left enclosure wall; EPV vent, EYS/LBY/disconnect on the right wall outside.
- Point wiring typicals: purge unit solenoid output SV1 to SOL1 (dashed), a 120VAC receptacle, hot to N via fuse (not any PLC typical).
- Agrees: TOC/SYM/TAS front matter, 1x4 wireway frame, sheet+line numbers, TS: strip names, wire colours.
- Departs: BOM gap (item 13 missing), item 7 and 9 shown outside the cabinet on SUB without a note; DIN rail on the top only with a large empty lower half.
- Drafting errors: BOM says standard duplex (item 12) but sheet shows GFCI; item 13 missing; "MANFIOLD" typo; ENC sheet shows only 3 views; SYM table has "PUSHBUTION", "POTENTIONMETER" typos (house template).

## W269320 Gas Cart_Phil Deaton_LyondellBasell CVO - AS-BUILT REV 0.pdf
- Customer / site / panel / job no: Techstar, Phil Deaton, LyondellBasell CVO, W269320, "GAS CART". Rev A 05/15/2026 approval, Rev 0 09/15/2026 as built. eng CI, approved JR. Panel code GAS_PNL.
- Function: solar-powered mobile gas detector cart: MSA X5000 gas monitor drives a strobe and a horn; Sierra Wireless Ranger LTE modem reports.
- Archetype: other (portable solar gas-detection cart, DC power/alarm box); not PLC.
- Platform: no PLC. MSA X5000 (2 sensors, relays RLY 1, RLY 2, fault, HART), Sierra Ranger modem, Federal Signal 490S-1280T strobe and 450EWBX-024 vibratone horn (hazardous-location rated).
- Enclosure / backplane: Saginaw SCE-16148CHNF 16x14x8 3R/4/12/13, continuous hinge, subpanel SCE-16P14 (14.75x12.88). Cart frame, wheels and panel shown on RACK (iso/front/back views).
- Hazardous area: RDA 100W 24V "Class 1, Div 2" solar panel, hazardous-location strobe and horn Type 4X. No purge, no seals on the sheets; the box is general purpose.
- Power: 24VDC solar (RDA 100W 24V) to Morningstar SS-10L-24 controller with LVD (drawing label "MS-SS-10L-12V", conflict), two 12VDC batteries in series (12AWG), LOAD+ via LOAD strip to fused 24VDC terminals FU1-FU4 2A (MSA, Ranger, spare, alarm branch), ALARM fuse 2A to relay contacts.
- Sheet set (9): CVR TOC SYM TAS BOM ENC RACK SUB 2000. 2000 = "24VDC - Power Distribution" (also carries solar and the MSA hookup). ENC at 3/16"=1" showing only a 16 1/8 x 8 1/4 outline. RACK sheet is a 3D iso of the cart.
- Wire numbering: sheet+line labels exist in the margin (200001-200090) but wires are named by function, not number: "MSA 24VDC" "SIG. FIRE 24VDC" 18AWG BLU, 0V 18AWG WHT/BLU, SOLAR+/BATT+ 14AWG RED, LOAD- 14AWG BLK. Cross-refs use "from 200032" and "to 200085" in the line-number style. Fuse tags FU1-FU4 (not FU2001...).
- Layout (SUB): one DIN rail near the bottom with 3 strips: SOLAR+/SOLAR-/BATT+/BATT-/LOAD+/LOAD- (6), LOAD+ x4 and LOAD- x4 (8 fused-LED UT4-HESILED plus feed-through), ALARM x2; solar controller on a plate at the top above a 1.5x4 horizontal wireway, a mid horizontal duct, a left vertical duct and a bottom duct; roughly 3-4 in free rail at the right.
- Point wiring typicals: MSA relay NO contacts to light/horn in series on 24VDC (relay RLY1/RLY2 NO to FU4 branch, not an interposing relay but dry output direct); sensors to X5000 with 4 colour-coded wires; solar/battery charge path.
- Agrees: 1.5x4 wireway frame, TS: strip names, 3/16"=1" scale entry, TOC/SYM/TAS front matter.
- Departs: RACK sheet is a mechanical iso of a cart (RACK is a PLC rack code on SYM); wire numbers are names not numbers; controller shown 12V in drawing but 24V in BOM.
- Drafting errors: Morningstar 24 V vs "12V" label; BOM item 12 missing; battery shown series but labelled 12VDC each; sheet 2000 mixes 12VDC (solar side) with 24VDC.

## Across these packages
- Not PLC panels. None has a rack, I/O cards, AI/AO typicals or an I/O strip order. Electrical content is one power distribution sheet (1000 or 2000) with a handful of devices; wire numbers are sheet+line (100xxx or 200xxx) with letter suffixes, TS: strip prefixes, and per-voltage fuse numbering (FU1000 on the 120VAC sheet, FU2000 on the 24VDC sheet; Gas Cart uses FU1-FU4).
- Sheet sets are short: 4 to 9 sheets, no RACK sheet except the gas cart's (misused), no card strip sheets (TS40x-TS70x). Coldstream is leanest (7 and 4): no TOC, SYM, TAS. QDos and gas cart keep the full front matter (CVR TOC SYM TAS BOM) and add ENC, SUB, power sheet. A new generator rule: small panel = CVR [TOC SYM TAS] BOM ENC SUB + one power/wiring sheet, front matter optional per customer.
- Layout: one DIN rail row (or two) inside a 1x4 or 1.5x4 wireway frame; roughly 4 in free rail at the end, no growth room needed; rail length labelled only on QDos (18.41"). Non-electrical parts (gas train, pump, cart frame) dominate the plan; the SUB sheet doubles as a mechanical assembly drawing, with views not plan.
- C1D2 in the sample set is done three ways: (1) Rev D rated parts, general purpose JB, no notes; (2) QDos purge system, so general purpose parts inside with a purge controller; (3) gas cart rated field devices and solar panel, general purpose box. None states the classification on a sheet; the cue is the BOM text. Suggestion for a C1D2 profile: BOM description must carry "C1D2" or class/group/T-code for each rated part; a note on the ENC or SUB sheet naming the method (rated parts, purge, or XP) so the reader does not infer it from the BOM; seal + elbow + hub grouped on conduit entries (EYS216/LBY25/ST2 used identically in Rev D and QDos); rated selector switches on the box face where the box itself is unrated.
- Repeated drafting slips to catch in checks: BOM sheet copied title SUBPANEL LAYOUT (Coldstream both revisions); BOM numbering gaps (QDos 13, gas cart 12); BOM vs drawing conflicts (QDos receptacle, gas cart 12V/24V); duplicate part lines (Rev D F and AD); overprinted title block text (V2).
- Guideline changes: add "analyzer/GC" and "power/purge box" as panel archetypes without an I/O layer; allow the power sheet to carry non-AC loads (NGC ports, solar) and record the sheet number in wire numbers (100xxx or 200xxx follows the sheet); keep balloons letters or numbers consistently (Rev D letters, V2 numbers; pick numbers to match BOM item).
