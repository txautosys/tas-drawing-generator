# Panel types

What each kind of panel TAS builds is for, and what it usually holds. A new panel starts from
the closest type and the closest panel we have built of it (LAY-009). Evidence: the sample
packages; detailed notes per package in `Samples/notes/` (in git; the packages are not).

| Type | What it does | Platform seen | Enclosure seen | Sheet set | Examples |
|---|---|---|---|---|---|
| RIO | Remote I/O on a network, no controller | 5069-AENTR + cards | 36x30 (CP3630) | full: ENC SUB RACK TSDC 1000 2000 I/O | Waste Connections Pond, Well, Tank Farm RIOs |
| Main PLC panel | Facility controller, comms to RIOs and devices | 5069-L3xxER + cards, gateways, RS-485 hubs, HMI | 36x48 (CP4836), 60x36 (CP6036), 48x48 | full set; layout sometimes on the BOM sheet | HOFL Main Pump, Civitas University, Magnolia retrofit |
| Well pad PLC | One controller per pad, a card per well group | 5069-L310ER (+AENTR split rack) | 36x48 (CP4836) | full set | Civitas East and West pads (one template, 5-9 AI cards) |
| CTB / facility PLC | Central tank battery: tanks, pumps, LACT, comms | 5069-L320/330ER, 12+ cards, DA30D, Comfront hubs, DC UPS | 60x48 floor-standing, 36x36 | full set, layout on BOM sheet | 3R RENA CTB, Brookston Jordan Pad |
| Skid control | Controller and I/O for one skid or unit | 5069, Micro800 (2080), 1769 | 24x24 to 60x48 | full set to short set | ECU005 skid (C1D2), Mutts Cutts (1769 / 2080), XTO ETX |
| Small brick-I/O panel | Few points on a brick controller or gateway | Red Lion E3 / DA30, Moxa E1242 | 24x24, 30x30 | short set, strips per point kind (4-8 positions) | XTO OK Solar, Exxon Ardmore |
| Drive panel | Variable frequency drives for motors, with their protection and control power | Fuji FRENIC, PowerFlex 525 and 753, ABB ACS580; no controller, or a rack beside the drives | 42x36 to 84x39 free-standing | CVR TOC SYM BOM ENC SUB TSDC 0000 2000 | Rainmaker (4 drives), 15 and 25 HP stock VFD, EnLink 60 HP, Landfill, RRC Ethos |
| Solar / DC panel | Battery-fed panel, no AC | MPPT charger, 24V or 12V battery, any controller | 30 in wide, battery box separate | power sheet starts at the battery; separate battery-box package | Cow Horn solar skid, XTO OK Solar |
| Analyzer / GC panel | Houses a gas chromatograph and its utilities | none | 60x36x24, 72x24x24 | CVR BOM ENC SUB + one power sheet | Coldstream GC (C1D2) |
| Power / UPS panel | 24VDC UPS or power for other panels | PULS supply + DC UPS + batteries | double-shelf aluminium | ENC SUB 1000, wires named by function | Brookston UPS |
| Comms / RMC panel | Radios, switches, RS-485 fan-out | ABB RMC, Moxa | 24x24 | short set; strips horizontal, bottom duct | Cow Horn RMC |
| Purged / power-control box | Equipment power in a hazardous area | purge unit, rated disconnect | small | short set | QDos (C1D2 by purge) |
| Other | Steel racks, gas carts, ticketing | | | mechanical views | Civitas Holly rack, LyondellBasell gas cart, Magnolia ticketing |

Platforms beyond 5069 (1769, Micro800, IDEC FC6A, ABB XIO, Red Lion E3, Moxa bricks) each
need a platform entry: point counts per module, terminal map, how strips are named.

## What is settled before the BOM

The major parts do not complete a panel: some lines on a TAS BOM come from decisions the salesman and the
designer made in conversation, and none of those can be worked out from the parts (Rainmaker: a completion
written from the drives alone matched what judgment could reach and missed exactly the decided lines;
`Samples/notes/rainmaker_vertex_apso.md`). For each panel type this is the list to go through. Ask only what
the request, the pasted BOM or the similar job does not already answer; put each answer and the parts it
brought on the workbook's Request tab.

### Drive panel
Guideline (proposed 2026-11-12 from Rainmaker and the four packages in `Samples/notes/drive_panels.md`;
pending Jose).

- **One panel or two.** Whether the 480 V stands apart from the controller. Rainmaker: two, a drive panel
  and a PLC panel. WM and RRC: one, with the 480 V area behind its own duct (LAY-023).
- **Indoors or outdoors, and the area.** Sets the enclosure's rating and material, and what cooling needs to
  stay weathertight. Rainmaker outdoors: a shroud kit on each fan and grille (HH09MS61004 x2).
- **Cooling.** Filter fans with a thermostat (Rainmaker: ATEMNOF, HF0924514, HG0900504) or an air conditioner
  on the left side wall (EnLink 6000 BTU/hr, WM 4000 BTU/hr with a heat table by part, RRC). It follows from
  the drives' heat loss and the ambient; no sizing table for it yet.
- **Main protection and its handle.** A breaker with a through-door handle (Rainmaker: BDL36150 and S29338,
  quoted in place of the fused disconnect first asked for), a fused disconnect on a flange (EnLink 1494U), a
  disconnect with a shaft handle (WM, stock VFD), or fed from protection elsewhere.
- **Surge suppressor on the mains.** Rainmaker on the designer's advice (2910386, on the rail); the stock VFD
  has one on the side wall.
- **Branch protection for each drive.** With more than one drive each has its own: a 1489-M breaker
  (Rainmaker), a 140MT protector (WM), a breaker a drive (RRC). One drive behind the main has none (EnLink,
  stock VFD).
- **Reactors.** EnLink has a line and a load reactor on a 60 HP; the others have none. The customer's
  standard or the motor lead length decides.
- **Control power.** A 24 V supply fed from the 480 V (Rainmaker 1606-XLS480E-3, which also feeds the PLC
  panel) or a 120 V transformer (stock VFD 500 VA, RRC 350 VA, WM 5 kVA) with its breakers; and which panel
  holds the UPS (Rainmaker: the PLC panel).
- **How the controller talks to the drives.** Modbus RTU (Rainmaker), Ethernet, or hardwired run, speed and
  status. It sets the control terminals a drive gets (Rainmaker: 24 between four drives) and whether the
  panel needs a switch.
- **Safety.** An E-stop and a safety relay, and which panel they are in (Rainmaker: the PLC panel).
- **What is on the door.** Drive keypads (EnLink under a hood, stock VFD behind an access panel), HOA,
  E-stop, reset, lights, a speed pot (stock VFD); or nothing (Rainmaker).
- **Where the motor leads land.** Terminals a motor on a rail (Rainmaker 3 x UT 35 and a PE each, WM, RRC),
  or a distribution block under a large drive with a ground lug beside it (stock VFD, EnLink; LAY-027).
