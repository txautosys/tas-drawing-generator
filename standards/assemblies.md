# What goes with what

What a TAS designer adds round the major parts, read from the BOMs of the jobs TAS has built
(`Library/Jobs.xlsx`; `python generator/jobs.py --show <job>` prints any of them). The agent completing a BOM
goes through the entries for the parts the panel has, adds what they bring, and names the entry on each line
it adds. Every entry here is a Guideline, proposed 2026-11-12 and 13 from the BOMs and pending Jose: the
drawings were re-read only where an entry says so, so a count that depends on how a panel is wired is marked as such.
Quantities and ratings in "Seen in" are what the job's BOM says.

A fresh agent completed EnLink's BOM from this file and `archetypes.md` alone on 2026-11-12; what it could not
decide became ASM-012 to ASM-016 and the corrections to ASM-008 and ASM-009. The test was weak in one way:
EnLink is one of the jobs these entries were read from. The real test is a job that is in none of them.

Jobs used: Rainmaker (four Fuji drives, 30 and 20 HP), stock 15 HP and 25 HP (one PowerFlex 753 each), EnLink
(one 60 HP ACS580), Landfill (two 10 HP PowerFlex 525 with a PLC), RRC Ethos (three 1 HP PowerFlex
525 with POINT I/O), SPM PCC, PTS1 and PTS2 (starters and drives with a PLC).

## Power panels: drives and starters

### ASM-001 A main device brings its handle, and a molded-case frame its lugs and covers
Guideline (proposed, pending Jose). The main disconnect or breaker is never one line. A PowerPact B breaker
(BDL36xxx) comes with a door operator: the cable kit 9421LB4, or the extended door-mount handle S29338. A 140G
molded-case switch or breaker comes with its cable operating kit (140G-N-FCX04, 140G-K-FCX04), two sets of
terminal lugs (line and load: 140G-N-TLA33, 140G-K-TLA2A3) and a terminal cover (140G-N-TC3L, 140G-K-TC3L). A
1494U flange disconnect is five lines and its fuses: switch and mechanism (1494U-D100), handle (1494U-HM1),
cable (1494U-C316), fuse block (1494U-F100), fuse clips (1494U-FC100J), three class J fuses. A 194R switch is
one line, bought kitted with its handle and shaft (194R-C30-1753-PYS1: switch, 194R-PY, 12 in S1 shaft); no
handle line beside it (Matt 2026-11-14: "we do not need extras"). The kit's row in Parts lists them under Includes, so the
handle is still drawn on the door, ballooned with the kit's item.
A breaker with a door operator is the panel's disconnect, and the BOM may call it one: PTS1 and PTS2 list the
400 A breaker 140G-K0F3-D40 as "disconnect switch" (Matt 2026-11-13).
Why: the device is on the backplane and is operated through the closed door; a frame's lugs are sold apart.
Seen in: stock 15 HP and 25 HP (BDL36040, BDL36070 with 9421LB4), Rainmaker (BDL36150 with S29338), SPM PCC
(140G-N6S3-E12), PTS1 and PTS2 (140G-K0F3-D40), EnLink (1494U), WM (194R-N60-1753-PYS1; the 194R-PY its BOM
also lists is a spare handle, not a rule).
Varies: which operator, by the enclosure (flange-mount disconnect enclosures take the cable kits).

### ASM-002 How big the main is against the load
Guideline (proposed, pending Jose; not a sizing rule: `Library/Sizing.xlsx` sizes, and its tables wait for a
TAS engineer). What the jobs show, as the main's rating over the drive's rated amps in its catalog number: 100 A
fuses on a 77 A drive (1.3), 40 A breaker on a 27 A drive (1.5), 70 A breaker on a 40 A drive (1.75), 150 A
breaker on four drives.
Seen in: EnLink, stock 15 HP, stock 25 HP, Rainmaker.
Varies: every job differs; say the ratio used and why.

### ASM-003 One drive behind the main has no branch protection; several each have their own
Guideline (proposed, pending Jose). A panel with one drive protects it with the main. With two or more, each
drive has a three-pole device ahead of it: a 1489-M D-curve breaker (Rainmaker: 63 A on the 30 HP, 40 A on the
20 HP), a Phoenix TMC 83D (RRC: 5 A on a 2.3 A drive), or a 140MT motor protector (WM: 14.5 to 20 A on a 17 A
drive; SPM PCC: 25 A on its LS drives).
Why: one drive's fault does not take the others down, and each can be isolated.
Seen in: Rainmaker, RRC, WM, SPM PCC; EnLink and the two stock panels for the single drive.
Varies: breaker or motor protector. `circuits.py` picks a 140MT protector today and has no range for 40 A;
the Circuits tab's Parts cell overrides it (PROTECTOR=1489-M3D630).

