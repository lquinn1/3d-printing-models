---
title: Filament Dry Cabinet
category: Storage
status: Design
material: ABS / ASA
printer: Voron 2.4 R2 350
tags: [filament, dry-box, dehumidifier, esphome, esp32, sk6812, spoolman, openprinttag, nfc, dowel, modular, stackable, ptfe]
thumbnail: images/thumbnail.jpg
summary: Modular, stackable, heated and desiccant-dried 12-spool cabinet (one per material). ESPHome control, SK6812 lighting, closable PTFE ports and Spoolman slot IDs. Under 20 in deep and tall.
---

# Filament Dry Cabinet

![Two cabinets (PLA and PETG) on a wire shelf next to a Voron 2.4](images/render_photo_shelf.jpg)

![Front (CAD render)](images/render_front.jpg)

A modular cabinet that stores **12 × 1 kg spools** and keeps them dry. A low-voltage **PTC heater** circulates warm air through **pull-out silica gel cartridges**. An **ESP32 running ESPHome** controls it, with a local display and knob for setpoints, and integrates with Home Assistant. **SK6812** lighting can highlight individual slots. Each spool position has an ID (`PETG-F3`, for example) for Spoolman's Location field. You'll build **one cabinet per material**. It plugs in through an **IEC C14 fused inlet** (120 V). At **19.4 in deep and 19.4 in tall**, it fits standard 20 in shelves. Cabinets **stack**, and **closable PTFE ports** on the top and back can feed a printer straight from any slot.

**Status: CAD, PCBs and firmware done; ready for the test build.** The shell (§13), front frame and header (§14), door (§15), rear pod (§16), interior drying unit (§17) and fit-test coupons (§12); two custom PCBs (§18), wiring (§19) and the ESPHome firmware (`firmware/`). The as-built parts list is in **[BOM.md](BOM.md)** (about $1,018 for one cabinet). The PN5180 NFC component is next. See **[DESIGN.md](DESIGN.md)** for the full spec.

![Two cabinets stacked (PLA under PETG)](images/render_stack.jpg)

![Rear: control pod, IEC inlet, back PTFE ports](images/render_rear.jpg)

*The top picture is a Blender/Cycles render of the CAD (`source/render/photo/`); the printer in it is a simplified stand-in. The others are rendered straight from the CAD (`cad/render_hero.py`).*

![Side section](images/layout_side.png)

![Front view](images/layout_front.png)

## At a Glance

| | |
|---|---|
| Capacity | 12 spools: two rows of 6, with the back row raised 120 mm |
| Size | 531 W × 442 D (492 with rear control pod) × 494 H mm (20.9 × 17.4 / 19.4 × 19.4 in) |
| Shelves | 1 in poplar dowel rods (same in every cabinet) in printed cradles, with printed index collars every 80 mm |
| Shell | Printed ABS/ASA tile panels (≤ 330 mm) with 1/2 in XPS foam, and a twin-pane polycarbonate door |
| PTFE ports | 12 on top (one per slot) + 12 on the back. Each one takes a PTFE pass-through module (PC4-M10) or a sealed blank plug. |
| Stacking | Feet nest into pockets in the cabinet below, with optional side links. Stacks of 2–3. |
| Drying | 24 V PTC heater, 150 W in every cabinet with PID (autotune), + PWM fan + about 700 g of silica gel |
| Control | ESP32-S3, SHT45/SHT40, 3.5 in IPS capacitive touchscreen TFT, 480 × 320 (shows the label; touch firmware later) + encoder, ESPHome |
| NFC | **PN5180 tap pad** in the header for **OpenPrintTag** (ISO 15693) and NTAG tags. Tap a spool and pick a slot, and Spoolman's Location updates. |
| Power | 120 V IEC C14 fused and switched inlet → Mean Well 24 V PSU in a rear pod outside the chamber |
| Door | Twin-pane polycarbonate, soft neoprene seal, flush lift-bar handle that is also a draw-in latch |
| Safety | Hardware thermal cutouts (85 °C auto-reset on a heater relay + 102 °C fuse) and firmware interlocks |

