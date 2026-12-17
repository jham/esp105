# Mounting base

A base for esp105 boards 0.6.0 and 0.6.1, for mounting inside an indoor unit. It's a flat plate the shape of the board, with
four standoffs at the board's mounting holes. The through-hole pins on the underside of the board
(the HVAC and TSTAT header pins and the USB-C shell tabs) sit 6.5 mm above an insulating floor, so
they can't touch the unit's sheet metal. There is no lid: the board's top side stays open, so the
LEDs, buttons and USB-C port can still be reached.

![The base](esp105-base.png)
![Board 0.6.1 on the base](esp105-base-assembly.png)

| File | What it is |
|---|---|
| `esp105-base.step` | The part, for ordering. JLC3DP takes STEP or STL. |
| `esp105-base.stl` | The same part as a mesh. |
| `base.py` | The model (build123d). Every dimension is a named constant at the top. |
| `check_fit.py` | Places the board's KiCad STEP export on the standoffs and checks that nothing intersects the base. |
| `render.py` | Makes the two pictures above. |

## Dimensions

- **Plate:** 46.0 × 37.6 mm, the board outline with the same 3 mm corner radii, 2.4 mm thick. The overall height
  is 8.9 mm. The ESP32 module's antenna overhangs the board's top edge by about 6 mm, as it does
  on the bare board. Nothing is under it.
- **Standoffs:** four, Ø5.5 mm, 6.5 mm tall, on the board's holes (40.0 × 28.2 mm apart). They have
  Ø2.2 mm pilot holes, 7.7 mm deep, for **M2.5 × 8 mm screws**: thread-forming screws for plastic
  are best, but plain machine screws also cut their own thread in PA12. If MJF's tolerance makes the holes too loose for the
  screws to bite, set `PILOT_D` to 2.0 and reorder.
- **Clearance under the board:** 6.5 mm. The tallest things on the underside are the JST PA pin
  tails, at about 3.5 mm. J1 (the UART0 debug header) is not normally fitted. If it is, its pins pass through the slot at the
  right-hand edge and stop 0.3 mm short of the base's underside.
- **Mounting to the unit,** with any one of these:
  - two countersunk holes for **#6 (or M3.5) flat-head sheet-metal screws** on the centre line;
    put these in before the board goes on;
  - a pair of slots for a **zip tie** up to 5 mm wide, running front to back;
  - **double-sided foam tape** (e.g. 3M VHB) on the flat underside.
- **Label:** "ESP105 0.6" and "USB-C edge", recessed 0.6 mm into the plate top, so the board goes on the right way
  round. The holes are symmetric, so it also fits turned 180°, but then the J1 slot is on the wrong
  side.

`check_fit.py` checks the base against the board's 3D export with every part fitted, J1 included:
no overlap. The JST PA headers only have VRML placeholder models, which a STEP export leaves out,
so their pin tails are covered by the 6.5 mm clearance, not by the check.

## Material: MJF PA12-HP nylon

Order it from JLC3DP (3d.jlcpcb.com) in **MJF PA12-HP nylon**, natural grey, or dyed black if you
prefer.

- **Heat:** JLC3DP lists PA12-HP's heat deflection temperature as 175 °C at 0.45 MPa. Even under
  the heavier 1.82 MPa load, MJF PA12 is rated around 95 °C. The unit reaches about
  110 °F (43 °C) inside, so there is plenty of margin, and the part carries almost no load.
- **Other properties:** it's an electrical insulator, it's tough rather than brittle, so the screw bosses won't crack, and it
  stands up to condensate and the oil film around a coil.
- **Avoid:**
  - **standard SLA/DLP resins:** many soften not far above 50 °C and get brittle with age;
  - **PLA:** it softens around 55–60 °C and creeps under screw pressure in a warm box.
- **Flammability:** PA12 is not flame-rated (UL94 HB). That's normal for a low-voltage
  plastic part like this. If you want a V-0 part, ask JLC3DP for a flame-retardant
  material.

### Ordering

1. At 3d.jlcpcb.com, upload `esp105-base.step`.
2. Choose MJF, PA12-HP nylon, natural grey, or dyed black. No extra surface finish is needed.
3. Choose the quantity, one per board.
4. The part is 46.0 × 37.6 × 8.9 mm and 4.3 cm³.

## Regenerating

```bash
cd hardware/case
uv venv --python 3.13 .venv && uv pip install --python .venv/bin/python build123d matplotlib
.venv/bin/python base.py
# fit check and pictures, from a board export:
(cd .. && kicad-cli pcb export step --force --user-origin 103.9x144mm --subst-models -o case/board.step cn105.kicad_pcb)
.venv/bin/python check_fit.py board.step
(cd .. && kicad-cli pcb export step --force --no-dnp --user-origin 103.9x144mm --subst-models -o case/board-nodnp.step cn105.kicad_pcb)
.venv/bin/python render.py board-nodnp.step
```

The board export is large (7 MB), so don't commit it. If the board outline, holes or
underside change in a later version, update the constants at the top of `base.py`. The KiCad
positions convert as x = kx − 103.9, y = 144.0 − ky.

## Installing

- Mount the board with the **antenna end away from sheet metal**, and with nothing metal over
  the module. A Wi-Fi signal inside a metal cabinet is weak to start with.
- Keep it out of the condensate drip path, with the USB-C opening pointing down or to the side.
- Route both CN105 cables so they don't pull sideways on the headers.