### ASM-004 A large single drive lands on two three-pole blocks with a ground lug beside each
Guideline (proposed, pending Jose). Incoming power and the motor leads of a single large drive land on a
three-pole distribution block each (Bussmann 16201-3, one in and one out a pole), each with its cover
(CPB162-3) and a ground lug beside it (Panduit LAMA1/0-14). When the incoming block also feeds the control
transformer it is the four-tap 16220-3.
Why: 6 AWG and larger does not go on rail terminals or in duct (LAY-027).
Seen in: EnLink 60 HP (2, 2, 2), stock 15 HP (2, 2, 2), stock 25 HP (16220-3 and 16201-3, 2 covers, 2 lugs).

### ASM-005 Several branches leave one distribution block with a tap for each and one to spare
Guideline (proposed, pending Jose). The block after the main has a load tap a pole for every branch (each
drive or starter, the control supply, the surge suppressor) and is not full. An open block takes its cover.
Seen in: Rainmaker (1492-PD3163, 6 taps: four drives and the 24 V supply), WM (three one-pole EPDB306, 6 taps:
two drives, the transformer, the air conditioner), RRC (PB1043 with cover PBC23), SPM PCC and PTS (PB5123, 12
taps).
Varies: one three-pole block or three one-pole.

### ASM-006 Motor leads: three terminals and a ground a motor
Guideline (proposed, pending Jose). Where motor leads land on rail terminals, each motor has three
feed-through terminals and one ground of the same size: UT 35 and UT 35-PE (3044225, 3044241) on most jobs,
UT 6 (3044131, 3044157) for small motors. The tool counts these from the Circuits tab.
Seen in: Rainmaker (12 and 4 for four motors), SPM PCC (48 and 16), PTS1 and PTS2 (24 and 8), WM (UT 6 for
two 10 HP motors; its three UT 35 and one PE are the incoming power).
Varies: none when the drive stands on blocks (ASM-004).

