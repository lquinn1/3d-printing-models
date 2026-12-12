---
title: Milk Bag Freezer Feeder
category: Storage
status: Draft
material: ABS
printer: Voron 2.4 R2 350
tags: [freezer, chest-freezer, breast-milk, lansinoh, storage, fifo, gravity-feed, flat-freeze, parametric, cadquery]
thumbnail: images/preview.png
summary: Gravity-feed chest-freezer tower (15 bags, first in first out) and band-clamped flat-freeze trays for Lansinoh 6 oz milk storage bags.
---

# Milk Bag Freezer Feeder

![Feeder with the oldest bag being pulled from the bottom slot](images/preview.png)

A two-part system for storing **Lansinoh 6 oz breast milk storage bags** in a small chest freezer:

1. **Flat-freeze trays.** Lay a freshly filled bag flat on a tray and stack the next tray on top. Guide pins keep the stack aligned but let each tray float down onto the bag below. A rubber band at each end pulls the stack together, so the bags freeze flat and evenly under light pressure.
2. **Gravity-feed tower.** Drop frozen bags in flat at the top. Pull the **oldest bag out of the slot at the bottom** of the front wall. The stack drops down by one bag, so it is always first in, first out. The tower holds **15 bags**. A 3 × 2 in index card on each end can carry a label or date range.

**Status: v1 concept, not printed yet.** The geometry is parametric (`source/milk_crates.py`).

| Feeder, back (push window) | Tray stack with bands | Single tray |
|---|---|---|
| ![Back](images/feeder_back.png) | ![Tray stack](images/tray_stack.png) | ![Tray](images/tray.png) |

## Design Basis

| Item | Value |
|------|-------|
| Bag envelope (filled, frozen) | 220 L × 100 W × 16 T mm |
| Feeder capacity | 15 bags (`N_BAGS`), 240 mm of stack |
| Feeder inside | 226 × 106 mm, 3 mm clearance around the bag |
| Feeder outside | 255 × 111 × 255 mm (including the end handles) |
| Pull slot | 19 mm tall across the front, between 10 mm corner posts. It passes one 16 mm bag, and the wall above holds the next one back. |
| Floor | Front-to-back slats, so the bag slides out along them. Two finger notches at the front let you get your fingers under the bag. |
| Front window | 36 mm wide, from the slot to the rim. You can see how full the stack is and hold the next bag back while you pull. |
| Back window | 90 × 18 mm, low in the back wall, for pushing the bottom bag forward if the back is reachable |
| Tray outside | 272 × 108 mm (including cleats) |
| Tray pitch | 23.6 mm over a full bag. Trays bottom out at 17.6 mm (10 mm gap), so a half-full bag isn't crushed. The pins stay engaged 7 mm at full spacing. |

## Files

| File | Description |
|------|-------------|
| [`files/feeder.stl`](files/feeder.stl) / [`.step`](files/feeder.step) | Gravity-feed tower, holds 15 bags |
| [`files/tray.stl`](files/tray.stl) / [`.step`](files/tray.step) | Flat-freeze tray. Print one per bag you freeze at a time, **plus one** for the cap. |
| [`source/milk_crates.py`](source/milk_crates.py) | CadQuery script. Every dimension is a parameter at the top. |
| [`source/render.py`](source/render.py) | Preview renders |

## Print Settings

| Setting | Value |
|---------|-------|
| Material | **ABS** (an enclosed printer) |
| Layer height | 0.24–0.28 mm |
| Walls / perimeters | 6 at 0.4 mm (the 2.4 mm walls print as solid perimeters) |
| Infill | 15% |
| Supports | None. The windows have pointed ends and the handles have 45° undersides. **Two bridges:** the top of the pull slot (about 85 mm each side of the front window) and the top of the back push window (90 mm). Tune bridging, or paint supports on just those edges. A little sag is fine, because the slot has 3 mm of headroom. |
| Brim | Recommended on the feeder (a 255 mm tall ABS part) |
| Orientation | Feeder: upright, open top up. Tray: deck up, ribs on the bed. |
| Est. filament (solid volume, ABS) | Feeder ≈ 310 g. Tray ≈ 80 g. |

## Usage

1. **Freeze flat.** Lay a filled, sealed bag on a tray and set the next tray on the pins. Repeat, then put an empty tray on top as a cap. Hook a rubber band around the cleat neck on the bottom tray and the cleat neck on the top tray, at **both ends**. The band rides outside the cleat heads on the middle trays. Freeze until the bags are solid.
2. **Load.** Drop the frozen bags flat into the top of the feeder, with the newest on top.
3. **Use.** Slide the bottom bag out through the front slot, using the finger notches. If the next bag tries to follow, hold it back through the front window.

## Notes & Revision History

- The bags are sealed, so the plastic never touches the milk. Wash the parts before first use anyway.
- Partly filled bags are thinner. If two thin bags try to come out together, lower `SLOT_H`, or keep freezing every bag to the same fill.
- Rubber bands: use a size whose relaxed loop is a bit shorter than the stack height between the bottom and top cleats (about 24 mm per bag). One thick band per end is enough. If the bands go brittle in the cold, swap in silicone bands.
- **v1** (2026-12-11): Moved to a gravity-feed tower for a chest freezer, holding 15 bags with a bottom pull slot. The trays now have floating guide pins and rubber-band cleats. The material is now ABS.
- **v0** (2026-12-11): First concept: stackable crates with bags filed on edge, and fixed-gap trays.

## License

Repository default: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) for the model files and docs, MIT for code in `source/`.
