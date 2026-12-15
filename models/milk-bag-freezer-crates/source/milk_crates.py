# SPDX-License-Identifier: MIT
"""Gravity-feed freezer tower + flat-freeze trays for Lansinoh 6 oz breast milk
storage bags (v1).

Bag envelope (filled to capacity, frozen flat): 220 L x 100 W x 16 T mm.

Parts (each prints in one piece on a 350 mm bed)
  feeder  Gravity-feed tower for a chest freezer. Frozen bags are dropped in
          flat at the top and the oldest bag is pulled out lengthwise through a
          slot at the bottom of the front (100 mm) end, so the stack is always
          first in, first out. A nesting foot lets towers stack.
          Holds 15 bags (15 x 16 mm = 240 mm of stack).
  tray    Flat-freeze tray. Lay a freshly filled bag on the deck and stack the
          next tray on top; each tray floats down onto the bag below (corner
          posts stop it short of crushing a thin bag). Rubber bands looped over the cleats at each end
          pull the stack together so the bags freeze flat under pressure, and the
          bands sitting in grooves on the cleat heads keep the trays lined up.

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
FOOT_H = 5.0           # stacking foot under the floor; nests inside the rim of the tower below
FOOT_CLR = 0.6         # per side
SLOT_H = 20.0          # front pull slot: passes one 16 mm bag, the wall above holds the next
                       # (slot spans the full 106 mm inside width; the side walls are the corners)
BACK_WIN_W = 60.0      # push window low in the back end wall
BACK_WIN_H = 18.0
WIN_W = 16.0           # wall windows (vertical, pointed ends: no bridging)
WIN_RIB = 8.0
BAND_Z = (70.0, 150.0)  # solid horizontal bands across the window field
BAND_H = 8.0
RIM_H = 12.0
BASE_H = 10.0          # solid band above the slot / floor
FUNNEL = 1.6           # lead-in chamfer on the top inner edge (leaves a 0.8 mm rim)
FINGER_W = 44.0        # finger notches in the front of the floor
FINGER_D = 32.0
SILL_D = 6.0           # solid floor strip behind the front wall, under the pull slot
# base grid (v1.5): through-holes, no bridges
B_RIB = 2.0            # 5 lines at 0.4 mm
B_FRAME = 4.0          # solid frame round the grid (front frame = SILL_D)
B_PITCH_X = 28.0       # holes run long in the pull direction
B_PITCH_Y = 16.0
B_FOOT_FLARE = 0.6     # rib feet widen per side for the first layers
B_FOOT_Z = 0.8
B_TOP_CHAMFER = 0.8    # hole top edges, so bags slide over

IN_X = BAG_L + 2 * SIDE_CLR            # 226
IN_Y = BAG_W + 2 * SIDE_CLR            # 106
H = FLOOR + N_BAGS * BAG_T + HEADROOM  # 255
XO = IN_X / 2 + WALL
YO = IN_Y / 2 + WALL

# front-end label card (3 x 2 in index card) and finger ledges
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
T_RIB = 2.0                # 5 lines at 0.4 mm
T_FRAME = 3.0              # outer frame under the deck
T_CELL_PITCH = 16.0        # dense underside grid: ~14 mm pockets
T_CELL_CHAMFER = 4.0       # 45 deg taper at the top of each pocket: deck bridges only ~6 mm
T_FOOT_FLARE = 0.6         # ribs widen by this much per side for the first layers (bed contact)
T_FOOT_Z = 0.8             # height of the flared first layers
T_POST = 10.0
T_STOP = 10.0              # trays bottom out here if a bag is thinner than this
# (v1.6) no alignment pins: they snapped along layer lines. The bands align the stack.
# rubber-band cleat (anchor shape) on each end
CL_NECK_W = 9.0
CL_NECK_L = 7.0
CL_HEAD_W = 24.0
CL_HEAD_L = 5.0
CL_T = 5.0
CL_GROOVE_W = 6.0          # band groove in the head's outer face (flat bottom width)
CL_GROOVE_D = 2.0          # depth; 45 deg flanks guide the band in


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
def _feeder_base():
    """Base from the bed (z = -FOOT_H) up to the floor top (z = FLOOR).

    A dense grid of ribs with through-holes, so nothing in the base bridges: every
    rib and the frame stand on the bed. The outer band flares out at 45 deg over
    the top 1.6 mm (matching the funnel of the tower below, so towers still stack)
    and leaves only a ~1.4 mm overhang under the walls. Rib feet flare for the
    first layers to add bed contact. Holes run long in X, the pull direction, and
    their top edges are chamfered so a frozen bag slides over without catching.
    """
    fx, fy = IN_X / 2 - FOOT_CLR, IN_Y / 2 - FOOT_CLR          # foot size at the bed
    flare = FUNNEL                                             # 45 deg, matches the funnel
    zf = -min(flare, FOOT_H - 1)
    base = box(-fx, fx, -fy, fy, -FOOT_H, zf + 0.01)
    base = base.union(cq.Workplane("XY").workplane(offset=zf).rect(2 * fx, 2 * fy)
                      .workplane(offset=-zf).rect(2 * (fx - zf), 2 * (fy - zf)).loft())
    base = base.union(box(-XO, XO, -YO, YO, 0, FLOOR))
    base = base.edges("<Z").chamfer(0.6)                        # elephant-foot relief

    # through-hole grid inside a solid frame; the front frame is the slot sill
    x0, x1 = -IN_X / 2 + SILL_D, IN_X / 2 - B_FRAME
    y0, y1 = -fy + B_FRAME, fy - B_FRAME
    nx = max(1, round((x1 - x0 + B_RIB) / B_PITCH_X))
    ny = max(1, round((y1 - y0 + B_RIB) / B_PITCH_Y))
    hw = (x1 - x0 - (nx - 1) * B_RIB) / nx
    hh = (y1 - y0 - (ny - 1) * B_RIB) / ny
    f, c = B_FOOT_FLARE, B_TOP_CHAMFER
    foot = box(-hw / 2 + f, hw / 2 - f, -hh / 2 + f, hh / 2 - f, -FOOT_H - 1, -FOOT_H + B_FOOT_Z)
    mid = box(-hw / 2, hw / 2, -hh / 2, hh / 2, -FOOT_H + B_FOOT_Z - 0.01, FLOOR - c + 0.01)
    top = (cq.Workplane("XY").workplane(offset=FLOOR - c).rect(hw, hh)
           .workplane(offset=c + 1).rect(hw + 2 * (c + 1), hh + 2 * (c + 1)).loft())
    hole = foot.union(mid).union(top).val()
    holes = [hole.moved(cq.Location(cq.Vector(x0 + hw / 2 + i * (hw + B_RIB),
                                              y0 + hh / 2 + j * (hh + B_RIB), 0)))
             for i in range(nx) for j in range(ny)]
    base = base.cut(cq.Workplane("XY").newObject([cq.Compound.makeCompound(holes)]))

    # finger pocket behind the sill (straight through, so no bridge)
    notch = (cq.Workplane("XY").workplane(offset=-FOOT_H - 1)
             .center(-IN_X / 2 + SILL_D + FINGER_D / 2, 0).rect(FINGER_D, FINGER_W)
             .extrude(FOOT_H + FLOOR + 2).edges("|Z").fillet(8))
    return base.cut(notch)


def feeder():
    """Front = the -X end (the 100 mm side of the bag); bags slide out lengthwise."""
    body = box(-XO, XO, -YO, YO, FLOOR - 0.01, H)
    body = body.cut(box(-IN_X / 2, IN_X / 2, -IN_Y / 2, IN_Y / 2, FLOOR - 1, H + 1))  # walls only

    # funnel lead-in at the top
    funnel = (cq.Workplane("XY").workplane(offset=H - FUNNEL)
              .rect(IN_X, IN_Y).workplane(offset=FUNNEL + 0.01)
              .rect(IN_X + 2 * FUNNEL, IN_Y + 2 * FUNNEL).loft())
    body = body.cut(funnel)

    body = body.union(_feeder_base())

    xf0, xf1 = -XO - 1, -IN_X / 2 + 1          # front end wall
    xb0, xb1 = IN_X / 2 - 1, XO + 1            # back end wall
    # front end: full-width pull slot along the bottom, windows below the label card
    body = body.cut(box(xf0, xf1, -IN_Y / 2, IN_Y / 2, FLOOR - 0.01, FLOOR + SLOT_H))
    wf = window_field("YZ", -IN_Y / 2 + 6, IN_Y / 2 - 6, FLOOR + SLOT_H + BASE_H, CARD_Z - 6,
                      xf0, xf1)
    if wf is not None:
        body = body.cut(wf)

    # back end: low push window + window field
    body = body.cut(box(xb0, xb1, -BACK_WIN_W / 2, BACK_WIN_W / 2,
                        FLOOR - 0.01, FLOOR + BACK_WIN_H))
    wf = window_field("YZ", -IN_Y / 2 + 6, IN_Y / 2 - 6, FLOOR + BACK_WIN_H + BASE_H,
                      H - RIM_H, xb0, xb1)
    if wf is not None:
        body = body.cut(wf)

    # long side walls: full window fields
    for y0, y1 in ((-YO - 1, -IN_Y / 2 + 1), (IN_Y / 2 - 1, YO + 1)):
        wf = window_field("XZ", -IN_X / 2 + 6, IN_X / 2 - 6, FLOOR + BASE_H, H - RIM_H, y0, y1)
        if wf is not None:
            body = body.cut(wf)

    # label card pocket (front end, above the slot) and finger ledges (both ends)
    cw = CARD_W / 2 + 3.0
    zt = CARD_Z + CARD_H + 4
    pocket = box(0, 3.0, -cw, cw, CARD_Z, zt)
    pocket = pocket.cut(box(0.8, 2.0, -CARD_W / 2, CARD_W / 2, CARD_Z + 2.5, zt + 1))
    pocket = pocket.cut(box(1.9, 3.1, -CARD_W / 2 + 4, CARD_W / 2 - 4, CARD_Z + 6, zt + 1))
    body = body.union(pocket.mirror("YZ").translate((-XO, 0, 0)))
    ledge = (cq.Workplane("XZ")
             .polyline([(-0.01, H - 6 - LEDGE_OUT - 4), (LEDGE_OUT, H - 10),
                        (LEDGE_OUT, H - 4), (-0.01, H - 4)]).close()
             .extrude(LEDGE_SPAN / 2, both=True))
    body = body.union(ledge.translate((XO, 0, 0)))
    body = body.union(ledge.mirror("YZ").translate((-XO, 0, 0)))
    return body


# ---------------------------------------------------------------------- tray
T_XE = T_IN_X / 2 + T_LIP                    # end of the deck
T_OX = T_XE + T_POST                         # outer X (excl. cleats)
T_OY = T_IN_Y / 2 + T_LIP
T_DECK = T_RIB_H + T_SKIN                    # deck top
T_TOP = T_DECK + T_STOP                      # post top (minimum pitch)


def _tray_pockets():
    """Dense grid of underside pockets. Each pocket has a narrow foot (wider ribs on
    the bed), straight walls, and a 45 deg taper up to a small flat ceiling."""
    x0, x1 = -T_XE + T_FRAME, T_XE - T_FRAME
    y0, y1 = -T_OY + T_FRAME, T_OY - T_FRAME
    nx = max(1, round((x1 - x0 + T_RIB) / T_CELL_PITCH))
    ny = max(1, round((y1 - y0 + T_RIB) / T_CELL_PITCH))
    cw = (x1 - x0 - (nx - 1) * T_RIB) / nx
    ch = (y1 - y0 - (ny - 1) * T_RIB) / ny
    c = min(T_CELL_CHAMFER, cw / 2 - 1.5, ch / 2 - 1.5)
    z_taper = T_RIB_H - c
    f = T_FOOT_FLARE
    foot = box(-cw / 2 + f, cw / 2 - f, -ch / 2 + f, ch / 2 - f, -1, T_FOOT_Z + 0.01)
    mid = box(-cw / 2, cw / 2, -ch / 2, ch / 2, T_FOOT_Z, z_taper + 0.01)
    top = (cq.Workplane("XY").workplane(offset=z_taper).rect(cw, ch)
           .workplane(offset=c).rect(cw - 2 * c, ch - 2 * c).loft())
    cell = foot.union(mid).union(top).val()
    solids = []
    for i in range(nx):
        for j in range(ny):
            cx = x0 + cw / 2 + i * (cw + T_RIB)
            cy = y0 + ch / 2 + j * (ch + T_RIB)
            solids.append(cell.moved(cq.Location(cq.Vector(cx, cy, 0))))
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(solids)])


def tray():
    t = box(-T_OX, T_OX, -T_OY, T_OY, 0, T_RIB_H)
    t = t.cut(_tray_pockets())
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
        # corner stop posts: the tray above rests on them when a bag is thinner than
        # T_STOP (v1.6: no pins; the bands in the cleat grooves keep the stack aligned)
        for sy in (-1, 1):
            ya, yb = sorted((sy * (T_OY - T_POST), sy * T_OY))
            cx, cy = (xa + xb) / 2, (ya + yb) / 2
            post = box(xa, xb, ya, yb, 0, T_TOP).faces(">Z").edges().chamfer(0.8)
            t = t.union(post)
        # rubber-band cleat (anchor): neck + head, band loops round the neck
        cl = (cq.Workplane("XY")
              .polyline([(0, -CL_NECK_W / 2), (CL_NECK_L, -CL_NECK_W / 2),
                         (CL_NECK_L, -CL_HEAD_W / 2), (CL_NECK_L + CL_HEAD_L, -CL_HEAD_W / 2 + 2),
                         (CL_NECK_L + CL_HEAD_L, CL_HEAD_W / 2 - 2), (CL_NECK_L, CL_HEAD_W / 2),
                         (CL_NECK_L, CL_NECK_W / 2), (0, CL_NECK_W / 2)]).close()
              .extrude(CL_T)
              .edges("|Z").fillet(1.0)
              .translate((-0.01, 0, 0)))
        # band groove across the outer face of the head: on the middle trays the band
        # runs past the heads and sits in this groove, which lines the trays up
        xh = CL_NECK_L + CL_HEAD_L
        groove = (cq.Workplane("XY").workplane(offset=-1)
                  .polyline([(xh + 0.01, -CL_GROOVE_W / 2 - CL_GROOVE_D),
                             (xh - CL_GROOVE_D, -CL_GROOVE_W / 2),
                             (xh - CL_GROOVE_D, CL_GROOVE_W / 2),
                             (xh + 0.01, CL_GROOVE_W / 2 + CL_GROOVE_D)]).close()
                  .extrude(CL_T + 2))
        cl = cl.cut(groove)
        if sx < 0:
            cl = cl.mirror("YZ")
        t = t.union(cl.translate((sx * T_OX, 0, 0)))
    return t


# --------------------------------------------------------------------- stand
# Bag stand: the bag drops in, its top is cuffed (folded down) over the rim, and
# the rim holds the mouth open for pouring or pumping into. The bag hangs in a
# wider, windowed body so the filled bag can bulge and the printed graduations
# on the bag stay readable. Only the outside of the sealed bag touches the part.
S_BAG_PERIM = 190.0        # open-mouth perimeter of the bag (100 mm flat width, less seams)
S_RIM_D = 40.0             # rim stadium depth (front to back)
S_BEAD = 1.2               # outward bead at the top of the rim that the cuff hooks under
S_RIM_W = (S_BAG_PERIM - 8 - 3.14159 * S_RIM_D - 2 * 3.14159 * S_BEAD) / 2 + S_RIM_D
S_RIM_H = 12.0             # straight rim band
S_NECK_H = 30.0            # taper from the body up to the rim
S_BODY_W = 104.0           # body stadium, outer
S_BODY_D = 64.0
S_TOP = 165.0              # top of the rim above the bottom of the base (bag 220 long, ~45 mm cuff)
S_WALL = 2.4
S_BASE_W = 150.0
S_BASE_D = 100.0
S_BASE_T = 3.0
S_WIN_W = 44.0             # front/back windows in the body (pointed ends)
S_SIDE_WIN_W = 14.0        # narrow windows on the curved ends


def stadium(w, d, h, z=0.0):
    return (cq.Workplane("XY").workplane(offset=z).slot2D(w, d).extrude(h))


def stand():
    z_body1 = S_TOP - S_RIM_H - S_NECK_H
    z_neck1 = S_TOP - S_RIM_H

    def shell(off):
        """Outer (off=0) or inner (off=S_WALL) solid of base-body-neck-rim."""
        bw, bd = S_BODY_W - 2 * off, S_BODY_D - 2 * off
        rw, rd = S_RIM_W - 2 * off, S_RIM_D - 2 * off
        z0 = S_BASE_T if off else 0.0
        body = stadium(bw, bd, z_body1 - z0, z0)
        neck = (cq.Workplane("XY").workplane(offset=z_body1 - 0.01).slot2D(bw, bd)
                .workplane(offset=S_NECK_H + 0.02).slot2D(rw, rd).loft())
        rim = stadium(rw, rd, S_RIM_H + (1 if off else 0), z_neck1)
        return body.union(neck).union(rim)

    s = shell(0).cut(shell(S_WALL))
    # base plate
    base = (cq.Workplane("XY").slot2D(S_BASE_W, S_BASE_D).extrude(S_BASE_T)
            .faces(">Z").edges().chamfer(1.0))
    s = s.union(base)
    # bead round the top of the rim (45 deg underside: no support)
    bead = (cq.Workplane("XY").workplane(offset=S_TOP - 2 - S_BEAD)
            .slot2D(S_RIM_W, S_RIM_D)
            .workplane(offset=S_BEAD).slot2D(S_RIM_W + 2 * S_BEAD, S_RIM_D + 2 * S_BEAD).loft()
            .union(stadium(S_RIM_W + 2 * S_BEAD, S_RIM_D + 2 * S_BEAD, 2, S_TOP - 2)))
    bead = bead.cut(stadium(S_RIM_W - 2 * S_WALL, S_RIM_D - 2 * S_WALL, 20, S_TOP - 10))
    s = s.union(bead)
    # windows: big ones front and back, narrow ones on the curved ends
    z0, z1 = S_BASE_T + 12, z_body1 - 6
    s = s.cut(slot_window("XZ", 0, z0, z1, S_WIN_W, -S_BODY_D / 2 - 1, S_BODY_D / 2 + 1))
    s = s.cut(slot_window("YZ", 0, z0 + 10, z1 - 10, S_SIDE_WIN_W, -S_BODY_W / 2 - 1, S_BODY_W / 2 + 1))
    return s


PARTS = {
    "feeder": feeder,
    "tray": tray,
    "stand": stand,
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
    print(f"feeder: inner {IN_X:.0f} x {IN_Y:.0f}, height {H:.0f} + {FOOT_H:.0f} foot, {N_BAGS} bags, "
          f"slot {IN_Y:.0f} x {SLOT_H:.0f} mm, stack pitch {H:.0f}, "
          f"clearance stack-top to foot above {H - FOOT_H - (FLOOR + N_BAGS * BAG_T):.0f} mm")
    print(f"tray: outer {2 * (T_OX + CL_NECK_L + CL_HEAD_L):.0f} x {2 * T_OY:.0f}, "
          f"min pitch {T_TOP:.1f}, full-bag pitch {T_DECK + BAG_T:.1f}")
    perim = 2 * (S_RIM_W - S_RIM_D) + 3.14159 * (S_RIM_D + 2 * S_BEAD)
    print(f"stand: rim {S_RIM_W:.1f} x {S_RIM_D:.0f} (perimeter over bead {perim:.0f} mm "
          f"vs bag {S_BAG_PERIM:.0f}), height {S_TOP:.0f}")


if __name__ == "__main__":
    main()