## Files

| File | Description |
|------|-------------|
| [`firmware/`](firmware/README.md) | ESPHome firmware for one cabinet (`dry-cabinet.yaml`), with flashing steps, first power-up checks and how the control works |
| [`pcb/`](pcb/README.md) | Electronics: two KiCad PCBs (controller + front breakout) built from `circuit.py`, with Gerbers, schematic and per-board BOMs |
| [`cad/`](cad/) | Parametric CAD: `params.py` (all dimensions), `coupons.py` (fit-test parts), `tiles.py` (20 shell tiles, feet, cradles), `front.py` (frame, header, LED rails), `door.py` (door, hinges, lift-bar latch, tag), `render_latch.py` (latch renders and animation), `latch_coupon.py` (latch fit-test coupon), `pod.py` (rear pod), `interior.py` (desiccant, plenum, heater and floor ducts, sensor housings), `verify*.py` (assembly and swing checks), `preview.py` / `render_tiles.py` (images); STLs in `cad/stl/` |
| [`DESIGN.md`](DESIGN.md) | Full design spec: requirements, layout options, construction, drying, electronics, ESPHome entities, Spoolman scheme, parts list, open questions |
| [`BOM.md`](BOM.md), [`BOM.csv`](BOM.csv) | As-built bill of materials: links, prices, quantities, where each part is used, status and test results. Generated from `bom/bom_source.csv` by `bom/build_bom.py` |
| [`QA_REVIEW.md`](QA_REVIEW.md) | Design and CAD QA review: what was fixed, and prioritised recommendations |
| [`images/render_front.jpg`](images/render_front.jpg), [`render_stack.jpg`](images/render_stack.jpg), [`render_rear.jpg`](images/render_rear.jpg) | Concept renders (front, stacked pair, rear) |
| [`images/wiring.png`](images/wiring.png) | Electrical block diagram |
| [`source/layout.py`](source/layout.py) | Layout calculator. Change the spool and rod sizes or the offset and rerun it. |
| [`source/draw.py`](source/draw.py), [`source/wiring.py`](source/wiring.py) | Scripts that draw the layout and wiring figures |
| [`source/render/`](source/render/) | The software renderer (`scene.py`) used by every `cad/render_*.py`. The three presentation views (front, rear, stack) come from `cad/render_hero.py`, built from the real CAD parts |

## License

