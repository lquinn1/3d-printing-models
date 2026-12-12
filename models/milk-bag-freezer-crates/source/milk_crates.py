# SPDX-License-Identifier: MIT
"""Stackable freezer crates + flat-freeze trays for Lansinoh 6 oz breast milk
storage bags (v0 concept).

Bag envelope (filled to capacity, frozen flat): 220 L x 100 W x 16 T mm.

Parts (each prints in one piece on a 350 mm bed)
  crate   Open-top stackable crate. Frozen bags stand on their long edge and
          are filed front-to-back (FIFO: newest in at the back, oldest out of
          the front).
  tray    Flat-freeze tray. Lay a freshly filled bag on the deck; the next
          tray stacks on the corner posts and caps the bag at 16 mm, so every
          bag freezes flat and the same thickness.

Coordinates: X along the bag length, Y across (front = -Y), Z up, centred.
Each part is modelled as the X >= 0 half and mirrored.

Usage: python3 milk_crates.py [out_dir]
"""
import os
import sys

import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"

# ---- bag ----
BAG_L = 220.0
BAG_W = 100.0          # stands this tall in the crate
BAG_T = 16.0           # frozen thickness at capacity

# ---- crate ----
N_BAGS = 10            # bags per crate
END_CLR = 3.0          # per end, along the bag length
Y_CLR = 6.0            # total slack front-to-back
WALL = 2.4             # 6 perimeters at 0.4 mm
FLOOR = 2.4
FOOT_H = 5.0           # stacking foot that nests inside the crate below
FOOT_CLR = 0.5         # per side
TOP_CLR = 1.5          # bag top to the underside of the next crate's foot
RIM_BAND = 8.0         # solid band at the top of each wall
BASE_BAND = 10.0       # solid band at the bottom of each wall
RIB = 4.0              # rib between wall windows
WIN_PITCH = 30.0       # target window pitch

IN_X = BAG_L + 2 * END_CLR                  # 376
IN_Y = N_BAGS * BAG_T + Y_CLR               # 166
H = FLOOR + BAG_W + FOOT_H + TOP_CLR        # 108.9 crate height (excl. foot)
XO = IN_X / 2 + WALL                        # outer X of a half
YO = IN_Y / 2 + WALL                        # outer Y

# end-wall label card pocket (3 x 2 in index card)
CARD_W = 77.0
CARD_H = 52.0
CARD_Z = 18.0
# end-wall finger ledge (45 deg underside, prints without support)
LEDGE_OUT = 12.0
LEDGE_SPAN = 120.0

# floor slats (run front-to-back, bags stand across them)
SLAT_W = 4.0
SLAT_PITCH = 46.0

# ---- flat-freeze tray ----
T_IN_X = BAG_L + 4.0       # deck inside the lip: 374
T_IN_Y = BAG_W + 4.0       # 104
T_LIP = 2.0
T_LIP_H = 3.0
T_SKIN = 1.6
T_RIB_H = 6.0
T_RIB = 1.6
T_POST = 10.0
T_GAP = 1.0                # air gap over a full bag
T_PIN_D = 4.0
T_PIN_H = 3.0


def box(x0, x1, y0, y1, z0, z1):
    return (cq.Workplane("XY")
            .box(x1 - x0, y1 - y0, z1 - z0, centered=False)
            .translate((x0, y0, z0)))


def windows_x(x0, x1, z0, z1, y0, y1):
    """Row of windows along X between x0..x1 (cut through a wall y0..y1)."""
    span = x1 - x0
    n = max(1, round(span / WIN_PITCH))
    w = (span - (n - 1) * RIB) / n
    s = None
    for i in range(n):
        a = x0 + i * (w + RIB)
        b = box(a, a + w, y0, y1, z0, z1)
        s = b if s is None else s.union(b)
    return s


