# Notes: ECU005 (Coldstream) and Arkema MSA, hazardous-area packages

Headline for C1D2: in both packages C1D2 is carried almost entirely by the BOM (a rating word in
the part description) and by part choice. No sheet draws a purge system, a barrier, an
intrinsically-safe circuit, a hazardous-area nameplate or a Div 2 boundary. The only sheet notes
that name a classification are the Arkema conduit notes (copied customer spec text) and one ECU
subpanel note about isolated DIN rail. See "What C1D2 changes" at the end of each section.

## TAS-SKID-W245896-ECU005-NEW REV B AS  COMMISSIONED.pdf
- Customer / site / panel / job no: Coldstream Energy, ECU005 (skid), "PLC AND HEAT TRACE PANEL" / MAIN PLC
  CONTROL PANEL. Job W245896 in every drawing name, W246896 in every title block (see errors). AS-BUILT rev 1
  06/02/2026 (GDH), rev 2 06/25/2026 "ISSUED FOR AS COMMISSIONED" (JR), approved MRS. 52 sheets.
- Function: PLC for a skid (flow, pressure, temperature, valve position, heat-traced drain and instrument-air lines,
  electric heater main contactor, "COELASOR" heat trace, gas chromatograph/PF2100 Profire burner Modbus). Skid inputs
  are mostly valve limit switches (ZSC/ZSO) with P&ID refs; analogs FT/PT/TT/PDIT; AO to control valves (PY/FCV/PCV).
- Archetype: skid control (heat trace and Modbus gateway are extras).
- Platform: 5069-L330ER CompactLogix, 17 slots: S1-S6 5069-IB16 (6 DI cards, 96 DI), S7-S10 5069-OB16 (4 DO cards,
  64 DO), S11-S15 5069-IF8 (5 AI cards; S15 labelled HART), S16-S17 5069-OF8 (2 AO). BOM lists 17 RTB18 + 1 RTB64.
  Red Lion G15C0000 15" HMI (HMI1) in a TAS "DEFENDER" hood (THD-1214), Red Lion SL-8ES-1 8-port switch (ESW1), Moxa
  TBL-UC8112-A-US Tosibox LTE radio (RAD1, 192.168.10.x subnet, GPS antenna "not used", Moxa MGate "future").
  Modbus: TS:MB485 terminals, four fused 485 ports to Profire PF2100 and customer plant, HMI serial.
- Enclosure / backplane: Hoffman A604812LP floor-mount Type 12, 60x48x12, 3-point latch; subpanel A60P48 56x44.
  Antenna on top, light on door top, E-stop with Eaton yellow half shroud, ZIPPORT RJ45 port on door. Enclosure heater
  HDM3-N 0020 100W mounted on the left side (ENC left view, item 6). Floor stand with legs.
- Power: 120VAC 50A from customer into TS:PWR IN (10-pole). CB1 15A, CB2 15A. CB3/CB4 5A feed two Puls CP20.241
  (24V 20A) PWS1/PWS2 into Puls YR4.242 redundancy module RM1 (C1D2) into UPS1 Puls UB40.241 (40A), battery BATT1
  UZK24.122 12Ah. CB5 7.5A to the Profire in-line heater (TS:ILH). CB6 20A = DO relay power (via E-stop PB1). CB7 15A
  control power. CB200-203 15A heat trace circuits, each switched by a contactor. TS:120V DIST fused 3A/5A for panel loads.
- Sheet set: CVR TOC SYM TAS BOM PLA ENC CUT SUB RACK COM TSLV0 TSLV1 1000 2000 2001 2002 4000-4011 5000-5007
  6000-6009 7000-7003 9000. (TOC lists 6000-6007, 7000-7001, 8000-8001, 9000: does not match the sheets.)
