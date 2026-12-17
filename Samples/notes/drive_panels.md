# Drive panels: four packages reviewed for areas and layout (2026-11-12)

Reviewed by rendering each layout, enclosure and 480V sheet and reading the BOM. No sample_pass run: the
dimensions quoted are the ones written on the sheets. The guidelines drawn from these are LAY-024 to LAY-034.

## W256759 EnLink 60 HP (TAS-W256759-60HPVFD-ENLINK, as built, 12 sheets)

- One ABB ACS580 60 HP drive, 77 A. Free-standing Hoffman A84XM4024FTC (84 x 39 x 24) with a flange disconnect;
  subpanel A84PM40, 72 x 33.75. Sheet set: CVR TOC SYM TAS BOM PLA ENC CUT SUB TSLV 0000 2000.
- SUB: no duct frame. The drive hangs top centre (top at 61 15/16 of 72). DISC1 (1494U 100 A with a fuse block,
  cable operated) is to its right, on the flange side. A 3-pole 5 A breaker for the air conditioner sits under the
  disconnect. One vertical 2x4 duct, 21 in, left of the drive, carries the control wiring to a short vertical rail
  of control terminals (VFD CONTROL WIRING).
- Below the drive: line reactor LR1 at the left, load reactor LR2 at the right; under them PDB1 (incoming, left)
  and PDB2 (drive output, right), a ground lug beside each. Leaders name each: INCOMMING POWER 100A "2AWG 75 C wire
  required", VFD OUTPUT 77A.
- ENC: air conditioner (6000 BTU/hr, 480 VAC) on the left side wall; keypad on the door under a padlocking hood;
  disconnect handle on the right flange.
- Slips: 0000 says "480VAC, 30A, FROM CUSTOMER" above 100 A fuses; the motor reads "3.4A FLC" on a 60 HP; the drive
  box says "DC DRIVE"; the TOC lists TAS-PNL-LOC-SH00.

## W256859.1 15 HP and W257990 25 HP stock VFD (as built, 14 sheets each)

- PowerFlex 753, 15 HP (20F11ND027) and 30 HP normal duty / 25 HP heavy duty (20F11ND040). Both in Saginaw
  SCE-42EL3616LP (42 x 36 x 16) on SCE-42P36, 39 x 33. The 25 HP was "rolled from the stock drawing set": the two
  SUB sheets are the same layout, part for part, with the bigger drive in the same place.
- SUB, two areas split by a full-height 2x4 duct at 16 5/16 in:
  - Left, a bare bay 16 5/16 wide: the drive at the top, and at the bottom the motor block (PDB3) and the incoming
    block (PDB1), a ground lug beside each. No duct in the bay; the conductors are 6 AWG.
  - Right, 15.5 in wide, four cells between 1.5x4 ducts, top to bottom: the 500 VA transformer XF1 and DISC1
    (bolted, the handle through the door at the top right); a rail with the transformer's line breaker and PDB2
    (480 VAC distribution); a rail with the 120 VAC distribution and the drive's control terminals (and the 24 V
    supply on the 25 HP); a rail with the field status terminals and relays (and the Ethernet switch on the 25 HP).
  - Dimensions down the right edge give each rail and duct height (38 1/16, 32 7/8, 25 7/8, 21 7/16, 17 3/8,
    12 15/16, 8 7/8, 4 7/8, 7/8).
- Door: drive keypad behind a 12 x 12 hinged access panel at the upper left, speed pot beside it, test port, power
  light, disconnect handle at the upper right; a row below of HOA, E-stop, reset, fault and running lights; 120 V,
  480 V and arc-flash labels at the lower right. Surge suppressor on the right side wall, shipped loose.
- 0000: PD1 (incoming), surge and test port ahead of DISC1, then PDB2, the drive, PDB3 and the motor.
- Slips: the SUB leader reads "FIELD MOTOR CONNECTION PDB2" on PDB3; 15 HP 0000 line 39 labels L3 "6AWG:BRN" and
  uses GNDLUG1 twice; the TOC of the 15 HP lists TAS-WXXXXXX names.

## W258268 RRC Ethos 3 VFD RIO (TAS-W258268-VFDPNL, preliminary, 16 sheets)

