# Standards

How TAS draws and lays out panels, written down so any agent applies it the same way and
every correction has somewhere to land.

| File | Covers |
|---|---|
| `layout.md` | Where parts go on the subpanel, rails and ducts, spare room, sizing the backplane |
| `starting-layouts.md` | Which built panel's plan to copy for each panel type, and what changes from job to job (SL-001 on) |
| `drawing.md` | How the sheets draw: symbols, text, wiring sheet conventions |
| `archetypes.md` | Panel types by function, what each holds, examples to start from; what is settled with the user before a type's BOM |
| `assemblies.md` | What goes with what: the lines a designer adds round a main device, a drive, a starter, a transformer, an I/O rack, an HMI, an enclosure (ASM-001 on), each with the jobs it was read from |
| `conversions.md` | Converting a customer's design (EPLAN, Siemens) to Allen-Bradley and TAS standard parts: reading their parts list, the swap table, servo drives (CNV-001 on) |
| `profile-c1d2.md` | Class I Div 2: what TAS does, and proposals |
| `typicals.md` | Ways of wiring a point: drawn today, and seen in samples but not drawn yet |
| `spec-clauses.md` | Bid-spec clauses that land on a panel and TAS's answer to each: bypass, harmonics, space heaters, fuses, nameplates, UL label and SCCR, warranty (SPC-001 on) |
| `../Library/Parts.xlsx` Picks | Not a standard but its neighbour: TAS's usual part for each need a panel request names |
| `../Library/Parts.xlsx` Parts | Its Power, Placement and Requires columns hold facts these standards apply per part (DRW-009 Power, LAY-018 and LAY-020 Placement); REFERENCE says what each holds |
| `samples.md` | The sample packages, measured and reviewed |

## An entry

```
### LAY-004 Power left, rack next, network right
Guideline. <the statement, plain language>
Why: <the reason, so it can be bent sensibly>
Seen in: <sample packages and sheets>   Source: <Matt 2026-11-09, sample pass, ...>
Varies: <where samples or projects differ>
```

- The first word is the entry's level, Rule or Guideline. What the levels mean, and what happens to an entry that
  keeps changing, are in GROUNDING, "How knowledge is recorded".
- IDs never change meaning. A replaced entry is marked superseded, with what replaced it.

## Checks

An entry that can be checked from the drawing has a check in `generator/qc.py` under its ID.
The count of every part the layout plan draws (terminals, relays, clamps, rails, ducts, breakers, the parts on the
rows and in the rack) is checked against the BOM in `generator/layout_plan.py` bom_agrees, which the ERC and the
quote check both run (DRW-019); only the relays' 10% loose spares are bought and not drawn. Balloons clear of ducts,
parts and the backplane edge and level with their own part (DRW-022), tags spelled alike and one tag per strip
(DRW-023), no text overprinted on a wiring sheet or line through a word on the I/O sheets and strip details (DRW-024), no two parts
overlapping on the subpanel (LAY-022), marker names that fit their carriers (LAY-004), strip details that draw the SUB sheet's blocks with
every part ballooned (DRW-025), a leader (a balloon's or the OF4/ECR label's) that ends on its part's lines and a leader balloon placed level with another item's part when a clear level place was free (DRW-022), the SUB sheet's duct names and rail lengths clear of line work (DRW-024) something under FOR: on the cover (DRW-026), a strip tag on an I/O sheet that is the strip details' own (DRW-023), an RS485 sheet for a panel with Modbus devices (DRW-028), and in the ERC one wire with one gauge (DRW-008) and no bus tied to nothing (DRW-027) are `qc.py` checks.
QC reports a broken Rule as an error and a departure from a Guideline as a warning, reading which
it is from the entry's first line: changing an entry's status changes the check.

What code cannot see (parts left as plain boxes, spacing, clearances to leads, placement against the
guidelines) is checked by a reviewer that did not build the package: `review-layout.md`, run as
the `layout-qc` agent. A finding code could have caught becomes a check here.

## Profiles

A profile is a set of entries a project switches on: hazardous location (`profile-c1d2.md`),
UL 508A, a customer's standard, solar/DC power. Each gets its own file here, with guidelines plus
checks against the part library.

## Feedback

Redlines and chat corrections go in `../feedback/log.md` first. A correction that says something
general becomes or changes an entry here, and the log line names the entry.
