"""Library rows for motor branch parts and the SPM PCC control side (plan phase 2b). Run from the repo root, as often as wanted:

    python generator/library_motor.py

It adds only the Parts rows that are missing, so after a merge that takes master's copy of Parts.xlsx it is
run again. Catalog numbers and descriptions are the SPM PCC bill of materials' (TAS W234546); footprints are
the TAS CAD library's drawings (TAS_Panel, same file names) and each row's size is read from its drawing.
Short-circuit ratings are not entered yet. A drive's Clearance (in) is entered from its maker's installation
manual, with the manual and page in Notes, before the drive can be laid out (LAY-037); it is blank here until read.
"""
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).parent))
import footprints  # noqa: E402

LIBRARY = Path(__file__).parent.parent / "Library"
AB, RAIL, BOLTED, STRIP = "ALLEN BRADLEY", "ROW, COLUMN TURNED", "MOUNT", "ROW EDGE, COLUMN STRIP"
C_FRAME, D_FRAME = "ALLEN BRADLEY/140MT-C3#_FNT.dxf", "ALLEN BRADLEY/140MT-D#_FNT.dxf"
FRAME = "The TAS CAD library draws this frame once for all its ratings."


def mcp(amps):
    return f"MOTOR CIRCUIT PROTECTOR, STANDARD MAGNETIC TRIP, 140MT C-FRAME, 3 POLE, {amps}"


