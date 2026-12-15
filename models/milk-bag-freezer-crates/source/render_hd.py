# SPDX-License-Identifier: MIT
"""High-resolution hero render of the whole system in use.

Scene: two stacked feeder towers plus one beside them (the bottom bag of the
lower tower half pulled out), a band-clamped flat-freeze tray stack, and the
bag stand with a bag cuffed over its rim.

Needs gcc and OpenCV. Builds source/raster.c on first use.
Usage: python3 render_hd.py [out.png] [width]
"""
import os
import struct
import subprocess
import sys
import tempfile

import cv2
import matplotlib.colors as mcol
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import milk_crates as mc  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "images", "hero.png")
WIDTH = int(sys.argv[2]) if len(sys.argv) > 2 else 3200
SS = 2                              # supersampling factor

FEEDER = "#7fb4de"
FEEDER2 = "#6aa2d0"
TRAY = "#7cbf98"
STAND = "#e9a86a"
BAG = "#f3eee0"
MILK = "#f6f0dc"
BAND = "#c0392b"
CARD = "#fbfbf8"
GROUND = "#d6dbe0"


def tris(shape, tol=0.15):
    v, f = shape.val().tessellate(tol, 0.25)
    v = np.array([(p.x, p.y, p.z) for p in v], dtype=np.float32)
    return v[np.array(f)]


class Scene:
    def __init__(self):
        self.parts = []

    def add(self, shape, color, move=(0, 0, 0)):
        t = tris(shape) + np.array(move, dtype=np.float32)
        c = np.array(mcol.to_rgb(color), dtype=np.float32)
        self.parts.append((t, np.repeat(c[None], len(t), 0)))

    def add_floor(self, x0, x1, y0, y1, step, color, z=-5.0):
        xs = np.arange(x0, x1, step, dtype=np.float32)
        ys = np.arange(y0, y1, step, dtype=np.float32)
        gx, gy = np.meshgrid(xs, ys)
        a = np.stack([gx, gy, np.full_like(gx, z)], -1).reshape(-1, 3)
        b, c, d = a + [step, 0, 0], a + [step, step, 0], a + [0, step, 0]
        t = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]).astype(np.float32)
        col = np.array(mcol.to_rgb(color), dtype=np.float32)
        self.parts.append((t, np.repeat(col[None], len(t), 0)))

    def write(self, fn):
        t = np.concatenate([p[0] for p in self.parts]).reshape(-1, 9)
        c = np.concatenate([p[1] for p in self.parts])
        data = np.concatenate([t, c], 1).astype(np.float32)
        with open(fn, "wb") as f:
            f.write(struct.pack("i", len(data)))
            f.write(data.tobytes())
        return len(data)


def bag(x0, y0, z0, sx, sy, sz):
    return mc.box(x0, x0 + sx, y0, y0 + sy, z0, z0 + sz).edges().fillet(min(sx, sy, sz) * 0.32)


def flat_bag(z, dx=0.0):
    return bag(-mc.BAG_L / 2 + dx, -mc.BAG_W / 2, z, mc.BAG_L, mc.BAG_W, mc.BAG_T - 0.8)


def card():
    x0 = -mc.XO - 1.95
    return mc.box(x0, x0 + 1.1, -mc.CARD_W / 2 + 0.4, mc.CARD_W / 2 - 0.4,
                  mc.CARD_Z + 2.6, mc.CARD_Z + 2.6 + mc.CARD_H)


def feeder_with_bags(sc, n_bags, pull=0.0, move=(0, 0, 0), color=FEEDER):
    sc.add(mc.feeder(), color, move)
    sc.add(card(), CARD, move)
    for i in range(n_bags):
        dx = -pull if i == 0 else 0.0
        sc.add(flat_bag(mc.FLOOR + 0.2 + i * mc.BAG_T, dx), BAG, move)