### ASM-007 Control power is a 24 V supply fed from the 480 V, or a control transformer; each with a breaker on both sides
Guideline (proposed, pending Jose). A 480 V input supply (1606-XLS480E-3) has a three-pole breaker ahead of it
(1489-M3D010, 1 A) and a one-pole breaker after it (1489-M1C150, 15 A on a 20 A supply). A control
transformer (Hammond or Automation Direct PH, 350 VA to 5 kVA) has a two-pole breaker on its primary, a
one-pole on its secondary and finger-safe covers on its terminals (FG4, FG5); the 24 V supply then runs from
the 120 V.
Seen in: Rainmaker (supply from 480 V); stock 15 HP (500 VA, 2907587 two-pole 5 A, 2907566 10 A), stock 25 HP
(500 VA, 1489-M2C020, 1489-M1C060, two FG4), RRC (350 VA, FG5, CP5.241), WM (5 kVA, 1489-M2C150, 1489-M1C500,
CP10.241).
Varies: by whether anything in the panel needs 120 V (air conditioner, receptacle, a customer's standard).

### ASM-008 A drive whose keypad is on the door needs the keypad and its door kit
Guideline (proposed, pending Jose). A drive bought without a keypad, or one whose keypad is to be used with
the door shut, takes the keypad and the door mounting kit as two lines: ABB ACS-CP-A with OPMP-01;
PowerFlex 750 20-HIM-A6 with the 20-HIM-B1 bezel. A PowerFlex 753 also takes its I/O module
(20-750-2262C-2R) and, on Ethernet, 20-750-ENET2P.
A keypad on the door, indoors or out, goes under a TAS padlocking hood (THD-1013 for a drive keypad; LAY-033).
Seen in: EnLink (ABB, with THD-1013), stock 15 HP and 25 HP (PowerFlex 753).
Varies: Rainmaker's Fuji drives have nothing on the door.
To check: EnLink's BOM puts ACS-CP-A and OPMP-01 on an ACS580, and its own description of OPMP-01 reads "for
use with ACS310, ACS355 and ACS550": confirm the ACS580's panel and door kit with ABB before quoting them.

### ASM-009 Grounding: a ground bar where there are rail circuits, a lug where a large ground lands
Guideline (proposed, pending Jose). A panel with branch circuits on rails has a ground bar (Eaton GBK10;
Square D PK12GTA; two on the SPM panels). A single drive standing on blocks has no bar: its grounds land on
the lugs beside the blocks (ASM-004). The incoming ground, and any conductor too large for the bar, takes a
lug bolted to the backplane (LAMA1/0-14; Ilsco MU250 or PB2-600-2N for the largest).
Seen in: Rainmaker (GBK10, one lug), SPM PCC (two GBK10, PB2-600-2N), PTS1 and PTS2 (two GBK10, MU250), WM
(PK12GTA), EnLink and the stock panels (lugs only).

### ASM-010 Surge protection on the mains is asked, not assumed
Guideline (proposed, pending Jose). A three-phase surge suppressor is on some drive panels and not others:
it is one of the decisions settled before the BOM (`archetypes.md`). On the rail it is Phoenix 2910386; on the
enclosure wall, shipped loose, Square D SDSA4040D.
Seen in: Rainmaker (2910386), stock 15 HP and 25 HP (SDSA4040D); not on EnLink, RRC or the SPM panels.

### ASM-011 Labels on a 480 V panel
Guideline (proposed, pending Jose). A "480 VOLTS" label (Brady 152371) and an arc flash and shock hazard
sign (Brady 101519); a "120 VOLTS" label (Brady 152349) when there is 120 V.
Seen in: 152371 on 7 jobs, 152349 on 5, 101519 on 4 (`python generator/jobs.py --show` for each).
Varies: EnLink's BOM has none.

### ASM-012 Reactors come as a pair of lines, sized to the drive's amps
Guideline (proposed, pending Jose). Where reactors are asked for (`archetypes.md`), the line reactor and the
load reactor are two lines of the same frame at the next rating above the drive's amps, the load one with
the higher inductance. Both bolt to the backplane under the drive (LAY-028).
Seen in: EnLink only (77 A drive: RL08002, 0.4 mH, line; RL08003, 0.7 mH, load; both 80 A).
Varies: one job. No table from drive size to reactor yet: ask for the catalog, or take the maker's selection
table and record it.

### ASM-013 An air conditioner brings its own breaker; the unit follows what the panel has to feed it
Guideline (proposed, pending Jose). A 480 V unit where the panel has no 120 V (EnLink: Hoffman G280646G050,
6,000 BTU/hr, on a three-pole 5 A supplementary breaker, Phoenix 1020019), a 120 V unit where a transformer
or a 120 V feed is there (Delta-T DI-02A-126, 2,000 BTU/hr; Hoffman N280416G051, 4,000 BTU/hr on WM). Fans
with a thermostat and outdoor shrouds are the other answer (Rainmaker: HF0924514, HG0900504, ATEMNOF,
HH09MS61004 x2). Size comes from the heat table (LAY-032).
Seen in: EnLink, WM, RRC, SPM PCC (one unit), PTS1 and PTS2 (two each), Rainmaker.
Varies: no rule yet for BTU/hr from the drives; where the 480 V unit's breaker is fed from is on the drawing,
not the BOM.

### ASM-014 A free-standing flange-disconnect enclosure is four lines
Guideline (proposed, pending Jose). The enclosure, its subpanel, a drip shield over the door, and the
operator adapter that fits the disconnect handle to the flange cutout.
Seen in: EnLink (Hoffman A84XM4024FTC, A84PM40, ADK42A, ABS). The SPM panels use A72CPX7218LPFTCG with A72P72.
Varies: one job shows the drip shield and adapter.

### ASM-015 Hardwired control to a drive: a short strip of control terminals with one fused and one ground
Guideline (proposed, pending Jose). A drive run from another system by wire has a rail of control terminals:
feed-through terminals for the signals (UT 4-MTD 3046184, and two-level UT 4-L/L 3214362 where a signal
needs two wires), one fused terminal for the 24 V leaving the panel (UT 4-HESILED 3046090), one ground
(3046223), end covers, a marker carrier a group and two end clamps. The drive's own 24 V serves them: there
is no separate supply when nothing else needs one.
Seen in: EnLink (5, 6, 1, 1; 4 covers 3047141, 6 marker carriers, 2 clamps), Rainmaker (24 UT 4-L/L and 8
fused between four drives).
Varies: the count is the signal list: ask for it (run, speed reference, running, fault, reset).

### ASM-016 Rail, clamps, marker carriers and duct are counted from the layout
Rule. They are not chosen: `layout.py --bom` counts them from the plan (DRW-019).

## Starters

Added 2026-11-13 from SPM PCC, PTS1 and PTS2, WM and the Exxon stock pump panel. ASM-017's pairs were read off
PTS1 sheet 14 (480 V power distribution); the rest from the BOMs.

### ASM-017 A starter is a protector, a contactor and an overload, a set a motor; a drive takes the protector alone
Guideline (proposed, pending Jose). Two styles are on TAS's jobs.
Protector style: a three-pole 140MT motor protector, which is the overload too, then a 100-C contactor with a
24 VDC electronic coil (100-CxxEJ10; the 97 A is 100-C97DJ10), then the motor terminals (ASM-006). C frame
140MT-C3E to 25 A, D frame 140MT-D9E to about 36 A.
Traditional style: short-circuit protection that is not an overload (a three-pole class CC fuse holder
CCP2-3-30CC with LP-CC fuses, or a magnetic-only 140MG motor circuit protector), then the contactor, then an
E100 electronic overload relay on the contactor (193-1EF.., by amps), with its rail adapter (193-1EPB) where it
stands apart.
A drive in the same panel has the protector ahead of it and no contactor (ASM-003). The coil is switched by the
PLC output's interposing relay.
Seen in: PTS1 sheet 14, protector over the motor's full-load amps then contactor: 60 HP 77 A: 100 A
(140MG-H8E-D10), 97 A; 50 HP 65 A fan: 90 A (140G-G2C3-C90), 85 A; 5 HP 7.6 A: 10 A (140MT-C3E-C10), 9 A; 2 HP
3.4 A: 6.3 A (140MT-C3E-B63), 9 A. Its drives: 50 HP PowerFlex 755 behind 90 A, 7.5 HP PowerFlex 523 behind 20 A
(140MT-D9E-C20). SPM PCC: 13 protectors and 12 contactors from 9 A to 85 A. Traditional: Pioneer Stingray
(W245315: four starters, four CCP2-3-30CC, four 100-C30EJ10, E100 relays in three ranges, fuses LP-CC 5 to 30 A
stocked a dozen each); EOG Pecan (W246416: 140MG-G8P-C15, 100-C09D10, 193-1EFCB).
Varies: the protector's rating ran 1.3 to 1.4 times full-load amps on the fixed-trip frames and the next
adjustable range up on the 140MT; the contactor is the first size at or above full-load amps (9 A the smallest
used). This is what the jobs show, not a sizing rule (`Library/Sizing.xlsx`). The Exxon stock pump panel buys the
starter complete (1232X-BNCD-A2G-24, a NEMA pump panel with disconnect) and adds only controls round it.
To check with Jose: PTS1's 60 HP and 50 HP starters stand behind a 140MG motor circuit protector and a 140G
breaker, neither of which is a motor overload, and the BOM lists no overload relay for them.

### ASM-018 Power monitoring on the main is three current transducers, a monitor, a phase relay and fused taps
Guideline (proposed, pending Jose). Asked, not assumed. Where the incoming power is monitored: three AcuAmp
flexible current transducers round the main conductors (ACTR500-42L-S on 400 A, ACTR2000-42L-S on 1200 A), a
PowerMonitor 500 (1420-V2A-ENT), a three-phase monitor relay (PAP480) on its socket (70169-D), and the voltage
taps through class CC fuse terminals (UK 10,3-CC HESI N 3048580: six terminals, three KTK-R-5 and three
KTK-R-2).
Seen in: SPM PCC, PTS1, PTS2. The Exxon stock pump panel has a phase monitor alone (SLA-440-ALE).

### ASM-019 A plug-in relay brings its socket
Guideline (proposed, pending Jose). One socket a relay, the socket the maker lists for that relay.
Seen in: Exxon stock pump (three RH2B, three SH2B-05), WM (700-HB33A1-3-4 on 700-HN153; RPM22F7 on RPZF2), APSO
RIO (eight RPM22BD and one RPM22F7 on nine RPZF2), SPM (PAP480 on 70169-D).
Varies: the Phoenix PLC-RSC interposing relays are relay and base under one number.

### ASM-020 A control transformer on a bought starter is fused both sides, not breakered
Guideline (proposed, pending Jose). Where the panel is a purchased starter with controls added, the control
transformer (Hammond SP100MQMJ, 100 VA) has finger guards (two SPFG1), a two-pole class CC fused disconnect on
its primary (CCP2-2-30CC, two LP-CC-1) and a one-pole on its secondary (CCP2-1-30CC, LP-CC-2).
Seen in: Exxon stock pump panel.
Varies: TAS-built panels use breakers both sides (ASM-007).

## PLC and RIO panels

Added 2026-11-13 from nineteen PLC and RIO BOMs (Civitas well pads and main, RENA, SPM RD and RIO, Titan,
Magnolia, Brookston, JH Operating, Mutts Cutts, XTO, Ardmore, APSO, HOFL). What each I/O point brings (the fused
terminal a DI, the fused terminal with ground an analogue, the relay and terminal a DO) is in `drawing.md` and
counted by the BOM tab; those counts were checked here and hold: one UT 4-PE/L/HESILED (3214321) an analogue
channel on Civitas main, RENA, SPM RD, Magnolia, HOFL main and RIO and SPM PCC; one relay (2966171, or 2909524
on the SPM panels) and one UT 4-MTD an output. The two Civitas well pads carry 8 and 16 more analogue terminals
than channels.

A Siemens job TAS built (W2610046, twelve S7-1500 and ET 200SP panels; BOM export read 2026-11-13) carries the
same TAS parts round a different rack: enclosure with its subpanel (ASM-024), fibre distributor with SFPs in
the switch (ASM-026), ground bar, end clamps, marker carriers, nameplates, the same fused terminals and
relays. Its per-point counts do not follow the Allen-Bradley panels (CP-2.1: 32 relays for 48 outputs, 12
analogue terminals for 16 channels), so those counts are checked on the drawings, not assumed, on a Siemens
panel. New on it: cable entry frames (Bimed BRM29-2, five a panel) and a multiple-power-source label.

Nine BOM exports read 2026-11-13 (`Samples/boms/`, in `Library/Jobs.xlsx` as "BOM export" jobs) include five
jobs these entries were not written from: Pioneer Stingray and EOG Pecan starters, Space X booster station, NGL
Buffalo Thunder (SWD, injection, metering and solar panels) and Coldstream PLC 004. On those the entries hold:
a disconnect with its operator (ASM-001), distribution blocks with covers (ASM-005), three terminals and a
ground a motor (ASM-006: Pioneer, 12 and 4 for four motors beside the incoming), control transformer with a
breaker each side and a cover (ASM-007: EOG), phase monitor on its socket (ASM-018, 019), one kit or base an
I/O module (ASM-021: Space X 8 and 8; Pioneer 4 POINT modules, 4 bases), the emergency stop with its shroud
(ASM-022), a 15 in screen under THD-1418 (ASM-023), enclosure with subpanel (ASM-024), a light and switch a door
(ASM-025), one relay an output. An analogue channel's terminal is 3214321 or the unfused 3214360 (Space X: 16
and 16 for 32 channels).

