# SPDX-License-Identifier: MIT
"""Preview renders (matplotlib, flat-shaded) of the feeder tower and tray stack.

Usage: python3 render.py [images_dir]
"""
import os
import sys

import cadquery as cq  # noqa: F401
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

sys.path.insert(0, os.path.dirname(__file__))
import milk_crates as mc  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "images"
LIGHT = np.array([0.4, -0.7, 0.9]); LIGHT = LIGHT / np.linalg.norm(LIGHT)
ABS = "#7fb3d5"
BAG = "#f8f3e6"


def subdivide(t, max_edge=12.0):
    """Split long triangles so the painter's-algorithm depth sort behaves."""
    out = []
    while len(t):
        e = np.max([np.linalg.norm(t[:, i] - t[:, (i + 1) % 3], axis=1) for i in range(3)], axis=0)
        ok = e <= max_edge
        out.append(t[ok])
        t = t[~ok]
        if not len(t):
            break
        a, b, c = t[:, 0], t[:, 1], t[:, 2]
        ab, bc, ca = (a + b) / 2, (b + c) / 2, (c + a) / 2
        t = np.concatenate([np.stack(x, 1) for x in
                            ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))])
    return np.concatenate(out)


def tris(shape, tol=0.4):
    v, f = shape.val().tessellate(tol, 0.5)
    v = np.array([(p.x, p.y, p.z) for p in v])
    return subdivide(v[np.array(f)])


_QUEUE = []


def add(ax, shape, color):
    """Queue a shape; finish() draws everything as one collection so faces depth-sort together."""
    t = tris(shape)
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    shade = 0.45 + 0.55 * np.clip(n @ LIGHT, 0, 1)
    base = np.array(matplotlib.colors.to_rgb(color))
    _QUEUE.append((t, np.clip(base[None] * shade[:, None], 0, 1)))
    return t.reshape(-1, 3)


def bag(x0, y0, z0, sx, sy, sz):
    return mc.box(x0, x0 + sx, y0, y0 + sy, z0, z0 + sz).edges().fillet(min(sx, sy, sz) * 0.3)


def finish(ax, pts, fn, elev=22, azim=-60):
    t = np.concatenate([q[0] for q in _QUEUE]); c = np.concatenate([q[1] for q in _QUEUE])
    _QUEUE.clear()
    ax.add_collection3d(Poly3DCollection(t, facecolors=c, edgecolors="none"))
    lo, hi = pts.min(0), pts.max(0)
    c = (lo + hi) / 2; r = (hi - lo).max() / 2 * 0.85
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1)); ax.set_axis_off(); ax.view_init(elev, azim)
    plt.savefig(fn, dpi=130, bbox_inches="tight", facecolor="white")
    plt.close()


def flat_bag(z, dy=0.0):
    return bag(-mc.BAG_L / 2, -mc.BAG_W / 2 + dy, z, mc.BAG_L, mc.BAG_W, mc.BAG_T - 0.6)


def band(x, z0, z1, w=6.0, t=1.5):
    return mc.box(x - t / 2, x + t / 2, -w / 2, w / 2, z0, z1)


