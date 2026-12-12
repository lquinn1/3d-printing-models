# SPDX-License-Identifier: MIT
"""Gravity-feed freezer tower + flat-freeze trays for Lansinoh 6 oz breast milk
storage bags (v1).

Bag envelope (filled to capacity, frozen flat): 220 L x 100 W x 16 T mm.

Parts (each prints in one piece on a 350 mm bed)
  feeder  Gravity-feed tower for a chest freezer. Frozen bags are dropped in
          flat at the top and the oldest bag is pulled out of a slot at the
          bottom of the front wall, so the stack is always first in, first out.
          Holds 15 bags (15 x 16 mm = 240 mm of stack).
  tray    Flat-freeze tray. Lay a freshly filled bag on the deck and stack the
          next tray on top. Guide pins keep the trays aligned but let them float
          down onto the bags; rubber bands looped over the cleats at each end
          pull the stack together so the bags freeze flat under pressure.

Coordinates: X along the bag length, Y across (front = -Y), Z up, centred in X/Y.

Usage: python3 milk_crates.py [out_dir]
"""
import os
import sys

import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"

# ---- bag ----
BAG_L = 220.0
BAG_W = 100.0
BAG_T = 16.0           # frozen thickness at capacity

# ---- feeder tower ----
N_BAGS = 15
SIDE_CLR = 3.0         # per side, around the bag
WALL = 2.4             # 6 perimeters at 0.4 mm
FLOOR = 3.0
HEADROOM = 12.0        # above a full stack
SLOT_H = 19.0          # front pull slot: passes one 16 mm bag, the wall above holds the next
SLOT_POST = 10.0       # solid corner post width either side of the slot
BACK_WIN_W = 90.0      # push window low in the back wall
BACK_WIN_H = 18.0
VIEW_W = 36.0          # front centre window: see the stack, hold back the next bag
WIN_W = 16.0           # wall windows (vertical, pointed ends: no bridging)
WIN_RIB = 8.0
BAND_Z = (70.0, 150.0)  # solid horizontal bands across the window field
BAND_H = 8.0
RIM_H = 12.0
BASE_H = 10.0          # solid band above the slot / floor
FUNNEL = 1.6           # lead-in chamfer on the top inner edge (leaves a 0.8 mm rim)
FINGER_W = 44.0        # finger notches in the front of the floor
FINGER_D = 32.0
FINGER_X = 55.0
SLAT_W = 6.0           # floor slats run front-to-back (the pull direction)
SLAT_PITCH = 36.0

IN_X = BAG_L + 2 * SIDE_CLR            # 226
IN_Y = BAG_W + 2 * SIDE_CLR            # 106
H = FLOOR + N_BAGS * BAG_T + HEADROOM  # 255
XO = IN_X / 2 + WALL
YO = IN_Y / 2 + WALL

# end-wall label card (3 x 2 in index card) and finger ledge
CARD_W = 77.0
CARD_H = 52.0
CARD_Z = H - RIM_H - 30 - CARD_H - 6
LEDGE_OUT = 12.0
LEDGE_SPAN = 80.0

# ---- flat-freeze tray ----
T_IN_X = BAG_L + 4.0       # deck inside the lip: 224
T_IN_Y = BAG_W + 4.0       # 104
T_LIP = 2.0
T_LIP_H = 3.0
T_SKIN = 1.6
T_RIB_H = 6.0
T_RIB = 1.6
T_POST = 10.0
T_STOP = 10.0              # trays bottom out here if a bag is thinner than this
T_PIN_D = 5.0
T_PIN_H = 13.0             # still engaged 7 mm when a full 16 mm bag holds the trays apart
T_SOCK_CLR = 0.35          # radial, so trays slide freely on the pins
# rubber-band cleat (anchor shape) on each end
CL_NECK_W = 9.0
CL_NECK_L = 7.0
CL_HEAD_W = 24.0
CL_HEAD_L = 5.0
CL_T = 5.0


def box(x0, x1, y0, y1, z0, z1):
    return (cq.Workplane("XY")
            .box(x1 - x0, y1 - y0, z1 - z0, centered=False)
            .translate((x0, y0, z0)))


def slot_window(plane, u, v0, v1, w, d0, d1):
    """Vertical window with pointed (45 deg) ends, cut through a wall.

    plane 'XZ': wall normal to Y, u = x, cut spans y in d0..d1.
    plane 'YZ': wall normal to X, u = y, cut spans x in d0..d1.
    """
    if v1 - v0 < w + 2:
        return None
    h = w / 2
    pts = [(u - h, v0 + h), (u, v0), (u + h, v0 + h),
           (u + h, v1 - h), (u, v1), (u - h, v1 - h)]
    if plane == "XZ":
        # XZ workplane normal is -Y: extrude from y=d1 toward -Y
        return cq.Workplane("XZ", origin=(0, d1, 0)).polyline(pts).close().extrude(d1 - d0)
    return cq.Workplane("YZ", origin=(d0, 0, 0)).polyline(pts).close().extrude(d1 - d0)