def windows_y(y0, y1, z0, z1, x0, x1):
    span = y1 - y0
    n = max(1, round(span / WIN_PITCH))
    w = (span - (n - 1) * RIB) / n
    s = None
    for i in range(n):
        a = y0 + i * (w + RIB)
        b = box(x0, x1, a, a + w, z0, z1)
        s = b if s is None else s.union(b)
    return s


# --------------------------------------------------------------------- crate
def _crate_half():
    body = box(0, XO, -YO, YO, 0, H)
    body = body.cut(box(-1, IN_X / 2, -IN_Y / 2, IN_Y / 2, FLOOR, H + 1))

    # floor: keep a frame, a seam rail and front-to-back slats
    fx0, fx1 = 2.0, IN_X / 2 - 4.0
    fy0, fy1 = -IN_Y / 2 + 4.0, IN_Y / 2 - 4.0
    n = max(1, round((fx1 - fx0) / SLAT_PITCH))
    w = (fx1 - fx0 - (n - 1) * SLAT_W) / n
    for i in range(n):
        a = fx0 + i * (w + SLAT_W)
        body = body.cut(box(a, a + w, fy0, fy1, -1, FLOOR + 1))

    # stacking foot: C-shaped ring under the floor, nests in the crate below
    fo_x = IN_X / 2 - FOOT_CLR
    fo_y = IN_Y / 2 - FOOT_CLR
    foot = box(0, fo_x, -fo_y, fo_y, -FOOT_H, 0.01)
    foot = foot.cut(box(-1, fo_x - WALL, -fo_y + WALL, fo_y - WALL, -FOOT_H - 1, 1))
    foot = foot.edges("|Y and <Z and >X").chamfer(1.2)
    body = body.union(foot)
    # slat ribs deepen the floor slats down to the foot (stiffness)
    for i in range(1, n):
        a = fx0 + i * (w + SLAT_W) - SLAT_W
        body = body.union(box(a, a + SLAT_W, -fo_y + WALL, fo_y - WALL, -FOOT_H, 0.01))
    body = body.union(box(0, 2.0, -fo_y + WALL, fo_y - WALL, -FOOT_H, 0.01))

    # long-wall windows (front and back)
    for sgn in (-1, 1):
        y0, y1 = (IN_Y / 2 - 1, YO + 1) if sgn > 0 else (-YO - 1, -IN_Y / 2 + 1)
        body = body.cut(windows_x(2.0, IN_X / 2 - 5, BASE_BAND, H - RIM_BAND, y0, y1))

    # end-wall windows either side of the label pocket
    xw0, xw1 = IN_X / 2 - 1, XO + 1
    body = body.cut(windows_y(-IN_Y / 2 + 5, -CARD_W / 2 - 6, BASE_BAND, H - RIM_BAND - 22, xw0, xw1))
    body = body.cut(windows_y(CARD_W / 2 + 6, IN_Y / 2 - 5, BASE_BAND, H - RIM_BAND - 22, xw0, xw1))

    # label card pocket on the end wall (slides in from the top)
    cw = CARD_W / 2 + 3.0
    zt = CARD_Z + CARD_H + 4
    pocket = box(XO, XO + 3.0, -cw, cw, CARD_Z, zt)
    pocket = pocket.cut(box(XO + 0.8, XO + 2.0, -CARD_W / 2, CARD_W / 2, CARD_Z + 2.5, zt + 1))
    pocket = pocket.cut(box(XO + 1.9, XO + 3.1, -CARD_W / 2 + 4, CARD_W / 2 - 4, CARD_Z + 6, zt + 1))
    body = body.union(pocket)

    # finger ledge under the rim (45 deg underside)
    ledge = (cq.Workplane("XZ")
             .polyline([(XO - 0.01, H - 6 - LEDGE_OUT - 4), (XO + LEDGE_OUT, H - 10),
                        (XO + LEDGE_OUT, H - 4), (XO - 0.01, H - 4)]).close()
             .extrude(LEDGE_SPAN / 2, both=True))
    body = body.union(ledge)

    return body


def mirrored(half):
    return half.union(half.mirror("YZ"))


def crate():
    return mirrored(_crate_half())