- Drawing-name scheme: `TAS-SKID-W245896-ECU005-<SHEET>` (e.g. TAS-SKID-W245896-ECU005-SUB, ...-4000, ...-TSLV0).
  Five fields: creator TAS, a type word SKID, job W245896, unit ECU005, then the sheet code. Ours is
  `TAS-W<job>-<PANEL>-<SHEET>` (Arkema: TAS-W245139-PLCPNL-CVR). So SKID is an
  added "package type" segment, and ECU005 is the panel/unit (our <PANEL>) with job moved ahead of it. Sheet 2's own
  legend defines the pattern as `TAS-PNL-LOC-SH00` (A creator, B panel type, C location, D sheet group, E sequence) and
  its panel-type list (PLC, RIO, RTU, JB, PWR, VFD, SFST, SPEC, COMM, MCC, BATT) has no SKID. So SKID breaks the TAS
  legend. The sheet-code list in the legend shows `TSLVx` 120AC strips, `TSDCx` 24VDC strips, `TS40x`-`TS70x` I/O strips;
  this package uses TSLV0/TSLV1 for strip details that cover all strips (DC and I/O too).
- Wire numbering: sheet+line. 100017 (sheet 1000 line 17, 120VAC line), 200114 (sheet 2001 line 14, +24VDC to DI card),
  500722 (sheet 5007 line 22, DO CH12 heat trace relay CR60). Neutral/0V takes A: 200114A style; 100017A neutral.
  Wire tags carry gauge and colour: 14AWG:BLU +24V, 14AWG:WHT/BLU 0V, 14AWG:RED/BLK/WHT AC, 18AWG:BRN DI signal, 18AWG:TAN
  DO coil, 18AWG:WHT AI. 900107/900107A for the Modbus pair.
  Fuse tags: FU4000-FU4095 (DI, group number + sequence, 1A), FU6000.. AI, FU7000.. AO (these AO fuses are on a
  GND/AO strip), FU8000-8007 (HART AI), FU9000-9003 (485), FU1000-1003 (120V), FU2000-2007 (24V DIST), FU1..FU18 on 24V strips.
  Relay tags: CR0-CR63 across the four DO cards (continuing sequence, as our DRW-010), plus CR200-203 for the heat-trace
  contactors. CB tags: CB1-7, CB200-203. Terminal strips: TS:R0S1 .. TS:R0S17, TS:24V DIST, TS:DO POWER, TS:ILH,
  TS:HEAT/TS:HT, TS:DRAIN 1 HT, TS:MB 485, TS:PWR IN, TS:120V DIST. Devices: PWS1, PWS2, RM1, UPS1, BATT1, HMI1, ESW1,
  RAD1, PB1, WLT1, HTR1, GND1, TC1 (panel temp), TT1 (signal conditioner).
- Layout (SUB, sheet 9): measured with generator/sample_pass.py at k = 9.0 pt/in (drawing scale 1/8" = 1"; check: the
  drawn rails 32.13" and 39.50" labels measure 32.1 and 39.5, side ducts 2.25 and cross ducts 3.25 as labelled). Duct
  frame: 1x4 across the top, 2x4 down both sides and under the power row, 3x4 under the rack and between columns.
  Rows: (1) power row top: TS:PWR IN, GND1, CB1-4, TS:120V DIST, PWS1, PWS2, RM1, UPS1, ESW1, RAD1, then BATT1 + 12Ah
  battery in a bracket at the right; rail 28.4 in, 92% full; (2) one rack rail 39.5 in, 91% full with 18-slot rack and
  the TS:ILH/CB5 and DC DIST parts, no spare; (3) under the 3x4 duct, four terminal columns. Column rails 32.1 in:
  col 1 DI TS:R0S1-S6 (82% full, 5.5 in free), col 2 DO TS:R0S7-S10 (relays then terminals, 78%, 6.9 in free),
  col 3 AI S11-S16 and AO S17 and MB485 (68%, 3.5 in free), col 4 heat trace drains and HART/MB (48%, 16.5 in free).
  Spare: rack rail none; columns 3 to 16 in. Order follows slot order, DI left, analog right (agrees LAY-014).