- **Design files and docs** (STL/STEP, DESIGN.md, drawings, renders): [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Free to build, modify and share with credit, but **no commercial use**, and remixes keep the same license.
- **Code** (Python in `cad/`, `source/` and `bom/`, and the ESPHome YAML and components when they're added): **MIT**.
- The display vendor's drawing and pinout in `docs/`, and `images/concept.jpg`, aren't covered.

See [`LICENSE.md`](LICENSE.md).

## Revision History

- **v0.26** (2026-12-02): **PC4-M10 coupler hole fixed**: it was hard to start and went in crooked. The PTFE module's hole now has a 10.3 mm guide counterbore and a chamfer so the coupler starts square, and the thread hole is 9.2 mm (was 9.0). New `pc4_coupon` (9.0 / 9.2 / 9.4) to confirm the size.
- **v0.25** (2026-11-25): **fit-test round 2.** `tile_joint_b` confirmed (0.05 mm flank gap). Port thread clearance **0.35 mm** (was 0.25), tested with **wall order inner/outer** (now in the print settings): the seven socket tiles, plug, PTFE module and gland regenerated. O-ring groove ID **23.0** (was 22.6) so the ring holds on better, plus a new `oring_groove_coupon` (22.6 / 23.0 / 23.4) to confirm it.
- **v0.24** (2026-11-25): **bottom LED strip.** Two new printed rails (`led_rail_bottom_left/right`) on the floor behind the door sill, flush with it, carry 23 more SK6812 LEDs aimed up and back at the spools, with a gap at slot 3 for the floor duct. One data chain of 51 LEDs: the top strip (data in at the right) feeds the bottom one through a wire down the front-left corner (W26, W27). Firmware: per-slot lights cover both strips, plus a **2.0 A LED current cap** so the 3 A 5 V supply is never overloaded. Inserts in the bottom rail; wiring, BOM quantities and renders updated (total unchanged, about $1,018).
- **v0.23.1** (2026-11-25): **photoreal render** of two cabinets on a wire shelf next to a Voron 2.4-style printer ([`images/render_photo_shelf.jpg`](images/render_photo_shelf.jpg)), Blender/Cycles from the CAD (`source/render/photo/`).
- **v0.23** (2026-11-25): **5 V supply is now a Mean Well SD-15B-5** ($14.80, 18–36 V in, 5 V 3 A, protected) in place of the $39.95 Pololu D36V50F5; it sits on `carrier_left` between printed corner stops (checked against the cover, PSU and glands). 5 V budget worked out: about 2 A worst real case. **Controller is now the ESP32-S3-DevKitC-1-N16R8** (16 MB flash; same pinout), firmware set to 16 MB and recompiled. Wiring list, schematic and pod render updated. About $1,018.
- **v0.22** (2026-11-25): **1 in poplar dowels replace the PVC rods** (Madison Mill 436580, two 48 in dowels per cabinet). One rod type for every plastic, and about 0.3 mm sag loaded against 2 mm or more for PVC at 50 °C, so the CPVC line for hot cabinets is gone. Rod cradles and collars resized for 25.4 mm (collar grip raised for undersize dowels); the cabinet size is unchanged. New prep steps: pre-dry, seal and measure the dowels (§4.3). BOM about $1,043.
- **v0.21** (2026-11-25): the NFC tap zone is now a **64 × 46 mm rectangle with a phone-and-waves icon and TAP HERE**, and the encoder gets a **printed orange knob** (`encoder_knob`, D-bore for the 6 mm shaft) in place of the aluminium one. Renders and the front layout drawing updated. About $1,026.
- **v0.20** (2026-11-25): **orange accents.** New `tft_bezel` (orange frame round the screen) and `nfc_tap_overlay` (orange Ø46 tap zone over the NFC reader), glued on the fascia and located by pegs. The fascia's old debossed NFC ring and its window chamfer are replaced by them. The latch handle, port plugs, PTFE modules and cable glands are printed in orange too. BOM: a 1 kg spool of orange ABS/ASA for the accents (about $1,029). Renders updated.
- **v0.19.1** (2026-11-25): **all renders redone from the current CAD.** The front, rear and stacked presentation views were still the v0.6 concept model (NFC box on the face, side handle, old door); they now come from `cad/render_hero.py` using the real tiles, frame, door with the lift-bar, pod, glands, interior and spools, with the screen showing the firmware's label page. Every `cad_*` render, the layout drawings (seal, latch, screen, 494 mm height), the schematic and the wiring diagram were re-run.
- **v0.19** (2026-11-25): **ESPHome firmware** in `firmware/`: sensors, PID heater with saved autotune, Maintain / Dry / Off modes, all firmware interlocks, fan control, door pause, label and detail screens, the encoder menu, light colours, find-slot (also as an HA action), desiccant tracking. Compiles on ESPHome 2026.11. NFC and touch come later.
- **v0.18** (2026-11-25): **Custom PCBs** replace the protoboard. The controller board (rear pod) carries a socketed ESP32-S3 DevKitC-1, the relay and MOSFET heater stage, the fan driver, fuses and sensor inputs. The front breakout (header bay) carries the display, NFC and encoder headers and the LED level shifter. A 26-way ribbon joins them. Files: KiCad boards, Gerbers, schematic and per-board BOMs in `pcb/`. **Wiring:** a full wiring diagram and a 25-wire list (gauge, colour, length, route). A **second cable gland** (14th back socket) for the ribbon, and a 40 × 7 mm slot into the header bay in place of the Ø10 hole. Also a **latch fit-test coupon**. BOM: every board part and harness item on its own line; the ESP32 is now the official Espressif DevKitC-1-N8R8. About $1,006.
- **v0.17** (2026-11-24): **Flush lift-bar latch** replaces the side lever. The handle is a bar flush in the right door stile; pull its bottom end and a hidden hook drops off a steel pin in the frame stile, then the door opens. Push the door shut and it latches itself; press the bar flush and it draws the door up to 2 mm onto the seal. Nothing sticks out past the door. Renders: closed, pulled, hidden parts, a 5-step section and an animation. BOM: post, sleeve, insert, washer and M3 × 12 removed; M3 × 25 and M3 × 16 flat heads added. About $931.
- **v0.16** (2026-11-24): QA fixes in the CAD and a fully broken-out BOM. **Door:** printed **draw latch** after the Clicky-Clack door (lever on the door edge, post on the frame stile, ramp draws the door in about 2 mm, magnetic click), D-pull handle removed; seal changed to 5 × 3 mm soft neoprene at 33 % squeeze (was EPDM at 50 %); one-piece hinge frame leaves, knuckles Ø11. **Interior:** PTFE pads under the heater; heater relay so the KSD301 switches a coil, not 6 A DC. **Tiles:** name debossed on each tile, 3 mm chamfered outside corners, foot base band. LED rail knife edges clipped. **BOM:** 71 lines, each part and passive on its own line, a protoboard for the electronics, an alternate source and link for every part, no auction sites. About $936. HP05-1/22 heater dropped (wrong part); a generic finned PTC is listed until a heater with a known surface temperature is confirmed.
- **v0.15.1** (2026-11-24): design and CAD **QA review** ([`QA_REVIEW.md`](QA_REVIEW.md)). Fixed: 11 threaded STLs had non-manifold (pinched) edges, now all 66 STLs are watertight when welded and `save()` checks for it; the desiccant lid was exported upside down. BOM: 12 PC4-M10 couplers, not 24 ($781). Open recommendations: lower-temperature PTC and a relay for the KSD301, test the door seal force, one-piece hinge leaves, CPVC rods for 55–60 °C cabinets, part labels on the tiles.
- **v0.15** (2026-11-24): as-built **bill of materials** for the first test build: [`BOM.md`](BOM.md) / [`BOM.csv`](BOM.csv), 42 lines with links, prices, quantities from the CAD, where each part is used, and status and test columns. About $793 for one cabinet. Filament estimate raised to 7 kg (from the STL volumes). DESIGN §9 now points to it.
- **v0.14** (2026-11-24): CAD phase 6, the interior: two lift-out desiccant cartridges (645 cm³ each) under back slots 1 and 6, a plenum with the 80 mm fan, a stepped heater duct (KSD301, TCO, NTC), a floor duct to the door, and sensor housings. **Correction:** a back spool comes out only after the front spool in its slot is removed (the earlier spec said it could go over the front spool). Removal paths are simulated in CAD. The 85 mm of headroom is kept, and the cabinet stays 19.4 in tall.
- **v0.13** (2026-11-24): CAD phase 5, the rear control pod. It's 330 × 230 × 50 mm: LRS-200-24 on rails with clamp bars, a snap-in IEC inlet in the side wall, two drillable carrier plates, a vented cover with the mains warning, and a gland module in the 13th back socket. The pod inserts in the back tiles moved to suit it. The header cable now runs through the chamber to the gland (header pass-through enlarged to Ø10). All assembly checks re-run clean. Details in DESIGN §16.
- **v0.12** (2026-11-24): CAD phase 4, the door. 30 mm members with twin polycarbonate panes (488.4 × 372.5 mm each) in grooves, rails in halves with a welded tenon, printed hinges with M3 pins, 4 magnets (catch + reed), D-pull, slot numbers 1–6 and the backup tag. Swing checked clear to 110°, and the seal loop is fully backed. Details in DESIGN §15.
- **v0.11** (2026-11-24): CAD phase 3, the front frame and header. The frame ring is two stiles, a split bottom rail and the header lip, with hinge inserts, magnet and reed pockets and a reed wire channel. The header is 3 chassis pieces and 3 fascias (NFC pad, 3.5 in TFT bezel with standoffs, encoder), plus 2 LED rails inside. The door opening is 480 × 377.8 mm. Verified against the shell. Parts, hardware and print notes are in DESIGN §14.
- **v0.10.1** (2026-11-24): O-ring groove on the port modules tightened (22.6 ID × 2.5 wide, was 22.0 × 2.7) after the test ring sat loose. The ring now stretches onto the groove's inner wall.
- **v0.10** (2026-11-23): CAD phase 2, the full shell: 20 tiles (all ≤ 299 × 226 mm) with port sockets, stacking pockets, cradle, pod and foot inserts, plus 4 feet and 8 rod cradles. Top and bottom span the full width so the walls carry the load. Assembly verified in CAD (no overlaps, every bolt station clear, rods and stacking fit). Parts list, hardware, foam sizes and assembly order are in DESIGN §13.
- **v0.9.2** (2026-11-23): first fit-test results in ABS: port socket clearance 0.25 mm chosen, tile groove fixed to an even 0.05 mm offset of the V tongue (reprint `tile_joint_b` to confirm), foam (0.5 in) and PVC (1.05 in OD) confirmed.
- **v0.9.1** (2026-11-22): display chosen: **3.5 in IPS 480 × 320 SPI TFT with FT6336U capacitive touch** (Haldzemo, 98 × 55.5 mm board). It still fits the 68 mm header. Mounting, bezel window, pinout and wiring notes are in DESIGN §6.6, and the vendor drawing and pinout are in `docs/`.
- **v0.9** (2026-11-22): display changed to a **3.2 in IPS capacitive touch TFT** (FT6336U boards are mostly 3.2 in). The header grows from 60 to 68 mm to fit it, so the cabinet is 494 mm (19.4 in) tall, 484 mm per cabinet when stacked. Figures and renders updated.
- **v0.8.1** (2026-11-22): the BOM uses the **capacitive touchscreen** version of the 2.8 in display (FT6336U on I2C, INT/RST pins reserved) so touch can be added in firmware later. The rotary encoder stays.
- **v0.8** (2026-11-22): the printed label plate is replaced by a **2.8 in IPS TFT that shows the material name** on a colour band, with status below. Added cabinet name, label colour and idle brightness settings, the screen behaviour, a backup tag on the door rail, and updated the header layout, figures and renders.
- **v0.7** (2026-11-22): CAD phase 1, fit-test coupons for the port thread and O-ring, PC4-M10 hole, rod cradle, index collar, tile joint, inserts and foam pocket. Walls are now 15.7 mm (2.4 mm skin + 1/2 in foam), so the outside is 531 × 442 (492) × 485 mm. The O-ring is now 22 × 2 mm. Index collars now slide on from the rod end.
- **v0.6.1** (2026-11-22): added concept renders (front, stacked PLA + PETG pair, rear). No spec changes.
- **v0.6** (2026-11-22): added an OpenPrintTag NFC reader: a PN5180 tap pad in the header, a Spools menu for checking spools in and out, an HA → Spoolman flow, and the ESPHome PN5180 component as new firmware work.
- **v0.5** (2026-11-22): RGB colour options for the lights: a preset colour list and a custom RGB colour, set from the encoder menu or Home Assistant.
- **v0.4** (2026-11-22): PID autotune now starts from the encoder menu (Tuning → PID autotune), with a confirmation step, instead of a button. Added a draft menu layout.
- **v0.3** (2026-11-22): every cabinet uses the same parts: a 150 W heater and Mean Well LRS-200-24, with PID control and autotune for each cabinet.
- **v0.2** (2026-11-22): decisions added: 20 in shelves (cabinet 19.5 in tall, lift room kept), closable PTFE ports on the top and back, stacking, 2.0 in TFT, 120 V only, ABS/ASA shell.
- **v0.1** (2026-11-22): first design spec and layout for review.
