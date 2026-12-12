# SPDX-License-Identifier: MIT
"""Export the hero scene as a Blender render kit.

Writes unique meshes as STL (mm) plus scene.json (instances with material and
offset), next to render_blender.py. The scene layout is the one in
source/render_hd.py, so both renders show the same thing.

Usage: python3 export_scene.py [kit_dir]
"""
import json
import os
import shutil
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import render_hd as rh  # noqa: E402

KIT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "kit")

MATERIAL = {
    rh.FEEDER: "abs_blue",
    rh.FEEDER2: "abs_blue_dark",
    rh.TRAY: "abs_green",
    rh.STAND: "abs_orange",
    rh.BAG: "bag",
    rh.MILK: "milk",
    rh.BAND: "band",
    rh.CARD: "card",
}


class Recorder:
    def __init__(self):
        self.meshes = {}      # key -> (name, shape)
        self.instances = []

    def add(self, shape, color, move=(0, 0, 0)):
        v = shape.val()
        bb = v.BoundingBox()
        key = (round(v.Volume(), 1), round(bb.xmin, 2), round(bb.ymin, 2), round(bb.zmin, 2),
               round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2))
        if key not in self.meshes:
            name = f"{MATERIAL[color]}_{len(self.meshes):02d}"
            self.meshes[key] = (name, shape)
        self.instances.append({"mesh": self.meshes[key][0], "material": MATERIAL[color],
                               "offset_mm": [float(m) for m in move]})

    def add_floor(self, *a, **k):
        pass                  # Blender builds its own backdrop


def main():
    os.makedirs(KIT, exist_ok=True)
    rec = Recorder()
    rh.feeder_with_bags(rec, 12, pull=115, move=(0, 0, rh.mc.FOOT_H))
    rh.feeder_with_bags(rec, 9, move=(0, 0, rh.mc.FOOT_H + rh.mc.H), color=rh.FEEDER2)
    rh.feeder_with_bags(rec, 15, move=(0, 2 * rh.mc.YO + 2, rh.mc.FOOT_H), color=rh.FEEDER2)
    rh.tray_stack(rec, (-215, -265, 0))
    rh.stand_with_bag(rec, (-420, 10, 0))
    for name, shape in rec.meshes.values():
        cq.exporters.export(shape, os.path.join(KIT, f"{name}.stl"),
                            tolerance=0.03, angularTolerance=0.1)
    scene = {
        "units": "mm",
        "camera": {"eye_mm": [-1180, -1020, 640], "target_mm": [-175, -70, 225], "vfov_deg": 29},
        "instances": rec.instances,
    }
    with open(os.path.join(KIT, "scene.json"), "w") as f:
        json.dump(scene, f, indent=1)
    shutil.copy(os.path.join(HERE, "render_blender.py"), KIT)
    print(f"{len(rec.meshes)} meshes, {len(rec.instances)} instances -> {KIT}")


if __name__ == "__main__":
    main()
