# Order log

One entry per board order, newest first. Board versions are semver; the git tag is `v<version>`
(tags `v0.1` and `v0.2` predate the three-part numbering and mean 0.1.0 and 0.2.0). A version is
tagged when it is set, so a version can appear here more than once (a repeat order) or not at all
(never ordered); the README's "Changes from … to …" sections describe every version. The order files
for any entry can be regenerated from its commit with `sh tools/export_jlcpcb.sh`. JLCPCB order
numbers are deliberately not recorded here; this repository is public.

## 0.3.0 — 2026-11-23

- Tag `v0.3.0`, commit see tag. Ordered from JLCPCB on 2026-11-23.
- Fab: 2 layers, 1.6 mm, 41.8 × 37.6 mm, green, lead-free HASL. Assembly: Economic, top side,
  24 BOM lines / 33 parts, 5 boards.
- Changes since 0.2.0: the CN105 link is now a 4-pin Grove HY2.0 right-angle SMD socket
  (Megastar ZX-HY2.0-4PWT) for a CN105-to-Grove cable (serin-labs.com/wiring.html pinout),
  replacing the JST PA header; 12 V position unused. Connector footprint origins moved to
  JLCPCB's reference points (Grove socket and USB-C), so the CPL places both on their pads. Blue
  COOL LED and rebalanced LED resistors were already in the files but first built here; board
  version and date now come from the title block (`ESP105 v${REVISION}` silkscreen).
- Extended parts: U1, U2, U3, CN105, USB-C1, COOL1; preferred (no fee): D3, U4.
- To verify on arrival: the Grove cable's black wire lands on socket pin 1 (marked "1"); the
  USB-C sits on its pads (first order with the corrected origin).

## 0.2.0 — 2026-11-23 (cancelled)

- Tag `v0.2`, commit 1176abf. Ordered from JLCPCB on 2026-11-23.
- **Cancelled** (noted 2026-11-30): this order was cancelled because of a problem with the CN105
  connector. Our side-entry JST PA footprint drew the S05B-PASK-2 1 mm too short at the front and
  left out its two support legs, which reach 3.5 mm behind the pin row (see JLCPCB's preview of
  C489718); the library footprint was corrected on 2026-11-30. No boards were built.
- Fab: 2 layers, 1.6 mm, 41.8 × 37.6 mm. Assembly: Economic, top side, 24 BOM lines / 33 parts.
- Changes since 0.1.0: module changed to ESP32-C6-WROOM-1-N8 (Economic-eligible, 8 MB) and the
  board re-laid out around it (antenna overhanging the top edge, both connectors on the bottom
  edge, four M2.5 holes). U4 → SRV05-4, D3 → SMAJ5.0A. COOL LED now blue (KT-0805B); LED resistors
  rebalanced (R7 1k, R8/R9 330 Ω). JLC BOM Comment column is the LCSC code.
- Extended parts: U1, U2, U3, CN105, USB-C1, COOL1; D3 and U4 preferred (no fee).
- Quantity and finish: not recorded.
- Known issue found 2026-11-23, after this order: the CPL reported USB-C1 at our footprint's
  origin (shell centre), 1.57 mm toward the board edge from JLCPCB's reference for C165948. If
  JLC's review did not realign the part to its pads, the receptacle sits 1.57 mm proud with its
  pins at the ends of the pads. Check the boards on arrival; the 0.2.0 order may still be
  correctable through JLC support.

## 0.1.0 — 2026-11-21 (cancelled)

- Tag `v0.1`, commit 138649b. Ordered from JLCPCB on 2026-11-21.
- **Cancelled** (noted 2026-11-30): this order was cancelled because of a problem with the CN105
  connector. Our side-entry JST PA footprint drew the S05B-PASK-2 1 mm too short at the front and
  left out its two support legs, which reach 3.5 mm behind the pin row (see JLCPCB's preview of
  C489718); the library footprint was corrected on 2026-11-30. No boards were built.
- Fab: 2 layers, 1.6 mm, 48 × 30 mm. Assembly: Standard (every ESP32-C6-MINI-1 variant is
  Standard-only at JLCPCB), top side, 24 BOM lines / 33 parts.
- Design: ESP32-C6-MINI-1-H8, side-entry JST PA CN105 header, HRO USB-C, AP2112K 3.3 V regulator,
  SN74AHCT1G125 TX level shifter, AO3401A power switch, three status LEDs.
- Quantity and finish: not recorded.
- Known issue found 2026-11-23, after this order: the CPL reported USB-C1 at our footprint's
  origin (shell centre), 1.57 mm toward the board edge from JLCPCB's reference for C165948. If
  JLC's review did not realign the part to its pads, the receptacle sits 1.57 mm proud with its
  pins at the ends of the pads. Check the boards on arrival; the 0.2.0 order may still be
  correctable through JLC support.
