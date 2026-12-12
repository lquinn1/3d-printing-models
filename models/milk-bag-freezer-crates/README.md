---
title: Milk Bag Freezer Crates
category: Storage
status: Draft
material: PETG
printer: Voron 2.4 R2 350
tags: [freezer, breast-milk, lansinoh, storage, stackable, fifo, flat-freeze, parametric, cadquery]
thumbnail: images/preview.png
summary: Stackable freezer crates and flat-freeze trays for Lansinoh 6 oz milk storage bags. Bags freeze flat at 16 mm, then get filed on edge so the oldest comes out first.
---

# Milk Bag Freezer Crates

![One crate with 7 bags filed on edge](images/preview.png)

A two-part system for storing **Lansinoh 6 oz breast milk storage bags** in a freezer:

1. **Flat-freeze trays.** Lay a freshly filled bag flat on a tray, then stack the next tray on the corner posts. The trays cap each bag at **16 mm**, so every bag freezes flat and the same thickness.
2. **Stackable crates.** Frozen bags stand on their long edge and get **filed front to back**: newest goes in at the back, the oldest comes out of the front (FIFO). A 3 × 2 in index card on each end shows the crate's date range. Crates stack with a nesting foot.

**Status: v0 concept, not printed yet.** The geometry is parametric (`source/milk_crates.py`) and open to change.

| Two crates stacked | Crate as printed | Flat-freeze trays |
|---|---|---|
| ![Stack](images/stack.png) | ![Crate](images/crate.png) | ![Tray stack](images/tray_stack.png) |

## Design Basis

| Item | Value |
|------|-------|
| Bag envelope (filled, frozen) | 220 L × 100 W × 16 T mm |
| Crate capacity | 10 bags (`N_BAGS`) |
| Crate inside | 226 × 166 mm, bags stand 100 mm tall |
| Crate outside | about 255 × 171 × 114 mm (including the end handles and the stacking foot) |
| Stacking pitch | 108.9 mm per crate |
| Tray outside | 248 × 108 mm. Stacking pitch is 24.6 mm, so 16 mm of bag plus a 1 mm air gap. |
| Printing | Each crate and each tray prints **in one piece** on a 350 mm bed. |

## Files

| File | Description |
|------|-------------|
| [`files/crate.stl`](files/crate.stl) / [`.step`](files/crate.step) | Stackable crate, holds 10 bags |
| [`files/tray.stl`](files/tray.stl) / [`.step`](files/tray.step) | Flat-freeze tray, holds 1 bag |
| [`source/milk_crates.py`](source/milk_crates.py) | CadQuery script. Every dimension is a parameter at the top. |
| [`source/render.py`](source/render.py) | Preview renders |

## Print Settings

| Setting | Value |
|---------|-------|
| Material | **PETG.** It stays tough at −18 °C, while PLA turns brittle in the cold. |
| Layer height | 0.24–0.28 mm |
| Walls / perimeters | 6 at 0.4 mm (walls are 2.4 mm, so they print as solid perimeters) |
| Infill | 15% (only the seam posts and ledges have any) |
| Supports | None |
| Orientation | Crate: upright, open top up. Tray: deck up, ribs on the bed. |
| Est. filament (solid volume, PETG) | Crate ≈ 230 g. Tray ≈ 100 g. |

## Usage

1. **Fill and freeze flat.** Squeeze out the air, seal the bag and lay it on a tray. Stack the next tray on the posts and repeat. Then put the whole stack in the freezer until the bags are solid.
2. **File.** Stand each frozen bag on its long edge at the **back** of the current crate, with the date written on the top edge where you can see it.
3. **Use.** Always take the bag at the **front**. When a crate is full, write its date range on the end card and start the next crate.

## Notes & Revision History

- Bags are sealed, so the plastic never touches milk. Even so, wipe the parts down, and PETG is the safer choice anyway.
- To change the bag size or capacity, edit `BAG_*` / `N_BAGS` and rerun `python3 source/milk_crates.py files`.
- **v0** (2026-12-11): first concept for a 220 mm bag. One-piece crate with a nesting stacking foot, window walls, a floor of slats, an end-card pocket and finger ledges. One-piece flat-freeze tray with corner posts and locating pins.

## License

Repository default: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) for the model files and docs, MIT for code in `source/`.