def tray_stack(sc, move):
    tray = mc.tray()
    pitch = mc.T_DECK + mc.BAG_T
    for k in range(4):
        sc.add(tray, TRAY, (move[0], move[1], move[2] + k * pitch))
        if k < 3:
            sc.add(flat_bag(k * pitch + mc.T_DECK + 0.1), BAG, move)
    xn = mc.T_OX + mc.CL_NECK_L / 2
    xo = mc.T_OX + mc.CL_NECK_L + mc.CL_HEAD_L - mc.CL_GROOVE_D + 1.6   # band seated in the head grooves
    ztop = 3 * pitch + mc.CL_T
    for sx in (-1, 1):
        a, b = sorted((sx * xn, sx * xo))
        c, d = sorted((sx * (xo - 1.6), sx * xo))  # strand thickness 1.6
        sc.add(mc.box(c, d, -3.5, 3.5, -1.0, ztop + 1.0), BAND, move)
        sc.add(mc.box(a, b, -3.5, 3.5, -1.0, 0.6), BAND, move)
        sc.add(mc.box(a, b, -3.5, 3.5, ztop - 0.6, ztop + 1.0), BAND, move)


def stand_with_bag(sc, move):
    sc.add(mc.stand(), STAND, move)
    rw, rd = mc.S_RIM_W + 2 * mc.S_BEAD, mc.S_RIM_D + 2 * mc.S_BEAD
    cuff = (mc.stadium(rw + 1.6, rd + 1.6, 44, mc.S_TOP - 43)
            .cut(mc.stadium(rw + 0.15, rd + 0.15, 50, mc.S_TOP - 46)))
    lip = (mc.stadium(rw + 1.6, rd + 1.6, 1.2, mc.S_TOP)
           .cut(mc.stadium(mc.S_RIM_W - 2 * mc.S_WALL - 0.4, mc.S_RIM_D - 2 * mc.S_WALL - 0.4, 3,
                           mc.S_TOP - 1)))
    sc.add(cuff.union(lip), BAG, move)
    z0 = mc.S_BASE_T + 0.5
    zb = mc.S_TOP - mc.S_RIM_H - mc.S_NECK_H
    body = mc.stadium(88, 40, zb - z0 - 2, z0).edges().fillet(6)
    sc.add(body, BAG, move)
    milk = mc.stadium(84, 36, 70, z0 + 1).edges(">Z").fillet(3)   # milk level seen through the window
    sc.add(milk.translate((0, 0, 0.5)), MILK, move)


def main():
    sc = Scene()
    # ground
    sc.add_floor(-3000, 7000, -3000, 7000, 125.0, GROUND)

    # feeders: A on the floor (bottom bag half out), B stacked on A, C beside A
    feeder_with_bags(sc, 12, pull=115, move=(0, 0, mc.FOOT_H))
    feeder_with_bags(sc, 9, move=(0, 0, mc.FOOT_H + mc.H), color=FEEDER2)
    feeder_with_bags(sc, 15, move=(0, 2 * mc.YO + 2, mc.FOOT_H), color=FEEDER2)

    tray_stack(sc, (-215, -265, 0))
    stand_with_bag(sc, (-420, 10, 0))

    W = WIDTH * SS
    H = int(W * 0.62)
    tmp = tempfile.mkdtemp()
    scene = os.path.join(tmp, "scene.bin")
    n = sc.write(scene)
    print(f"{n} triangles")
    exe = os.path.join(tmp, "raster")
    subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-o", exe,
                    os.path.join(HERE, "raster.c"), "-lm"], check=True)
    ppm = os.path.join(tmp, "out.ppm")
    eye = (-1180, -1020, 640)
    tgt = (-175, -70, 225)
    subprocess.run([exe, scene, ppm, str(W), str(H), *map(str, eye), *map(str, tgt), "29"],
                   check=True)
    img = cv2.imread(ppm)
    img = cv2.resize(img, (WIDTH, int(WIDTH * 0.62)), interpolation=cv2.INTER_AREA)
    os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
    cv2.imwrite(OUT, img)
    print("wrote", OUT, img.shape)


if __name__ == "__main__":
    main()
