# SPDX-License-Identifier: MIT
"""Preview renders (matplotlib, flat-shaded) of the assembled crate and tray stack.

Usage: python3 render.py [images_dir]
"""
import os
import sys

import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

sys.path.insert(0, os.path.dirname(__file__))
import milk_crates as mc  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "images"
LIGHT = np.array([0.4, -0.7, 0.9]); LIGHT = LIGHT / np.linalg.norm(LIGHT)


def tris(shape, tol=0.4):
    v, f = shape.val().tessellate(tol, 0.5)
    v = np.array([(p.x, p.y, p.z) for p in v])
    return v[np.array(f)]


def add(ax, shape, color, alpha=1.0):
    t = tris(shape)
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    shade = 0.45 + 0.55 * np.clip(n @ LIGHT, 0, 1)
    base = np.array(matplotlib.colors.to_rgb(color))
    cols = np.clip(base[None] * shade[:, None], 0, 1)
    pc = Poly3DCollection(t, facecolors=cols, edgecolors="none", alpha=alpha)
    ax.add_collection3d(pc)
    return t.reshape(-1, 3)


def bag(x0, y0, z0, sx, sy, sz):
    return mc.box(x0, x0 + sx, y0, y0 + sy, z0, z0 + sz).edges().fillet(min(sx, sy, sz) * 0.3)


def finish(ax, pts, fn, elev=24, azim=-58):
    lo, hi = pts.min(0), pts.max(0)
    c = (lo + hi) / 2; r = (hi - lo).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1)); ax.set_axis_off(); ax.view_init(elev, azim)
    plt.savefig(fn, dpi=130, bbox_inches="tight", facecolor="white")
    plt.close()


def crate_assembly(z=0.0, n_bags=mc.N_BAGS):
    parts = [(mc.crate().translate((0, 0, z)), "#7fb3d5")]
    bags = []
    for i in range(n_bags):
        y = mc.IN_Y / 2 - 3 - (i + 1) * mc.BAG_T
        bags.append((bag(-mc.BAG_L / 2, y + 0.5, z + mc.FLOOR, mc.BAG_L, mc.BAG_T - 1, mc.BAG_W),
                     "#f8f3e6"))
    return parts, bags


def main():
    os.makedirs(OUT, exist_ok=True)

    # 1. one crate, filled
    fig = plt.figure(figsize=(9, 7)); ax = fig.add_subplot(projection="3d")
    parts, bags = crate_assembly(n_bags=7)
    pts = [add(ax, s, c) for s, c in parts + bags]
    finish(ax, np.vstack(pts), f"{OUT}/preview.png")

    # 2. two crates stacked
    fig = plt.figure(figsize=(8, 8)); ax = fig.add_subplot(projection="3d")
    p1, b1 = crate_assembly(0, n_bags=10)
    p2, b2 = crate_assembly(mc.H, n_bags=4)
    pts = [add(ax, s, c) for s, c in p1 + b1 + p2 + b2]
    finish(ax, np.vstack(pts), f"{OUT}/stack.png", elev=20, azim=-50)

    # 3. empty crate as printed
    fig = plt.figure(figsize=(8, 7)); ax = fig.add_subplot(projection="3d")
    pts = [add(ax, mc.crate(), "#7fb3d5")]
    finish(ax, np.vstack(pts), f"{OUT}/crate.png", elev=28, azim=-125)

    # 4. flat-freeze tray stack (3 trays, 2 bags)
    fig = plt.figure(figsize=(9, 6)); ax = fig.add_subplot(projection="3d")
    th = mc.tray()
    pts = []
    for k in range(3):
        z = k * mc.T_TOP
        pts.append(add(ax, th.translate((0, 0, z)), "#82c09a"))
        if k < 2:
            pts.append(add(ax, bag(-mc.BAG_L / 2, -mc.BAG_W / 2, z + mc.T_DECK,
                                   mc.BAG_L, mc.BAG_W, mc.BAG_T - 0.5), "#f8f3e6"))
    finish(ax, np.vstack(pts), f"{OUT}/tray_stack.png", elev=22, azim=-60)
    print("renders written to", OUT)


if __name__ == "__main__":
    main()
