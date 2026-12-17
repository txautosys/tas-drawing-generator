# Drawing requests

Parts whose real drawing an agent could not fetch after the TAS library, Google's AI mode and the maker's page were
all tried. Each line is something only a person can do. Strike a line when the drawing is in `Library/`. The
part-fetcher agent adds to this file (`.claude/agents/part-fetcher.md`), and the lead checks every line against a
Google AI lookup before it stays.

| Part | Job | Who has it | What to ask or do | Since |
|---|---|---|---|---|
| Xylem Nexicon XBS 251, XBP 251, XAM 912, FPM 611, FPM 411, XAC 411, XDC 411 | Axia Ranchland | Xylem (TAS is the rep) | 2D front-view DXF or DWG of each module, or STEP; the FPM 411 installation guide; which article number is right for the XAM 912 (848 21 00 or 847 16 00). Not yet looked up with Google's AI mode. | 2026-11-13 |
| Phoenix Contact 1085254, 1085256 (FL SWITCH 1105N, 1008N) | several TAS jobs | phoenixcontact.com product page, CAD tab | The CAD dialog froze the agent's browser: to retry in Chrome before asking anyone | 2026-11-13 |
| TAS THD-1013 (HMI Defender hood, 10.5 x 13 in) | Ranchland BPVFD; 5 earlier TAS jobs | TAS CAD department (Jose): TAS_Panel/TAS/HMI DEFENDER holds only THD-1013_SD | THD-1013_FNT (front view), and what the 12.46 in high side view is against the 13 in size. SharePoint file-name search for THD-1013, THD1013, THD-10 finds only the _SD. Not yet looked up with Google's AI mode (a TAS part, so the maker has nothing). | 2026-11-13 |

## Found by search 2026-11-13 (to fetch and confirm on the maker's page; no person needed)

- Hoffman A90SP36F3 swing-out panel: 2D DXF and 3D STEP under Resources on nVent's product page. Google's AI mode,
  citing nVent: devices can be mounted on it as a dead front; its depth on the mounting channels is adjustable,
  within about 10.75 in of the door opening to swing fully out; 2.5 to 4 in back from the flange clears 30 mm
  operators and a flush HMI under the closed door. To confirm on nVent's page and manual.
- ~~Hoffman A483616LP enclosure: 2D DXF from the CAD tab of nVent's product page.~~ Done 2026-11-13: front, top and
  right side views in Library/HOFFMAN, row filled.
- ~~MTE RL-05503: 8.9 x 6.9 x 6.3 in, mounting 3.0 and 4.3 x 3.9 in; MTE asks 4 in clear at the sides and 6 in above and
  below.~~ Done 2026-11-13: drawn from MTE's drawing CD RL-05503 rev 19 (a web image: MTE sends a native DXF only on
  request, 800 455 4683); clearance read in RL-TRM-E p 36 and entered.
- Simpson 35022 (Model 25, 3.5 in round, 4-20 mA): cutout 2.82 in round, three #4-40 studs on a 3.00 in circle, bezel
  3.50 in, about 1.4 to 1.6 in behind the panel; a psi or feet dial is a custom dial from Simpson through a
  distributor, or from a modification centre (Weschler, Instrument Meter Specialties). To confirm on Simpson's sheet.
- Bussmann 16201-3: not looked up yet.

- **ABB ACS580-01 frame R4 front view (DXF or DWG)**, for the 065A-4 on Axia Ranchland's booster drive enclosures. ABB's library gave an empty page for dimension drawing 3AXD10001330082 and TAS's library has only the 078A-4, which is frame R5 (2026-11-13). Ask the ABB rep for the R4 2D dimension drawing. Drawn meanwhile as an outline 7.99 x 25.04 in from the hardware manual Rev G p 413.

- **ICP DAS ET-7083 front view (DXF or DWG)**, for the Payzone Trailer 70001 data box (two encoders to Modbus TCP).
  TAS's library has none (ICP DAS CO folder: TGW-715I only) and icpdas.com's Download Center lists no 2D/3D file for it
  (2026-12-02). ICP DAS USA's CAD Files page (icpdasusa.com) gives the ET-7000 drawings after a name and email form:
  someone fills the form, or ask ICP DAS USA sales for the ET-7000 series 2D outline. Laid out meanwhile as the
  CommFront hub's 4.98 x 2.87 in (Matt 2026-12-02); ICP DAS gives 72 x 123 x 35 mm.