# ---------------------------------------------------------------------- tray
T_OX = T_IN_X / 2 + T_LIP + T_POST           # outer X of a tray half
T_OY = T_IN_Y / 2 + T_LIP                    # outer Y
T_DECK = T_RIB_H + T_SKIN                    # deck top
T_TOP = T_DECK + BAG_T + T_GAP               # post top = stack pitch


def _tray_half():
    # rib frame + grid under the deck
    t = box(0, T_OX, -T_OY, T_OY, 0, T_RIB_H)
    cells_x = 3
    cells_y = 2
    x0, x1 = 0.8, T_IN_X / 2 + T_LIP - T_RIB
    y0, y1 = -T_OY + T_RIB, T_OY - T_RIB
    cw = (x1 - x0 - (cells_x - 1) * T_RIB) / cells_x
    ch = (y1 - y0 - (cells_y - 1) * T_RIB) / cells_y
    for i in range(cells_x):
        for j in range(cells_y):
            a = x0 + i * (cw + T_RIB)
            b = y0 + j * (ch + T_RIB)
            t = t.cut(box(a, a + cw, b, b + ch, -1, T_RIB_H + 1))
    # deck skin
    t = t.union(box(0, T_IN_X / 2 + T_LIP, -T_OY, T_OY, T_RIB_H - 0.01, T_DECK))
    # lip around the deck (long sides + end)
    t = t.union(box(0, T_IN_X / 2 + T_LIP, T_IN_Y / 2, T_OY, T_DECK - 0.01, T_DECK + T_LIP_H))
    t = t.union(box(0, T_IN_X / 2 + T_LIP, -T_OY, -T_IN_Y / 2, T_DECK - 0.01, T_DECK + T_LIP_H))
    t = t.union(box(T_IN_X / 2, T_IN_X / 2 + T_LIP, -T_OY, T_OY, T_DECK - 0.01, T_DECK + T_LIP_H))
    # end tab + corner posts
    xe = T_IN_X / 2 + T_LIP
    t = t.union(box(xe - 0.01, T_OX, -T_OY, T_OY, 0, T_RIB_H))
    for sgn in (-1, 1):
        ya, yb = sorted((sgn * (T_OY - T_POST), sgn * T_OY))
        post = box(xe, T_OX, ya, yb, 0, T_TOP)
        pin = (cq.Workplane("XY").workplane(offset=T_TOP - 0.01)
               .center((xe + T_OX) / 2, (ya + yb) / 2)
               .circle(T_PIN_D / 2).extrude(T_PIN_H)
               .faces(">Z").edges().chamfer(0.6))
        sock = (cq.Workplane("XY").workplane(offset=-0.01)
                .center((xe + T_OX) / 2, (ya + yb) / 2)
                .circle(T_PIN_D / 2 + 0.25).extrude(T_PIN_H + 0.5))
        t = t.union(post).union(pin).cut(sock)
    return t


def tray():
    return mirrored(_tray_half())


PARTS = {
    "crate": crate,
    "tray": tray,
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in PARTS.items():
        s = fn()
        v = s.val().Volume()
        bb = s.val().BoundingBox()
        print(f"{name:12s} vol {v / 1000:7.1f} cm3  ~{v / 1000 * 1.27:6.0f} g PETG  "
              f"bbox {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f}")
        cq.exporters.export(s, f"{OUT}/{name}.step")
        cq.exporters.export(s, f"{OUT}/{name}.stl", tolerance=0.05, angularTolerance=0.2)
    print(f"crate: inner {IN_X:.0f} x {IN_Y:.0f}, height {H:.1f} (+{FOOT_H} foot), "
          f"outer {2 * XO + 2 * LEDGE_OUT:.0f} x {2 * YO:.0f}, {N_BAGS} bags")
    print(f"tray: outer {2 * T_OX:.0f} x {2 * T_OY:.0f}, stack pitch {T_TOP:.1f} mm")


if __name__ == "__main__":
    main()