# catalog: (maker, description, kind, mounting, footprint, placement, notes)
PARTS = {
    "140MT-C3E-B63": (AB, mcp("6.3A"), "PROTECTOR", "RAIL", C_FRAME, RAIL, FRAME),
    "140MT-C3E-C10": (AB, mcp("10A"), "PROTECTOR", "RAIL", C_FRAME, RAIL, FRAME),
    "140MT-C3E-C16": (AB, mcp("16A"), "PROTECTOR", "RAIL", C_FRAME, RAIL, FRAME),
    "140MT-C3E-C20": (AB, mcp("20A"), "PROTECTOR", "RAIL", C_FRAME, RAIL, FRAME),
    "140MT-C3E-C25": (AB, mcp("25A"), "PROTECTOR", "RAIL", C_FRAME, RAIL, FRAME),
    "140MT-D9E-C36": (AB, "MOTOR PROTECTION CIRCUIT BREAKER, D FRAME, 30- 36A, HIGH TRIP", "PROTECTOR", "RAIL", D_FRAME,
                      RAIL, FRAME),
    "100-C09EJ10": (AB, "100-C CONTACTOR, 3-POLE, 9A, 24VAC 50/60Hz, 24VDC", "CONTACTOR", "RAIL",
                    "ALLEN BRADLEY/100-C09EJ10_FNT.dxf", RAIL, None),
    "100-C12EJ10": (AB, "100-C CONTACTOR, 12A, 24VDC COIL", "CONTACTOR", "RAIL", "ALLEN BRADLEY/100-C12EJ10_FNT.dxf", RAIL, None),
    "100-C16EJ10": (AB, "100-C CONTACTOR, 3-POLE, 16A, 24VDC ELECTRONIC COIL, 1NO", "CONTACTOR", "RAIL",
                    "ALLEN BRADLEY/100-C16EJ10_FNT.dxf", RAIL, None),
    "100-C23EJ10": (AB, "100-C CONTACTOR, 3-POLE, 23A, 24VDC COIL W/ INTEGRATED DIODE, 1 NO", "CONTACTOR", "RAIL",
                    "ALLEN BRADLEY/100-C30EJ10_FNT.dxf", RAIL,
                    "Footprint is the 100-C30EJ10 drawing: the TAS CAD library has none for the 23 A size. Check the frame."),
    "100-C37EJ10": (AB, "100-C CONTACTOR, 3-POLE, 37A, 24VAC 50/60Hz, 24VDC", "CONTACTOR", "RAIL",
                    "ALLEN BRADLEY/100-C37EJ10_FNT.dxf", RAIL, None),
    "100-C85EJ10": (AB, "100-C CONTACTOR, 3-POLE, 85 A, 24VDC ELECTRONIC COIL, 1NO", "CONTACTOR", "RAIL",
                    "ALLEN BRADLEY/100-C85EJ10_FNT.dxf", RAIL + ", MOUNT", None),
    "140G-G2C3-C70": (AB, "MOLDED CASE CIRCUIT BREAKER, THERMAL MAGNETIC, 140G G-FRAME, 3 POLE, 70A", "BREAKER", "PANEL",
                      "ALLEN BRADLEY/140G-G##3_FNT.dxf", BOLTED, FRAME),
    "140G-N6S3-E12": (AB, "DISCONNECT SWITCH, 1200A, N FRAME", "DISCONNECT", "PANEL", "ALLEN BRADLEY/140G-N_FRAME_FNT.dxf",
                      BOLTED, FRAME),
    "LSLV0150H100-4COFN": ("LS ELECTRIC", "VARIABLE FREQUENCY DRIVE, 3-PHASE,480VAC, 20HP", "DRIVE", "PANEL",
                           "LS ELECTRIC/LSLV0150H100-#.dxf", BOLTED,
                           None),
    "PB5123": ("EDISON", "POWER DISTRIBUTION BLOCK, MAIN - (1) #4/300KCMIL, BRANCH - (12) #14-4, ALUMINUM,600VAC/DC,760A",
               "DISTRIBUTION BLOCK", "PANEL", "EDISON/PB5123_30xx-51xx_FNT.dxf", BOLTED, None),
    "1353605": ("MARATHON", "POWER DISTRIBUTION BLOCK, MAIN - (2) #2-600 KCMIL, BRANCH - (2) 6-350 KCMIL",
                "DISTRIBUTION BLOCK", "PANEL", "MARATHON/1353605_FNT.dxf", BOLTED, None),
    "PB2-600-2N": ("ILSCO", "GROUND BAR, 2-HOLE, 600KCMIL", "GROUND LUG", "PANEL", "ILSCO/PB2-600-2N.dxf", BOLTED, None),
    "A72P72": ("HOFFMAN", 'SUBPANEL, PAINTED STEEL, 68" X 68"', "SUBPANEL", "PANEL", (68, 68), "BACKPLANE",
               "Size from the SPM PCC bill of materials and its SUB sheet's 68 x 68 dimensions; no drawing fetched yet."),
    # the SPM PCC control side
    **{f"1489-M1C{code}": (AB, f"MINIATURE CIRCUIT BREAKER, UL 489, C CURVE, 1 POLE, 277VAC/48VDC, {amps}A", "BREAKER", "RAIL",
                           "ALLEN BRADLEY/1489-M1C.dxf", STRIP, FRAME)
       for code, amps in (("050", 5), ("070", 7), ("100", 10), ("200", 20), ("300", 30), ("400", 40))},
    **{f"1489-M2C{code}": (AB, f"MINIATURE CIRCUIT BREAKER, UL 489, C CURVE, 2 POLE, 277VAC/96VDC, {amps}A", "BREAKER", "RAIL",
                           "ALLEN BRADLEY/1489-M2C.dxf", STRIP, FRAME)
       for code, amps in (("350", 35), ("400", 40))},
    "1606-XLB480E": (AB, "POWER SUPPLY, 100-240VAC INPUT, 24VDC OUTPUT, 20A", "POWER SUPPLY", "RAIL",
                     "ALLEN BRADLEY/1606-XLB480E_FNT.dxf", "ROW", None),
    "1606-XLSRED40": (AB, "REDUNDANT/DECOUPLING MODULE, 24VDC, 40A", "REDUNDANCY MODULE", "RAIL",
                      "ALLEN BRADLEY/1606-XLSRED40.dxf", "ROW", None),
    "LMX-1202M-SFP": ("ANTAIRA", "SWITCH, 10 ETHERNET, 2 SFP, 10/100/1000, 12-48VDC", "SWITCH", "RAIL",
                      "ANTAIRA/LMX-1202M-SFP_FNT.dxf", "ROW", None),
    "ACTR2000-42L-S": ("ACUAMP", 'AC CURRENT TRANSDUCER, 42" FLEXIBLE CABLE WHIP, 0-2000A, 4-20mA OUTPUT', "CURRENT TRANSDUCER",
                       "RAIL", "ACUAMP/ACTR500-42L-S_FNT.dxf", "ROW",
                       "Footprint is the ACTR500-42L-S drawing: the TAS CAD library has none for the 2000 A size. Check the body."),
    "700S-P1020A1": (AB, "SAFETY RELAY, 10 POLE, 10 NO, 2 NC, 120VAC COIL, 10A CONTACTS", "SAFETY RELAY", "RAIL",
                     "ALLEN BRADLEY/700S-P1020A1_FNT.dxf", "ROW", None),
    "PAP480": ("MACROMATIC", "3-PHASE MONITOR RELAY, PHASE LOSS, PHASE REVERSAL, UNDERVOLTAGE PROTECTION", "PHASE MONITOR",
               "ACCESSORY", "MACROMATIC/PAP480_FNT.dxf", "ROW", "Plugs into socket 70169-D."),
    "70169-D": ("MACROMATIC", "RELAY SOCKET, DIN RAIL MOUNT", "RELAY SOCKET", "RAIL", "MACROMATIC/70169-D.dxf", RAIL, None),
    "1420-V2A-ENT": (AB, "POWER MONITOR 500 UNIT, ETHERNET CONNECTION, 2 ANALOG OUTPUTS, 0-20mA", "POWER MONITOR", "DOOR",
                     "ALLEN BRADLEY/1420-V2A-ENT_FNT.dxf", "DOOR", None),
    "3044102": ("PHOENIX CONTACT", "TERMINAL BLOCK, FEED THROUGH, UT 4, GRAY, 1000V, 26-10 AWG", "TERMINAL", "RAIL",
                "PHOENIX CONTACT/3044102.dxf", STRIP, None),
    "3046223": ("PHOENIX CONTACT", "TERMINAL BLOCK, GROUND, UT 4-MTD-PE, GREEN/YELLOW, 26-10 AWG", "TERMINAL", "RAIL",
                "PHOENIX CONTACT/3046223.dxf", STRIP, None),
    "3048580": ("PHOENIX CONTACT", "TERMINAL BLOCK, FUSED, UK 10,3-CC HESI N, CLASS CC, 600V, 16-4 AWG", "TERMINAL", "RAIL",
                "PHOENIX CONTACT/3048580.dxf", STRIP, None),
    "3214325": ("PHOENIX CONTACT", "TERMINAL BLOCK, MODULAR, UT 4-L/HESI (5X20), 5 x 20 mm, 250V, 6.3A,  26-10 AWG", "TERMINAL",
                "RAIL", "PHOENIX CONTACT/3214325.dxf", STRIP, None),
    "3214362": ("PHOENIX CONTACT", "TERMINAL BLOCK, FEED THROUGH, MULTI LEVEL, UT 4-L/L, GRAY, 500V, 26-10 AWG", "TERMINAL",
                "RAIL", "PHOENIX CONTACT/3214362.dxf", STRIP, None),
    "2909524": ("PHOENIX CONTACT", "RELAY, PLC-RSC-24DC/21/EX, SPDT, CLASS I, DIV II, 24VDC COIL, 6A CONTACTS", "RELAY", "RAIL",
                "PHOENIX CONTACT/2909524.dxf", STRIP, None),
    "3044225": ("PHOENIX CONTACT", "TERMINAL BLOCK, FEED THROUGH, UT 35, GRAY, 1000V, 16-1/0 AWG", "TERMINAL", "RAIL",
                "PHOENIX CONTACT/3044225.dxf", STRIP, None),
    "3044241": ("PHOENIX CONTACT", "TERMINAL BLOCK, GROUND, UT 35-PE, GREEN/YELLOW, 16-2 AWG", "TERMINAL", "RAIL",
                "PHOENIX CONTACT/3044241.dxf", STRIP, None),
    # the small stock enclosure (Stock tab: Cow Horn RMC, XTO OK Solar, XTO ETX skids), for a junction box
    "CSD242410": ("HOFFMAN", 'ENCLOSURE, WALL-MOUNT, MILD STEEL, TYPE 4/12, HINGED WITH QUARTER-TURN LATCH, 24" X 24" X 10"',
                  "ENCLOSURE", None, "HOFFMAN/CSD242410_FNT.dxf", "ENCLOSURE",
                  "Front view; _TOP and _RTSD views beside it in Library/HOFFMAN (TAS CAD library, Concept Single-Door Encl)."),
}