def main():
    os.makedirs(OUT, exist_ok=True)
    feeder = mc.feeder()
    tray = mc.tray()

    # 1. feeder with 9 bags, the bottom one half pulled out of the slot
    fig = plt.figure(figsize=(8, 8)); ax = fig.add_subplot(projection="3d")
    pts = [add(ax, feeder, ABS)]
    pts.append(add(ax, bag(-mc.BAG_L / 2 - 120, -mc.BAG_W / 2, mc.FLOOR,
                           mc.BAG_L, mc.BAG_W, mc.BAG_T - 0.6), BAG))
    for i in range(1, 9):
        pts.append(add(ax, flat_bag(mc.FLOOR + i * mc.BAG_T), BAG))
    finish(ax, np.vstack(pts), f"{OUT}/preview.png", elev=18, azim=-140)

    # 2b. two towers stacked + one beside them
    fig = plt.figure(figsize=(8, 8)); ax = fig.add_subplot(projection="3d")
    pts = [add(ax, feeder, ABS), add(ax, feeder.translate((0, 0, mc.H)), "#5d9cc6"),
           add(ax, feeder.translate((0, 2 * mc.YO + 1, 0)), "#5d9cc6")]
    finish(ax, np.vstack(pts), f"{OUT}/feeder_stack.png", elev=18, azim=-140)

    # 2. empty feeder from the back
    fig = plt.figure(figsize=(8, 8)); ax = fig.add_subplot(projection="3d")
    pts = [add(ax, feeder, ABS)]
    finish(ax, np.vstack(pts), f"{OUT}/feeder_back.png", elev=25, azim=30)

    # 3. tray stack: 4 trays, 3 bags, rubber bands on the cleats at each end
    fig = plt.figure(figsize=(9, 6)); ax = fig.add_subplot(projection="3d")
    pitch = mc.T_DECK + mc.BAG_T
    pts = []
    for k in range(4):
        z = k * pitch
        pts.append(add(ax, tray.translate((0, 0, z)), "#82c09a"))
        if k < 3:
            pts.append(add(ax, flat_bag(z + mc.T_DECK), BAG))
    # band loops round the bottom and top cleat necks and rides outside the middle heads
    xn = mc.T_OX + mc.CL_NECK_L / 2
    xo = mc.T_OX + mc.CL_NECK_L + mc.CL_HEAD_L - mc.CL_GROOVE_D + 1.6
    ztop = 3 * pitch + mc.CL_T
    for sx in (-1, 1):
        a, b = sorted((sx * xn, sx * xo))
        red = "#c0392b"
        pts.append(add(ax, band(sx * xo, -0.8, ztop + 0.8), red))
        pts.append(add(ax, mc.box(a, b, -3, 3, -0.8, 0.7), red))
        pts.append(add(ax, mc.box(a, b, -3, 3, ztop - 0.7, ztop + 0.8), red))
    finish(ax, np.vstack(pts), f"{OUT}/tray_stack.png", elev=20, azim=-55)

    # 5. bag stand with a bag cuffed over the rim
    fig = plt.figure(figsize=(7, 8)); ax = fig.add_subplot(projection="3d")
    pts = [add(ax, mc.stand(), "#f0b27a")]
    rw, rd = mc.S_RIM_W + 2 * mc.S_BEAD, mc.S_RIM_D + 2 * mc.S_BEAD
    cuff = (mc.stadium(rw + 1.6, rd + 1.6, 42, mc.S_TOP - 41)
            .cut(mc.stadium(rw + 0.2, rd + 0.2, 50, mc.S_TOP - 45))
            .cut(mc.stadium(mc.S_RIM_W - 6, mc.S_RIM_D - 6, 50, mc.S_TOP - 45)))
    lip = (mc.stadium(rw + 1.6, rd + 1.6, 1.2, mc.S_TOP)
           .cut(mc.stadium(mc.S_RIM_W - 2 * mc.S_WALL - 0.4, mc.S_RIM_D - 2 * mc.S_WALL - 0.4, 3, mc.S_TOP - 1)))
    inner = (mc.stadium(84, 36, mc.S_TOP - mc.S_RIM_H - mc.S_NECK_H - mc.S_BASE_T - 4, mc.S_BASE_T + 0.5)
             .edges().fillet(3))
    pts += [add(ax, cuff.union(lip), BAG), add(ax, inner, BAG)]
    finish(ax, np.vstack(pts), f"{OUT}/stand.png", elev=22, azim=-60)

    # 4. single tray
    fig = plt.figure(figsize=(8, 5)); ax = fig.add_subplot(projection="3d")
    pts = [add(ax, tray, "#82c09a")]
    finish(ax, np.vstack(pts), f"{OUT}/tray.png", elev=35, azim=-60)
    print("renders written to", OUT)


if __name__ == "__main__":
    main()
