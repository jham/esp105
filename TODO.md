# To do

Open work as of 2026-12-01. Board 0.3.0 (tag `v0.3.0`) arrived on 2026-11-30; bring-up has started (section 3). Board 0.4.0 (R13, D4, F1, J1; see "Changes from 0.3.0 to 0.4.0" in `hardware/README.md`) is tagged `v0.4.0` and was never ordered. Board 0.5.0 (thermostat port, TXU0202 translators on both ports, RGB LED, moved UART pins; see "Changes from 0.4.0 to 0.5.0") is tagged `v0.5.0` and was never ordered. Board 0.6.0 (the same circuit with the corrected JST PA footprint and a board widened to 46.0 mm; see "Changes from 0.5.0 to 0.6.0") is tagged `v0.6.0`. Board 0.6.1 (the same board; the placement file now carries JLC rotation corrections; see "Changes from 0.6.0 to 0.6.1") is tagged `v0.6.1` and was ordered on 2026-12-01 (15 boards; see `hardware/ORDER_LOG.md`).

## 1. Thermostat port (MHK2 proxy) and TXU0202 translators

Boards 0.5.0 and 0.6.0 have it, laid out and checked (`hardware/README.md`, "Changes from 0.4.0 to 0.5.0"). Still to do:

1. **Cable.** The heat pump now needs a straight 5-wire CN105-to-CN105 cable (JST PAP-05V-S both ends) instead of the Serin Grove cable.
2. **Firmware.** Board 0.5.0 moves the heat pump UART to TX GPIO19 / RX GPIO18 (0.3.0 and 0.4.0: TX GPIO6 / RX GPIO7), and replaces the HEAT/COOL LEDs (GPIO22/21, on when high) with an RGB LED on GPIO16 red / GPIO3 green / GPIO2 blue, on when low, and moves the PWR LED from GPIO23 to GPIO7. J1 moves to GPIO21 (TX) / GPIO20 (RX), so a J1 log needs its own `uart` there (ESPHome: `rgb` light on three inverted `ledc` outputs). So both firmwares need a per-board pin and LED setting (an ESPHome substitution; a build option in `software/matter/main/board.h`) before they run on it. Neither firmware drives the thermostat port. The ESPHome route is the mUART component `mitsubishi_itp` with `uart_thermostat` on IO10 (TX) / IO11 (RX), 2400 baud, even parity; it replaces the echavet CN105 component the Wi-Fi firmware uses now. The Matter firmware would need its own forwarding.
3. **Bench testing without the heat pump:** the TXU0202 B sides run from `5V_HVAC`, so on USB power alone both ports are switched off. To scope the UARTs on the bench, feed 5 V into `5V_HVAC` (HVAC pin 3) as well.
4. **Unknown:** whether the MHK2 receiver draws from the 12 V or the 5 V pin. Both are passed through; check the receiver's current draw on the bench once boards exist.

## 2. Before the next order

