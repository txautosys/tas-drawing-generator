# JH Operating Ricky Bobby (IDEC) package

Read: all 26 sheets (text of every sheet; rendered every sheet at 80 dpi, zoomed SUB, RACK, 1000, 2000, 4000, 4001, 5000,
5001, 6000, 6001, 7000 at 200-450 dpi). Sheet 1224x792 pt; rotation 270 on CVR, TOC, 1000 and the I/O sheets, 0 on SYM,
TAS, BOM, SUB, RACK, 2000. Sheet codes below are the drawing-name suffix (TAS-W257795-PLCPNL-<code>).

## W257787 JH Operating RICKY BOBBY.pdf  (26 sheets, rev A 08/26/2025, ISSUED FOR APPROVAL)
- Customer / site / panel / job no: JH Operating, "RICKY BOBBY (IDEC)", panel code PLCPNL. Every title block, drawing
  name and the TOC say W257795; the file name says W257787 (the Newbury IDEC/ABB job, cowhorn_jh.md). Engineer JR,
  approver JN, same date and platform as Newbury IDEC rev A: a sister of that quote, drawn as a full wiring set.
- Function: well-pad style PLC panel, IDEC controller with local expansion I/O, 120VAC in, 24VDC with DC-UPS ride-through,
  15" HMI and E-stop on the door. No I/O list behind it: every channel is drawn bare (address boxes only, no tags, no
  field devices).
- Archetype: well pad PLC / main PLC panel, non-AB platform (IDEC FC6A MicroSmart).
- Platform (RACK, BOM; slots as the I/O sheets number them): R0/S0 FC6A-C16R1CE (24VDC, 9 DI + 7 relay DO on board,
  "DI-9CH, DO-7CH") with FC6A-PC3 RS485 adapter plugged into its face (balloon 9 with leader); S1-S3 FC6A-N16B1 (16 DI);
  S4 FC6A-R161 (16 relay DO); S5-S7 FC6A-J8A1 (8 AI, 0-10V / 0/4-20mA); S8 FC6A-K4A1 (4 AO). Totals 57 DI, 23 DO, 24 AI,
  4 AO. Red Lion G15C0000 15" HMI under TAS THD-1418 hood; Phoenix FL SWITCH 1105N (1085254). No gateway, hub or radio.
- Enclosure / backplane: Hoffman CSD423612 (42x36x12, Type 4/12) + CP4236 (40.20 x 34.20). Door (front view on SUB only):
  HMI in its hood high and centred, E-stop 800T-FX6A1 with guard 800T-N381 and an "E-STOP" plate below it (about 13 in
  and 26 in from the top, read from the render). Ground bar Eaton GBK10. Not hazardous: no class/division note anywhere.
- Power (1000, 2000): 120VAC "SUPPLY FROM CUSTOMER" (dashed box; L and N refs read "??") -> CB1 TMC 81C 10A (2907566) ->
  PWS1 PULS CP20.241 20A (100010 14AWG:BLK, 100010A 14AWG:WHT; N via TS:120VAC DIST terminal 0) -> 100014 14AWG:BLU /
  100014A 14AWG:WHT/BLU -> DC-UPS PULS UB20.241 tagged "PM" ("DC-UPS CONTROLLER"; BATTERY + / - to TS:BATTERY +/-
  100020, 100021; status screws 11, 12, 13 unwired) -> 100023 / 100023A "to 200001" -> CB2 TMC 81C 20A (2907573) ->
  TS:24V DIST, 13 positions FU2000-FU2012 at 2A. GND1 = 10-pole equipment ground bar. The battery itself is on no BOM line.
- Sheet set: CVR TOC SYM TAS BOM SUB RACK 1000 2000 4000-4006 5000-5002 6000-6005 7000. No ENC, no TSDC, no COM/NW, no 8000.
- Wire numbering: sheet+line (DRW-008). 200014B (third wire on line 14: 200014 +24V, 200014A the switch's GND, 200014B
  its 0V), 400106 (DI S1 ch0), 600006, 700007 (AO commons to AO returns, 18AWG:WHT). Fuses run on across cards of a kind:
  FU4000-FU4056 (DI, 1A), FU6000-FU6023 (AI, 1/4A), FU7000-FU7003 (AO, 1A), FU2000-FU2012 (DIST, 2A). Relays CR0-CR22
  across both DO cards. Strip tags on the power sheets TS:120VAC DIST, TS:24V DIST, TS:BATTERY; over the I/O fuses R0/S0,
  R0/S1 ... Device tags PWS1, PM, CB1, CB2, ETH, GND1, "PROCESSOR RO/SO".