- Point wiring typicals beyond our four:
  - DI to a dry contact from field, fused 1A at a per-point fuse terminal (matches DI-DRY). PB1 pull E-stop wired to CH01.
  - DO drives a relay coil; the contact does the work. Heat trace is two stage: DO CH12-15 -> Ex relay CR60-63 (24V) ->
    Finder 66-series contactor coil CR200-203 -> 120VAC through CB200-203 (15A) to TS:HT heater terminals with a GND
    terminal per circuit (sheet 37). The 66.82 contactors carry no C1D2 marking in the BOM.
  - Panel heater and remote E-stop each on a DO relay (CR59, CR58). "RELAY USED FOR PANEL HEATER" note 2 sheet 37.
  - AI 2-wire fused loop (FU6000 1A), shield drain to a GND terminal per channel (SHLD on the card, grounded at the
    strip), 3 to 5 transmitters per sheet.
  - Thermocouple/RTD panel temp TC1: Honeywell HEL-705 RTD -> Prosense SC6-7102 conditioner (loop powered, C1D2) -> AI
    CH06 on S15 (sheet 47).
  - Modbus RS485: four 4-wire ports (0V, S+, S-, GND) each with a 1A fuse, to PF2100, a customer plant system, HMI,
    a future Moxa M-GATE (sheet 52).