def window_field(plane, u0, u1, z0, z1, d0, d1, skip=()):
    """Columns of pointed windows between u0..u1, split by the horizontal bands."""
    span = u1 - u0
    n = max(1, int((span + WIN_RIB) // (WIN_W + WIN_RIB)))
    pitch = span / n
    cuts = [z0] + [b for z in BAND_Z if z0 + 20 < z < z1 - 20 for b in (z, z + BAND_H)] + [z1]
    spans = [(cuts[i], cuts[i + 1]) for i in range(0, len(cuts), 2)]
    out = None
    for i in range(n):
        u = u0 + pitch * (i + 0.5)
        if any(a <= u <= b for a, b in skip):
            continue
        for a, b in spans:
            s = slot_window(plane, u, a, b, min(WIN_W, pitch - WIN_RIB), d0, d1)
            if s is not None:
                out = s if out is None else out.union(s)
    return out


# -------------------------------------------------------------------- feeder
def feeder():
    body = box(-XO, XO, -YO, YO, 0, H)
    body = body.cut(box(-IN_X / 2, IN_X / 2, -IN_Y / 2, IN_Y / 2, FLOOR, H + 1))

    # funnel lead-in at the top
    funnel = (cq.Workplane("XY").workplane(offset=H - FUNNEL)
              .rect(IN_X, IN_Y).workplane(offset=FUNNEL + 0.01)
              .rect(IN_X + 2 * FUNNEL, IN_Y + 2 * FUNNEL).loft())
    body = body.cut(funnel)

    # floor: frame + front-to-back slats; finger notches through the front
    fx = IN_X / 2 - 4
    n = max(1, round(2 * fx / SLAT_PITCH))
    w = (2 * fx - (n - 1) * SLAT_W) / n
    for i in range(n):
        a = -fx + i * (w + SLAT_W)
        body = body.cut(box(a, a + w, -IN_Y / 2 + 4, IN_Y / 2 - 4, -1, FLOOR + 1))
    for sx in (-1, 1):
        notch = (cq.Workplane("XY").workplane(offset=-1)
                 .center(sx * FINGER_X, -YO).rect(FINGER_W, 2 * FINGER_D).extrude(FLOOR + 2)
                 .edges("|Z").fillet(8))
        body = body.cut(notch)

    # front wall: pull slot along the bottom, centre viewing window above it
    sx0 = IN_X / 2 - SLOT_POST
    body = body.cut(box(-sx0, sx0, -YO - 1, -IN_Y / 2 + 1, FLOOR - 0.01, FLOOR + SLOT_H))
    body = body.cut(box(-VIEW_W / 2, VIEW_W / 2, -YO - 1, -IN_Y / 2 + 1,
                        FLOOR + SLOT_H - 0.01, H - RIM_H))
    wf = window_field("XZ", -IN_X / 2 + 6, IN_X / 2 - 6, FLOOR + SLOT_H + BASE_H, H - RIM_H,
                      -YO - 1, -IN_Y / 2 + 1, skip=[(-VIEW_W / 2 - 10, VIEW_W / 2 + 10)])
    if wf is not None:
        body = body.cut(wf)

    # back wall: low push window + window field
    body = body.cut(box(-BACK_WIN_W / 2, BACK_WIN_W / 2, IN_Y / 2 - 1, YO + 1,
                        FLOOR - 0.01, FLOOR + BACK_WIN_H))
    wf = window_field("XZ", -IN_X / 2 + 6, IN_X / 2 - 6, FLOOR + BACK_WIN_H + BASE_H, H - RIM_H,
                      IN_Y / 2 - 1, YO + 1)
    if wf is not None:
        body = body.cut(wf)

    # end walls: window field below the label card, card pocket, finger ledge
    for sx in (-1, 1):
        x0, x1 = (IN_X / 2 - 1, XO + 1) if sx > 0 else (-XO - 1, -IN_X / 2 + 1)
        wf = window_field("YZ", -IN_Y / 2 + 6, IN_Y / 2 - 6, FLOOR + BASE_H, CARD_Z - 6, x0, x1)
        if wf is not None:
            body = body.cut(wf)

        cw = CARD_W / 2 + 3.0
        zt = CARD_Z + CARD_H + 4
        pocket = box(0, 3.0, -cw, cw, CARD_Z, zt)
        pocket = pocket.cut(box(0.8, 2.0, -CARD_W / 2, CARD_W / 2, CARD_Z + 2.5, zt + 1))
        pocket = pocket.cut(box(1.9, 3.1, -CARD_W / 2 + 4, CARD_W / 2 - 4, CARD_Z + 6, zt + 1))
        ledge = (cq.Workplane("XZ")
                 .polyline([(-0.01, H - 6 - LEDGE_OUT - 4), (LEDGE_OUT, H - 10),
                            (LEDGE_OUT, H - 4), (-0.01, H - 4)]).close()
                 .extrude(LEDGE_SPAN / 2, both=True))
        add = pocket.union(ledge)
        if sx < 0:
            add = add.mirror("YZ")
        body = body.union(add.translate((sx * XO, 0, 0)))
    return body


# ---------------------------------------------------------------------- tray
T_XE = T_IN_X / 2 + T_LIP                    # end of the deck
T_OX = T_XE + T_POST                         # outer X (excl. cleats)
T_OY = T_IN_Y / 2 + T_LIP
T_DECK = T_RIB_H + T_SKIN                    # deck top
T_TOP = T_DECK + T_STOP                      # post top (minimum pitch)


def tray():
    t = box(-T_OX, T_OX, -T_OY, T_OY, 0, T_RIB_H)
    cells_x, cells_y = 5, 2
    x0, x1 = -T_XE + T_RIB, T_XE - T_RIB
    y0, y1 = -T_OY + T_RIB, T_OY - T_RIB
    cw = (x1 - x0 - (cells_x - 1) * T_RIB) / cells_x
    ch = (y1 - y0 - (cells_y - 1) * T_RIB) / cells_y
    for i in range(cells_x):
        for j in range(cells_y):
            a = x0 + i * (cw + T_RIB)
            b = y0 + j * (ch + T_RIB)
            t = t.cut(box(a, a + cw, b, b + ch, -1, T_RIB_H + 1))
    t = t.union(box(-T_XE, T_XE, -T_OY, T_OY, T_RIB_H - 0.01, T_DECK))
    # lip
    t = t.union(box(-T_XE, T_XE, T_IN_Y / 2, T_OY, T_DECK - 0.01, T_DECK + T_LIP_H))
    t = t.union(box(-T_XE, T_XE, -T_OY, -T_IN_Y / 2, T_DECK - 0.01, T_DECK + T_LIP_H))
    for sx in (-1, 1):
        a, b = sorted((sx * T_IN_X / 2, sx * T_XE))
        t = t.union(box(a, b, -T_OY, T_OY, T_DECK - 0.01, T_DECK + T_LIP_H))
    for sx in (-1, 1):
        xa, xb = sorted((sx * T_XE, sx * T_OX))
        # end web between the posts
        t = t.union(box(xa, xb, -T_OY, T_OY, 0, T_RIB_H))
        # corner guide posts: pin on top, sliding socket underneath
        for sy in (-1, 1):
            ya, yb = sorted((sy * (T_OY - T_POST), sy * T_OY))
            cx, cy = (xa + xb) / 2, (ya + yb) / 2
            post = box(xa, xb, ya, yb, 0, T_TOP)
            pin = (cq.Workplane("XY").workplane(offset=T_TOP - 0.01).center(cx, cy)
                   .circle(T_PIN_D / 2).extrude(T_PIN_H)
                   .faces(">Z").edges().chamfer(0.8))
            sock = (cq.Workplane("XY").workplane(offset=-0.01).center(cx, cy)
                    .circle(T_PIN_D / 2 + T_SOCK_CLR).extrude(T_PIN_H + 1.0))
            t = t.union(post).union(pin).cut(sock)
        # rubber-band cleat (anchor): neck + head, band loops round the neck
        cl = (cq.Workplane("XY")
              .polyline([(0, -CL_NECK_W / 2), (CL_NECK_L, -CL_NECK_W / 2),
                         (CL_NECK_L, -CL_HEAD_W / 2), (CL_NECK_L + CL_HEAD_L, -CL_HEAD_W / 2 + 2),
                         (CL_NECK_L + CL_HEAD_L, CL_HEAD_W / 2 - 2), (CL_NECK_L, CL_HEAD_W / 2),
                         (CL_NECK_L, CL_NECK_W / 2), (0, CL_NECK_W / 2)]).close()
              .extrude(CL_T)
              .edges("|Z").fillet(1.0)
              .translate((-0.01, 0, 0)))
        if sx < 0:
            cl = cl.mirror("YZ")
        t = t.union(cl.translate((sx * T_OX, 0, 0)))
    return t


PARTS = {
    "feeder": feeder,
    "tray": tray,
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in PARTS.items():
        s = fn()
        v = s.val().Volume()
        bb = s.val().BoundingBox()
        print(f"{name:8s} vol {v / 1000:7.1f} cm3  ~{v / 1000 * 1.04:6.0f} g ABS  "
              f"bbox {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f}  "
              f"valid={s.val().isValid()} solids={len(s.val().Solids())}")
        cq.exporters.export(s, f"{OUT}/{name}.step")
        cq.exporters.export(s, f"{OUT}/{name}.stl", tolerance=0.05, angularTolerance=0.2)
    print(f"feeder: inner {IN_X:.0f} x {IN_Y:.0f}, height {H:.0f}, {N_BAGS} bags, slot {SLOT_H} mm")
    print(f"tray: outer {2 * (T_OX + CL_NECK_L + CL_HEAD_L):.0f} x {2 * T_OY:.0f}, "
          f"min pitch {T_TOP:.1f}, full-bag pitch {T_DECK + BAG_T:.1f}")


if __name__ == "__main__":
    main()