# catalog: (Clearance (in), where the maker says so). Entered when the row has none (LAY-037).
CLEARANCE = {
    "LSLV0150H100-4COFN": ("ABOVE 4 BELOW 4 LEFT 2 RIGHT 2",
                           "Clearance: LSIS LSLV-H100 user manual, section 1.4, pages 6 to 9 (4 in min above and below, 2 in min "
                           "each side). Drives to 30 kW may stand side by side 0.1 in apart with their vent covers removed "
                           "(page 8): the tool keeps 2 in until it knows that case; SPM PCC stands two about 1 in apart."),
}


# Sizing.xlsx, Ranges: the current each part covers. A protector's is its overload setting range, as Rockwell's
# product page for the catalog number prints it (maker-spec skill, read 2026-11-12); a contactor carries any
# current up to its rating, so its range starts at 0.
PAGE = "Rockwell product page, rockwellautomation.com/en-us/products/details.{}.html (read 2026-11-12)"
PROTECTORS = {"140MT-C3E-B63": (4.0, 6.3), "140MT-C3E-C10": (6.3, 10), "140MT-C3E-C16": (10, 16), "140MT-C3E-C20": (14.5, 20),
              "140MT-C3E-C25": (18, 25), "140MT-C3E-C29": (24, 29), "140MT-C3E-C32": (26.5, 32),
              "140MT-D9E-C20": (14.5, 20), "140MT-D9E-C36": (30, 36)}
