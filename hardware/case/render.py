"""Preview pictures of the base, alone and with the board on it.

Usage: .venv/bin/python render.py <board.step>   (board export as in check_fit.py, with --no-dnp)
Writes esp105-base.png and esp105-base-assembly.png.
"""

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

from build123d import Pos, import_step

import base


def mesh(shape, tol=0.05):
    verts, tris = shape.tessellate(tol, 0.2)
    v = np.array([(p.X, p.Y, p.Z) for p in verts])
    return v[np.array(tris)]


def shade(tris, rgb):
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    light = np.array([0.4, -0.5, 0.75])
    light /= np.linalg.norm(light)
    k = 0.45 + 0.55 * np.abs(n @ light)
    return np.clip(np.outer(k, rgb), 0, 1)


def draw(parts, path, views, size=(12, 5.4)):
    fig = plt.figure(figsize=size, dpi=130)
    for i, (elev, azim, title) in enumerate(views):
        ax = fig.add_subplot(1, len(views), i + 1, projection="3d")
        allv = []
        for tris, rgb in parts:
            ax.add_collection3d(Poly3DCollection(tris, facecolors=shade(tris, rgb), linewidths=0))
            allv.append(tris.reshape(-1, 3))
        allv = np.vstack(allv)
        lo, hi = allv.min(0), allv.max(0)
        c, r = (lo + hi) / 2, (hi - lo).max() / 2
        ax.set_xlim(c[0] - r, c[0] + r)
        ax.set_ylim(c[1] - r, c[1] + r)
        ax.set_zlim(c[2] - r, c[2] + r)
        ax.set_box_aspect((1, 1, 1))
        ax.view_init(elev=elev, azim=azim)
        ax.set_axis_off()
        ax.set_title(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


part = base.build()
grey = (0.55, 0.57, 0.6)
base_tris = mesh(part)
draw([(base_tris, grey)], "esp105-base.png",
     [(35, -60, "Top"), (-35, -60, "Underside")])

board = Pos(0, 0, base.PLATE_T + base.STANDOFF_H) * import_step(sys.argv[1])
draw([(base_tris, grey), (mesh(board, 0.1), (0.15, 0.45, 0.25))], "esp105-base-assembly.png",
     [(25, -55, "Board 0.6.1 on the base"), (0, -90, "From the USB-C edge")])
print("wrote esp105-base.png, esp105-base-assembly.png")