### ASM-021 Every I/O module brings its terminal kit
Guideline (proposed, pending Jose). 5069: one 5069-RTB18-SCREW an I/O module, and one power kit for the
controller or adapter (5069-RTB64-SCREW; 5069-RTB5-SCREW on the 5069-AENTR). POINT I/O: one 1734-TOP base a
module.
Seen in: Civitas East pad 1 (11 modules, 11 kits), RENA (12, 12), SPM RD (6, 6), Magnolia (8, 8), HOFL main
(16, 16) and tank farm RIO (14, 14); SPM RIO (24 POINT modules, 24 bases), APSO (9, 9).
Varies: Civitas main lists 9 kits for 10 modules. 5069-ECR (the end cap) is listed on SPM RD and the SPM
starter panels only: it ships with the controller.

### ASM-022 An emergency stop brings its guard
Guideline (proposed, pending Jose). The push-pull operator and its shroud are two lines: Eaton 10250T5B63-1X
with the half shroud 10250ED1241, or Allen-Bradley 800T-FX6A1 with the guard 800T-N381.
Seen in: the Eaton pair on Civitas pads, RENA, Mutts Cutts, HOFL main and RIO, SPM PCC and PTS; the 800T pair
on JH Newbury IDEC and Ricky Bobby. Titan (C1D2) uses 800T-FX6AF with the Eaton shroud.