- Agrees with our standards: DRW-008 wire numbers by sheet+line with A for 0V; DRW-009 one fused circuit per card on
  the 24V sheets (2000-2002); DRW-010 relay tags continue across DO cards; LAY-005/006 power left, rack next, comms right
  (modified: comms on the power row, not by the rack); LAY-010/011 duct frame; LAY-013/014 columns and slot order;
  DRW-005 "ALLEN BRADLEY" on card faces; DRW-006 rail lengths labelled (32.13", 39.50", 54.75").
- Departs from our standards: DRW-009 the DI fuses are per-point terminals (HESI-LED) not a branch from the 24V DIST bus;
  heat trace relay chain is two-stage; LAY-006 no spare rail beside the rack (rack rail 91% full); LAY-007 the rack
  rail is shared with DC distribution; 18 slots on one rail without a separate rail. Fuse rating is outside the fuse
  (DRW-001).
- What C1D2 changes here (what is on the drawings and the BOM):
  - Rated parts, flagged in the BOM descriptions: Banner HLS27DW0285C enclosure light "C1D2" (item 4); Prosense SC6-7102
    "C1D2" (7); Puls YR4.242 redundancy module "C1D2" (14); Moxa TBL-UC8112-A-US radio "DINRAIL MOUNT C1D2" (30);
    Phoenix hydraulic-magnetic breakers 2907194/95/97/99 "120VAC/50VDC ... C1D2" (items 32-35) in place of the usual
    thermal-magnetic; Phoenix relay "PLC-RSC-24DC/21/EX ... CLASS I, DIV II" 2909524 x64 (36), the DO interposing relay;
    the enclosure heater Intertec HDM3-N 0020 "C1D1, T3 TEMPERATURE CLASS" (6) is rated above Div 2 and carries a
    temperature class. Parts with no marking in the BOM: the 5069 controller and cards, Puls CP20 and UB40, Red Lion G15
    HMI and SL-8ES-1 switch, the E-stop, Finder relays, all terminal blocks and fuses. Whether they are Div 2 rated is
    not stated on any sheet; check against the part library's rating column.
  - Enclosure: Type 12 mild steel. No Type 7/Type 4X-EX, no purge and pressurisation unit, no pressure switch, no purge
    sheet. A purge system is not part of the package.
  - Barriers/isolation: none. No IS barriers, zener or galvanic isolators on any I/O sheet. The legend defines "SI
    signal isolator" and "RM redundancy module (diode)" symbols but no SI is drawn. Heat trace 120VAC runs through
    contactors in the panel.
  - Isolated rails: sheet 9 DRAWING NOTES: "1. ALL ISOLATED DINRAIL TO BE BONDED TO ISOGND1. (ALL I/O)". So the I/O
    terminal rails (the four vertical columns) are meant to sit isolated from the subpanel and bonded to a separate
    isolated ground bar ISOGND1. ISOGND1 appears nowhere else (no BOM item, no ground diagram); only GND1 (Eaton GBK10
    ground bar, item 15) is drawn. Each analog channel has its own GND terminal for shield drain.
  - Notes: sheet 4 (TAS Project Guidelines) is the generic TAS set with no classification wording; the conduit section
    that Arkema has is removed. It still says "ALL NEW 24VDC POWERED RELAY AND SOLENOID DEVICES SHALL HAVE SUPPRESSION
    DIODES ACROSS THE COILS" (instrumentation 4) and refers to "SHEET 1102" for a wiring colour chart that does not exist
    in this set (sheet 3 SYM holds the symbols).
  - Nameplates: sheet 6 PLA NAMEPLATE SCHEDULE lists 54 plates (A-BB): MAIN PLC / CONTROL PANEL (door), E-STOP, and 52
    Phoenix-marker items (TS:R0S1.., CB1.., UPS1, GND1, RACK0, ESW1, RAD1, RM1 ...). Nothing like "WARNING - DO NOT OPEN
    WHEN ENERGISED / CLASS I DIV 2" appears. The PLA legend says plates are acrylic, black on white, 0.125 in minimum.
  - Temperature class T3 on the heater: the drawing has no area T-code anywhere else.
- Notable design choices, drafting errors:
  - Name/ID errors: drawing names say W245896, every title block says W246896; sheet 2 (TOC) carries the name -9000 in
    its title block, copy of the last sheet; TOC row numbers 46-52 do not match the sheets (46/47 are named 6008/6009, 48-51
    are 7000-7003, TOC calls them 7000/7001/8000/8001/9000); sheet 47 title says HART but carries 6009.
  - BOM: item 37 Finder 668290240003 has no description; item numbers skip (11, 21, 28, 54).
  - Sheet 12 (TSLV0) labels DI fuses 4010 onward as 1/4A, but sheets 18-29 and the BOM (158 GMC-1-R 1A fuses, no 1/4A) are 1A.
  - Thermocouple tag TT1 for the SC6 conditioner reuses the TT-nnn instrument family.
  - AO card S17 is all SPARE on sheets 50-51; its strip still carries fuses FU7008-7015.
  - Cascaded relay for each heat trace circuit; both relay stages tagged CRnn so tag counts reach CR200-203.

## W245139 Arkema Houston Plant MSA Controller Panel and Service.pdf
- Customer / site / panel / job no: Techstar for Arkema, Houston plant; "MSA CONTROLLER PANEL"; job W245139; PO 2100003945.
  Drawing prefix TAS-W245139-PLCPNL. Rev A 7/18/2024 (JR, JN), "ISSUED FOR AS BUILT"; some sheets are marked PRELIMINARY or
  ISSUED FOR CONSTRUCTION in the title block while rev A reads As Built (mixed status stamps). 14 sheets.
- Function: small alarm/monitor controller: 4 pairs of 3-wire AI, 8 DI, 4 relays driving red/green strobes and a horn;
  fibre converters for two conveyors (COM sheet shows ETH SW, HMI, PLC, CONV 1, CONV 2).
- Archetype: other: small alarm controller panel (Micro800), nearest main PLC panel/CTB.
- Platform: Allen-Bradley Micro820 2080-LC20-20QWB (R0/S0: 12 DI, 4 configurable analog in, 7 relay out, 1 AO) plus 2 x
  2080-IF4 (4-ch current AI, shown as R0/S1 with 4 channels). Red Lion G15C0000 HMI, Phoenix FL SWITCH 1005NT switch, two
  IPOLEX bidi SFP media converters with 30 m LC jumpers. 4 x A-B 1489-M1C100 120VAC 10A breakers (CB1 shown 10A).
- Enclosure / backplane: Hoffman CSD243010 wall-mount Type 4/12, 24x30x10, panel CP3024 (28.2x22.2), 2x3 wireway. Beacon and
  horn mounted on top of the enclosure through conduit entry, 6 in from each side (ENC sheet, 15 in centre), the HMI door cut out.
- Power: 120VAC incoming TS:INCOMING 120VAC, CB1 10A, GFCI receptacle REC1 (EM-DUO/120/15/GFI), PWS1 Puls CP20.241 24V 20A;
  7 relays Phoenix 2909528 (BOM description repeats the part number only). 24V DIST FU1-FU8: controller, HMI, switch, DI,
  DO, AI, AI, solenoid.
- Sheet set: CVR TOC SYM TAS ENC BOM COM 1000 2000 4000 5000 5001 6000 6001. No SUB, RACK, TSLV or PLA sheets: the BOM sheet
  carries the panel picture (balloons A-T) and the ENC sheet is the only dimensioned layout. TOC is a two-column drawing
  number / description table.
- Drawing-name scheme: `TAS-W245139-PLCPNL-<SHEET>`: our TAS-W<job>-<PANEL>-<SHEET> form; PLCPNL is the panel (not the
  legend's PNL type plus LOC). Sheet 4 TAS and 3 SYM sheets are the generic set (legend `TAS-PNL-LOC-SH00` repeated).
- Wire numbering: sheet+line, 6 digits. 100007 (120V line sheet 1000 line 7), 200012 (24V), 400010 (DI signal, 18AWG:BRN),
  500008 (DO coil, 18AWG:TAN), 600008 (AI signal, 18AWG:WHT), 200014B (GND). A suffix for 0V/neutral: 100007A.
  Fuses FU1-FU8 (24V DIST), FU4000-4007 (DI), FU5000-5006 (120V outputs), FU6000-6003 (AI). Relays RLY0-RLY3 (not CRnn).
  Terminals TS:R0S0DI, TS:R0S1AI, TS:24VDC DIST., TS:120VAC OUTPUTS, TS:INCOMING 120VAC. Devices REC1, PWS1, LT1-LT7, GND1/GND2.
- Layout: no SUB sheet. From the BOM picture: two DIN rails (top: breakers, supply, terminals, controller with two IF4s, two
  SFP converters; bottom: terminal blocks, relays, switch, GFCI), 2x3 wireway between. Not measured (no scaled sheet).
- Point wiring typicals beyond our four:
  - DO 120VAC: controller relay output -> RLYn coil (24V) -> NO contact drives red/green strobe LTn through a 5x20 fuse
    terminal (FU5000-5006), neutral to TS:NEUT; the NC contact feeds the second colour (RLY0 NO=red LT1, NC=green LT2).
  - AI 3-wire powered: +24V fused FU6000 (1/4A), 0V, signal S to a 2080-IF4 channel (C0..C3 with common), shield to a GND
    terminal (sheet 13).
  - DI dry contact fused FU4000 to controller input, common to 0V (sheet 10).
  - HMI on 24V, switch on 24V, GFCI REC1 from the 120VAC bus (sheet 8, no separate GFCI breaker).
- Agrees with our standards: DRW-008 wire numbers by sheet+line with A for 0V; DRW-010 relay numbering across the panel
  (RLY0-3 only on one card); LAY-004 groups named by marker (TS:...); DRW-005 N/A (cards drawn as AB with catalog).
- Departs from our standards: no SUB/RACK/PLA/TSDC sheets (14-sheet short form); 120VAC outputs through relays (our
  DO-RELAY expects 24V field); RLYn tags instead of CRn; fuse ratings not inside the fuse body (DRW-001); rack-slot
  naming R0/S0 and R0/S1 for a Micro800 plugin module.
- What C1D2 changes here:
  - Panel itself: not marked. BOM has Type 4/12 enclosure, general-purpose Puls CP20.241, 1489-M1C100 (thermal-magnetic,
    no rating text), Phoenix relays 2909528 and terminals with no rating text, Red Lion G15, FL SWITCH. No purge, no barriers,
    no isolated rail, no hazardous nameplate. The 2080 Micro800 is not described as rated.
  - Field devices carry the rating: items L and M "Strobe, Class I, Div 2, Group A,B,C,D. Red/Amber, 120 vac, pipe mount"
    (SignalGuys 490S-120R-T, 490S-120A-T); item K horn (SignalGuys 874-N5) "Indoor Horn ... indoor mount". Mounting the Div 2
    strobes to the top of a general-purpose enclosure implies the panel sits in a safe or unclassified area or just outside the
    boundary; the drawing does not say.
  - Sheet 4 conduit notes (copied from a customer plant spec) bring Div 2: item 5 "DRAINAGE PROVISIONS SHALL BE MADE IN THE
    BOTTOM OF ALL PULL BOXES AND JUNCTION BOXES IN GENERAL PURPOSE AND DIV 2 AREAS"; item 17 "CONDUIT UNION SHALL BE INSTALLED
    BETWEEN A SEAL FITTINGS AND EQUIPMENT"; item 20 "LFME SHALL BE USED IN GENERAL PURPOSE AND CLASS 1 DIVISION 2 AREAS.
    LISTED AND APPROVED FLEXIBLE CONDUIT SHALL BE USED IN CLASS 1 DIVISION 1 AREAS." Item 7 sealing fittings "SHALL NOT BE
    FILLED WITH COMPOUND UNTIL ALL TEST ARE SUCCESSFULLY COMPLETED". These are installation notes, not panel changes.
  - The beacons and horn enter the enclosure top (ENC sheet), while sheet 4 note 6 says "IN OUTDOOR LOCATIONS CONDUIT SHALL ENTER
    EQUIPMENT FROM THE BOTTOM OR SIDE. TOP ENTRY IN NOT ALLOWED." (device hubs vs conduit; worth a look).
- Notable design choices, drafting errors:
  - BOM item G: 7 x Phoenix 2909528, description is just "2909528"; item J part number shows as 3.30124E+13 (spreadsheet
    mangling of the Harting part).
  - Sheet 5 (ENC) title block says PRELIMINARY while rev A text says issued for as built; sheet 6 AS-BUILT; sheet 7 ISSUED FOR CONSTRUCTION.
  - Notes: "SHEET 1102" colour chart again referenced; 1100-series sheet absent.
  - 2080-IF4 channel numbering drawn R0/S1 with terminals B2-B6, A1-A6 not in numeric order.

## Across these packages
- C1D2 is carried by part choice and a rating word in the BOM, not by sheets. The ECU panel marks 8 part families with C1D2
  (enclosure light, signal conditioner, redundancy module, radio, four hydraulic-magnetic breaker ratings, Ex relay) and one C1D1
  heater with a T-class; both drawing sets draw no purge, no IS barriers and no Div 2 boundary sheet.
- What does change in the drawings for C1D2 in these samples: (1) the part itself, from the generic: Phoenix hydraulic-
  magnetic breaker 2907194-99 instead of 1489 thermal-magnetic; PLC-RSC-24DC/21/EX instead of PLC-RSC-24DC/21; Banner light;
  rated radio and redundancy module; (2) AC-switched loads (heat trace, strobe lights) go through relay contacts and not
  directly from I/O; (3) a note on isolated DIN rails bonded to a dedicated ground; (4) conduit/seal notes in the general
  notes when the customer spec supplies them; (5) a nameplate sheet (PLA) exists but has no hazard nameplate. No sample here
  shows a purge unit or barrier; the Titan "NO PURGE C1D2" panel is the better reference for that.
- Guideline candidates: (a) C1D2 profile = swap each BOM item for its rated equivalent via a rating column in
  Library/Parts.xlsx (relay, breaker, radio, redundancy, light), flag every unmarked part for review; (b) add a
  "classification" drawing note (area, group, T-class) the samples lack; add an isolated I/O rail and ISOGND bar to the part
  list and subpanel when the note appears, since the sample note refers to a bar that is never drawn; (c) hazard nameplate
  to the PLA sheet; (d) heater and any AC load switched through a rated relay.
- Naming: ECU uses TAS-SKID-<job>-<unit>-<sheet>, Arkema our standard TAS-W<job>-<PANEL>-<SHEET>; the TAS legend (sheet 2)
  pattern TAS-PNL-LOC-SH00 matches neither exactly. The generator's Drawing Prefix column handles both; the legend sheet
  should be updated if SKID is to stay. The job number also differs between name and title block in ECU (W245896/W246896);
  have the generator draw both from one Project field.
- Sheet-count conventions: ECU is a full 52-sheet set (every card a sheet pair, 16-point cards use two sheets), Arkema is
  14 sheets (no SUB, RACK, strip details). Our generator's full set matches the ECU set.
- Both TAS legends carry the stale "SHEET 1102" reference and the non-matching sheet-code list (TSLVx for all strips).
