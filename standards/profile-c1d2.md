# Profile: Class I, Division 2

Switched on for a panel that sits in, or serves, a Class I Div 2 area. What TAS does today, from
the samples (Titan Williams, ECU005 skid, Arkema, Coldstream GC, QDos); and proposals, marked as
such, for Matt to accept or strike.

## What TAS does

### C1D2-001 The rating lives in the parts
Rule. Every part in or on the panel that is in the classified area is a C1D2-rated part, and its
BOM description says so ("C1D2", "Class I Div 2", or class/group/T-code). The drawings change
little; the BOM changes a lot.
Seen in: ECU005 (rated breakers, Ex relays, light, signal conditioner, redundancy module, radio;
C1D1 T3 heater), Coldstream GC rev D (rated breakers, selectors, heater, seals), Titan.

### C1D2-002 Rated substitutes
Guideline. The usual swaps: PLC-RSC 24DC/21 relay to its /EX version; thermal-magnetic breakers
(1489) to Phoenix hydraulic-magnetic (2907194-99); a rated enclosure light, radio and redundancy
module; seals and rated hubs at conduit entries.
Seen in: ECU005, Coldstream GC.

### C1D2-003 AC loads through relays
Guideline. AC loads (heat trace, strobes) are switched by a rated relay or contactor driven from
an output, never straight from an I/O point.
Seen in: ECU005 heat trace (DO, Ex relay, contactor), Arkema strobes.

### C1D2-004 Isolated I/O rail
Guideline. The I/O sits on isolated DIN rail bonded to its own ground (ISOGND1), with a sheet
note saying so.
Seen in: Titan, ECU005 (the note appears; the ground bar is not drawn or on the BOM).

### C1D2-005 Three ways to meet it
Guideline. TAS has met C1D2 three ways: rated parts in a general-purpose enclosure (Coldstream rev
D, ECU005); a purge system with general-purpose parts inside (QDos: purge unit and rated
disconnect); rated field devices with the panel outside the area (gas cart, Arkema). Which one is
a decision per job.

## Proposals (not yet TAS practice)

- P1. A classification note on the cover or TAS sheet: the method (rated, purged, outside the area),
  class, division, group and T-code. No sample states it today.
- P2. Draw the ISOGND bar and put it on the BOM whenever C1D2-004 applies (the samples name a bar
  they never draw).
- P3. A hazardous-area nameplate on the nameplate (PLA) sheet.
- P4. In the part library, a Rating column (C1D2, C1D1, general) and a "rated equivalent" column,
  so the profile can swap parts and the ERC can flag any unrated part on a C1D2 panel.