### ASM-023 An HMI on the door brings a TAS hood sized to it
Guideline (proposed, pending Jose). The hood is its own line (LAY-033).
Seen in: 7 in Graphite with THD-1013 (Mutts Cutts, Ardmore); 10 in Graphite with THD-1013 (JH Newbury IDEC)
and THD-1214 (Brookston); 15 in Graphite with THD-1214 (Civitas pads, RENA) and THD-1418 (Ricky Bobby); 19 in
panel computer with THD-1522 (Titan).
To check with Jose: the 10 in and the 15 in each appear under two hood sizes; which is current.

### ASM-024 An enclosure and its subpanel are two lines
Guideline (proposed, pending Jose). The subpanel is bought apart and is the maker's panel for that enclosure.
Seen in: Hoffman CSD483612 with CP4836, CSD363612 with CP3636, CSD603612 with CP6036, CSD423612 with CP4236,
CSD303010 with CP3030, CSD302410 with CP3024, CSD242410 with CP2424; A48H3612SSLP3PT with A48P36;
A48H4812WFSSLP3PT with A48P48; A72CPX7218LPFTCG with A72P72; Saginaw SCE-60EL4812LP with SCE-60P48.

### ASM-025 A large enclosure has a light and a door switch a door
Guideline (proposed, pending Jose). Asked, not assumed, on enclosures 48 in and taller: an LED light with its
door-activated switch, one pair a door.
Seen in: RENA, two doors (two Finder 7L.46.0.024.2200, two SCE-LSA); HOFL main and RIO (one 7L.46, one ALFSWD);
SPM PCC and PTS (two Banner WLB32C285PB with magnets LMBWLB32MAG, two SCE-LSA).
Varies: none on the Civitas, JH and Brookston panels of the same size.