CONTACTORS = ("100-C09EJ10", "100-C12EJ10", "100-C16EJ10", "100-C23EJ10", "100-C37EJ10", "100-C85EJ10")


def ranges():
    path = LIBRARY / "Sizing.xlsx"
    wb = openpyxl.load_workbook(path)
    ws = wb["Ranges"]
    head = [c.value for c in ws[1]]
    col = {h: head.index(h) + 1 for h in head}
    at = {str(ws.cell(r, col["Catalog"]).value): r for r in range(2, ws.max_row + 1)}
    done = []
    for catalog, (low, high) in PROTECTORS.items():
        if catalog not in at:
            row = {"Kind": "PROTECTOR", "Family": "140MT", "Catalog": catalog, "Min (A)": low, "Max (A)": high,
                   "Source": PAGE.format(catalog)}
            ws.append([row.get(h) for h in head])
            done.append(f"Ranges: {catalog} {low:g} to {high:g} A")
        elif ws.cell(at[catalog], col["Min (A)"]).value is None:
            ws.cell(at[catalog], col["Min (A)"], low)
            ws.cell(at[catalog], col["Source"], PAGE.format(catalog))
            done.append(f"Ranges: {catalog} from {low:g} A")
    for catalog in CONTACTORS:
        if catalog in at and ws.cell(at[catalog], col["Min (A)"]).value is None:
            ws.cell(at[catalog], col["Min (A)"], 0)
            done.append(f"Ranges: {catalog} from 0 A")
    ws = wb["Sizing"]
    if not any(r[0] == "RULE" and r[1] == "OVERLOAD" for r in ws.iter_rows(min_row=2, values_only=True)):
        ws.append(["RULE", "OVERLOAD", 1.15, "x FLC", "NFPA 70 430.32(A)(1), a motor not marked with a 1.15 service factor "
                   "or a 40 C rise", None])
        done.append("Sizing: RULE OVERLOAD 1.15")
    if done:
        wb.save(path)
    return done


# Terminals already in the library that SPM PCC also stands in strips on a rail or column (its TSLV sheet).
PLACEMENT = {"3046032": STRIP, "3044157": STRIP}


def main():
    path = LIBRARY / "Parts.xlsx"
    wb = openpyxl.load_workbook(path)
    ws = wb["Parts"]
    head = [c.value for c in ws[1]]
    have = {str(r[head.index("Catalog")]) for r in ws.iter_rows(min_row=2, values_only=True)}
    done = []
    for catalog, (mfg, what, kind, mounting, drawing, placement, notes) in PARTS.items():
        if catalog in have:
            continue
        if isinstance(drawing, tuple):           # no drawing in the TAS CAD copy yet: the size as the BOM gives it
            (w, h), drawing = drawing, None
        else:
            f = footprints.load(drawing)
            w, h = round(f.width, 3), round(f.height, 3)
        row = {"Catalog": catalog, "Mfg": mfg, "Description": what, "Kind": kind, "Mounting": mounting, "Footprint": drawing,
               "Width (in)": w, "Height (in)": h, "Placement": placement, "Notes": notes}
        ws.append([row.get(h_) for h_ in head])
        done.append(f"Parts: {catalog} {kind} {w:.2f} x {h:.2f} in")
    cat, clear, note = head.index("Catalog") + 1, head.index("Clearance (in)") + 1, head.index("Notes") + 1
    place = head.index("Placement") + 1
    for row in range(2, ws.max_row + 1):
        wider = PLACEMENT.get(str(ws.cell(row, cat).value))
        if wider and ws.cell(row, place).value != wider:
            done.append(f"Parts: {ws.cell(row, cat).value} Placement {ws.cell(row, place).value or 'blank'} -> {wider}")
            ws.cell(row, place, wider)
        want = CLEARANCE.get(str(ws.cell(row, cat).value))
        if want and not ws.cell(row, clear).value:
            ws.cell(row, clear, want[0])
            ws.cell(row, note, want[1])
            done.append(f"Parts: {ws.cell(row, cat).value} Clearance {want[0]}")
    if done:
        wb.save(path)
    done += ranges()
    print("\n".join(done) if done else "nothing to add")


if __name__ == "__main__":
    main()
