---
title: Milk Bag Freezer Feeder
category: Storage
status: Draft
material: ABS
printer: Voron 2.4 R2 350
tags: [freezer, chest-freezer, breast-milk, lansinoh, storage, fifo, gravity-feed, flat-freeze, bag-holder, parametric, cadquery]
thumbnail: images/hero_blender.jpg
summary: Gravity-feed chest-freezer tower (15 bags, first in first out), band-clamped flat-freeze trays and a fill stand for Lansinoh 6 oz milk storage bags.
---

# Milk Bag Freezer Feeder

![The whole system: stacked feeder towers, a tray stack banded for freezing, and the bag stand (Blender Cycles render)](images/hero_blender.jpg)

![Feeder with the oldest bag being pulled from the bottom slot](images/preview.png)

![Pull slot: solid sill wall to wall, finger pocket behind it](images/slot_sill.png)

![Tray underside: dense tapered pocket grid](images/tray_underside.png)

![Bands seated in the hook grooves keep the trays aligned (v1.6, no pins)](images/tray_band_groove.png)

![Feeder base: through-hole grid, no bridges](images/feeder_base.png)

A three-part system for filling, freezing and storing **Lansinoh 6 oz breast milk storage bags** in a small chest freezer:

1. **Flat-freeze trays.** Lay a freshly filled bag flat on a tray and stack the next tray on top. Each tray floats down onto the bag below. A rubber band at each end pulls the stack together, so the bags freeze flat and evenly under light pressure. The bands sit in grooves on the band hooks, which keeps the trays lined up. There are no pins to break.
2. **Gravity-feed tower.** Drop frozen bags in flat at the top. Pull the **oldest bag out lengthwise through the slot at the bottom of the front end** (the 100 mm side). The stack drops down by one bag, so it is always first in, first out. The tower holds **15 bags**. A 3 × 2 in index card on the front end, above the slot, can carry a label or date range. Towers **stack** (a foot under each one nests in the rim of the tower below) and **stand side by side** on a 111 mm pitch.
3. **Bag stand.** Drop an empty bag in and fold its top down over the rim. The rim holds the mouth open, so you can pour from a bottle or pump straight into the bag with both hands free. Windows in the body let you read the bag's printed graduations.

**Status: v1.6. Trays and feeder test-printed. Redesigned after testing: the tray underside (v1.4), the feeder base (v1.5) and the tray pins, now removed (v1.6). The stand is not printed yet.** The geometry is parametric (`source/milk_crates.py`).

| Towers stacked and side by side | Feeder, back end (push window) | Tray stack with bands | Bag stand (bag cuffed over the rim) |
|---|---|---|---|
| ![Stack](images/feeder_stack.png) | ![Back](images/feeder_back.png) | ![Tray stack](images/tray_stack.png) | ![Stand](images/stand.png) |

## Design Basis