### ASM-026 Fibre in brings a patch panel and a converter or SFPs
Guideline (proposed, pending Jose). Where the panel's network leaves on fibre: a rail patch panel
(DINSPACE SNAP-12ST-SC-MM; Phoenix 1019710 on Titan) and either a media converter (Moxa IMC-101-S-SC-T) beside
an unmanaged switch, or SFP modules in a managed switch (four TN-GLC-LX-SM-RGD in a SISGM1040-284-LRT).
Seen in: Civitas well pads (converter), HOFL main (SFPs), Titan.

### ASM-027 Fuses are listed, one a fused terminal, on some BOMs and left off others
Guideline (proposed, pending Jose). Where listed, the fuse count equals the fused-terminal count and the
ratings follow the circuit drawings.
Seen in: SPM RIO (173 fused terminals, 173 fuses: 136 GMC-250-R, 37 GMC-1-R), SPM RD (64 and 64). Not listed on
the Civitas, RENA, Magnolia or HOFL BOMs.
To check with Jose: whether the BOM always lists them.

### ASM-028 A 24 V system with battery backup is a supply, a DC-UPS controller and its battery
Guideline (proposed, pending Jose). Asked, not assumed. PULS: the supply (CP20.241, or QS40.241 for 40 A), the
DC-UPS controller of the same amps (UB20.241, UB40.241) and a battery module (UZK24.122 with the 20 A). Two
supplies, or a supply and a battery bus, join through a redundancy module (PULS YR40.241, YR20.242, YR2.DIODE;
1606-XLSRED40 with two 1606-XLB480E).
Seen in: Space X booster station (W269239: CP20.241, UB20.241, UZK24.122), RENA (QS40.241, UB40.241), Ricky
Bobby (UB20.241), NGL main SWD panel (CP20.241 with YR40.241) and remote injection panel (CP10.241 with
YR2.DIODE), SPM PCC and PTS.
Varies: a 120 VAC UPS in the panel instead (APC SMT1500C: WM, Space X).

### ASM-029 A saltwater disposal panel with a screen has a panel computer and a monitor
Guideline (proposed, pending Jose). OnLogic Karbon K410 on the rail and a panel-mount monitor on the door, in
place of an HMI terminal; an air conditioner where the enclosure is sealed (ASM-013).
Seen in: Magnolia Tahoe SWD main and RIO (K410, Maple MON1016APHV2), NGL Buffalo Thunder main SWD and remote
injection panels (W2610492: K410, 22 in HIS-ML22-STTD, SCE-AC1000B120V).

## Not written yet

Solar skids (NGL Buffalo Thunder has three with their batteries, charge controller and inverter), C1D2 and purged panels.
The jobs are in `Library/Jobs.xlsx`.
