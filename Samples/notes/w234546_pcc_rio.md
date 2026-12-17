## TAS-VFDPLC-W234546-PCC - Copy.pdf
Read rendered (all wiring, SUB, ENC, SYM, TSHV, TSLV, COM, RACK) and from text. Sheets are not rotated (rotation 0). SUB measured at k = 6.75 pt/in (the 0 and 68 ordinate dimensions, 459 pt apart); sample_pass run at 6.72.

- Customer / site / panel / job no: SPM Oil and Gas (A Caterpillar Company), Production Test Stand, "PCC- POWER FEED, PLC AND MOTOR CONTROL PANEL", door nameplate "PRODUCTION TEST STAND 1 / PTS1 VFD PLC"; TAS W234546, customer no. UJ-22-014. Rev A 03/22/2024 DESIGN (GDH, approved JWW), Rev B 07/31/2024 AS-BUILT. 35 sheets.
- Function: 480VAC service entrance and distribution for the test stand: 1200A main disconnect, feeders to two pressure test stands (480V and 120V), 14 motor branches (12 across-the-line, 2 on VFDs), a 15kVA transformer for 120V, power metering, and the PLC that runs the motors.
- Archetype: other: power distribution plus starter/VFD plus main PLC panel in one (TOC legend would call it VFD/PWR/MCC; drawing prefix TAS-VFDPLC).
- Platform: 5069-L330ER R0/S0; S1 5069-IB16, S2 IB16, S3 5069-OB16, S4 OB16, S5 5069-IF8, S6 5069-OF8, S7 IB16, S8 IF8 (RACK, I/O sheets), 5069-ECR, 8 RTB18 + 1 RTB64. Antaira LMX-1202M-SFP (ESW1), 1420-V2A-ENT PowerMonitor 500, Macromatic PAP480 phase monitor on 70169-D socket, 3x ACUAMP ACTR2000-42L-S (0-2000A, 4-20mA). COM also draws CONV1 and a fiber patch panel FOPP ("FDX 20 series"): neither is on the BOM.
- Enclosure / backplane: Hoffman A72CPX7218LPFTCG two-door free-standing Type 12 with disconnect provision, 72 1/2 W x 72 H x 18 1/8 D, 87 in to floor on its stand; A72P72 subpanel drawn 68 x 68. Delta-T DI-02A-126-12-J4 2000 BTU/h A/C on the left side wall; XF1 Eaton S20N11S15N 15kVA mounted outside on the right side on Unistrut (ENC note 1, 0002 "EXTERNAL MOUNTED"). Not hazardous-area, but relays are 2909524 PLC-RSC-24DC/21/EX.
- Power: 480VAC 1200A 3-phase, (3) 600 kcmil per phase, to DISC1 140G-N6S3-E12 (N frame, 140G-N-TLA33 lugs, 140G-N-FCX04 cable operator), GNDLUG1 ILSCO PB2-600-2N; through CT1-CT3 to PDB2 Marathon 1353605 (test stand feeders) and PDB1 Edison PB5123 (motor branches, meters, transformer). CBXF 1489-M2C400 40A 2P to XF1 480 to 240/120; secondary (2) 2AWG to the 120V bus: CB:PTS1, CB:PTS2 (test stand 120V), CB1 1489-M1C300 30A 120V main on 1000, then CB2 5A GFCI REC1, CB3 7A A/C, TS:1 FU1-FU3 spare, CB4 and CB5 10A to PWS1 and PWS2 1606-XLB480E (20A each), into RM1 1606-XLSRED40, CB6 to the 24VDC bus (2000), TS:2 FU1-FU22.
- Sheet set: CVR TOC SYM TAS BOM PLA ENC CUT SUB RACK COM TSHV TSLV 0000 0001 0002 1000 2000 2001 4000-4005 5000-5003 6000-6003 7000 7001.
- Wire numbering: sheet+line. 480V labels carry phase and colour: L1-BRN-000021, L2-ORG-000053A (load side of the MCP), T1-BRN-000051 (load side of the contactor); 120V and 24V plain: 100019, 200002A, 200154A; I/O points by address R00:S03:CH00 on the card side. Fuse tags restart on each strip: FU1-FU3 on TS:1, TS:PM1 and TS:PM2, FU1-FU22 on TS:2; I/O fuses carry no FU tag (TS:R0S1 and the terminal number). Relays CR1-CR32 across S3 and S4; E-stop relay CR101; strips TS:1, TS:2, TS:CT, TS:ESD, TS:PM1, TS:PM2, TS:XF, TS:PTS1, TS:PTS2, TS:M1-TS:M14, TS:R0S1-TS:R0S8; breakers CB1-CB7, CBXF, CB:PTS1, CB:PTS2.
- Layout (SUB, 1/8" = 1" printed; k 6.75): left third (0 to 22 in) is a duct-framed control area: 2x4 sides, top and between rows; four rows 8.6 to 9.0 in between ducts: (1) TS:1 120VAC dist with CB1-CB5 and FU1-FU3, then TS:CT and CT1-CT3 (96% used); (2) PWS1, PWS2, RM1, GND1 ground bar (58%); (3) TS:2 with CB6, CB7 and 22 fused terminals, TS:ESD, CR101, ESW1 (96%); (4) RACK 0 (83%). Under them two terminal columns (rails 21.12", one 2x4 between): right column TS:R0S1, R0S2 (DI), R0S3, R0S4 (DO, relays only); left column TS:R0S5 (AI), R0S6 (AO), R0S8 (AI), R0S7 (DI); ISOGND1 bar between. Rails labelled 17.47" and 21.12", ducts 65.75" and 44.75". Power area: DISC1 centre (22 to 35 5/8 in) with GNDLUG1 and MCP1 above, PDB1 mid, PDB2 low; VFD3 and VFD4 top right; three vertical rails (MCP2-MCP14 turned 90 deg, 43.7 in; MC1-MC14 with PM1 and TS:XF, TS:PTS1, TS:PTS2 at the foot, 44.9 in; TS:M1-TS:M14, 44.9 in), 2x4 and 3x4 grey "(480VAC)" ducts between, a 1x3 white duct beside each.
- Point wiring typicals not ours: DO to contactor coil (5002, 5003); DO to VFD run input (5002); contactor and VFD relay contacts as DI (4003, 4004); E-stop chain status taps (2001 to 4002, 4003); universal 2/3/4-wire AI (6000-6003); AO fused in the + leg (7000, 7001). Details in the sections below.
- Agrees with our standards: LAY-002, LAY-004 (marker per strip, TS: names), LAY-007 (rack on its own row), LAY-013, LAY-015 (strips of a kind butted), DRW-001 (rating inside the fuse body), DRW-003 (descriptions beside the card on DI/DO), DRW-005 (AB and catalog on RACK and SUB faces), DRW-006 (rail lengths on a PLC panel SUB), DRW-008 (sheet+line, A suffix, to/from), DRW-009 in part (controller MOD/SA PWR on FU2/FU3, a fused circuit per card in slot order, AO none), DRW-010 (CR1-CR32 run on), DRW-017 (line numbers both halves on 0000-2001).
- Departs from our standards: LAY-005 (power, supplies, 24V dist and rack each on their own row, not one top rail); LAY-012 (rows 8.6 to 9.0 in between ducts, not 6 to 7); LAY-014 (DI and DO in the right column, analog left, S7 DI after S8 AI); DRW-007 (left, front, right views; no top view); DRW-009 (DO strips have no field terminals: relays drive in-panel coils; AI channels carry a second, 1A device-power fuse); fuse tags not unique (FU1 on four strips).
- Notable: one motor index ties Mn, MCPn, MCn or VFDn and TS:Mn; every device has a Phoenix UC-EMLP marker (PLA, 60x15 for big parts, 20x8 small); grey duct for 480V, white for the rest (SUB note 1); all I/O on isolated DIN rail bonded to ISOGND1 on isolation standoffs (SUB note 2, ISOGND1 12-term bar, 1000).
- Drafting slips: listed under section 6.

### 1. Power and motor circuits (PCC)
- Service and main disconnect (0000 lines 01-04): bracket "480VAC, 1200A, FROM CUSTOMER (3) 600 KCMIL PER PHASE" to DISC1 1200A (ganged 3-pole disconnect, 140G-N6S3-E12), ground to GNDLUG1 600KCMIL (dashed). Out L1-BRN-000004, L2-ORG-000004A, L3-YEL-000004A (A on two phases of one line). Notes 1 and 2: two 600 kcmil per phase through the CTs to PDB2, two 250 kcmil per phase through the CTs to PDB1. CT1-CT3 sit on the phases (lines 12-17).
- Feeders to equipment (0000 lines 19-32): PDB2 "LINE SIDE (2) #2-600 KCMIL, BRANCH (4) #6-350KCMIL" to "TO PRESSURE TEST STAND 1 / PTS1 L1 480VAC (2)250 KCMIL", same for PTS2; no branch protection drawn on these taps. PDB1 "LINE SIDE (2) #3-300 KCMIL, BRANCH (12) #14-4 AWG" feeds everything else; 0001 and 0002 note "EACH 12AWG BRANCH CIRCUIT IS DOUBLE LANDED ON PDB1".
- Across-the-line motor branch (0000 MCP1/MC1/M1, MCP2/MC2/M2, MCP5/MC5/M5; 0001 MCP6-MCP13): MCPn box (per pole: circle, breaker arc, circle, thermal element, circle; L1-L3 in, T1-T3 out, rating in the third pole) then MCn power contacts (3 NO with dashed link, L1/T1 labels, coil xref and rating under: "500213 85A"), then TS:Mn T1, T2, T3 terminals, dashed to the motor circle (HP inside), dashed ground from the motor to TS:Mn GND. Motor text: tag, service, voltage, FLC ("M2 MAIN LUBE TANK RECIRCULATION PUMP 480V 27A FLC"). Ratings: MCP1 140G-G2C3-C70 70A MCCB with MC1 100-C85EJ10 85A, 6AWG, M1 "40? HP" 52A FLC; MCP2 140MT-D9E-C36 36A with MC2 100-C37EJ10, 10AWG, 20HP 27A; MCP5 140MT-C3E-C20 with MC5 100-C16EJ10 16A, 10HP 14A, 10AWG; MCP6-MCP9 140MT-C3E-C16 16A with 100-C12EJ10 12A, 7.5HP 11A, 12AWG; MCP10-MCP12 140MT-C3E-B63 6.3A with 100-C09EJ10 9A, 5HP 7.6A and 3HP 4.8A, 12AWG; MCP13 140MT-C3E-C10 10A with 9A, 3HP 4.8A. No separate overload relays anywhere: the MPCB is the overload. M1 sits on a 70A MCCB (BOM "THERMAL MAGNETIC, 140G G-FRAME"), drawn with the same thermal symbol: as built it has no motor overload sized to 52A FLC (inferred from the BOM; worth a check).
- VFD branch (0000 MCP3/VFD3/M3, MCP4/VFD4/M4): MCPn 140MT-C3E-C25 25A to VFDn box "LS ELECTRIC LSLV0150H100-4COFN 33A" R(L1), S(L2), T(L3) in, U, V, W out, 10AWG both sides, to TS:Mn and a 15HP 21A FLC motor. No line reactor, no output filter, no bypass, no STO, no Ethernet to the drive. SUB note 5 "VFD'S PROVIDED BY CUSTOMER" though BOM item 64 lists two. Under the drive the xref list of every line it appears on: "400329,400413,500221,600325,700126".
- Single-phase motor (0002 MCP14/MC14/M14): 120V from the XF1 secondary through 3-pole MCP14 140MT-C3E-C20 (20A) and MC14 100-C23EJ10 (23A): the hot runs through poles 1 and 2 in series (jumper 000271C back into L2), the neutral through pole 3; TS:M14 terminals numbered 1-4 (not T1-T3); M14 1HP 120V 16A FLC, 12AWG.
- Transformer (0002 lines 249-268): CBXF 40A 2-pole (dashed tie) on L1 and L3, 8AWG, to XF1 "240V/120V SECONDARY, 240/480V PRIMARY, 15KVA, 125A SECONDARY" in a dashed box "EXTERNAL MOUNTED", H1-H4 primary with links, X1-X4 secondary; secondary 000259, 000259A "(2) 2AWG" to the 120VAC bus "to 100001" and N. Then the 120V feeders CB:PTS1 and CB:PTS2 (each 35A on 0002) with N and GND terminals on TS:PTS1, TS:PTS2. Not a control power transformer in the usual sense: the PLC 120V comes off this lighting transformer.
- Metering (0002): PM1 drawn as a circle with pins 3, 4, 5 fed from TS:PM1 FU1-FU3 2A Class CC fused terminals (3048580 UK 10,3-CC HESI N, KTK-R-2), "POWER MONITORING RELAY"; PM2 box 1420-V2A-ENT, L1-L3 via TS:PM2 FU1-FU3 5A (KTK-R-5), S1/S2 per phase from the CTs ("from 000013 CT1-", "to 200132 CT1 0V"). The CTs are 24V-powered 4-20mA transducers (2001 FU20-FU22 1A "CURRENT TRANSFORMER CT1") whose loop runs through PM2's S1-S2 and back to TS:2 0V. Whether a PowerMonitor 500 current input takes a 4-20mA loop is a question for the designer (inferred, not checked against the 1420 manual).
- 120VAC circuits (1000): vertical bus from "from 000287", CB1 30A (vertical breaker), branches drawn horizontally: CB2 5A to REC1 GFCI (H, N, G; "COMPUTER USE ONLY"), CB3 7A to ACU1 box (120VAC, N, GND), TS:1 FU1-FU3 fused spares; neutrals return to TS:1 2-6 on the N bus. GND1 "EQUIPMENT GROUND 10 POLE" to customer ground; ISOGND1 "ISOLATION GROUND 12 TERM" to "ISO GND SYSTEM". Bus wires 100003A and 100003 8AWG.
- 24VDC (2000): CB4 and CB5 10A, 12AWG to PWS1 and PWS2 (120VAC, N, GND; +24VDC, 0V 20A, 8AWG out) to RM1 INPUT 1 and INPUT 2, OUTPUT + through CB6 (drawn 40A) to the bus 200026 6AWG, 0V 200026B 6AWG. Devices on 2001: ESW1 fed twice (FU18 to pin 2, FU19 to pin 8, 1A each), WLT1 and WLT2 through door switches DSW1, DSW2 (1/4A), LT1 red from a PM contact (FU14 1A).
- Control tie-in (5002, 5003, 4003, 4004, 6003, 7001, 2001): DO card output to CRn coil A1-A2 to 0V; CRn contact 11-14 from +24V through the E-stop relay contact CR101 11-14 (200154) to the contactor coil MCn A1-A2 to 0V (coil circle carries the contactor rating, "85A"; xref "000037,000039,000041,400405" = the three power contacts and the aux contact). Aux contact MCn 13-14 back to a DI ("MARLEY CHILLER COOLING SYSTEM MOTOR RUN STATUS"). VFD: CR21 contact to VFD3 P1, return CM ("RUN PERMISSIVE"); fault relay A1-B1 and run relay A2-C2 to DIs; speed reference AO to VFD "VR" and "CM" ("SPEED SETTING"); speed feedback from VFD "AO1" with a "24V" tab, drawn as a loop-powered 2-wire device on a 1/4A fused terminal. On LS drives VR is the potentiometer supply output, not an input (from memory, not checked): check the AO landing. HOA: none. Safety: E-stop chain (below) removes the +24V to every motor-run contact; no STO.
- E-stop (2001 right): FU17 +24V "TO E-STOP CONTROL LOGIC" to TS:ESD 1, PB1 (NC, mushroom), TS:ESD 2, then field E-STOP 1-6 NC contacts in series (dashed), through TS:ESD 3-14, to CR101 coil (A1-A2, "10A") to 0V; each node "to 4002xx E-STOP1 STATUS" into a DI. BOM item 116 for it is 700S-P1020A1 "120VAC COIL" while it is drawn on 24VDC (check).
- Not present: soft starter, line reactor, output filter, bypass, surge protection, heater, fan (the A/C is the only cooling).

### 2. Analog and other input kinds (PCC)
- Universal AI channel (6000-6003, TSLV TS:R0S5): each 5069-IF8 channel gets four numbered terminals and a GND: 1/4A fused loop +24V, signal, GND (shield, PE level), 1A fused device power, 0V. Drawn on one card side by side: 2-wire (T1: + to the 1/4A fuse, - to the signal terminal), 3-wire (T10: S to signal, + to the 1A fuse, - to 0V), 4-wire (T12: S+ to signal, P+ to the 1A fuse, S- and P- both to 0V). IN n+ from the signal terminal, IN n- back to the 0V bus (wire 200076A), every channel. Cable to the card is drawn as a twisted, shielded pair (two X crossings, shield ovals); the card's SHLD pin unused. Fuses: 3214321 (UT 4-PE/L/HESILED 24) and 3214366.
- VFD speed feedback (6003 CH06, CH07): drive tabs "24V" and "AO1" on the 2-wire layout (see section 1).
- AO (7000, 7001): 5069-OF8 OUT n+ to a 1/4A fused terminal, OUT n- to its own terminal, shield to a GND terminal per channel; device + and - tabs (T19, T3...); speed commands to VFD VR/CM. Same as AO-FUSED in the backlog.
- CT transducers (0000, 0002, 2001): 4-wire powered from TS:2 (1A), output loop through PM2, terminals TS:CT 1-6 with 2, 4, 6 on 3046223 UT 4-MTD-PE (disconnect to ground). None reach a PLC AI.
- Ethernet devices: 1420-V2A-ENT, ESW1, CONV1 and FOPP (COM, no BOM line), Grace P-R62-K2RF0 interface port (RJ45 plus GFCI) on the door. No RTD, thermocouple, HART, pulse, RS485 or isolators.

### 3. Symbols the generator cannot draw (PCC; looked at rendered)
- Ganged 3-pole disconnect (0000 DISC1): three slanted blades each between an open circle above and below, a dashed horizontal link through them. SYM's "DISCONNECT SWITCH" draws it as three horizontal blades stacked with a vertical dashed link.
- MPCB / MCP box (0000 MCP3, 0001 any): rectangle, per pole circle, breaker arc, circle, circle, thermal element, circle; pole labels L1-L3 and T1-T3; rating at the foot.
- Thermal overload element (SYM; inside every MCP): circle, two facing hooks (a C and a reversed C, like "ɔC"), circle.
- 3-pole contactor power contacts (0000 MC1): three pairs of short parallel bars stacked, vertical dashed link, L/T labels each side, coil xref and rating under.
- Coil with A1/A2 open-circle ends and the contactor rating inside (5002 MC1 "85A", VFD3 "33A" with P1/CM).
- 3-phase motor (0000 M2): circle with "20 HP" inside, three dashed leads converging from the T1-T3 terminals; SYM version: circle with three short lines entering from the left.
- VFD block (0000 VFD3): rectangle, maker and catalog centred, current rating, screw glyphs (circle with diagonal stroke) at R(L1), S(L2), T(L3) left and U, V, W right, xref list under.
- Screw terminal glyph itself (every device box: circle with a diagonal stroke): symbols.screw may already be it; confirm.
- Power distribution block (0000 PDB1 horizontal, PDB2 vertical): rectangle across or along the three phases, one screw glyph per phase, text block beside.
- Ground lug and ground bar (0000 GNDLUG1; 1000 GND1, ISOGND1): narrow vertical rectangle with one or three screw glyphs and a zig-zag break at the foot.
- Equipment ground, vertical (1000 REC1 "GND1 EQUIPMENT", 2000 controller GND): three vertical bars of falling length on a horizontal lead.
- Current transformer (0000 CT1): two semicircular loops on the left of the phase conductor, leads to two circles marked + and -.
- Dual-voltage transformer (0002 XF1): two scalloped coil rows facing across a core line, H1, H3, H2, H4 and X1, X3, X2, X4 with crossed link straps, in a dashed box.
- 2-pole breaker, vertical (0002 CBXF): two breaker arcs side by side on vertical conductors, dashed tie. Vertical single-pole breaker (1000 CB1). The tool draws only the horizontal single-pole one (power.draw_120vac).
- Inline fuse on a fused terminal, horizontal power version (0002 TS:PM1 FU1 2A; 1000 TS:1 FU1): tilted cartridge between two circles; fuse_terminal may cover it with a different strip and no field circle; SYM "FUSED DISCONNECT" is the same shape.
- Phase monitor relay (0002 PM1): circle with pin leads 3, 4, 5 converging, like the motor.
- Multi-terminal device box with labelled terminal boxes (0002 PM2): tall rectangle, screw glyph plus a small labelled rectangle per terminal (L1, L2, L3, S1, S2).
- GFCI receptacle (1000 REC1): rounded box holding a duplex-outlet glyph, H, N, G pins.
- Enclosure light with integral switch (2001 WLT1): rectangle with a switch and three diodes with emission arrows.
- Door switch / toggle switch (2001 DSW1; SYM): circle, slanted line, circle.
- NC contact (2001 E-STOP 1; SYM "RELAY CONTACTS NORMALLY CLOSED"): two bars with a diagonal stroke through.
- Twisted shielded pair (6000 any channel, 7000): two conductors crossing twice (X), shield ovals at each end of the run.
- 3- and 4-wire field device (6000 T10: S, +, -; T12: S+, P+, S-, P-): field_device draws only + and -.
- SYM legend only, not on the wiring sheets: NC and mushroom pushbuttons, 2- and 3-position selectors, push-to-test pilot light, limit (NO, NC, held open, held closed), proximity, level, pressure, temperature, flow and foot switches, four time-delay contacts, solenoid, plain fuse, resistor, diode, analog device, heater, fan, potentiometer, battery, plug/jack, node.

### 4. Layout of non-rail parts (PCC SUB, k 6.75)
- Bolted to the backplane: DISC1 (centre, 22 to 35 5/8 in), MCP1 MCCB (top, right of GNDLUG1), PDB1 (mid; note 4 "PDB1, TO BE MOUNTED ON TOP OF 3D PRINT"), PDB2 (bottom), VFD3 and VFD4 (top right, side by side), GND1 and ISOGND1 bars. On DIN rail but power: MCP2-MCP14 turned 90 deg on a vertical rail, MC1-MC14 on a vertical rail, motor terminals (UT 35 3044225, UT 35-PE 3044241) on a vertical rail.
- VFD clearances: none dimensioned or noted. Measured: drives about 7.0 W x 11.1 H in, about 1.0 in apart, 0.8 to 0.9 in from the 480V ducts each side, about 3.4 in above the 1x3 duct below (47 5/8 ordinate), about 5 in clear to the subpanel's top edge (no duct over them).
- Separation: control area 0 to 22 in, framed by its own 2x4 ducts; 480V area right of it; no barrier. Duct colour separates voltage (note 1: 480VAC grey F2X4LG6, F3X4LG6; others white F2X4WH6, F1X3WH6); a 1x3 white duct beside each grey 480V duct for the 24V coil wiring.
- Grounding: note 3 "REMOVE SUB PANEL PAINT TO ENSURE A STRONG GROUND BOND"; note 2 isolated I/O rail bonded to ISOGND1, isolation standoffs (Eaton ISGRD).
- Door (ENC, CUT): left door E-stop PB1 with half shroud and three 30mm pilot lights (red, amber, green on PLA) above REC1 Graceport; right door PowerMonitor 500 display; disconnect operator handle; warning labels Y4460667 on both doors; "480 VOLTS" and "120 VOLTS" labels top right; WLT1, WLT2 inside top (magnet mount); DSW1, DSW2 at the door split. CUT dimensions every cutout (details A-C, e.g. 3 9/16 square).
- Cooling: one 2000 BTU/h A/C on the left side (ACU2 on ENC). No heat load shown.

### 5. Sheet set and numbering, against the PLC-panel set (PCC)
- New codes: PLA (nameplate and marker schedule, letters A to CU), CUT (door cutouts), COM (Ethernet and fibre diagram, NTS), TSHV (480V terminal details: TS:M1-TS:M14, TS:XF), TSLV (120V, 24V and I/O strips), 0000-0002 "480V POWER DISTRIBUTION WIRING DIAGRAM" (the TOC legend's 00xx "HV WIRING DIAGRAM SHEETS"). The legend also lists TS12x, TS485x, TS40x-TS70x, 90xx HART, NW00x.
- No sheet per drive or motor: each motor branch is a block of about 11 lines (three phases at two-line pitch, the ground) on 0000-0002, four blocks per half sheet; a drive's control points stay on the I/O sheets, tied together by the xref list on each appearance of the drive.
- Tags: motor n gives Mn, MCPn, MCn or VFDn (MC3, MC4 skipped, VFD3, VFD4 used), TS:Mn. Breakers on a feeder strip take the strip name (CB:PTS1). Power monitoring PM1, PM2; CT1-CT3 on TS:CT; E-stop relay CR101, strip TS:ESD. SYM's designation list has DR (drive), MS (motor starter), OL, XF, but not VFD, MC, MCP, PM or CT, which the drawings use.

### 6. Candidate standards (PCC), and slips
Proposed entries:
- A 480V conductor label is phase-colour-sheet/line: L1-BRN-000051 into the protector, L1-BRN-000051A out of it, T1-BRN-000051 out of the contactor or drive; colours from the SYM wiring key (480V BRN/ORG/YEL, 240/208V BLK/RED/BLU), gauge under the label.
- One motor index n names the motor, its protector, its contactor or drive and its terminal strip (Mn, MCPn, MCn or VFDn, TS:Mn with T1, T2, T3, GND).
- A motor branch draws protector, contactor or drive, TS:Mn, the motor circle with HP inside, and beside it tag, service, voltage and FLC; the power contacts carry the coil's line and the contactor rating.
- A DO that runs a motor drives an interposing relay whose contact, fed through the E-stop relay contact, energises the contactor coil; the contactor's aux 13-14 returns to a DI as run status; the coil lists its power-contact and aux lines.
- A hardwired drive takes run permissive (DO), fault and run relays (two DIs), speed command (AO) and speed feedback (AI); the drive symbol carries the list of all its lines.
- E-stops in series from the panel PB through the field stations to the E-stop relay coil, each node tapped to a DI for status.
- Every AI channel strip is universal: 1/4A loop fuse, signal, shield GND, 1A device-power fuse, 0V; 2-, 3- and 4-wire devices land without rework.
- I/O DIN rail isolated and bonded to its own isolation ground bar; equipment ground separate.
- 480V duct grey and labelled (480VAC) on the SUB; control duct white; a 1x3 white duct runs beside each 480V duct for control wiring; the control area has its own duct frame.
- Two 24V supplies through a redundancy module with a breaker on its output.
- A DO card that only drives in-panel coils has a relay strip and no field terminals (TSLV TS:R0S3-R0S4).
- A single-phase motor on a 3-pole MPCB and contactor runs its hot through two poles in series and its neutral through the third.
- Meter voltage taps through Class CC fused terminals, one per phase (TS:PM1, TS:PM2).
Slips:
- TOC: lists 2002 (no such sheet), omits 4004, 4005, 6002, 6003; titles TSLV "480V TERMINAL BLOCK DETAILS".
- Slot labels on 2000 shifted by one: FU4 "TO DIGITAL INPUT MODULE R0S2" goes to 400002 (S1), FU5 R0S3 to S2, FU6 R0S4 to S3, FU7 R0S5 to S4, FU8 R0S6 to S5 (S7 and S8 right). The SUB leader labels carry the same shift (DIGITAL INPUTS TS:R0S2, TS:R0S3 ... ANALOG OUTPUTS TS:R0S7, DIGITAL INPUTS TS:R0S7) while the strip markers read TS:R0S1-R0S8 correctly.
- 6000 takes its buses "from 200076" (+24V 200076, 0V 200076A), the S8 circuit; 2000 sends S5 as 200068 and 200066 "to 600001".
- 1000 labels the incoming 120V bus 000266 and 000266A; 0002 numbers the XF1 secondary 000259 and 000259A.
- 480V bus continuations off by a line: 0000 right foot L2 "to 000101", L1 "to 000102" where 0001 receives them on 102 and 103; 0001 left foot L2 "to 000145" where it arrives on 146.
- L1 labelled BRW on 20 wires, BRN on 32 (L1-BRW-000037 into MCP1, T1-BRN-000037 out of MC1); the SYM key says BROWN.
- CB6 drawn 40A on 2000; SUB and TSLV say CB6 10A, CB7 20A; CB7 is on no wiring sheet. CB:PTS1 35A on 0002, 40A on TSLV (balloon 9, 1489-M1C400 1-pole) while both feeders are drawn alike; PTS2 ground labelled "PTS1 GROUND" on 0002.
- Drives VFD3, VFD4 on 0000, I/O sheets and SUB balloons; SUB markers and leader, and PLA, say VFD2, VFD3.
- PM1/PM2 swapped between sheets: 0002 PM1 is the Macromatic relay, PM2 the 1420; ENC and COM call the 1420 "PHASE MONITOR PM1"; SUB calls the relay PM2; 2001 draws the 1-8 contact as PM2 at 000217.
- A/C is ACU1 on 1000 and ACU2 on ENC; PLA lists both; BOM has one.
- LT2, LT3 (amber, green) on ENC and PLA, wired nowhere; BOM has 2 red 800L-30L24R only.
- Balloon 112 on every TSHV/TSLV marker: no BOM item 112 (the UC-EMLP markers have no BOM line).
- TS:M8-TS:M14 strips run T3, T2, T1; TS:M1-TS:M7 run T1, T2, T3.
- M1 "40? HP", M8 "7.5? HP", M9 "7.5? HP", M13 "3? HP": unresolved query marks in an as-built.
- Mixed status stamps: SUB "ISSUED FOR APPROVAL", 4004, 6002, 6003 "PRELIMINARY", the rest "ISSUED FOR CONSTRUCTION", Rev B AS-BUILT.
- 4000 prints "DESC 3 DESC 4 DESC 5" beside channel 0; 4004 prints "OIL COOLER" under VFD3 and VFD4 contacts; 4004 wires 400429C, 400429B (no 400429, 400429A).
- 6003 VFD feedback and 7001 VR landing (section 1) and the 4-20mA CT loop into PM2's CT inputs: engineering questions, not drafting.

## TAS-RIOPNL-W234546.pdf
Read rendered (SUB, RACK, ENCL, COM, TSDC, 2000, 2001, sample DI, DO, AI, AO sheets) and from text. Rotation 0. SUB measured with sample_pass at k = 9.03 pt/in (33 in subpanel width).

- Customer / site / panel / job no: SPM Oil and Gas, Production Test Stand, "PTS1 AND PTS2 RIO CONTROL PANEL", TAS W234546 (same job as the PCC; customer no. blank). Rev A 11/30/2023 IFA (MW), B 05/14/2024 LAYOUT UPDATE (GDH), C 07/24/2024 ADDED ANALOG INPUT MODULE. Status PRELIMINARY. 47 pages (cover and title blocks say 45).
- Function: remote I/O for the two pressure test stands, one POINT I/O rack per stand in one enclosure, plus a data logger and ten signal splitters that share transmitters between the stands.
- Archetype: RIO (two racks).
- Platform: two 1734-AENTR (R1A = PTS1, R1B = PTS2 per SUB, 2000 and the I/O sheets), each with 12 modules on 1734-TOP: S1-S4 1734-IB8, S5-S7 1734-OB8, S8-S10 1734-IE8C, S11 1734-OE4C, S12 1734-IE8C (Rev C), then 1734-EP24DC "PWREXP" at the end. ESW1 Antaira LMX-1202M-SFP; DATAQ DI-4108-E data logger; 10x Moore Industries ECT/4-20MA/2X4-20MA/24DC/-TX [DIN] "ECT SIGNAL SPLITTER" SIG-SPLIT1-10; PULS YR2.DIODE (RM1).
- Enclosure / backplane: Hoffman CSD603612 60x36x12 wall-mount Type 4/12, A60P36 subpanel 57 x 33. No hazardous-area marking; relays 2909524 PLC-RSC-24DC/21/EX. Door: "PTS1" and "PTS2" groups, each START and RESET (800H-AR2D1) and RUNNING, ALARM, FAULTED pilot lights (800L-30L24G, -R, -A; PLA: ALARM white on red).
- Power: 24VDC only, no AC and no supply in the panel. "PNL 1A 24VDC IN" (PTS1) and "PNL 1B 24VDC IN" (PTS2) on UT 6 terminals, CB1 A and CB1 B 10A (1489-M1C100), to the 1A and 1B 24VDC DIST fused strips (1A fuses, 0VDC beside each). Both feeds diode-ORed in RM1, output through CB1 C (drawn 1A) to 1C 24VDC DIST: SIG-SPLIT1-10 and ESW1, 1A each. Per rack: adapter one fuse; DI one fuse per two cards (R1A:S1-R1A:S2); DO one per card, 0V back; AI one per two cards; AO none.
- Sheet set: CVR TOC SYM TAS BOM PLA ENCL CUT SUB RACK COM TSDC TSDC 2000 2001 4000-4007 5000-5005 6000-6015 7000 7001. Two sheets per AI card (6000/6001 = R1A S8 ... 6012-6015 = the two S12 cards, out of rack order).
- Wire numbering: I/O sheet lines sheet+line (relay xref 500010, AO common 700007); card wires by address and gauge "R01A:S08:CH00 18AWG:WHT", "R01A:S07:CH00 18AWG:TAN"; power sheets name wires by function: "PTS1 AENTR 24VDC", "PTS1 DI 1 24VDC", "PTS1 DO 1 0VDC", "ETC-1 24VDC", "ETC-1 IN+" (DRW-008's Varies case), with the bus gauge "PTS1 AI 1 24VDC 14AWG:BLU". Fuses FU1-FU8 on every DI strip (repeated eight times); AI and AO fuses untagged. Relays CR1-CR48 across both racks. Strip tags TS:R1AS1 (marker "TS:R1AS1 - DI"), TS:R1BS12; points R01A:S04:CH00.
- Layout (SUB, k 9.03): 3x4 sides, 2x4 top, 3x4 under the rack row; top rail 26.4 in: R1A rack, ESW1, R1B rack (81% used, no power on it). Three columns, rails 44.2 in, 3x4 ducts between. Left: PNL 1A 24VDC IN, PTS1 RIO 24VDC with CB1 A, 1A 24VDC DIST, then TS:R1AS1-S4 DI (2.7 in each), S5-S7 DO (4.6 in each, 8 relays over 8 terminals), S8-S10 AI (2.7), S11 AO (1.7), S12 AI: 98% used, 0.8 in free. Right: the same for R1B. Middle: data logger screwed to the backplane between the ducts, RM1, PTS1C RIO 24VDC with CB1 C and 1C DIST, the ten splitters side by side down the rail, SPLIT INPUT strip, GBK10 ground bar beside it. Rails labelled 26.47" and 44.34", side ducts 56.97".
- Point wiring typicals not ours: DI with a 1/4A point fuse (not 1A); DO relay contact from +24V to an in-panel pilot light (RUN LT1 G, FAULT LT2 A, ALARM LT3 R) and the per-point terminal TS:R1AS7 n tied to the 0V return (DO-RELAY-0V); self-powered AI (splitter outputs); transmitter loop through a splitter; AO fused with one common. Details in section 2.
- Agrees with our standards: LAY-002, LAY-004 (marker per strip), LAY-013, LAY-015 (strips of a kind butted, DO relays first), DRW-001, DRW-005 (AB and catalog on RACK faces), DRW-010 (CR1-CR48 run on), DRW-012 in part (spare DO relays drawn with no device).
- Departs from our standards: LAY-005 and LAY-014 (no power on the top rail; one column per rack with every signal type in slot order, not DI | DO | analog columns); LAY-006 (no spare rail: each rack ends at its EP24DC, 0.6 in free at the rail end); DRW-006 (a RIO with rail lengths labelled); DRW-009 (fuses shared by two cards, DI points at 1/4A, function-named power wires); DRW-018 (TOC); DRW-019 (ENCL balloons); DRW-023 (R1A/R1B swapped on RACK); DRW-003 (no point descriptions; field tags T1, T2 ...); fuse tags not unique.
- Notable: RIO with no power supply, fed 24V from two outside sources and diode-ORed only for the shared devices; transmitters shared between two RIOs through 1-in, 2-out isolators; I/O module count per rack fixed at 12 with a power expansion at the end.
- Drafting slips: listed under section 6.

### 1. Power and motor circuits (RIO)
- None at 480, 240 or 120V. 24VDC entry (2000 lines 01-05, 46-50): UT 6 incoming terminals (24VDC, 0VDC), CB1 A/B 10A vertical breaker, the adapter's fused circuit drawn to a box "PROCESSOR R1A/S0 AB 5069-L330ER" (copied from a 5069 template; the part is a 1734-AENTR) with +24VDC, 0V and GND to "GND1 EQUIPMENT". Redundancy (2001 lines 101-107): RM1 PULS YR2.DIODE INPUT 1 from 200045 (PTS1), INPUT 2 from 200090 (PTS2), OUTPUT through CB1 C to "PTS1/PTS2 24VDC" terminal 1 and the 1C DIST strip.

### 2. Analog and other input kinds (RIO)
- 2-wire AI on 1734-IE8C (6000): 1/4A fused +24V (TS:R1AS8 1) to tx +, tx - to terminal 2, to IN-0; single-ended, no IN- wire (the card has no per-channel minus); shield to a GND terminal at the panel only; signal wire R01A:S08:CH00 18AWG:WHT.
- Self-powered / 4-wire AI (6003 and 6009 CH06, CH07): the source's signal lands on the fused terminal (13, 1/4A), straight to IN-6; the return on terminal 14, tied to the card's 0V bus ("PTS1 AI 2 0V from 200045"); no loop power. These are the splitter outputs (xref "600326,600926" under SIG-SPLIT1 on 2001); 6003 and 6009 draw no device at the field side.
- Signal splitter (2001 lines 166-189): field 2-wire transmitter, shielded cable, + via a 1A fused terminal ("SPLIT INPUT 24VDC") as "ETC-1 IN+" to the splitter's +, the other conductor via a 0VDC terminal as "ETC-1 TX+" to its -, shield to GND. The IN+/TX+ naming against +/- looks crossed; check against the Moore ECT terminal map (not read). Each splitter powered from 1C DIST (1A) and its outputs go to one AI on each RIO.
- AO on 1734-OE4C (7000): OUT n through a 1/4A fused terminal to the device +, device - to its own terminal; all returns tied to the card's single "C" pin (wire 700007); shield GND per channel.
- Ethernet: two AENTRs and the data logger on ESW1 (COM draws the logger on a USB "misc comm" line to the switch; the DI-4108-E is listed as Ethernet). No RTD, thermocouple, HART, pulse, RS485.

### 3. Symbols the generator cannot draw (RIO)
- Vertical single-pole breaker (2000 CB1 A): arc on a vertical conductor between two circles.
- Equipment ground, vertical bars (2000 "GND1 EQUIPMENT").
- Twin shield ovals on a field cable (6000 T1): one at the device, one at the strip, shield tail to a GND terminal; shield() may cover it.
- Signal splitter as a circle with + and - tabs and an xref under it (2001 SIG-SPLIT1), and as a box with +24VDC/0V screws (2001 lines 112-158): field_device and the device box are close.
- Pilot light in a DO circuit (5002 LT1 "G"): pilot_light exists.

### 4. Layout of non-rail parts (RIO)
- Only the data logger is off the rail: panel-mounted with two screw tabs in the middle column between its ducts, under the 3x4 duct. No backplane power parts, no cooling, nothing on the enclosure sides. Door devices: two groups of five, dimensioned from the door's right edge (ENCL: 5 13/16 to 29 13/16 in).

### 5. Sheet set and numbering, against the PLC-panel set (RIO)
- No 1000 (no AC); 2000-2001 carry the 24V entry, ORing and the splitters' power; COM draws both racks and the logger. Strips and points carry the rack letter (TS:R1AS1, R01A:S01:CH00); DIST strips are named 1A/1B/1C 24VDC DIST by feed. TOC names the strip sheet TSLV; the sheets are titled TSDC.

### 6. Candidate standards (RIO), and slips
Proposed entries:
- Two racks for two machines in one enclosure: one terminal column per rack in slot order, the shared parts (feed ORing, splitters, logger) in a middle column.
- A RIO fed 24V from outside: a UT 6 entry pair and a breaker per feed at the head of its column; a redundancy module only for devices both feeds must keep alive.
- A transmitter shared by two controllers goes through a 1-in, 2-out isolator; each output lands as a self-powered input (signal on the fused terminal, return to 0V).
Slips:
- RACK: the drawing titled PTS1 RIO carries R1B/S0-S12, PTS2 RIO carries R1A; SUB, 2000 and the I/O sheets put R1A on PTS1. Adapters drawn and labelled "PROCESSOR" and "5069-L330ER" (2000, RACK, SUB).
- RM1 INPUT 2 labelled "PTS1 24VDC DIST." and "PTS1 0V DIST." for the PTS2 feed (2001); 2000 right half "PTS1 DO 2 0VDC" on the PTS2 side.
- CB1 C drawn 1A ahead of eleven 1A fuses; BOM has three 1489-M1C100 10A.
- Drawing note on every sheet "PANEL SHOP TO MOUNT UNISTRUT ... TO SUPPORT TRANSFORMER": copied from the PCC, no transformer here.
- 6009 (R1B/S9) labels its points R01A:S09:CHxx; relay xrefs on 5002 and the R1B DO sheets repeat 500010, 500014 ... from 5000.
- 5002: CR17-CR21 contacts end short of their TS:R1AS7 terminals (nothing between 14 and the terminal); 6000 field tags T1, T2, T2, T2.
- Data logger on BOM, SUB and COM only: no power circuit, no I/O wiring.
- ENCL balloons 23 (BOM: the data logger) and 27 (no item) on the pushbuttons and lights (BOM 16, 19-21).
- Sheet count: cover and title blocks "OF 45", first TSDC "OF 47" with a blank sheet number; TOC 43 rows, missing BOM, PLA, CUT and the second TSDC.
- Door order RUNNING, ALARM, FAULTED; 5002 LT1 RUN (G), LT2 FAULT (A), LT3 ALARM (R).

## Across these packages
- One job, two panels: the PCC (480V entry, motors, PLC, Rev B as-built) and the RIO (two POINT I/O racks, Rev C preliminary). They share the title block, SYM legend and TOC legend, and copied text runs between them (the transformer note, the 5069-L330ER "PROCESSOR" box on the RIO's 2000).
- Both depart from the Waste Connections conventions the generator follows: power wires named by function on the RIO; analog strips with a fuse for device power (PCC) or self-powered landings (RIO); DO strips with no field terminals (PCC) or a 0V return terminal per point (RIO); DI point fuses 1A (PCC) and 1/4A (RIO); fuse tags restart per strip on both. Fuse rating, AI strip makeup and DO return style should be per-typical data, not constants.
- Both draw shields at the panel end only, and twisted pairs between strip and card on the PCC.
- Slip pattern: copied blocks keep stale tags and numbers (slot labels shifted by one, R01A on an R1B sheet, xrefs from the first DO sheet, PM1/PM2 and VFD2/VFD3 swaps). Cross-sheet tag agreement (DRW-023) and the TOC check (DRW-018) would catch most of it; a check that a device's xref list points at lines that draw that device would catch the rest.
- Guidelines to consider: LAY-014 needs a "per rack" variant for multi-rack RIOs; DRW-006 for RIOs is customer practice, not universal (this RIO labels rails); LAY-012 row height grows on big panels (8.6 to 9.0 in here); a power-area section in layout.md (duct colour by voltage, control duct beside power duct, control area framed separately, drive spacing with the maker's clearances in Parts.xlsx).
- Circuit templates the tool would need for these two panels, most-needed first:
  1. Across-the-line motor branch: MPCB (3-pole, thermal), contactor, TS:Mn T1-T3 and GND, motor with HP and FLC; with its control: DO relay, permissive contact, contactor coil with xrefs, aux contact to a DI. 11 of 14 motors on the PCC.
  2. Universal analog input channel (2-, 3-, 4-wire on one strip) and the self-powered input; AO fused in the + leg. Every AI and AO on both panels.
  3. VFD branch: MPCB, drive (R/S/T to U/V/W), TS:Mn, motor; control set run permissive, fault and run relays, speed command, speed feedback. Optional reactor, filter, bypass and STO slots, none used here.
  4. Main feeder: ganged disconnect with ground lug, CTs, power distribution blocks, feeder taps with conductor notes (parallel sets).
  5. 24VDC source variants: redundant supplies with redundancy module and output breaker (PCC); external 24V feeds with entry terminals, breakers and diode ORing (RIO).
  6. E-stop chain: panel PB and field stations in series, status taps to DIs, E-stop relay, its contact breaking the motor-run supply.
  7. Transformer feeder: 2-pole breaker, dual-voltage transformer with H/X links, secondary to a 120V bus and branch breakers (feeders, receptacle, A/C, supplies).
  8. 120V device branch: breaker, device box, neutral terminal (A/C, GFCI receptacle, supplies).
  9. Metering: fused voltage taps (Class CC) and CT inputs to a power meter or phase relay, relay contact to a pilot light.
  10. Single-phase motor on 3-pole devices (two poles in series).
  11. Signal splitter: loop-powered transmitter into a 1-in, 2-out isolator, outputs to two cards.
  12. 24V device circuits: enclosure light through a door switch, dual-fed switch, powered transducer.
