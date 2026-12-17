# Converting a customer's design to TAS parts

When a customer hands over a panel designed with another maker's parts and asks TAS to build it in
Allen-Bradley, the BOM starts from the customer's own parts list, not from a blank request. Every entry is a
Guideline, proposed 2026-11-13 from one job (a European EPLAN design with Siemens parts) and pending Jose.

### CNV-001 Read the customer's parts list first
Guideline. An EPLAN schematic carries PARTS LIST pages: `python generator/bom_from_eplan.py <pdf> <out.xlsx>`
reads them as drawn (device tag, maker, order number, description, technical data, quantity). Terminal blocks
are not on them: EPLAN keeps terminals on the terminal diagrams, so they are counted the TAS way, from the
I/O and the circuits.

### CNV-002 Swap line by line, and say who settles each line
Guideline. One row a line as drawn: the part proposed, the basis, who settles it. An exact catalog number only
where TAS has used the part (`Library/Jobs.xlsx`); elsewhere the family, the number left to pick. Lines sort
into four piles: a TAS standard part of the same rating (breakers, protectors, terminals, supply, switch);
a part that drops out (base units, memory cards, the enclosure maker's own accessories); a part as drawn
(field devices already specified); and a design decision that is the customer's (the drive family, safety in
the controller, operator size).

### CNV-003 Siemens to Allen-Bradley and TAS standard, by family
Guideline. What stands for what, as families:
- 3VA molded-case breaker with door rotary operator: 140G with its operator, lugs and cover (ASM-001).
- 5SJ4 UL 489 breakers: 1489-M, same poles and amps. 3RV2 motor protectors: 140MT (ASM-017).
- SITOP supply: 1606-XLS or PULS CP. SITOP electronic channel protection: TAS fused terminals unless channel
  status to the PLC is required.
- S7-1500 CPU: CompactLogix 5380 (5069-L3xxER). An F CPU (the order number has an F: 6ES7516-3FP) is a safety
  controller: Compact GuardLogix, and safety I/O. It moves the price; ask.
- ET 200SP interface module, base units and server module: drop out when the I/O sits on the controller's own
  rack; 5069 modules take RTB kits (ASM-021). DI 16: 5069-IB16. DO 16: 5069-OB16.
- CP communication module: the controller's second Ethernet port. SCALANCE switch: the TAS switch of that
  port count.
- SIRIUS ACT 22 mm operators: TAS uses 30 mm 800T; ask which.
- A gateway between the customer's fieldbus and another (Anybus): probably drops out; ask what it talks to.

### CNV-004 Servo drives are not a part-for-part swap
Guideline. A Siemens S120 booksize line-up is a line module (an active one regenerates to the line) with an
interface module, a shared DC bus, single and double motor modules, and a control unit that holds the motion.
An Allen-Bradley line-up is not shaped the same: Kinetix 5300 drives each take the line voltage, there is no
double-axis module (two drives for a double motor module) and no control unit (motion is in the Logix
controller); Kinetix 5700 is the shared-bus family. So count axes and each axis's amps off the motor modules,
ask whether regeneration is needed, and leave the drive family and sizes to the customer and Rockwell. The
library has no servo drive yet; each needs its maker's clearance before it is laid out (LAY-037).
Seen in: Leonardo ILCP1 (16 kW active line module, two 18 A single and one 9 A + 9 A double motor module).
