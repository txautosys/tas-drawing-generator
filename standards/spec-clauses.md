# Spec clauses

Clauses that keep turning up in bid specs and land on a panel, each with TAS's answer, so the BOM
answers them on day 1 instead of after the price is built. Finding them in a bid set is outside this tool's
scope (GROUNDING, Scope); when the user names one, this file is what the panel does about it.

An entry whose source says "agent" is the agent's recommendation on that job, not yet Matt's
ruling: apply it, say so, and change the entry when Matt rules (GROUNDING, "How knowledge is recorded").

### SPC-001 VFD bypass package in the drive spec
Guideline. A drive spec that asks for a full bypass (door-interlocked breaker, output and bypass
contactors, drive-only fast fuses, bypass overloads, single-phase detection, stand-alone bypass)
is excluded in the quote unless the drawings show the bypass. The panel has no bypass.
Why: the text is HVAC drive-with-bypass boilerplate; a bypass adds two contactors, fuses and an
overload per drive and usually a larger enclosure.
Seen in: Ranchland booster drive panel (16160 ¶2.1.F; sheet 39 shows none)   Source: Matt 2026-11-19
Varies: price it as an add when the owner's drawings show a bypass or the owner asks.

### SPC-002 Pulse count and harmonics
Guideline. "12-pulse" or "THD under 5%" against a 6-pulse drive: quote the 6-pulse drive with its DC
choke and a line reactor as the approved equal, state that harmonic distortion is not guaranteed,
and offer a harmonic calculation as an add.
Why: a 6-pulse drive with a 5% reactor runs about 30–40% current THD; low-harmonic drives or
filters are a different price.
Seen in: Ranchland (sheet 39 "12 PULSE ABB ... OR APPROVED EQUAL WITH INPUT FILTERS"; 16160 ¶1.4.A.5)
Source: Matt 2026-11-19 (6-pulse with reactor); agent (THD wording)

### SPC-003 Drive comms protocols with no gateway
Guideline. A spec that asks for Modbus, N2, FLN and BACnet MS/TP built in, no gateways: where the
control path is hardwired run, status and 4–20 mA speed, state the drive's built-in protocol and
take the rest as an exception.
Why: the protocol list is HVAC text; the panel does not use the serial port.
Seen in: Ranchland 16160 ¶2.1.D   Source: agent 2026-11-19

### SPC-004 Motor space heaters
Guideline. Where the motor spec or the one-line gives the motor a space heater, the drive or starter
panel carries the heater circuit: a relay that drops the heater while the motor runs, and heater
terminals. Heater power comes from the lighting panel unless the drawings feed it from the panel.
Why: the motor vendor supplies the heater, nobody else switches it.
Seen in: Ranchland (11130 ¶2.01.H "provided with motor space heaters"; sheet 39 one-line)
Source: agent 2026-11-19

### SPC-005 Control circuit fuses Class CC
Guideline. "Control circuits: Class CC, time delay": comply on control power (Class CC holders on
the control transformer or supply feed). I/O point fusing stays on fused terminals.
Why: the cost is small; an exception on it reads as a shop that cannot do the work.
Seen in: Ranchland 16475 ¶3.02.A   Source: agent 2026-11-19 (exception dropped under the proposal lens)

### SPC-006 Ring-tongue lugs on instrument cable
Guideline. "Terminate on crimp ring-tongue lugs": comply on the analog field rows with stud-type
terminals; the rest of the panel stays on DIN terminals with ferrules.
Seen in: Ranchland 16121 ¶3.2.C.1   Source: agent 2026-11-19

### SPC-007 Nameplates fixed with stainless screws
Guideline. Engraved nameplates on self-tapping stainless screws when the spec says so (no adhesive);
on a NEMA 12 or 4 door the holes are sealed. Colors follow the drawings when drawings and spec differ,
and the submittal says which.
Seen in: Ranchland (16195 ¶2.02.E; sheet 44 white on black against 16195 black on white)
Source: agent 2026-11-19

### SPC-008 "UL listed as a complete assembly" and SCCR on the label
Rule. When the spec asks for the assembly, not only its parts, to be UL listed, or for an SCCR on the
UL label, the panel needs a UL 508A label and an SCCR at or above the available fault current. Ask for
the available fault current at bid; no number, no SCCR claim. Whether the panel carries the label is
Matt's call on each job.
Seen in: Ranchland (16160 ¶1.2.B.1, ¶2.1.F.3; sheet 45 note 2 "65K AIC")   Source: agent 2026-11-19

### SPC-009 Drive warranty beyond the maker's
Guideline. A drive warranty longer than the maker's standard is priced, not excepted: the maker's
extensions run from delivery, so a term from Substantial Completion needs the longer extension.
Cover for accidental damage, lightning, collision or moisture is an exception; no maker sells it.
Seen in: Ranchland (16160 Pt 3 ¶3.A: 36 months from Substantial Completion with accidental damage;
ABB standard 1 year, extensions 36 or 60 months from delivery)   Source: agent 2026-11-19, terms with Matt

### SPC-010 Backup level switch overrides the controller
Guideline. A backup float or electrode that "overrides" the level transmitter is wired through a relay
straight into the pump run circuits, independent of the PLC, and stops and restarts the pumps on its
own (TCEQ low-level cutoff).
Seen in: Ranchland (16903 ¶1.3.A; bid form B.07 "backup manual float"; sheet 3 TCEQ note 16)
Source: agent 2026-11-19

### SPC-011 Disconnect maker list without our standard brand
Guideline. When the spec's disconnect or breaker maker list leaves out the brand on the BOM, either
switch to a listed maker or state the substitution as an exception; never leave it silent.
Seen in: Ranchland (16165 ¶2.01 Eaton, GE, Siemens, Square D; BOM Rockwell 194R; 16476 closed list
with no "or equal")   Source: agent 2026-11-19