- Layout (SUB): k = 12.375 pt/in (door width 36 drawn 445.5 pt; checks: top duct 27.8 pt = 2.25 in, side duct 40.3 pt =
  3.26 in, backplane 423.9 x 498.2 pt = 34.25 x 40.26 in). Measured from the line work, not sample_pass (below).
  - Ducts: 2x4 top (0-2.25 in) and under the top row (9.47-11.72); 3x4 both sides full height and two between columns
    (x 10.56-13.82, 20.91-24.18). No bottom duct. Row 1 is 7.2 in between ducts.
  - Top rail: controller + PC3 + 8 expansion modules from 4.4 to 16.4 in (end clamps included), 13.0 in of bare rail
    (16.4-29.4), switch at the right end (29.4-31.0). About 49% used.
  - Three columns, clear 7.29 / 7.12 / 6.82 in, rails 28.5 in (11.72 in to the bottom edge).
    Left: MAIN 120VAC marker, CB1 + one UT 6 (N), clamp, PULS CP20.241 and UB20.241 turned on the vertical rail (124 mm
    across the column, 48 mm along it), clamp, 24VDC DIST. marker, CB2, 13 fused, then R0/S0-DI (9), R0/S1-DI + R0/S2-DI
    butted (16+16), BATTERY (2 UT 6) at the foot. About 0.7 in free.
    Middle: R0/S3 (DI, 16), R0/S0 DO (7 relays over 7 UT 4-MTD), R0/S4 DO (16 + 16). About 8.7 in free (render).
    Right: R0/S5, R0/S6, R0/S7 (8 AI each), R0/S8 (4 AO), about 18.6 in free; GBK10 sits beside the rail at the foot, on
    the backplane, unballooned.
  - The SUB terminals carry their text at sheet scale (rating, FU tag, terminal name: "1A FU4041 DI0", "1/4A FU6000 AI0 GND"):
    the SUB is the strip-details sheet as well.
  - sample_pass at 12.375 misread this sheet: it took the door view for a 15.3x19.3 duct, measured only the bare 13.0 in of
    the top rail, started the left rail at 18.0 in (below the turned supplies), and counted the ground bar and a phantom
    28.0-28.5 block as rail parts. Use the numbers above.
- Point wiring typicals not in our four:
  1. DO from a relay-output controller and relay module (5000-5002): Q0-Q6 (C16R1CE) and Q0-Q17 (R161) to PLC-RSC coils
     A1, A2 to 0V; contacts 11 on +24V. Interposing relays behind relay outputs. COM0/COM1 drawn unwired (see slips).
  2. AI on a differential card used for 2-wire loops (6000-6005): fused 24V (1/4A) to the field, return on AI terminal to
     In+, every In- tied to the 0V bus (not only the last), GND level per channel. Module 24VDC+ / 0V screws drawn unwired.
  3. AO with module power and a fused + leg (7000): Q+ through a 1A fuse terminal; Q- commons bused and tied by 700007 to
     the AO return terminals; the module's own 24VDC / 0V from DIST FU2010 (200062, 200062A) and its GND to GND1 (700042).
- Agrees with our standards: DRW-001 (rating inside the fuse body, 1/4A and 1A, 6000/7000: a TAS sheet that already does
  it), DRW-008, DRW-010, DRW-013/014 n/a, DRW-016 ("0V JUMPER to 500145 / from 500202"), DRW-017, DRW-018 (26 rows match),
  DRW-019 (every balloon a BOM item; 3 N16B1, 1 R161, 3 J8A1, 1 K4A1 match the I/O sheets), DRW-020 terminal counts
  (3214366 70 = 57 DI + 13 DIST; 3214321 28 = AI + AO; UT 4-MTD 23), DRW-021 (maker's names I0-I7, I10-I17, Q0-Q17,
  COM0/COM1, I0+/I0-), DRW-026, LAY-002, LAY-004, LAY-006, LAY-010, LAY-011, LAY-012, LAY-013, LAY-014 (DI overflows to
  the top of the next column), LAY-019 (4 rails; 3x4 x4, 2x4 x2), DRW-007's door content (E-stop centred with its guard and
  the E-STOP plate above it; the HMI above both).
- Departs from our standards:
  - LAY-005: power is not on the top rail; it stacks down the left column, supplies turned on the vertical rail.
  - LAY-003: no 0V UT 6 under CB2 and no clamp between CB2 and the fused terminals.
  - LAY-015: each AI and the AO strip closed by a clamp; R0/S0-DI a block of its own above S1/S2.
  - DRW-005: faces read IDEC / catalog / "DI 16CH"; RACK has no slot labels over the modules.
  - DRW-006: PLC panel, no rail lengths on SUB.
  - DRW-007: no ENC sheet; one front door view on the SUB sheet, no top or side view.
  - DRW-009: FU2001 feeds the switch and the controller's DI; the AO module gets a circuit; the HMI none; 13 positions.
  - DRW-012 / DRW-003: no devices and no point names anywhere; DO contacts end at pin 14 with nothing to the terminal.
  - DRW-020: relays 23 for 23 DO, no 10% spares. DRW-004: the door E-stop is on no wiring sheet.
  - DRW-023: SUB markers "MAIN 120VAC", "24VDC DIST.", "BATTERY" against TS:120VAC DIST, TS:24V DIST, TS:BATTERY.
