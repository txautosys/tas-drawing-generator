# Micro850 terminals: 2080-LC50-48QWB, 2080-IF4, 2085-OF4

Facts from Rockwell publications (literature.rockwellautomation.com); page numbers are the
printed ones.

## 2080-LC50-48QWB (28 inputs 24V DC/AC, 20 relay outputs)

Source: Micro850 48 Point Programmable Controllers Installation Instructions, 2080-IN008C-EN-P
(August 2017), p12 "Wire the Controller" (figure 45039, shared with 2080-LC50-48AWB).

Four 16-pin terminal blocks. Inputs on blocks 1 and 3, outputs on blocks 2 and 4 (block numbers
as printed under each strip).

| Pin | TB1 (input) | TB3 (input) | TB2 (output) | TB4 (output) |
|---|---|---|---|---|
| 1 | COM0 | I-13 | +DC24 | CM7 |
| 2 | I-00 | I-14 | -DC24 | O-07 |
| 3 | I-01 | I-15 | CM0 | O-08 |
| 4 | I-02 | I-16 | O-00 | O-09 |
| 5 | I-03 | I-17 | CM1 | O-10 |
| 6 | I-04 | I-18 | O-01 | O-11 |
| 7 | I-05 | I-19 | CM2 | CM8 |
| 8 | COM1 | COM3 | O-02 | O-12 |
| 9 | I-06 | I-20 | CM3 | O-13 |
| 10 | I-07 | I-21 | O-03 | O-14 |
| 11 | I-08 | I-22 | CM4 | O-15 |
| 12 | I-09 | I-23 | O-04 | CM9 |
| 13 | I-10 | I-24 | CM5 | O-16 |
| 14 | I-11 | I-25 | O-05 | O-17 |
| 15 | COM2 | I-26 | CM6 | O-18 |
| 16 | I-12 | I-27 | O-06 | O-19 |

Groups (brackets on the same figure):

- Inputs: COM0 = I-00..I-05; COM1 = I-06..I-11; COM2 = I-12..I-19 (TB1-15, 16 and TB3-1..7);
  COM3 = I-20..I-27.
- Outputs: CM0..CM6 one output each (CM0 = O-00 ... CM6 = O-06); CM7 = O-07..O-11;
  CM8 = O-12..O-15; CM9 = O-16..O-19.
- Power: +DC24 (TB2-1), -DC24 (TB2-2), the controller's only 24V input.

Plug-in slots: five (2080-IN008C p8: "can accommodate up to five plug-in modules"). Numbered
1 to 5, slot 1 the far left (Micro800 Plug-in Modules User Manual 2080-UM004F-EN-E, Feb 2026,
p37, SlotID "1…5 (starting with the far left slot 1)").

Expansion I/O: up to four 2085 modules on the right, ended by a 2085-ECR (2080-UM002S-EN-E,
April 2026, p17 and p44).

Lifecycle: discontinued 2023-07-31; Rockwell's functional replacement is 2080-L50E-48QWB
(rockwellautomation.com product page for 2080-LC50-48QWB).

## 2080-IF4 (plug-in, 4 analog inputs)

Plugs into a plug-in slot on the controller's face: no rail, no added width (2080-UM004F p14,
Chapter 2).

Source: 2080-UM004F p14, Table 4, 12-pin female terminal block, 2080-IF4 column.

| Pin | Terminal | Pin | Terminal |
|---|---|---|---|
| B1 | VI-0 | A1 | COM |
| B2 | CI-0 | A2 | VI-2 |
| B3 | COM | A3 | CI-2 |
| B4 | VI-1 | A4 | COM |
| B5 | CI-1 | A5 | VI-3 |
| B6 | COM | A6 | CI-3 |

VI-n is the voltage input, CI-n the current input of channel n.

## 2085-OF4 (expansion, 4 analog outputs)

Source: Micro800 4-channel and 8-channel Analog Voltage/Current Input and Output Modules
Installation Instructions, 2085-IN006G-EN-P (April 2025), p6, wiring figure. One 12-pin RTB,
top to bottom:

| Pin | Terminal |
|---|---|
| 1 | CO-0 |
| 2 | VO-0 |
| 3 | COM0 |
| 4 | CO-1 |
| 5 | VO-1 |
| 6 | COM1 |
| 7 | CO-2 |
| 8 | VO-2 |
| 9 | COM2 |
| 10 | CO-3 |
| 11 | VO-3 |
| 12 | COM3 |

CO-n is the current output, VO-n the voltage output of channel n, COMn its return. Pin numbers
are the RTB positions top to bottom in the figure; the figure prints no pin numbers.
