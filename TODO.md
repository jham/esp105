# To do

Open work as of 2026-11-26. Board 0.3.0 (tag `v0.3.0`) is ordered and not yet received. Board 0.4.0 (R13, D4, F1, J1; see "Changes from 0.3.0 to 0.4.0" in `hardware/README.md`) is laid out, committed and tagged `v0.4.0`, but not ordered. Since then the schematic has a second CN105 port for an MHK2 thermostat and TXU0202 level translators on both ports (section 1); the board does not have them yet.

## 1. Thermostat port (MHK2 proxy) and TXU0202 translators

The schematic, BOM and `hardware/README.md` ("Changes since 0.4.0") have it; ERC 0. Still to do:

1. **Layout (hands-on, in the PCB editor).** Press `F8` and let it replace HVAC's (was CN105) footprint (Grove socket → JST PA S05B-PASK-2) and the heat pump translator's (SOT-23-5 → VSSOP-8, every pad changes). The U parts are renumbered too (translators U4/U5, USB ESD array U3); F8 carries that over. R3 goes. Place TSTAT (was J2), U5, C8, C9, C10, R14, R15, R17, R18, D5 and the new pull-ups R20/R21, and route them plus the new U3. HEAT1 and COOL1 are replaced by the RGB LED MODE plus R19 (R8 and R9 change value). The README's "Layout (still to do)" list has the placement notes; the two JST headers plus the USB-C may not all fit on the bottom edge.
2. **Cable.** The heat pump now needs a straight 5-wire CN105-to-CN105 cable (JST PAP-05V-S both ends) instead of the Serin Grove cable.
3. **Firmware.** The next board moves the heat pump UART to TX GPIO19 / RX GPIO18 (0.3.0 and 0.4.0: TX GPIO6 / RX GPIO7), and replaces the HEAT/COOL LEDs (GPIO22/21, on when high) with an RGB LED on GPIO16 red / GPIO3 green / GPIO2 blue, on when low, and moves the PWR LED from GPIO23 to GPIO7. J1 moves to GPIO21 (TX) / GPIO20 (RX), so a J1 log needs its own `uart` there (ESPHome: `rgb` light on three inverted `ledc` outputs). So both firmwares need a per-board pin and LED setting (an ESPHome substitution; a build option in `software/matter/main/board.h`) before they run on it. Neither firmware drives the thermostat port. The ESPHome route is the mUART component `mitsubishi_itp` with `uart_thermostat` on IO10 (TX) / IO11 (RX), 2400 baud, even parity; it replaces the echavet CN105 component the Wi-Fi firmware uses now. The Matter firmware would need its own forwarding.
4. **Bench testing without the heat pump:** the TXU0202 B sides run from `5V_HVAC`, so on USB power alone both ports are switched off. To scope the UARTs on the bench, feed 5 V into `5V_HVAC` (HVAC pin 3) as well.
5. **Unknown:** whether the MHK2 receiver draws from the 12 V or the 5 V pin. Both are passed through; check the receiver's current draw on the bench once boards exist.

## 2. Before the next order

- **Version number:** 0.4.0 is set and tagged, but the thermostat port changes the schematic and (once laid out) the copper. The `/order` skill (`.claude/skills/order/SKILL.md`) will therefore run `/bump-version` (`.claude/skills/bump-version/SKILL.md`) first, which proposes 0.5.0. Ordering 0.4.0 as it is would mean checking out `v0.4.0`.
- **Rotations in the placement file:** JLCPCB's engineers had to correct 10 parts on the 0.3.0 order: Q1, U3, U4, PWR1, COOL1, HEAT1, C5, R6, BOOT1 and RESET1.
  - JLCPCB's zero rotation is 180° off from KiCad's for these packages:
    - SOT-23 (Q1)
    - SOT-23-5 (U3 on 0.3.0: the 74AHCT1G125, gone from later boards; U2 is also SOT-23-5 but was not flagged)
    - SOT-23-6 (U4 on 0.3.0: the SRV05-4, now U3)
    - KENTO 0805 LEDs (`LED0805-R-RD`)
  - The NationStar red LED (`LED0805-RD`) numbers its pads the same way KiCad does.
  - `hardware/tools/export_jlcpcb.py` applies no rotation corrections yet. Add them, check each part against EasyEDA's pad numbering, and include the new D4 and D5 (also SOT-23), F1, the TXU0202s U4/U5 (VSSOP-8) and MODE (EasyEDA's footprint for C965840 has pin 1 in the opposite corner to ours, so expect 180°).
  - EasyEDA footprint data: `https://easyeda.com/api/products/<LCSC>/components?version=6.5.42`. It needs a browser User-Agent. Pads are the `PAD~` lines in `dataStr.shape`, in units of 10 mil.
- **Extended parts:** D4 and F1 are extended parts at JLCPCB, so each adds a loading fee. Check stock with `hardware/tools/jlc_stock.py`.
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