- Notable / slips: see the sections below.

### Power and motor circuits
None: no VFD, starter, soft starter, contactor, control transformer, surge suppressor, heater or fan. "VFD", "SFST" and
"MCC" appear only in the TOC panel-type legend; "MOTOR STARTER", "DRIVE", "HEATER", "FAN", "SURGE SUPPRESSOR",
"TRANSFORMER" only in the SYM designations and symbol table. The only power chain is the 120VAC -> supply -> DC-UPS ->
24V DIST chain under Power above (1000, 2000).

### Analog and other input kinds
- Drawn: 2-wire current only (6000-6005), on a card that also takes 0-10V (BOM item 6). No 3/4-wire, self-powered, RTD,
  thermocouple, HART, barrier or pulse inputs.
- RS-485: FC6A-PC3 adapter on BOM 9, RACK and SUB; no RS485 strip, no wiring, no 8000 sheet.
- Ethernet: switch powered on 2000 (FU2001), its GND to GND1; the HMI G15C0000 (24VDC, Ethernet) is on no wiring sheet.
  No network sheet.
- Battery: the DC-UPS battery lands on TS:BATTERY (2 UT 6, foot of the left column, 1000 lines 20-21); no solar.

### Symbols beyond generator/symbols.py
Rendered and looked at. The SYM legend (SYM) is the standard TAS sheet the Rainmaker/APSO notes already list; nothing new
there. On the wiring sheets:
- DC-UPS box (1000, lines 17-27): box titled "DC-UPS CONTROLLER / PM", input + / -, BATTERY + / -, output + / -, status
  screws 11 12 13. A device box with named screws per catalog; power._device draws boxes, but not this terminal set.
- Equipment ground on a horizontal wire, three vertical bars shrinking right, label GND1 (2000 lines 9 and 14, 7000 line
  42). power.py draws it inline for the controller on 2000; not a symbols.py function, and the I/O sheets need it (7000).
- Ground bar box GND1 "EQUIPMENT GROUND 10 POLE" (1000, top right): already in the Rainmaker notes.
- Terminal with an attached ground glyph, "GND", per AI/AO channel (6000, 7000): already in the Rainmaker notes.
- Module power screws at the foot of an I/O card (24VDC, 0V, GND on 7000; 24VDC+, 0V on 6001): card geometry, not a symbol.
- Breaker arc, supply box, coil, NO contact, fuse terminal, terminal: already drawn by the generator.

### Layout beyond DIN rail rows
- Off the rail: only the GBK10 ground bar, on the backplane beside the right column rail at its foot (SUB).
- Turned parts: PULS CP20.241 and UB20.241 on the left column's vertical rail (SUB, balloons 2 and 3); Placement
  COLUMN TURNED already exists for this.
- Door: HMI in hood, E-stop with guard and plate (SUB left half). Nothing on top; no light, door switch, stack light.
- Cooling: none (no fan, vent, A/C or heat note).

### Sheet set and numbering against the PLC-panel set
- Missing: ENC (door drawn on SUB), TSDC (terminal text drawn on SUB), COM, 8000.
- I/O sheets: 8 points a sheet for DI and DO (16-point cards take two sheets: 4001-4002, 5001-5002), 4 a sheet for AI
  (6000-6001 per card), AO one sheet. The controller's embedded DI (9) and DO (7) are each one sheet, slot 0 (4000, 5000).
- Card position: right of the wiring on DI and AI sheets, left on DO and AO sheets.
- Card titles carry the maker's type line: "16PT 24VDC EXP MODULE SCREW", "8PT VOLTAGE CURRENT INPUT MOD".
- Strip naming is rack-slot (R0/Sn) on a platform without a rack, while Newbury IDEC, same date and platform, names by type
  (DI-1, AI-1): naming follows the drawing's template, not the platform.

### Candidate standards
- DC ride-through: PWS1 -> DC-UPS (PULS UB20.241) -> CB2 on sheet 1000, the UPS output going "to 200001"; battery leads to
  a TS:BATTERY strip at the foot of the left column. Decide whether the UPS status contact goes to a DI (here it is unwired).
