# Typicals

A typical is one way of wiring one point; each lives in `generator/typicals/`. Drawn today, and
seen in the samples but not drawn yet (the backlog, roughly in order of how often they appear).

## Drawn
| Typical | What | Seen in |
|---|---|---|
| DI-DRY | fused 24V (1A per point) to a dry contact, back to the input | every PLC sample |
| DO-RELAY | output drives an interposing relay; its contact switches 24V to an unfused UT 4-MTD field terminal | Waste Connections, Civitas pads |
| DI-DIST | 24VDC from the distribution terminals, no fuse per point, to a contact (NO, or NC jumpered when unused) or a 3-wire photo eye (M12 pins 1/3/4), back to the input; for OEM boxes built to the customer's design | AESI W245536 REV 3.0 4001A/B |
| DO-DRY | the controller's own relay contact straight to a field terminal; its common fed by the customer (AC or DC) | AESI W245536 REV 3.0 5001A, 4002, 4003 |
| DO-COIL | the controller's own relay contact drives a 120VAC relay coil in the panel (A2 to X2); its common fed from L1 | AESI W245536 REV 3.0 5001B |
| AI-2W | fused 24V (1/4A) loop-powering a 2-wire transmitter into IN+; last IN- back to 0V | every PLC sample |
| AO-2W | output to a 2-wire field device; a wire at line 7 (700007, 18AWG:BLK) ties the OUT- commons to the AO- returns | Waste Connections (JED Pond RIO and Main Pump 7000) |
| RS485-DEV | powered Modbus device on an RS485 sheet (8000 up, DRW-028): gateway pair to the hub, port A and B to the TS:MODBUS terminals, fused 24V and 0V to P+ and P-, four devices to a sheet | RENA CTB 8000-8008, Civitas University 8000-8001, Magnolia |

## Backlog
| Typical | What | Seen in |
|---|---|---|
| RS485-FANOUT | paralleled A/B/GND terminals per COM port, no fuse | Cow Horn RMC, ABB XIO |
| AO-FUSED | 1/4A fuse in the AO + leg, OUT- to a ground strip | Civitas University, Exxon Ardmore |
| DO-RELAY-0V | relay contact feeds the field device; a UT 4-MTD per point is its 0V return | Civitas pads, RENA |
| DO-AC-RELAY | output, rated relay, contactor, switching a 120VAC load (heat trace, strobe) | ECU005, Arkema |
| AI/AO 4-PER-SHEET | analog cards with an internally linked negative, four channels per sheet | Magnolia |
| BRICK | points on a brick controller (Red Lion E3, Moxa E1242): device terminal map, strips per kind | XTO OK Solar, Exxon Ardmore |
| FIELD-CONNECTOR | field wiring through a multi-pin connector per well (Turck 19-pin) with a pin map | XTO OK Solar |
| DC-STATUS | battery or DC power status into DI 0 on solar panels | Cow Horn |
| MOTOR-ATL | across-the-line branch: protector, contactor, TS:Mn, motor (DRW-029); a DO relay contact to the coil, the auxiliary contact back as a DI | SPM PCC, PTS1, PTS2 |
| MOTOR-VFD | drive branch: protector, drive, TS:Mn, motor; run from a DO, fault and run status to DIs, speed from an AO, feedback to an AI (DRW-032) | SPM PCC, PTS1, PTS2, Rainmaker |
| AI-UNIVERSAL | five positions per channel for 2-, 3- and 4-wire transmitters (DRW-031) | SPM PCC, PTS1, PTS2 |
| AI-SELF | self-powered signal on the fused terminal, return to 0V | SPM RIO, PTS |
| MOTOR-BYPASS | drive with isolation and bypass contactors and an overload | Vertex (one sample, 2023 template) |
