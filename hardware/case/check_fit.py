"""Fit check: the board's STEP export on the base's standoffs must not touch the base.

Usage: .venv/bin/python check_fit.py <board.step>
Export the board first (from hardware/):
  kicad-cli pcb export step --force --user-origin 103.9x144mm --subst-models -o board.step cn105.kicad_pcb
The JST PA headers have VRML placeholder models only, so they are not in the export; their pin
tails (about 3.5 mm below the board) are checked against STANDOFF_H by hand.
"""

import sys

from build123d import Pos, import_step

import base

board = import_step(sys.argv[1])
bb = board.bounding_box()
print(f"board export: x {bb.min.X:.2f}..{bb.max.X:.2f}  y {bb.min.Y:.2f}..{bb.max.Y:.2f}  "
      f"z {bb.min.Z:.2f}..{bb.max.Z:.2f}")
print(f"deepest part below the board: {-bb.min.Z:.2f} mm (gap is {base.STANDOFF_H} mm)")

part = base.build()
board_on_base = Pos(0, 0, base.PLATE_T + base.STANDOFF_H) * board
overlap = part.intersect(board_on_base)
pieces = [] if overlap is None else (list(overlap) if hasattr(overlap, "__iter__") else [overlap])
vol = sum(getattr(p, "volume", 0.0) for p in pieces)
for p in pieces:
    if getattr(p, "volume", 0.0) > 1e-3:
        b = p.bounding_box()
        print(f"  clash at x {b.min.X:.2f}..{b.max.X:.2f} y {b.min.Y:.2f}..{b.max.Y:.2f} "
              f"z {b.min.Z:.2f}..{b.max.Z:.2f} ({p.volume:.3f} mm3)")
print(f"overlap volume: {vol:.4f} mm3")

# Touching faces (board underside on the standoff tops) give zero volume; anything else fails.
sys.exit(0 if vol < 1e-3 else 1)