| Item | Value |
|------|-------|
| Bag envelope (filled, frozen) | 220 L × 100 W × 16 T mm |
| Feeder capacity | 15 bags (`N_BAGS`), 240 mm of stack |
| Feeder inside | 226 × 106 mm, 3 mm clearance around the bag |
| Feeder outside | 255 × 111 × 260 mm (including the end handles and the 5 mm stacking foot) |
| Pull slot | In the **front end wall** (100 mm side): **20 mm tall × the full 106 mm inside width**. The side walls form the corners. The 100 mm bag slides out lengthwise. The wall above the slot holds the next bag back by 12 mm. |
| Floor | Slats run lengthwise, so the bag slides out along them. A **solid 6 mm sill** runs wall to wall under the pull slot and ties the floor, the side walls and the stacking foot together across the front. A finger pocket just behind the sill lets you reach over it and under the front edge of the bag. |
| Feeder base | An 8 × 6 grid of 25 × 14.5 mm through-holes in 2 mm ribs inside a 4 mm frame (6 mm sill at the front), solid from the bed to the floor top. Nothing in the base bridges. The rib feet flare for the first 0.8 mm, and the hole top edges are chamfered so bags slide over. **Bed contact is 7490 mm², up from 1306 mm² in v1.4.** The outer band flares out at 45° over its top 1.6 mm to match the funnel of the tower below, leaving only a ~1.4 mm overhang under the walls. |
| Stacking | A 5 mm foot ring under the floor nests inside the top rim of the tower below, with 0.6 mm clearance per side. The upper tower rests on the lower tower's rim. A full 15-bag stack in the lower tower clears the foot above by 7 mm. Two stacked towers are 515 mm tall. |
| Side by side | Nothing sticks out of the long sides, so towers sit side by side on a 111 mm pitch. The handles stick out 12 mm at each end. |
| Checked in CAD | A 100 × 16 mm bag slides out through the slot with zero overlap. The next bag up is blocked by the front wall. Stacked towers don't overlap, but they lock against 1 mm of sideways shift. |
| Back window | 60 × 18 mm, low in the back end, for pushing the bottom bag out from behind |
| Tray outside | 272 × 108 mm (including cleats) |
| Tray underside | 14 × 6 grid of 14 × 15 mm pockets under a 2 mm rib grid with a 3 mm frame. Each pocket tapers in at 45° at the top, so the deck only bridges about 6 × 7 mm, down from ~42 × 48 mm in v1.3. The ribs flare to 3.2 mm wide for the first 0.8 mm, which puts **44% of the footprint on the bed** (v1.3: 17%). |
| Tray pitch | 23.6 mm over a full bag. Trays bottom out on the corner posts at 17.6 mm (10 mm gap), so a half-full bag isn't crushed. |
| Tray alignment | No pins (removed in v1.6 after they snapped at the layer lines). The band passes the middle trays' hooks and sits in a 6 mm groove with 45° sides on each hook head, which lines up every tray side to side and end to end. |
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
| [`source/blender/`](source/blender/) | Blender render kit. `export_scene.py` writes the meshes and `scene.json`; `run_render.bat` runs `render_blender.py` (Cycles, GPU) to make `images/hero_blender.jpg`. |
| [`source/render_hd.py`](source/render_hd.py) + [`raster.c`](source/raster.c) | High-resolution scene render (`images/hero.png`, 3200 × 1984). It uses a small CPU rasterizer with shadows, ambient occlusion and outlines, and needs gcc and OpenCV. |

## Print Settings

| Setting | Value |
|---------|-------|
| Material | **ABS** (an enclosed printer) |
| Layer height | 0.24–0.28 mm |
| Walls / perimeters | 6 at 0.4 mm (the 2.4 mm walls print as solid perimeters) |
| Infill | 15–20% **gyroid** (it warps less than grid in ABS). Most of each part prints as solid perimeters and top/bottom layers anyway: feeder and stand walls are 2.4 mm (6 × 0.4 mm), tray ribs 2.0 mm (5 × 0.4 mm), tray deck 1.6 mm and stand base 3 mm. Only the tray corner posts, band hooks, slot band, ledges and label pocket get infill. |
| Top / bottom shells | ≥ 1.2 mm, so the tray deck and stand base print solid |
| Supports | None, except at the slot. The windows have pointed ends, the handles and the rim bead have 45° undersides, and the stand neck tapers at about 33°. **The top of the pull slot is a 106 mm bridge.** Either paint a support block under just that edge (it stands on the floor and snaps out) or tune your bridging. The slot has 4 mm of headroom over a 16 mm bag. The back push window is a 60 mm bridge. |
| Brim | Recommended on the feeder (a 255 mm tall ABS part) and the trays (long and flat). Let the chamber heat-soak to 50 °C or more before printing ABS trays. |
| Orientation | Feeder: upright on its foot, open top up. Tray: deck up, ribs on the bed. Stand: upright, base on the bed. |
| Est. filament (solid volume, ABS) | Feeder ≈ 325 g. Tray ≈ 140 g. Stand ≈ 120 g. These assume solid plastic; expect a few percent less, and about 5–10% less on trays, where only the posts get infill. |