- Three PowerFlex 525 2.3 A (1 HP), a 1734 rack, a Red Lion DA10 and a switch. Saginaw SCE-42EL3010SSLP
  (42 x 30 x 10, stainless) with a "bent" SCE-42P30 subpanel. No SUB sheet: the layout is drawn on the BOM sheet.
- Layout, with a legend "HIGH VOLTAGE WIREWAY" (cross-hatched, grey duct) and "LOW VOLTAGE WIREWAY" (hatched,
  white duct):
  - Top, across: the 120 VAC row (main 120 VAC breaker, AC and supply breakers, the 24 V supply, the 350 VA
    transformer) in grey ducts; top right corner DISC1 and the distribution block PD1, bolted.
  - Left column, white ducts: 24 VDC distribution, then the rack, DA10 and switch, then the I/O strips
    (DI, DO, AI, RS485) at the bottom.
  - Right column, grey ducts: a rail of branch breakers (CB4, CB1 to CB3), then the three drives side by side,
    then a rail of three motor terminal groups at the bottom. A 1x2 white duct runs under the drives, above the
    2x4 grey one.
- Enclosure: air conditioner on the left side wall, disconnect handle at the door's upper right, E-stop at the
  door's centre.
- Slips: the TOC lists TAS-W245278 names; 0000 is titled "480VDC POWER DISTRIBUTION DIAGRAM"; no SUB, RACK or
  terminal strip sheets yet.

## W257822 Landfill pump panel (TAS-W257822-PUMP_PNL, issued for approval rev E, 19 sheets)

- Two PowerFlex 525 10 HP, a 1769-L19ER with a 1734-IE8C, firewall, managed switch, two I.S. barriers, 10 in HMI,
  UPS. Hoffman two-door A48H4812WFSSLP3PT (48 x 48 x 12) on A48P48, 44 x 44.
- SUB, two areas split by a full-height 2x4 duct:
  - Left, control, about 24 in: a 120 VAC and 24 V row at the top, the controller, switch and firewall on the
    second row, terminal columns below. At the bottom left the two I.S. barriers on their own rail inside
    1x4 ducts labelled "(I.S.)". Note 1: "Separation of I.S. and non I.S. circuits done with wireway dividers".
  - Right, 480 V, 16.11 in wide, four cells between 1.5x1 grey ducts, a 1.5x4 duct down the right edge. Top to
    bottom: DISC1 (60 A, shaft to a handle on the right door) and three single-pole distribution blocks, bolted;
    a rail with the transformer breaker and the two motor protectors; the two drives, about 5 in apart; a rail
    with the motor terminals M1 and M2 at the left and the incoming power terminals (L1 L2 L3 GND) at the right.
- 0000: a branch is MCPn, VFDn, TS:Mn, the pump (P-0201, P-0202). The sheet also holds a 120 VAC load table by
  breaker (3,628 VA of 5,000) and a heat table by part (966.5 W, 3,366 BTU/hr) for the 4,000 BTU/hr air
  conditioner on the left side wall.
- Doors: HMI under a hood on the left (control) door, disconnect handle and nameplate on the right (480 V) door,
  a GFCI receptacle and the "DANGER 480 VOLTS" label low on the left door.
- Slips: the protectors are MCP1 and MCP2 on 0000 and SMP1 and SMP2 on the SUB; the BOM buys one 140MT-D9E-C20
  where two protectors are drawn; balloon 21 (the drives) also sits on a breaker; the 5 kVA transformer is not on
  the SUB.

## What the four agree on, with Rainmaker and SPM PCC

- The 480 V parts are one area, at the right, behind a full-height duct. The disconnect is at its top, on the
  handle side.
- Inside it the parts follow the circuit downward: disconnect and distribution block, branch protection on a
  rail, drives, motor terminals. Field power lands at the bottom.
- Drives to 10 HP sit in that column. Drives of 15 HP and more take a bare bay of their own, with the incoming
  and motor blocks under the drive.
- Grey duct for 480 V and 120 VAC, white for 24 V and signals.
- Cooling is on the left side wall, away from the disconnect.

## What they do not say

- What gives first when the panel is tight.
- A drive between 10 and 15 HP, and any soft starter or across-the-line starter in these four (SPM PCC has those).
- Clearance round a drive: none is drawn or noted in any of them.