- **Version number:** 0.6.1 is set and tagged (`v0.6.1`). The `/order` skill (`.claude/skills/order/SKILL.md`) orders it as it is if the design files haven't changed since the tag; any later design change makes it run `/bump-version` (`.claude/skills/bump-version/SKILL.md`) first.
- **Rotations in the placement file:** done in 0.6.1. `hardware/tools/export_jlcpcb.py` now corrects each part's rotation for JLC's own footprint (`ROT_CORRECTION`, checked against EasyEDA's footprint for every LCSC code on 2026-12-01: 180° for Q1, D4/D5, U3, U4/U5, PWR1 and MODE, 90° for U2) and stops if the board uses an LCSC code that isn't listed. JLC's placement preview for the 0.6.1 order showed every part correctly rotated, U2's 90° included, which confirms that JLC turns parts counter-clockwise, as KiCad does. Still look over the preview on each order.
  - EasyEDA footprint data, for checking a new part: `https://easyeda.com/api/products/<LCSC>/components?version=6.5.42`. It needs a browser User-Agent. Pads are the `PAD~` lines in `dataStr.shape`, in units of 10 mil, relative to `dataStr.head` x/y.
- **Extended parts:** nine BOM lines are extended at JLCPCB and each adds a loading fee (D4/D5, F1, HVAC/TSTAT, MODE, U1, U2, U4/U5, USB-C1; D3, U3 and R19 are preferred, no fee). All 28 lines were in stock on 2026-12-01; recheck with `hardware/tools/jlc_stock.py`.
- **J1:** it is marked DNP, so it stays out of the BOM and placement file. Check that it does.

## 3. When the 0.3.0 boards arrive

- Work through the bring-up checklist in `hardware/README.md`. Step 4 checks the Serin cable's orientation: cavity 2 (black) must beep to GND, and cavity 3 (red) must beep to Q1 pin 3. Do this before connecting to the heat pump.
- **Grove pin 1 orientation is unconfirmed.** It follows the Serin page's numbering, while M5Stack's NanoC6 schematic numbers the socket the other way round. If step 4 shows it mirrored:
  - the fix is a re-pinned cable, not a new board;
  - correct the footprint before the next order.
- Record what you find:
  - Doc-only notes that apply to the boards as built go on branch `release/v0.3.0` (from tag `v0.3.0`) and on `main`. Commit on `main`, then cherry-pick to the release branch. The branch can't be called `v0.3.0`, because that clashes with the tag.
  - Design fixes go on `main` only.
- Flash `software/wifi/esp105.yaml` and check the firmware on real hardware:
  - UART1 on GPIO6 (TX) / GPIO7 (RX) at 2400 8E1 (0.3.0 pins)
  - the PWR, HEAT and COOL LEDs
  - BOOT short-press toggling the LEDs
  - OTA
  - the web UI
- Check whether Wi-Fi transmit peaks reset the board when it runs from the heat pump's 5 V. C7 is there to prevent that.
- Try the Matter-over-Thread firmware in `software/matter/` on a board: commissioning, Thread attach, then the heat pump link. Its README lists what is untested ("Not done yet").

## 4. Later / optional

- Thread firmware is still an open question; the hardware supports both Wi-Fi and Thread.
- Conformal-coat the assembled board (mask the two connectors) before installing it next to the coil.
- Stale "JST PA" wording was left in deliberately:
  - `hardware/fp-lib-table`'s library description
  - the old generator scripts `hardware/tools/fp.py`, `gen.py` and `models.py`

  The generators are history only. Never run them: they overwrite the hand-edited design.

## Working rules (so they survive the move)

- Commit and push only when asked. Any PCB layout change gets a manual review in KiCad first.
- You do the placement and routing; Claude edits only the schematic, BOM and docs.
- Don't edit a KiCad file while its editor has it open. Check for lock files first: `find hardware -maxdepth 1 -name '*.lck'`.
- Board versions are semver (tags `v<version>`), never "rev A/B". Setting a version (`/bump-version`, tags it) is separate from ordering (`/order`, which bumps first only if the design changed since the last tag).
- Never write JLCPCB order numbers anywhere in this public repo.
- Every power net name includes its voltage (`5V_USB_IN`, `5V_USB`, `5V_HVAC`, `+5V`, `+3V3`), never a bare `VBUS`.
- `software/wifi/secrets.yaml` is git-ignored and is never committed. The template is `secrets.example.yaml`.
- Licenses: CERN-OHL-P-2.0 for hardware, Apache-2.0 for software.

## Relocation notes

- On 2026-11-26 the repo moved from `~/Desktop/cn105` to `~/src/mitsubishi/esp105`. Sibling repos for related hardware go next to it.
- Claude's memory for this project is stored per folder path. It now lives at the parent workspace's entry, `~/.claude/projects/-Users-jham-src-mitsubishi/memory/`, so start sessions in `~/src/mitsubishi` to pick it up.
- `hardware/production/` (the order files) is git-ignored, so it won't come with a fresh clone. Regenerate it from a tag with `hardware/tools/export_jlcpcb.sh`.
- Your PCB edits discarded on 2026-11-25 are backed up only in a temporary folder that will not survive: `/private/tmp/claude-502/-Users-jham-Desktop-cn105/8aeec4d0-c675-404b-9398-c04ec4bf28e0/scratchpad/pcb-backup-20261125-143736/` (the board file and a diff). Copy it somewhere if you want it.
