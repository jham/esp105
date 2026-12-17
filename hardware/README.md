# CN105 ↔ ESP32-C6 adapter — hardware

A small board that plugs into the CN105 port of a Mitsubishi mini-split, is powered by it, and talks
to it over its 5 V serial port using an ESP32-C6 module (Wi-Fi or Thread, chosen in firmware).

**Design state:** version 0.6.1 (set 2026-12-01, tag `v0.6.1`), schematic and board complete,
not yet ordered (see the title block, the `ESP105 v…` silkscreen, and [ORDER_LOG.md](ORDER_LOG.md)
for what has been built; the latest boards made are 0.3.0). 0.6.1 is 0.6.0 with rotation
corrections in the JLCPCB placement file ([Changes from 0.6.0 to 0.6.1](#changes-from-060-to-061));
0.6.0 corrected the JST PA header footprint and widened the board to fit it, see
[Changes from 0.5.0 to 0.6.0](#changes-from-050-to-060); the circuit is the one 0.5.0 introduced
([Changes from 0.4.0 to 0.5.0](#changes-from-040-to-050)): a second CN105 port (TSTAT) for an MHK2
thermostat, a 5-pin JST PA header for the heat pump again, TXU0202 level translators on both ports,
an RGB status LED and moved UART pins. ERC 0; DRC 0 errors with schematic parity. Board 46.0 × 37.6 mm
with 3 mm rounded corners, 2 layers, ESP32-C6-WROOM-1-N8 with its antenna overhanging the top edge,
the heat pump header (HVAC) on the right edge, the thermostat header (TSTAT) on the left edge,
USB-C on the bottom edge, four M2.5 holes. The
LCSC numbers in the BOM were checked against JLCPCB's parts database. Board versions are semver;
the git tag is `v<version>` (the early tags `v0.1` and `v0.2` mean 0.1.0 and 0.2.0). A version is
tagged when it is set, whether or not it has been ordered.

![Top of the board](cn105-board-3d.png)

## What is in this folder

| File | What it is |
|---|---|
| `cn105.kicad_pro` | The project. Double-click this to open KiCad. Contains JLCPCB-friendly design rules and two net classes (Default 0.25 mm tracks, Power 0.5 mm). |
| `cn105.kicad_sch` | The schematic. Complete, ERC 0. Its title block carries the board version and date. |
| `cn105.kicad_pcb` | The board: 46.0 × 37.6 mm, 2 layers, fully routed, GND pours on both layers. DRC 0 errors. Its title block rev/date feed the `ESP105 v${REVISION}` and `${ISSUE_DATE}` silkscreen texts on the back. |
| `cn105.kicad_sym`, `sym-lib-table` | Project symbol library: the ESP32-C6-WROOM-1 symbol (KiCad 10 does not ship one), derived from the MINI-1 symbol with the WROOM pin numbers, and the TXU0202 level translator (also missing from KiCad 10). |
| `cn105.pretty/`, `fp-lib-table` | Project footprint library: the Grove HY2.0-4P right-angle SMD socket (drawn from the Megastar ZX-HY2.0-4PWT drawing), Espressif's official ESP32-C6-WROOM-1 footprint, project copies of the HRO USB-C and TS-1187A switch footprints with working 3D models, and footprints for the TS-1088 switch and the XL-1615RGBC RGB LED (the LED has no 3D model). The JST PA header footprints (CN105 header through 0.2.0) and the ESP32-C6-MINI-1 footprint from 0.1.0 are kept for reference. Don't delete `fp-lib-table`. |
| `cn105.3dshapes/` | 3D models not shipped with KiCad: Espressif's `ESP32-C6-WROOM-1.step` (and the 0.1.0 `ESP32-C6-MINI-1.step`) and plain-box placeholders for the Grove socket and the JST PA headers (from `tools/models.py`). The USB-C uses KiCad's GCT USB4105 model and the switches KiCad's Alps SKRK model, both near-identical parts. |
| `BOM.csv` | Human-readable parts list with LCSC numbers and the reason for each part. The JLCPCB-format BOM is generated, see below. |
| `cn105-board-3d.png` | Render of the board, regenerated with `kicad-cli pcb render` after board changes. |
| `ORDER_LOG.md` | One entry per board order: version, date, tag, fab and assembly options, what changed. |
| `case/` | A mounting base for boards 0.6.0/0.6.1, with standoffs on the four holes, to print at JLC3DP in MJF PA12 nylon. See `case/README.md`. |
| `tools/` | `export_jlcpcb.sh` (+ `export_jlcpcb.py`) writes the JLCPCB order files into `production/`; `set_version.py` records a board version and date in both title blocks; `jlc_stock.py` checks a JLCPCB BOM for stock and Standard-only parts; `silk_values.py` switches footprints to print their Value on the silkscreen. `gen.py`, `ksym.py`, `place.py`, `fp.py`, `models.py`, `module_fp.py` generated the original 0.1.0 starter files and **overwrite everything**; see the last section. |

## How the circuit works (read this with the schematic open)

**CN105 interface.** The board carries a 5-pin JST PA header (S05B-PASK-2), reference HVAC, the
same part as the heat pump's own CN105 socket, and connects to it with a straight CN105-to-CN105
cable: JST PAP-05V-S housings on both ends, all five pins, pin 1 to pin 1. (Boards 0.3.0 and
0.4.0 have a 4-pin Grove socket instead and use the Serin CN105-to-Grove cable, which leaves out
the 12 V pin; see the changes sections.)

| CN105 pin | Signal | Used for |
|---|---|---|
| 1 | 12 V | Nothing on this board; passed straight through to pin 1 of the thermostat port |
| 2 | GND | Ground |
| 3 | 5 V | Powers the whole board, and pin 3 of the thermostat port |
| 4 | TX from the heat pump (5 V logic) | Pulled up to `5V_HVAC` by R20 (10k) in case the heat pump only pulls it low (open collector), then through R2 (1k) into U4's B2 input; U4 (TXU0202) translates it to 3.3 V on ESP IO18 (UART RX, net `HVAC_RX`) |
| 5 | RX into the heat pump | Driven by U4's other channel from ESP IO19 (UART TX, net `HVAC_TX`), through R13 (100 Ω), so the heat pump gets a real 5 V signal. R6 holds IO19 high while the ESP is still booting so the heat pump never sees garbage. |

U4 is a TI TXU0202: a two-channel level translator with one channel each way, Schmitt-trigger
inputs and push-pull outputs. Its A side runs from +3V3 and its B side from `5V_HVAC`, the heat
pump's own 5 V, so when the heat pump is off U4's outputs switch off and a board running from USB
never pushes current into an unpowered unit. R18 (100k) holds `5V_HVAC` at 0 V when nothing is
plugged into CN105, so that rail never floats. OE is tied to +3V3 (always on). C9 decouples the A
side and C6 the B side. Its inputs have weak internal pull-downs, which R6 overrides on the TX
line. (Boards 0.3.0 and 0.4.0 use a 74AHCT1G125 buffer from `+5V` and a 10k/15k divider instead.)

D4, a dual TVS diode at the header, clamps ESD on pins 4 and 5. The cable is wired straight
through, pin for pin; the UART crossover (heat pump TX into ESP RX and back) is built into the
numbering. Verify the CN105 pinout on **your** unit with a meter before plugging anything in.

**Thermostat port.** TSTAT is a second JST PA header with the same pinout, for the receiver
of an MHK2 wireless thermostat (MIFH2), whose own cable then plugs into this board instead of the
heat pump. On this port the board plays the heat pump, so the data pins are mirrored: pin 4 is
driven by U5 (a second TXU0202, wired like U4, with input IO10 (`TSTAT_TX`), idle pull-up R14 and
series resistor R17) and pin 5 comes back through R15 (1k) and U5's other channel to IO11
(`TSTAT_RX`). R21 (10k) pulls pin 5 up to `5V_HVAC`, as a heat pump's input would be: it idles
high with no thermostat plugged in (U5's 5 MΩ input pull-down alone would hold IO11 low, a
permanent UART break), and it works whether the thermostat's TX is push-pull or open collector. C10 and C8
decouple U5. D5 clamps ESD on both. Pins 1 (12 V) and 3
(5 V) pass straight through from CN105, so the receiver gets the same supply it would get from the
heat pump. The firmware runs a second UART on IO10 (TX) / IO11 (RX) (2400 baud, 8E1) and forwards packets
between the two ports, the way a Kumo Cloud Wireless Interface 2 passes an MHK2 through.

**ESP32-C6 module.** U1 (ESP32-C6-WROOM-1-N8, 8 MB flash) with its decoupling C4 (22 µF) and C5
(100 nF) at the 3V3 pin, the EN reset circuit (R1, C1, button RESET), the BOOT button on IO9, and
two status LEDs: green PWR (0805, R7 1k, IO7, net LED_PWR, on when high) and MODE, a 1.6 × 1.5 mm
common-anode RGB LED (MODE, XINGLIGHT XL-1615RGBC-RF) with its anode on +3V3 and each cathode
through its own resistor to a GPIO: red R8 220 Ω to IO16 (`LED_RED`), green R19 680 Ω to IO3
(`LED_GREEN`), blue R9 100 Ω to IO2 (`LED_BLUE`). A colour is on when its GPIO is **low**, and
PWM on all three mixes any colour. The resistors cap the currents at about 6, 1 and 5 mA, which
should give each colour roughly 30–80 mcd, close to the PWR LED. The green and blue dies need
2.6–3.4 V at 20 mA, so at 3.3 V their brightness varies more from part to part; the firmware can
trim each channel. (Boards up to 0.4.0 have separate red HEAT and blue COOL 0805 LEDs on IO22 and
IO21, active high.) UART1 is on IO19 (TX) / IO18 (RX) for
the heat pump (moved from IO6/IO7 after 0.4.0, see below), and the thermostat port needs a second UART on IO10 (TX) / IO11 (RX). Module pads 16–19 run heat pump RX, heat pump TX, J1 RX (IO20), J1 TX (IO21) in order; pads 25–27 are red (IO16, the module's TXD0 pin), green (IO3) and blue (IO2); pads 11 and 12 are thermostat TX and RX, and pad 7 (IO7) is PWR. J1 is a 3-pin header on the back that is not fitted (TX, RX, GND, for a
3.3 V USB-serial adapter), wired to IO21 (TX) / IO20 (RX), so it only carries a UART the firmware
routes there; the console, the ROM boot messages and flashing all use the module's USB-Serial-JTAG
over the USB-C port. The ROM also prints its boot messages on IO16, so the red LED flickers briefly at reset.
Of the strapping pins, IO9 is the BOOT button and both IO9 and IO8 carry 10k pull-ups (R12, R11) so
boot mode never depends on the weak internal pull-ups; the rest are left unconnected. The LEDs,
buttons, USB-C and module print their Value (PWR, MODE, RESET, BOOT, USBC, ESP32-C6) on the
silkscreen instead of their reference designator.

**USB-C.** Wired for USB 2.0 only: D+/D- go straight to the C6's native USB pins (IO13/IO12, module
pads 14/13), so no USB-UART chip is needed. The receptacle's two D+ pads and two D- pads are
bridged on the board, as the USB-C spec requires. R4/R5 (5.1k) on CC1/CC2 tell a USB-C charger or
laptop we want 5 V. U3 (SRV05-4, a 4-channel TVS array with pins 1+6 and 3+4 paired on the board)
clamps ESD on D+, D- and VBUS, since the port lives in a damp metal box and gets plugged into by
hand. The VBUS pins are net `5V_USB_IN`; F1, a resettable fuse, feeds `5V_USB` from it.

**Power.** Two 5 V sources feed the `+5V` rail. USB comes in through F1 and then D1, a Schottky. The heat
pump's 5 V comes in through Q1, a P-channel MOSFET: with no USB present R10 holds its gate low and
it conducts with about 30 mV of drop; plugging in USB pulls the gate high through the `5V_USB`
line and switches it off, so USB can never back-feed the heat pump and the heat pump never drives
the USB port. Q1's body diode still lets the heat pump help out if USB sags. D1 is what keeps the
USB line separate from the rail so the gate reads "USB present". D3 (SMAJ5.0A TVS) sits across the
CN105 5 V input, C7 (100 µF) is the bulk reservoir for Wi-Fi transmit peaks, and U2 (AP2112K-3.3,
600 mA) makes 3.3 V with C2/C3 (10 µF) on its input and output. The PWR_FLAG symbols are not real
parts: they tell KiCad's checker that those nets are powered.

## Working on it in KiCad 10

**Opening.** Double-click `cn105.kicad_pro`. The project carries its own symbol and footprint
library tables, so no library setup is needed. Open the Schematic Editor or PCB Editor from the
project manager; `Home` fits the sheet or board in the window. The board sits at x=100, y=100 mm
on the sheet, so if the PCB editor looks empty press `Home`.

**Schematic.** Hover a wire and press `` ` `` (backtick) to highlight its net; `E` opens any item's
properties; `V` edits a value. **Inspect → Electrical Rules Checker → Run ERC** should report 0.
Parts carry `LCSC` and `MPN` fields; the JLCPCB export reads `LCSC`, and `MPN` is for people.

**From schematic to board.** After any schematic change press `F8` in the PCB editor (Update PCB
from Schematic) to push new parts, values and fields onto the board, then place and route what is
new. The board's `Value` field is what prints on the silkscreen for the LEDs, buttons, connectors
and module, so keep those values short.

**Board basics.** Layers tab on the right: `F.Cu`/`B.Cu` copper, `F.SilkS`/`B.SilkS` printing,
`Edge.Cuts` outline, `F.CrtYd` courtyards (the no-overlap zone around each part). White ratsnest
lines are connections not yet routed. `M` moves, `R` rotates, `E` edits, `X` routes a track, `V`
drops a via while routing, `B` refills the ground pours, `Esc` cancels. Hold `Ctrl` while moving to
ignore the grid. Don't press `F` on a part: that flips it to the back and single-sided assembly is
cheaper. `Ctrl+Shift+M` measures; `Space` sets a local origin so the status bar shows distances
from it.

**Rules already set** (File → Board Setup): 0.15 mm clearance (board minimum and both net
classes; 0.2 mm up to 0.4.0, lowered so the TXU0202's 0.5 mm-pitch pads, 0.15 mm apart, pass DRC),
0.15 mm minimum track, 0.5 mm vias with 0.3 mm holes, all within JLCPCB's cheap 2-layer process. Net class `Power` covers `+5V`,
`+3V3`, `GND`, `5V_USB`, `5V_USB_IN`, `5V_HVAC` and `12V_HVAC` and makes those tracks 0.5 mm
automatically; everything else is 0.25 mm.

**Antenna keep-out.** The 6 mm antenna section of the WROOM-1 (the end away from the pins) hangs
over the top edge. No copper, tracks, vias or parts under it on either layer, and Espressif asks
for no metal, including the enclosure, within about 15 mm of that end.

**Placement rules that matter.** C5 (100 nF) stays tight against the module 3V3 pin, and C6/C9
(C8/C10 for U5) against U4's VCCB/VCCA pins; C2/C3 at U2; C1, C4 and C7 are relaxed. D3 goes next to HVAC with a
short ground return. D1 and R10 can sit anywhere on their nets. The USB D+/D- pair runs side by
side; a via or two and a few millimetres of length mismatch are fine at USB full speed. Each
connector's opening is at its board edge: HVAC and TSTAT flush with the right and left edges, and
the USB-C shell 0.10 mm past the bottom edge (its origin is JLCPCB's reference point
for the part, 1.57 mm behind the shell centre, and the shell front is 5.22 mm from it). The two JST
PA footprints share a bottom line, so keep them aligned if either moves. (0.3.0 and 0.4.0 had the
Grove socket on the bottom edge instead.)

**Footprint origins must match JLCPCB's.** JLC places a part at the origin of *its* footprint
(EasyEDA's), which is the centre of the pad pattern for connectors. The CPL reports our footprint
origin, so a project footprint with its origin elsewhere is placed wrong by that offset; the Grove
socket and the USB-C both had this before 2026-11-23. Check a new footprint against
`https://easyeda.com/api/products/<LCSC>/components?version=6.5.42` (pad coordinates relative to
the origin, units of 10 mil) before trusting the placement preview.

**Checks.** `Inspect → Design Rules Checker` with schematic parity on. Expect 0 errors, 0
unconnected, twelve `silk_edge_clearance` warnings where the outlines of USB-C1, the module's
antenna, HVAC, TSTAT and J1 (on the back) cross the board edge, plus D3's reference at the bottom
edge. A "thermal relief connection incomplete" error means a GND pad is boxed in by
tracks: draw a short GND track from the pad to the nearest GND via. From the shell:

```bash
/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli sch erc --severity-all cn105.kicad_sch
```

```bash
/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli pcb drc --severity-all --schematic-parity --refill-zones cn105.kicad_pcb
```

**Version and date.** Both title blocks hold the board version (semver) and the date it was
set; `python3 tools/set_version.py 0.4.0` sets them with the schematic and PCB editors closed, and
the back silkscreen prints them through `${REVISION}` and `${ISSUE_DATE}`. Setting a version and
ordering boards are separate steps, each with a Claude Code skill in `.claude/skills/`:

- `/bump-version` checks whether the design files changed since the last version tag, proposes
  the next version (PATCH for part or export fixes with the schematic and copper unchanged, MINOR
  for schematic or copper changes, MAJOR on request), sets the title blocks, adds a "Changes from
  … to …" section below, runs the checks, commits and tags `v<version>`.
- `/order` builds a tagged version. If the design changed since the last tag it runs
  `/bump-version` first; if not, it orders the last tagged version again without a new number.
  It then exports the order files, waits for you to place the order, logs it in `ORDER_LOG.md`
  and pushes.

## Production files (JLCPCB)

```bash
sh tools/export_jlcpcb.sh
```

Needs KiCad in /Applications. It writes `production/` (git-ignored): `cn105-gerbers.zip` (Gerbers
for F.Cu, B.Cu, both masks, both silkscreens, F.Paste, Edge.Cuts, plus Excellon PTH/NPTH drills),
`cn105-bom-jlcpcb.csv` and `cn105-cpl-jlcpcb.csv` in JLC's column format, built from the `LCSC`
field on every part. The BOM's Comment column is the LCSC code, so JLC's matcher cannot confuse a
part with a similarly named one. Mounting holes are skipped. Through-hole parts are reported at the
centre of their pin pattern, which is what JLC's preview expects (the 0.2.0 CN105 header needed
this, and so do the JST PA headers HVAC and TSTAT from 0.5.0; the Grove socket on 0.3.0 and 0.4.0
is SMD). Rotations are corrected per part for JLC's own footprints: `ROT_CORRECTION` in
`tools/export_jlcpcb.py` lists every LCSC code on the board with the angle its JLC (EasyEDA)
footprint is turned from ours, and the export stops if the board uses a code that isn't listed, so
a new part has to be checked against JLC's footprint before it can be ordered.

```bash
python3 tools/jlc_stock.py production/cn105-bom-jlcpcb.csv
```

checks every line against JLCPCB's database and flags missing or out-of-stock parts, parts that
force Standard assembly, and which extended parts carry a loading fee.

## Firmware

Neither firmware drives the thermostat port yet. The mUART project's ESPHome component
(`mitsubishi_itp`, [muart-group.github.io](https://muart-group.github.io/user/configuration/thermostat))
proxies an MHK2 on a second UART (`uart_thermostat`, here IO10 TX / IO11 RX, 2400 baud, even
parity) and forwards most packets unchanged.

Two firmwares live in [`../software/`](../software/): ESPHome over Wi-Fi in `software/wifi/` and
Matter over Thread in `software/matter/`, each with build and flashing steps. The pins both rely
on: UART TX GPIO6 and RX GPIO7 (boards up to 0.4.0; 0.5.0 moves them to TX GPIO19 and
RX GPIO18, which the firmware does not handle yet), LEDs PWR GPIO23 / HEAT GPIO22 / COOL GPIO21 (high is
on; 0.5.0 moves PWR to GPIO7 and replaces HEAT and COOL with an RGB LED on GPIO16 red /
GPIO3 green / GPIO2 blue, on when low, also not handled yet), BOOT on GPIO9, console on the USB-C port.

## Bring-up checklist

Written for the 0.3.0 and 0.4.0 boards (Grove socket, Serin cable). On later boards step 4
checks the straight CN105 cable instead: pin 2 to GND, pin 3 to Q1 pin 3, pin 1 to TSTAT pin 1.
Step 3 also differs on later boards: their TXU0202 translators run from the heat pump's 5 V, so on
USB power alone HVAC pin 5 reads about 0 V; check it once the heat pump is connected (step 5).

1. Power from USB only. Measure +3V3 on C3: expect 3.25–3.35 V. The module should enumerate as a
   USB serial/JTAG device on the Mac (`ls /dev/cu.usb*`).
2. Flash the firmware from `software/`. The PWR LED blinks until Wi-Fi joins, then stays on.
3. Measure Grove pin 4 relative to pin 1: ~5 V (USB-powered it'll read ~4.6 V). That's UART idle.
4. Check the cable's orientation. Unplug USB, plug the Serin cable into the board's Grove socket
   with its CN105 end loose, and use the meter's continuity mode, poking a probe (or a bit of wire)
   into the cavities of the CN105 plug. Cavity 1 (the ▲ end) is empty.
   - Cavity 2 (black) beeps to the USB-C shell, which is GND.
   - Cavity 3 (red) beeps to Q1 pin 3, the lone pin on one side of the SOT-23 (the `5V_HVAC`
     net), and does **not** beep to the USB-C shell.

   If black does not reach GND, the socket's pin 1 is mirrored relative to the cable; do not
   connect it to the heat pump (see the Grove note under "Things I assumed").
5. Only now plug into the heat pump. Confirm pin 3 is 5 V and pin 2 is ground **with the cable
   unplugged from the board** first, meter on the heat pump side.
6. **Do not have USB and the heat pump connected at the same time** unless the USB host is
   battery powered or you use a USB isolator. USB ties the heat pump's control ground to the
   PC's earth through this board, and the two are not guaranteed to agree. Flash on the bench,
   then install; use OTA afterwards.

## Changes from 0.6.0 to 0.6.1

Set on 2026-12-01 (tag `v0.6.1`); not ordered yet. The schematic and board are those of 0.6.0
apart from the title block; only the JLCPCB placement file changes.

- **Rotation corrections in the placement file.** JLC places each part with its own footprint from
  the JLCEDA/EasyEDA official library, and for some parts that footprint's zero orientation differs
  from KiCad's; on the 0.3.0 order JLC's engineers corrected those parts by hand. Every LCSC part on
  the board was compared pad by pad with its EasyEDA footprint (fetched 2026-12-01). Turned 180°:
  Q1 (AO3401A, C15127), D4/D5 (ESD5V0AP, C5199224), U3 (SRV05-4, C85364), U4/U5 (TXU0202, C5186957),
  PWR1 (KENTO green LED, C2297) and MODE (XL-1615RGBC, C965840). Turned 90°: U2 (AP2112K-3.3,
  C51118), whose JLC footprint has pins 1–3 along the bottom where ours has them down the left side.
  The other 20 parts match. `tools/export_jlcpcb.py` subtracts these angles (`ROT_CORRECTION`) and
  refuses to export a part it has no entry for. Placing JLC's footprints at the new rotations puts
  every JLC pad on the board's pad of the same number, within 0.4 mm (D3's longer SMA pads) and
  0.2 mm for everything else.
- **Footprint origins checked** at the same time: JLC's origins match the placement point of every
  part (our origin for SMD parts, the centre of the pin pattern for the HVAC and TSTAT headers)
  within 0.07 mm, so no offsets are needed.
- **Checks:** ERC 0; DRC 0 errors, 0 unconnected, schematic parity clean; the same 12
  `silk_edge_clearance` warnings as 0.6.0. The BOM is unchanged.

## Changes from 0.5.0 to 0.6.0

Set on 2026-12-01 (tag `v0.6.0`); not ordered yet. This version fixes the JST PA header footprint
and the layout around it.

### Circuit

- **No changes.** The schematic, parts, LCSC numbers, nets and GPIO assignments are those of 0.5.0,
  so firmware written for 0.5.0 runs on 0.6.0 unchanged, and the BOM is the same.

### Layout

- **JST PA header footprint corrected** (`cn105:JST_PA_S05B-PASK-2_1x05_P2.00mm_Horizontal`, used
  by HVAC and TSTAT). The old footprint drew the S05B-PASK-2 1 mm too short at the front and left
  out its two support legs. It now follows JST's ePA-F drawing (6.1 / 8.2 / 11.7 mm from the front
  face) and JLCPCB's EasyEDA footprint for C489718: the front face is 8.2 mm in front of the pin
  row (was 7.2 mm), the body's back is 0.5 mm in front of it, and two 1.0 mm legs along the outer
  edges reach 3.5 mm behind it. The courtyard, fab and silkscreen outlines follow the body and
  legs, with the courtyard notched between the legs behind the pin row; pads and boss holes are
  unchanged. The silkscreen "1" now sits 1.6 mm behind pin 1, between the legs. The placeholder
  3D model matches. The same footprint error is why the 0.1.0 and 0.2.0 orders were cancelled
  (see [ORDER_LOG.md](ORDER_LOG.md)).
- **Outline:** widened by 2.1 mm on each side to 46.0 × 37.6 mm (x 103.9–149.9), still with 3 mm
  rounded corners and 2 layers. The module stays centred with its antenna over the top edge. The
  four M2.5 holes moved out 2.1 mm with the sides.
- **Connectors:** HVAC moved 1.15 mm right and TSTAT 1.0 mm left, so both front faces are now flush
  with their edges (TSTAT was 0.15 mm past the left edge on 0.5.0). Their footprints are still
  aligned at the bottom (y 137.46). USB-C moved 1.6 mm right, its face still 0.10 mm past the
  bottom edge. J1 (on the back, not fitted) moved 2.2 mm right with the edge.
- **Placement:** the power parts moved right with the USB-C: Q1 2.2 mm, D1, F1 and R10 1.6 mm;
  D3 is now vertical at (135.0, 139.5), 2 mm lower, and R18 moved 2 mm up. R4 and R5 moved
  2.25 mm right. On the HVAC side D4, R2 and R13 moved 1.95 mm right and 0.7 mm down, and R20 moved
  to (139.4, 127.2); on the TSTAT side D5, R15, R17 and R21 moved 1.5 mm left. RESET moved 0.5 mm
  left, BOOT and R12 1 mm right.
- **Routing:** 307 track segments and 42 vias (31 of them GND stitching), against 308 and 45 (34)
  on 0.5.0. Design rules unchanged (0.15 mm clearance).
- **Silkscreen:** U5 is back to the library footprint, so its pin-1 marker is where the library
  puts it (0.5.0 had moved it 0.7 mm right); with TSTAT further left it no longer touches the
  TSTAT label, and DRC no longer reports a library difference.
- **Checks:** ERC 0; DRC 0 errors, 0 unconnected, schematic parity clean. The remaining warnings
  are 12 `silk_edge_clearance`: the outlines of USB-C1, U1's antenna, HVAC, TSTAT and J1 crossing
  the board edge, and D3's reference at the bottom edge.

## Changes from 0.4.0 to 0.5.0

Set on 2026-11-29 (tag `v0.5.0`); not ordered yet.

### Circuit

- **Pull-ups on the incoming data pins.** R20 (10k, C25744) pulls HVAC pin 4 (`HVAC_TX_5V`, the heat
  pump's TX) and R21 pulls TSTAT pin 5 (`TSTAT_TX_5V`, the thermostat's TX) up to `5V_HVAC`. CN105
  lines are often described as needing 10k pull-ups to 5 V (SwiCago's HeatPump notes), so this
  covers an open-collector TX on either side; with a push-pull TX they draw 0.5 mA when low. R21
  also keeps the thermostat UART idle-high when nothing is plugged into TSTAT.
- **Connectors, buttons and nets renamed:** the heat pump header CN105 is now HVAC, the thermostat
  header J2 is now TSTAT, RESET1/BOOT1 are now RESET/BOOT, and MODE1 is now MODE. These references have no number,
  so the silkscreen reads as a plain label. The heat pump's UART nets now match the `TSTAT_*` ones:
  `HP_TX`/`HP_RX` are `HVAC_TX`/`HVAC_RX`, `CN105_TX_BUF`/`CN105_RX_BUF` are
  `HVAC_TX_BUF`/`HVAC_RX_BUF`, and `CN105_TX_5V`/`CN105_RX_5V` are `HVAC_TX_5V`/`HVAC_RX_5V`. The
  power nets follow too: `5V_CN105` is now `5V_HVAC` and `12V_CN105` is `12V_HVAC`, each still one
  net from HVAC through to TSTAT. Sections about 0.4.0 and earlier keep the old names.
- **HEAT1 and COOL1 replaced by one RGB LED, MODE** (XINGLIGHT XL-1615RGBC-RF, 1.6 × 1.5 mm,
  common anode, LCSC C965840, extended, 514,192 in stock at JLCPCB on 2026-11-27, about $0.02).
  The anode goes to +3V3; the red, green and blue cathodes go through R8 (220 Ω, C25091), R19
  (680 Ω, C25130, new) and R9 (100 Ω, C25076), all three 0402 to save space next to the LED, to IO16, IO3 and IO2 (module pads 25, 26 and 27; IO16 was J1's TXD0, see below). Nets `LED_HEAT`/`LED_COOL` are now `LED_RED`/`LED_BLUE`, plus
  `LED_GREEN`. Each colour
  is on when its GPIO is low (the old LEDs were on when high).
  - New project footprint `cn105:LED_XINGLIGHT_XL-1615RGBC_1.6x1.5mm`, from the datasheet's
    recommended pads (0.45 × 0.65 mm on 1.25 × 0.95 mm centres). No 3D model.
  - Pinout from the datasheet: 1 red, 2 anode, 3 green, 4 blue, pin 1 marked by the triangle. LCSC's
    EasyEDA part numbers pins 3 and 4 the other way round but puts green and blue on the same pads,
    so only the numbering differs. If green and blue turn out swapped on the real part, swap them in
    firmware; no board change is needed.
  - Extended parts: C965840 replaces C2293 (the blue LED), so the count is unchanged. The red LED
    (C84256) and the 330 Ω (C23138) leave the BOM.
- **Most resistors are now 0402.** R1, R4, R5, R6, R7, R10, R11, R12, R14 and R18 moved from 0603
  to 0402 (UNI-ROYAL 0402WGF, all JLCPCB basic: 10k C25744, 100k C25741, 5.1k C25905, 1k C11702),
  like the MODE resistors R8, R9 and R19. None dissipates more than about 5 mW, even with a faulty
  USB-C cable, against 62.5 mW for an 0402. R2, R13, R15 and R17, the four in the CN105 and TSTAT
  data lines, stay 0603: a shorted or miswired line puts more power through R13/R17 than an 0402
  takes, and the larger case handles ESD pulses at the connector better.
- **Smaller RESET and BOOT buttons.** RESET and BOOT are now the XUNPU TS-1088-AR02016
  (3.9 × 3.0 mm, 2.0 mm high, 1.8 mm round actuator, LCSC C720477, JLCPCB basic, 680,703 in stock on
  2026-11-27) instead of the 5.1 × 5.1 mm XKB TS-1187A (C318884). New project footprint
  `cn105:SW_Push_1P1T_XUNPU_TS-1088_3.9x3mm`, with two pads per the datasheet's land pattern
  (1.05 × 2.0 mm on 4.45 mm centres, pin 1 on the left) and KiCad's Alps SKRK 3D model, which has
  a near-identical body. The symbol was already a two-pin `SW_Push`, so the nets don't change.
- **Small capacitors are now 0402 too.** C1 (1 µF, Samsung CL05A105KA5NQNC, 25 V X5R, C52923) and
  the five 100 nF decoupling caps C5, C6, C8, C9 and C10 (Samsung CL05B104KB54PNC, 50 V X7R,
  C307331), all JLCPCB basic. C2 and C3 (10 µF 0603), C4 (22 µF 0805) and C7 (100 µF 1206) keep
  their size: at 0402 a 10 µF part is only rated 6.3 V and keeps much less capacitance under DC
  bias, and the larger values don't come in 0402 at all.
- **UART pins moved and renamed.** The heat pump UART is now TX IO19 (module pad 17) and RX IO18
  (pad 16), nets `HVAC_TX`/`HVAC_RX` (were `ESP_TX`/`ESP_RX` on IO6/IO7). The thermostat UART is TX IO10
  (pad 11) and RX IO11 (pad 12), nets `TSTAT_TX`/`TSTAT_RX` (were `TSTAT_ESP_TX`/`TSTAT_ESP_RX`).
  IO6 is now unconnected (IO7 carries the PWR LED). Module pads 16–19 run heat pump RX, heat pump TX, J1 RX, J1 TX; the PWR LED moved
  from IO23 to IO7 (pad 7). R6 and R14 stay on the TX nets. None of these pins is a strapping pin. Note that
  `HVAC_TX`/`TSTAT_TX` are the ESP's TX, while `HVAC_TX_5V`/`TSTAT_TX_5V` are the far end's TX.
  Firmware for this board needs the new pins; 0.3.0 and 0.4.0 boards keep TX GPIO6 / RX GPIO7.
- **J1 moved off the module's UART0 pins.** J1 pin 1 (TX) is now IO21 (pad 19) and pin 2 (RX) IO20
  (pad 18), next to the heat pump UART, on nets `DEBUG_TX`/`DEBUG_RX` (were `UART0_TX`/`UART0_RX`); TXD0 (IO16, pad 25) drives the red LED and RXD0 (IO17,
  pad 24) is unconnected. The ROM only uses TXD0/RXD0 for its boot messages and serial download, so
  J1 no longer gives either: it carries only a UART the firmware maps to IO20/IO21 (ESP32-C6 can put
  any UART on any GPIO). Flashing and the console are on the USB-C port, which also shows the ROM
  boot messages. If firmware ever breaks USB-Serial-JTAG, hold BOOT while plugging in USB-C to get
  the ROM's download mode back.
- **D4's and D5's diodes swapped lines** (D4 pin 1 on `HVAC_RX_5V`, pin 2 on `HVAC_TX_5V`; D5
  pin 1 on `TSTAT_RX_5V`, pin 2 on `TSTAT_TX_5V`). The two diodes in each are identical, so only
  the routing changes.
- **Renumbered U parts.** The heat pump's translator is now U4 (was U3, the 74AHCT1G125) and the
  USB ESD array is now U3 (was U4), so U1 is the module, U2 the regulator, U3 the USB protection
  and U4/U5 the two TXU0202 translators side by side. The 0.4.0 and earlier sections below keep
  the old numbers. In the PCB editor, `F8` carries the new numbers over by symbol link.
- **Second CN105 port, TSTAT, for an MHK2 receiver.** A copy of the heat pump interface with
  the data pins mirrored: U5 (TXU0202, wired like the new U4 below) drives TSTAT pin 4
  (`TSTAT_RX_5V`) from IO10 (`TSTAT_TX`, module pad 11) through R17 (100 Ω), with R14 (10k)
  holding IO10 high during boot. TSTAT pin 5 (`TSTAT_TX_5V`) comes back through R15 (1k) and U5 to
  IO11 (`TSTAT_RX`, pad 12). C10 and C8 (100 nF) decouple U5's two sides. D5 (ESD5V0AP)
  clamps both data pins. TSTAT pins 1 and 3 are the heat pump's 12 V and 5 V, passed straight
  through.
- **Level translators: U4 and U5 are TI TXU0202DCUR** (VSSOP-8, 2.3 × 2 mm, 0.5 mm pitch, LCSC
  C5186957, extended, 10,601 in stock at JLCPCB on 2026-11-27, about $0.74). Each replaces a
  74AHCT1G125 buffer (C7484) and a 10k/15k divider. One channel goes each way, with Schmitt-trigger
  inputs and push-pull outputs (±12 mA at 5 V). The A side is `+3V3` and the B side `5V_HVAC`
  (not `+5V`), so with the heat pump off the outputs switch off (they do below 100 mV on either
  supply) instead of driving an unpowered unit from USB power; OE is tied to `+3V3`.
  - R2 and R15 are now 1k (C21190, basic) in series with the B2 inputs; R3 and R16 are gone.
  - C6 and C8 now decouple `5V_HVAC` (the B sides); new C9 and C10 (100 nF) decouple
    `+3V3` (the A sides).
  - R18 (100k, 0402, C25741, basic) from `5V_HVAC` to GND, so the B supply sits at a defined 0 V
    when the heat pump is unplugged instead of floating on D3's leakage. It draws about 50 µA
    from the heat pump while running.
  - R6 and R14 stay: TXU inputs have weak internal pull-downs, so a floating ESP TX during boot
    would otherwise send the heat pump a break.
  - Side effect: on USB power alone, with no heat pump, both ports are switched off, so the UART
    lines can't be checked on the bench without the heat pump's 5 V (or a bench 5 V on
    `5V_HVAC`).
  - Same number of extended parts as before (C5186957 replaces C7484), so no new loading fee.
- **The heat pump header is a 5-pin JST PA header again** (JST S05B-PASK-2(LF)(SN), LCSC C489718, extended,
  4,786 in stock at JLCPCB on 2026-11-27), replacing the Grove socket. The Grove cable leaves out
  the heat pump's 12 V pin, and the thermostat port has to pass it on. Pins 2–5 keep their
  connections; pin 1 is the new `12V_HVAC` net, which only goes to TSTAT pin 1. The heat pump now
  needs a straight 5-wire CN105-to-CN105 cable instead of the Serin cable, and the Grove pin-1
  question goes away.

### Layout

- **Outline:** still 41.8 × 37.6 mm, 2 layers, with the same four M2.5 holes and GND zones on both
  sides, but the corners are now rounded to 3 mm (was a plain rectangle). The module and its
  antenna overhang are where they were.
- **Connectors:** the heat pump header HVAC (JST PA, was the Grove socket on the bottom edge) is on
  the right edge with its opening flush, and the thermostat header TSTAT is on the left edge
  (opening 0.15 mm past the edge). Their footprints are aligned at the bottom (y 137.46). USB-C
  stays on the bottom edge, 3.1 mm further right than on 0.4.0, its face still 0.10 mm past the
  edge. J1 (not fitted) moved along the back's right edge to between H2 and HVAC.
- **Placement:** U4 sits by HVAC with D4, R2, R13, R20 and its caps C9 (1.5 mm from VCCA) and C6
  (1.4 mm from VCCB); U5 sits on the left by TSTAT with C10 and C8, and D5, R15, R17 and R21 sit
  between it and the header. MODE with R8, R19 and R9 is in the top-right corner; RESET and BOOT
  flank the module. The power parts (U2, Q1, D1, D3, C2, C3, C7, F1, R10, R18) are in the bottom
  middle. U3, R4 and R5 sit at the USB-C.
- **Routing:** 308 track segments and 45 vias (34 of them GND stitching), against 216 and 43 on
  0.4.0. `12V_HVAC` runs between the two headers as a 0.5 mm power track. The power tracks neck
  to 0.25 mm at the TXU0202 pads.
- **Design rules:** clearance lowered from 0.2 mm to 0.15 mm (board minimum and both net classes)
  so the TXU0202's 0.5 mm-pitch pads, 0.15 mm apart, pass DRC; within JLCPCB's 2-layer process.
- **Silkscreen:** front text is now 0.8 mm with a 0.15 mm stroke, which is also the board default.
  HVAC, TSTAT, RESET, BOOT and MODE print their reference as a label; PWR1, USB-C1 and U1 print
  their value. U5's pin-1 marker is moved 0.7 mm right to clear the TSTAT label, so DRC flags U5 as
  differing from the library; updating U5 from the library would put the marker back.
- **Checks:** ERC 0; DRC 0 errors, 0 unconnected, schematic parity clean. The remaining warnings
  are silkscreen outlines clipped by the board edge (USB-C1, U1's antenna, HVAC, TSTAT, J1) and
  the U5 library difference.

## Changes from 0.3.0 to 0.4.0

0.4.0 is laid out and passes ERC, DRC and schematic parity, but it has not been ordered. The 0.3.0
boards (tag `v0.3.0`) have none of these changes, and none of them is needed for 0.3.0 to work.
The board outline, mounting holes, connectors, module position and design rules are unchanged.

### Circuit

- **R13, 100 Ω in series with U3's output** (0603, UNI-ROYAL 0603WAF1000T5E, LCSC C22775, JLCPCB
  basic). U3 pin 4 is now net `CN105_RX_BUF`, and R13 joins it to `CN105_RX_5V` at Grove pin 4.
  The 74AHCT1G125 is only rated for about 2 kV human-body ESD; R13 limits current into it from a
  static discharge, a short or a miswired cable, and costs nothing at 2400 baud.
- **D4, ESD5V0AP dual TVS on Grove pins 3 and 4** (SOT-23, ElecSuper ESD5V0AP, LCSC C5199224,
  extended). Pins 1 and 2 go to `CN105_TX_5V` and `CN105_RX_5V`, pin 3 (the common anode) to GND.
  5 V working voltage, 6 V breakdown, ±30 kV contact; the 3.3 V diodes the M5Stack NanoC6 uses
  would conduct on our 5 V signals.
- **J1, UART0 header, not fitted** (`PinHeader_1x03_P2.54mm_Vertical`, marked DNP so JLCPCB leaves
  it empty): pin 1 TXD0 (module pad 25, GPIO16, net `UART0_TX`), pin 2 RXD0 (pad 24, GPIO17,
  `UART0_RX`), pin 3 GND. With a 3.3 V USB-serial adapter it gives the ROM boot messages, and
  serial flashing with BOOT held, if firmware breaks USB-Serial-JTAG or the USB-C connector is
  damaged. It does not get around the ground warning in step 6 of the bring-up checklist, since a
  USB-serial adapter ties the grounds together just as USB-C does.
- **F1, resettable fuse on USB VBUS** (0805, BHFUSE BSMD0805-075-6V, LCSC C883110, extended; 6 V,
  0.75 A hold, 1.5 A trip). The USB-C VBUS pins and U4's VBUS clamp are now net `5V_USB_IN`
  (renamed from `USBC_5V`, and in the `Power` net class), and F1 feeds `5V_USB` from it. It
  protects the computer's USB port from a fault on this board, such as a solder bridge or a failed
  TVS or capacitor; most USB hosts already limit current, so it is the least important of the
  four. Its resistance (70–385 mΩ) adds up to about 0.1 V of drop at Wi-Fi peaks on top of D1,
  which still leaves the AP2112K enough headroom.

D4 and F1 are extended parts, each adding JLCPCB's extended-part loading fee to an order. The
firmware needs no change: no ESP pin moved.

### Layout

- **New parts.** D4 sits about 3 mm from Grove pins 3 and 4, on the connector side of R2 and R13,
  with a ground via about 1 mm from its ground pin. R13 is next to U3. F1 is on the bottom edge
  between the USB-C and Grove sockets. J1 is on the back at the right edge, with TX, RX and GND
  printed on the back silkscreen.
- **Moved to make room.** U3 and C6 moved 2.5 mm right, and R2 and R3 moved next to D4. C7 (100 µF)
  moved from beside U3 to beside U2 and Q1, where it holds up the regulator input during Wi-Fi
  peaks. Q1, D1 and R10 shifted to fit around it. C2, C3, D3, R4, R5, R6, R11 and U2 moved by about a
  millimetre or less.
- **Routing.** USB power now runs from the VBUS pins on the bottom layer to F1, and U4's VBUS
  clamp is on that side of the fuse. A bottom-layer track carries `+5V` across to U3 and C6. UART0
  runs to J1 with two vias per signal. The board went from 179 track segments and 41 vias to 216
  and 43; all power nets are still 0.5 mm.
- **Silkscreen.** Every front label is now 0.8 mm high with a 0.1 mm stroke (most were 1.0 mm with
  0.15 mm), except RESET and BOOT, which are 1.2 mm and bold.

## Things I assumed that you should double-check

- **MHK2 receiver supply.** Nothing published says whether the MIFH2 receiver runs from CN105's
  12 V pin, its 5 V pin or both, so the thermostat port passes both through unchanged. With a
  receiver connected, the heat pump powers this board and the receiver together. Mitsubishi warns
  that some indoor units cannot power a Wireless Interface 2 and an MHK1 at once, so watch for
  resets when both are plugged in.
- **Thermostat pin roles.** The mUART docs say the thermostat's TX/RX are swapped relative to the
  heat pump (pin 4 to the ESP's TX, pin 5 to its RX); TSTAT is wired that way. A schedule on the
  thermostat still sends commands that override Home Assistant's.

- CN105 pin order (12V, GND, 5V, TX, RX) and which end is pin 1 on your unit's socket.
- (0.3.0 and 0.4.0 only.) The Grove socket footprint was drawn from the Megastar ZX-HY2.0-4PWT drawing. Pin 1 was taken
  to be the left end with the opening toward you and the latch window up, the JST PH convention
  the HY2.0 family copies and the numbering the Serin page uses (pin 1 = black GND). M5Stack's
  NanoC6 schematic numbers the same socket the other way (GND = pin 4), and Megastar's drawing
  numbers no pins at all, so this is unconfirmed until bring-up step 4 passes. If it is mirrored,
  the heat pump's GND lands on U3's output, its 5 V on the R2/R3 divider, its TX on the
  `5V_HVAC` input and its RX on GND: the board gets no power and nothing works. The fix is a
  cable with the Grove end re-pinned in reverse order, not a new board.
- (0.3.0 and 0.4.0 only.) U3 must be an **AHCT** part. AHC or LVC in the same package will not translate 3.3 V → 5 V reliably.
- The heat pump's 5 V pin can supply a few hundred mA on most units. C7 (100 µF on +5V near Q1 and U2)
  is there to ride through Wi-Fi transmit peaks; if you still see resets during Wi-Fi activity,
  the supply is the suspect.
- The CN105 5 V input has a TVS (D3, SMAJ5.0A) that clamps at about 9 V. It protects against a
  mis-wired cable; it is not a substitute for checking the pinout, since a sustained 12 V would
  eventually cook it.
- It lives next to a cold coil: conformal-coat the assembled board (mask the two connectors),
  mount it above the drip path, and point the USB-C opening down or cap it.
- Thread firmware is still the open question; the hardware supports both.

## The generator scripts

`tools/gen.py`, `ksym.py`, `fp.py`, `models.py`, `module_fp.py` and `place.py` produced the
original 0.1.0 starter project (ESP32-C6-MINI-1, 48 × 30 mm, generic J1/J2 names) and are kept for
history. The current schematic and board were edited by hand from there. **Do not run them:**
`gen.py` rewrites the schematic, project file and board, and `place.py` throws away all
footprints, tracks and pours. Nothing they produce matches the current design.

## License

Copyright 2026 Jeff Hamilton.

This source describes Open Hardware and is licensed under the
[CERN Open Hardware Licence Version 2 - Permissive](https://ohwr.org/cern_ohl_p_v2.txt)
(SPDX: `CERN-OHL-P-2.0`). You may redistribute and modify this documentation and make products
using it under the terms of that licence. It is distributed WITHOUT ANY EXPRESS OR IMPLIED
WARRANTY, INCLUDING OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE.
See [LICENSE](LICENSE) for the full text and conditions.
