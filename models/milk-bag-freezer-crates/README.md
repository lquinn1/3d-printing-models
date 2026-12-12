---
title: Milk Bag Freezer Feeder
category: Storage
status: Draft
material: ABS
printer: Voron 2.4 R2 350
tags: [freezer, chest-freezer, breast-milk, lansinoh, storage, fifo, gravity-feed, flat-freeze, bag-holder, parametric, cadquery]
thumbnail: images/preview.png
summary: Gravity-feed chest-freezer tower (15 bags, first in first out), band-clamped flat-freeze trays and a fill stand for Lansinoh 6 oz milk storage bags.
---

# Milk Bag Freezer Feeder

![Feeder with the oldest bag being pulled from the bottom slot](images/preview.png)

A three-part system for filling, freezing and storing **Lansinoh 6 oz breast milk storage bags** in a small chest freezer:

1. **Flat-freeze trays.** Lay a freshly filled bag flat on a tray and stack the next tray on top. Guide pins keep the stack aligned but let each tray float down onto the bag below. A rubber band at each end pulls the stack together, so the bags freeze flat and evenly under light pressure.
2. **Gravity-feed tower.** Drop frozen bags in flat at the top. Pull the **oldest bag out lengthwise through the slot at the bottom of the front end** (the 100 mm side). The stack drops down by one bag, so it is always first in, first out. The tower holds **15 bags**. A 3 × 2 in index card on the back end can carry a label or date range.
3. **Bag stand.** Drop an empty bag in and fold its top down over the rim. The rim holds the mouth open, so you can pour from a bottle or pump straight into the bag with both hands free. Windows in the body let you read the bag's printed graduations.

**Status: v1.1 concept, not printed yet.** The geometry is parametric (`source/milk_crates.py`).

| Feeder, back end (card + push window) | Tray stack with bands | Bag stand (bag cuffed over the rim) |
|---|---|---|
| ![Back](images/feeder_back.png) | ![Tray stack](images/tray_stack.png) | ![Stand](images/stand.png) |

## Design Basis

| Item | Value |
|------|-------|
| Bag envelope (filled, frozen) | 220 L × 100 W × 16 T mm |
| Feeder capacity | 15 bags (`N_BAGS`), 240 mm of stack |
| Feeder inside | 226 × 106 mm, 3 mm clearance around the bag |
| Feeder outside | 255 × 111 × 255 mm (including the end handles) |
| Pull slot | In the **front end wall** (100 mm side): 19 mm tall × 86 mm wide, between 10 mm corner posts. The bag slides out lengthwise. The slot passes one 16 mm bag, and the wall above holds the next one back. |
| Floor | Slats run lengthwise, so the bag slides out along them. A finger notch at the front end lets you get your fingers under the bag. |
| Front window | 30 mm wide, from the slot to the rim, in the front end. You can see how full the stack is and hold the next bag back while you pull. It also splits the slot-top bridge into two short spans. |
| Back window | 60 × 18 mm, low in the back end, for pushing the bottom bag out from behind |
| Tray outside | 272 × 108 mm (including cleats) |
| Tray pitch | 23.6 mm over a full bag. Trays bottom out at 17.6 mm (10 mm gap), so a half-full bag isn't crushed. The pins stay engaged 7 mm at full spacing. |
| Stand rim | 64 × 40 mm rounded oval, 182 mm around the bead, against about 190 mm for the open bag mouth (`S_BAG_PERIM`). A 1.2 mm bead at the top holds the folded-down cuff. |
| Stand | 150 × 100 mm base, 165 mm tall. The body (104 × 64 mm) is wider than the rim, so the filling bag can bulge. Bag 220 mm long, about 45 mm cuffed over the rim. |

## Files

| File | Description |
|------|-------------|
| [`files/feeder.stl`](files/feeder.stl) / [`.step`](files/feeder.step) | Gravity-feed tower, holds 15 bags |
| [`files/tray.stl`](files/tray.stl) / [`.step`](files/tray.step) | Flat-freeze tray. Print one per bag you freeze at a time, **plus one** for the cap. |
| [`files/stand.stl`](files/stand.stl) / [`.step`](files/stand.step) | Bag stand for filling and transferring |
| [`source/milk_crates.py`](source/milk_crates.py) | CadQuery script. Every dimension is a parameter at the top. |
| [`source/render.py`](source/render.py) | Preview renders |

## Print Settings

| Setting | Value |
|---------|-------|
| Material | **ABS** (an enclosed printer) |
| Layer height | 0.24–0.28 mm |
| Walls / perimeters | 6 at 0.4 mm (the 2.4 mm walls print as solid perimeters) |
| Infill | 15% |
| Supports | None. The windows have pointed ends, the handles and the rim bead have 45° undersides, and the stand neck tapers at about 33°. The only bridges are the top of the pull slot (two spans of about 28 mm) and the back push window (60 mm). |
| Brim | Recommended on the feeder (a 255 mm tall ABS part) |
| Orientation | Feeder: upright, open top up. Tray: deck up, ribs on the bed. Stand: upright, base on the bed. |
| Est. filament (solid volume, ABS) | Feeder ≈ 285 g. Tray ≈ 80 g. Stand ≈ 120 g. |

## Usage

1. **Fill.** Drop an empty bag into the stand and fold the top down over the rim so it hooks under the bead. Pour or pump into it, then lift the bag out, squeeze out the air and seal it.
2. **Freeze flat.** Lay a filled, sealed bag on a tray and set the next tray on the pins. Repeat, then put an empty tray on top as a cap. Hook a rubber band around the cleat neck on the bottom tray and the cleat neck on the top tray, at **both ends**. The band rides outside the cleat heads on the middle trays. Freeze until the bags are solid.
3. **Load.** Drop the frozen bags flat into the top of the feeder, with the newest on top.
4. **Use.** Slide the bottom bag out lengthwise through the slot in the front end, using the finger notch. If the next bag tries to follow, hold it back through the front window.

## Notes & Revision History

- The bags are sealed, and the stand only touches the outside of the bag, so the plastic never touches the milk. ABS isn't food-safe, so keep it that way: no printed funnels. Wash the parts before first use anyway.
- Partly filled bags are thinner. If two thin bags try to come out together, lower `SLOT_H`, or keep freezing every bag to the same fill.
- Rubber bands: use a size whose relaxed loop is a bit shorter than the stack height between the bottom and top cleats (about 24 mm per bag). One thick band per end is enough. If the bands go brittle in the cold, swap in silicone bands.
- **v1.1** (2026-12-11): Moved the feeder's pull slot to the 100 mm end, so bags slide out lengthwise. Added the bag stand.
- **v1** (2026-12-11): Moved to a gravity-feed tower for a chest freezer, holding 15 bags with a bottom pull slot. The trays now have floating guide pins and rubber-band cleats. The material is now ABS.
- **v0** (2026-12-11): First concept: stackable crates with bags filed on edge, and fixed-gap trays.

## License

Repository default: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) for the model files and docs, MIT for code in `source/`.
