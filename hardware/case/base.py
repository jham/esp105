"""Mounting base for esp105 boards 0.6.0 and 0.6.1 (the same board; 0.5.0 and earlier are narrower).

Copyright 2026 Jeff Hamilton. SPDX-License-Identifier: CERN-OHL-P-2.0

A flat plate the shape of the board with four standoffs at the board's mounting holes, so the
through-hole pins on the underside (HVAC/TSTAT header pins, USB-C shell tabs) sit in air above
an insulating floor instead of on the heat pump's sheet metal. The plate mounts in the unit
with two countersunk screws, a zip tie, or double-sided foam tape on its flat underside.

Made for JLC3DP MJF PA12-HP nylon (heat deflection 175 °C at 0.45 MPa).

Coordinates: x right, y up, origin at the board's bottom-left corner (the USB-C edge is y = 0),
z up from the underside of the plate. KiCad positions convert as x = kx - 103.9, y = 144.0 - ky.

Run:  .venv/bin/python base.py      (writes esp105-base.step and esp105-base.stl)
"""

from pathlib import Path

from build123d import (
    Align,
    Axis,
    BuildPart,
    BuildSketch,
    Cylinder,
    CounterSinkHole,
    Hole,
    Locations,
    Mode,
    Plane,
    RectangleRounded,
    SlotOverall,
    Text,
    chamfer,
    export_step,
    export_stl,
    extrude,
    fillet,
)

# ---- Board 0.6.1 (hardware/cn105.kicad_pcb, Edge.Cuts and H1-H4) --------------------------
BOARD_W = 46.0          # x
BOARD_H = 37.6          # y
BOARD_R = 3.0           # corner radius
HOLES = [(3.0, 3.2), (43.0, 3.2), (3.0, 31.4), (43.0, 31.4)]   # 2.7 mm holes, for M2.5

# J1 (UART0 debug header, on the back, not fitted): courtyard x 43.05-46.59, y 20.1-28.7.
# If someone fits it, its pins reach about 8.5 mm below the board; this slot lets them through.
J1_SLOT = (44.8, 24.4, 4.4, 10.0)     # centre x, centre y, width, height

# ---- Base ---------------------------------------------------------------------------------
PLATE_T = 2.4           # plate thickness
STANDOFF_H = 6.5        # plate top to board underside. The tallest things under the board are
                        # the JST PA header pin tails, about 3.5 mm with solder; a fitted J1
                        # (not normally fitted) reaches 8.6 mm, through its slot but not past
                        # the underside (6.5 + 2.4 = 8.9).
STANDOFF_D = 5.5        # must stay under 6.0 so the standoffs don't pass the board edge
PILOT_D = 2.2           # for an M2.5 thread-forming (plastite) screw in PA12;
                        # use 3.6 for an M2.5 heat-set insert (short, 4 mm)
PILOT_DEPTH = STANDOFF_H + 1.2

# Mounting to the unit: two countersunk holes for #6 / M3.5 sheet-metal screws,
# on the centre line between the standoffs (fit them before the board goes on).
SCREWS = [(15.0, 18.8), (31.0, 18.8)]
SCREW_D = 3.9
SCREW_HEAD_D = 7.6
# Zip-tie slots: a pair on the centre line, for a tie up to 5 mm wide running along y.
TIE_SLOTS = [(23.0, 5.0), (23.0, 32.6)]
TIE_SLOT = (5.6, 2.2)   # length along x, width along y

OUT = Path(__file__).resolve().parent


def build():
    with BuildPart() as base:
        # Plate
        with BuildSketch():
            with Locations((BOARD_W / 2, BOARD_H / 2)):
                RectangleRounded(BOARD_W, BOARD_H, BOARD_R)
        extrude(amount=PLATE_T)
        chamfer(base.edges().group_by(Axis.Z)[0], 0.4)       # underside edge
        fillet(base.edges().group_by(Axis.Z)[-1], 0.8)       # top edge

        # Standoffs
        with Locations(*[(x, y, PLATE_T) for x, y in HOLES]):
            Cylinder(STANDOFF_D / 2, STANDOFF_H,
                     align=(Align.CENTER, Align.CENTER, Align.MIN))
        # (No root fillet: the standoffs reach to within 0.25 mm of the plate edge.)

        # Pilot holes from the standoff tops
        top_z = PLATE_T + STANDOFF_H
        with Locations(*[(x, y, top_z) for x, y in HOLES]):
            Hole(PILOT_D / 2, PILOT_DEPTH)

        # Countersunk screw holes, head flush with the plate top
        with Locations(*[(x, y, PLATE_T) for x, y in SCREWS]):
            CounterSinkHole(SCREW_D / 2, SCREW_HEAD_D / 2, depth=PLATE_T)

        # Zip-tie slots and the J1 slot, through the plate
        with BuildSketch(Plane.XY.offset(PLATE_T)):
            with Locations(*TIE_SLOTS):
                SlotOverall(TIE_SLOT[0], TIE_SLOT[1])
            with Locations((J1_SLOT[0], J1_SLOT[1])):
                RectangleRounded(J1_SLOT[2], J1_SLOT[3], 1.0)
        extrude(amount=-PLATE_T, mode=Mode.SUBTRACT)

        # Label on the plate top, readable with the USB-C edge toward you. MJF holds details down
        # to about 0.5 mm, so the letters are 4 mm / 3.4 mm high and 0.6 mm deep.
        with BuildSketch(Plane.XY.offset(PLATE_T)):
            with Locations((13.5, 26.4)):
                Text("ESP105 0.6", font_size=4.0)
            with Locations((34.5, 9.8)):
                Text("USB-C", font_size=3.4)
            with Locations((34.5, 5.6)):
                Text("edge", font_size=3.4)
        extrude(amount=-0.6, mode=Mode.SUBTRACT)
    return base.part


if __name__ == "__main__":
    part = build()
    bb = part.bounding_box()
    print(f"size {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm, "
          f"volume {part.volume / 1000:.2f} cm3")
    export_step(part, OUT / "esp105-base.step")
    export_stl(part, OUT / "esp105-base.stl", tolerance=0.01, angular_tolerance=0.1)
    print("wrote esp105-base.step, esp105-base.stl")