## Usage

1. **Fill.** Drop an empty bag into the stand and fold the top down over the rim so it hooks under the bead. Pour or pump into it, then lift the bag out, squeeze out the air and seal it.
2. **Freeze flat.** Lay a filled, sealed bag on a tray and set the next tray on top. Repeat, then put an empty tray on top as a cap. Hook a rubber band around the cleat neck on the bottom tray and the cleat neck on the top tray, at **both ends**. On the middle trays, press the band into the groove on each hook head; that keeps the stack lined up. Freeze until the bags are solid.
3. **Load.** Drop the frozen bags flat into the top of the feeder, with the newest on top.
4. **Use.** Slide the bottom bag out lengthwise through the slot in the front end, using the finger notch. If the next bag tries to follow, press it back through the side windows.
5. **Stack (optional).** Set a full tower on top of another. Both still dispense from their bottom slots, but you have to lift the top tower off to refill the one underneath, so stack towers that are already full.

## Notes & Revision History

- The bags are sealed, and the stand only touches the outside of the bag, so the plastic never touches the milk. ABS isn't food-safe, so keep it that way: no printed funnels. Wash the parts before first use anyway.
- Partly filled bags are thinner. If two thin bags try to come out together, lower `SLOT_H`, or keep freezing every bag to the same fill.
- Rubber bands: use a size whose relaxed loop is a bit shorter than the stack height between the bottom and top cleats (about 24 mm per bag). One thick band per end is enough. If the bands go brittle in the cold, swap in silicone bands.
- **v1.6** (2026-12-15): Removed the tray alignment pins, which kept snapping at the layer lines because they printed standing up. The bands now do the aligning: each band hook head has a groove the band sits in. The corner posts stay as stops.
- **v1.5** (2026-12-13): Rebuilt the feeder base after the test print lifted and its floor bridged 50+ mm between the foot ring and three cross ribs. It is now a dense grid of through-holes, solid from the bed up, with no bridges, flared rib feet and a 45° outer flare. Bed contact went from 1306 to 7490 mm². The feeder is about 325 g, up from 301 g. Re-checked: the bag slides out, the next bag is held back, and stacked towers nest and lock.
- **v1.4** (2026-12-12): Redesigned the tray underside after a test print warped and bridged badly. It now has a dense grid of small pockets that taper at the top, about 6 mm bridges instead of about 42 mm, and flared rib feet, taking bed contact from 17% to 44%. The tray is heavier (about 140 g instead of 78 g) but much stiffer.
- **v1.3** (2026-12-12): The finger notch no longer cuts through the front of the floor and foot. The floor now runs continuously across the bottom of the slot as a solid sill joined to both side walls, which makes the front corners much stronger. The finger pocket sits behind the sill instead. Re-checked: the bag still slides out, the next bag is still held back, and stacking still fits.
- **v1.2** (2026-12-11): Fixed the pull slot to the full 106 mm inside width (v1.1's 86 mm slot couldn't pass a 100 mm bag). Moved the label card to the front end and dropped the front view window. Added a nesting stacking foot. Stacking, side-by-side fit and bag clearance are now checked in CAD.
- **v1.1** (2026-12-11): Moved the feeder's pull slot to the 100 mm end, so bags slide out lengthwise. Added the bag stand.
- **v1** (2026-12-11): Moved to a gravity-feed tower for a chest freezer, holding 15 bags with a bottom pull slot. The trays now have floating guide pins and rubber-band cleats. The material is now ABS.
- **v0** (2026-12-11): First concept: stackable crates with bags filed on edge, and fixed-gap trays.

## License

Repository default: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) for the model files and docs, MIT for code in `source/`.