- A controller with relay outputs still gets interposing relays, one per DO, as a transistor card does; each output group's
  COM is fed from that card's 24V DIST circuit (needed; not drawn here).
- A differential AI card used for 2-wire loops ties every In- to 0V.
- An I/O module that needs its own 24VDC (FC6A-K4A1 here) gets a 24V DIST circuit like a card, and its GND to GND1.
- On a panel whose top rail holds a long controller and spare, power can stack down the head of the first column
  (CB1, supply, UPS, CB2, DIST), supplies turned on the rail.
- The SUB sheet may carry the door view and the terminal text, replacing ENC and TSDC, on a quote-template package.
  Ask Matt whether this short set is intended or a stage of a package that grows.

### Drafting slips
- Cross-references: 4000 +24VDC "from 200039" (2000 sends 200014 "to 400001"); 5000 0V "from 200075" labelled 200054A
  (should be 200034A from 200034); 6003 buses 200044/200044A (slot 6 is 200054); 5002 coil and contact xrefs 500106-500134
  copied from 5001 (should be 5002xx).
- Unwired: COM0/COM1 of the C16R1CE relay outputs (5000) and of the R161 (5001 prints COM0 twice, 5002 COM1 twice), so no
  coil has a source; J8A1 24VDC+/0V (6001, 6003, 6005); PWS1 GND and UPS 11/12/13 (1000); HMI power (nowhere).
- DO field terminals: on 5000 their bus loops back into the +24VDC contact bus (line 38); on 5001 the same jumper is numbered
  200039 at terminal 0 and labelled "0V JUMPER from 500202".
- 1000: "??" on the incoming L and N references; stray "401121" under PWS1 (the HOFL/JED template slip).
- Strip markers inconsistent: R0/S0-DI, R0/S1-DI, R0/S2-DI but R0/S3 (DI), R0/S0 and R0/S4 (DO), R0/S5-S8; S0's DI strip
  names DI0-DI8 (decimal) where S1-S3 use DI0-DI7, DI10-DI17 (octal) and the card's ninth input is I10.
- SYM wiring key says DI 16 AWG brown and 24VDC supply 16 AWG blue; the sheets use 18AWG:BRN and 14AWG:BLU.
- Text: "FC6A-C16R1CEE" (4000), pin "87" under I7 (4001, 4003, 4005), "EHERNET SWITCH" and "RO/SO" with letter O (2000),
  "OUPUT" (7000), "PERMSION" (5001, 5002), status "ISSED FOR APPROVAL" on every sheet; RACK's frame reads PRELIMINARY,
  the rest ISSUED FOR APPROVAL. BOM item numbers skip 26; E-STOP plate drawn, no BOM line; GBK10 unballooned.
- File name W257787 against W257795 inside.

## Across these packages
One package here, so this is what it adds to the sister reviews (w234546_pcc_rio, w234546_pts, rainmaker_vertex_apso)
and to cowhorn_jh, without repeating them:
- No power or motor content. The motor, VFD, feeder, CPT and 120V-branch templates from the sister reviews get nothing
  from it.
- First full IDEC FC6A wiring set (Newbury had CVR, BOM, SUB only). It is the data a platform entry needs: octal addresses
  (I0-I7, I10-I17, Q0-Q17), COM0/COM1 per eight relay outputs, In+/In- per AI channel, Q+/Q- per AO channel, module power
  screws on the J8A1 and K4A1, 8 points per DI/DO sheet and 4 per AI sheet. A Terminals.xlsx job, not code.
- Templates it adds, most needed first:
  1. DO-RELAY behind a relay-output card: coil from Qn, COMn fed from the card's DIST circuit. New; and the sample itself
     shows why the COM feed must be part of the template (it is missing on every DO sheet).
  2. AI-2W on a differential card: every In- to 0V, module power from DIST. Variant of AI-2W.
  3. AO with module power and a fused + leg (1A here; Civitas/Ardmore 1/4A in typicals.md AO-FUSED): one template, rating
     and module power as data.
  4. DC-UPS ride-through (supply, DC-UPS, CB2, battery strip, status contact): confirms the APSO/RENA item in the Rainmaker
     list with a second maker's part (PULS UB20.241) and a battery strip location.
- Layout: power stacked down the first column with turned supplies is a third LAY-005 variant (WC top rail, Titan top
  rail with the rack below, this). SUB doubling as ENC and TSDC is a short-set form not in DRW-011's list.
- Slip pattern matches the sisters': copied sheets keep stale bus numbers and xrefs (5002, 6003, 5000). Two checks would
  catch most here: every "from" naming a wire of the sheet it points to (the ERC does this), and every module screw that
  powers or commons a point (COM, 24VDC+, 0V) wired to something.
