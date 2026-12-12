# SPDX-License-Identifier: MIT
"""Blender (Cycles, GPU) hero render of the milk-bag system.

Run from the kit folder made by export_scene.py:
    blender -b -P render_blender.py -- [samples] [width]

Writes hero_blender.png (RGBA: transparent background, shadow-catcher floor)
and hero_blender.blend next to this script. Tested API paths cover Blender 3.6 to 5.x.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

KIT = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAMPLES = int(argv[0]) if len(argv) > 0 else 384
WIDTH = int(argv[1]) if len(argv) > 1 else 3840
EXPOSURE = float(argv[2]) if len(argv) > 2 else 0.0
MM = 0.001


def srgb(hexstr):
    h = hexstr.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, 1.0)


def set_in(node, names, value):
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = value
            return


def material(name, color, rough, subsurface=0.0, coat=0.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    set_in(bsdf, ["Base Color"], srgb(color))
    set_in(bsdf, ["Roughness"], rough)
    set_in(bsdf, ["Subsurface Weight", "Subsurface"], subsurface)
    set_in(bsdf, ["Subsurface Radius"], (0.6 * MM * 10, 0.5 * MM * 10, 0.4 * MM * 10))
    set_in(bsdf, ["Coat Weight", "Clearcoat"], coat)
    set_in(bsdf, ["Specular IOR Level", "Specular"], spec)
    if subsurface:
        set_in(bsdf, ["Subsurface Scale"], 0.004)
    return m


def make_materials():
    return {
        "abs_blue": material("ABS blue", "#1f5fa8", 0.38),
        "abs_blue_dark": material("ABS navy", "#173f78", 0.38),
        "abs_green": material("ABS green", "#1f8a4c", 0.38),
        "abs_orange": material("ABS orange", "#e06a12", 0.38),
        "bag": material("Bag film", "#e9e1cc", 0.22, subsurface=0.2, coat=0.35),
        "milk": material("Milk", "#efe3c2", 0.35, subsurface=0.5),
        "band": material("Rubber band", "#c3141a", 0.55, spec=0.3),
        "card": material("Index card", "#f4f4ef", 0.9, spec=0.2),
    }


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_stl(path):
    before = set(bpy.data.objects)
    try:
        bpy.ops.wm.stl_import(filepath=path)
    except (AttributeError, RuntimeError):
        bpy.ops.import_mesh.stl(filepath=path)
    obj = next(o for o in bpy.data.objects if o not in before)
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)   # STL units are mm here
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    bpy.data.objects.remove(obj)
    return me


def add_light(name, loc_mm, target, size, energy, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = "DISK"
    ld.size = size
    ld.energy = energy
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = Vector(loc_mm) * MM
    d = target - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def setup_gpu(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    picked = None
    for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            if any(d.type == kind for d in prefs.devices):
                picked = kind
                break
        except TypeError:
            continue
    for d in prefs.devices:
        d.use = d.type != "CPU" if picked else True
    scene.cycles.device = "GPU" if picked else "CPU"
    print(f"[render] compute: {picked or 'CPU'}; devices: "
          f"{[d.name for d in prefs.devices if d.use]}")
    scene.cycles.samples = SAMPLES
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPTIX" if picked == "OPTIX" else "OPENIMAGEDENOISE"
    except TypeError:
        pass


def main():
    with open(os.path.join(KIT, "scene.json")) as f:
        sc = json.load(f)
    clear_scene()
    mats = make_materials()
    scene = bpy.context.scene
    coll = scene.collection

    meshes = {}
    for inst in sc["instances"]:
        name = inst["mesh"]
        if name not in meshes:
            meshes[name] = import_stl(os.path.join(KIT, name + ".stl"))
        ob = bpy.data.objects.new(name, meshes[name])
        coll.objects.link(ob)
        ob.scale = (MM, MM, MM)
        ob.location = Vector(inst["offset_mm"]) * MM
        if not ob.data.materials:
            ob.data.materials.append(None)          # one slot on the shared mesh
        slot = ob.material_slots[0]
        slot.link = "OBJECT"                        # material per object, mesh stays shared
        slot.material = mats[inst["material"]]
        es = ob.modifiers.new("EdgeSplit", "EDGE_SPLIT")
        es.split_angle = math.radians(32)
    print(f"[render] {len(meshes)} meshes, {len(sc['instances'])} objects")

    # shadow-catcher floor
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    floor = bpy.context.active_object
    floor.is_shadow_catcher = True

    cam_d = sc["camera"]
    eye = Vector(cam_d["eye_mm"]) * MM
    tgt = Vector(cam_d["target_mm"]) * MM
    cd = bpy.data.cameras.new("Camera")
    cd.sensor_fit = "VERTICAL"
    cd.angle = math.radians(cam_d["vfov_deg"])
    cd.clip_start = 0.01
    cd.dof.use_dof = True
    cd.dof.focus_distance = (tgt - eye).length
    cd.dof.aperture_fstop = 8.0
    cam = bpy.data.objects.new("Camera", cd)
    coll.objects.link(cam)
    cam.location = eye
    cam.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    # lighting: big soft key front-left, fill right, rim behind, soft world
    add_light("Key", (-1500, -1300, 1700), tgt, 1.2, 170)
    add_light("Fill", (300, -1700, 700), tgt, 1.8, 35, (0.92, 0.95, 1.0))
    add_light("Rim", (900, 1100, 1300), tgt, 0.8, 140, (1.0, 0.96, 0.9))
    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.78, 0.82, 0.88, 1)
    bg.inputs[1].default_value = 0.12
    scene.world = world

    setup_gpu(scene)
    scene.render.film_transparent = True
    scene.render.resolution_x = WIDTH
    scene.render.resolution_y = int(round(WIDTH * 0.62))
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "16"
    for vt, looks in (("AgX", ("AgX - Punchy", "Punchy", "AgX - Medium High Contrast",
                                 "Medium High Contrast")),
                      ("Filmic", ("Filmic - Medium High Contrast", "Medium High Contrast"))):
        try:
            scene.view_settings.view_transform = vt
        except TypeError:
            continue
        for lk in looks:
            try:
                scene.view_settings.look = lk
                break
            except TypeError:
                continue
        break
    scene.view_settings.exposure = EXPOSURE
    print(f"[render] view {scene.view_settings.view_transform} / {scene.view_settings.look}, "
          f"exposure {EXPOSURE}")
    out = os.path.join(KIT, "hero_blender.png")
    scene.render.filepath = out
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(KIT, "hero_blender.blend"))
    print(f"[render] rendering {scene.render.resolution_x}x{scene.render.resolution_y}, "
          f"{SAMPLES} samples ...")
    bpy.ops.render.render(write_still=True)
    print(f"[render] DONE -> {out}")


main()
