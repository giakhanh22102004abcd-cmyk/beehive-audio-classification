"""The hive for the web: one binary file, one picture of its soft shadows, one list of comb cells."""

import json
import os
import time

import bee as b
import bpy
import hive as h
import numpy as np
from PIL import Image

WORK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work")
OUT, SIZE = os.path.join(WORK, "out"), 1024
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
box = h.join("box", h.brood_box())
floor, stand = h.floor_and_stand()
frame = h.frame()
inner, lid, tin = h.covers()
rec, cloth = h.microphone()
side, lens = h.lamp_box()
comb = h.comb("comb", "comb_brood", 1)
shapes = h.cell_shapes()
b.bee("worker", detail=2, seed=1, pollen=False)
b.wing_picture(os.path.join(WORK, "tex", "wing.png"))
b.bee("worker_mid", detail=1, seed=7)
b.bee("worker_far", detail=0, seed=3)
b.bee("queen", queen=True, detail=2, seed=4)
b.bee("flyer", detail=1, flying=True, wings=False, pollen=True)
solid = [box, floor, stand, frame, inner, lid, tin, rec, side]


def only(objects, active=None):
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active or objects[0]


# ---- a second set of picture coordinates: every face of every solid part has its own place in one square
for o in solid:
    if not o.data.uv_layers:
        o.data.uv_layers.new(name="UVMap")
    light = o.data.uv_layers.new(name="Light")
    o.data.uv_layers.active = light
only(solid)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=0.0022, shape_method="AABB")
bpy.ops.object.mode_set(mode="OBJECT")

# ---- what little sky reaches each point: path-traced once, kept as a picture
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device, scene.cycles.samples, scene.cycles.use_denoising = "CPU", 96, False
scene.world = bpy.data.worlds.new("w")
image = bpy.data.images.new("light", SIZE, SIZE, float_buffer=True, is_data=True)
image.generated_color = (1, 1, 1, 1)
for m in bpy.data.materials:
    m.use_nodes = True
    n = m.node_tree.nodes.new("ShaderNodeTexImage")
    n.image = image
    m.node_tree.nodes.active = n
bpy.ops.mesh.primitive_plane_add(size=6)
ground = bpy.context.object
ground.name = "ground"
together = (
    ([box, floor, stand, side], [ground, lens], 0.22),
    ([inner], [], 0.2),
    ([lid, tin], [], 0.24),
    ([frame], [comb], 0.05),
    ([rec], [frame], 0.03),
)
started = time.time()
for targets, around, reach in together:
    scene.world.light_settings.distance = reach
    for o in bpy.data.objects:
        o.hide_render = o not in targets and o not in around
    only(targets)
    bpy.ops.object.bake(type="AO", margin=5, margin_type="EXTEND", use_clear=False)
print("shadows", round(time.time() - started), "s")
bpy.data.objects.remove(ground, do_unlink=True)
px = np.array(image.pixels[:], np.float32).reshape(SIZE, SIZE, 4)[::-1, :, 0]
Image.fromarray((np.clip(px, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, "light_raw.png"))

# ---- names for the materials survive only when they differ, so each gets a colour of its own
for i, m in enumerate(bpy.data.materials):
    m.node_tree.nodes.remove(m.node_tree.nodes.active)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    if p:
        p.inputs["Base Color"].default_value = ((i + 1) / 64, 0.5, 0.5, 1)
for o in list(bpy.data.objects):
    me = o.data
    col = me.color_attributes.get("Col")
    if o in solid:
        if col:
            me.color_attributes.remove(col)
    else:
        if col is None:
            col = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
            col.data.foreach_set("color", np.ones(len(me.vertices) * 4, np.float32))
        me.color_attributes.active_color = col
        me.color_attributes.render_color_index = me.color_attributes.active_color_index
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")


def write(name, objects):
    only(objects)
    bpy.ops.export_scene.gltf(
        filepath=os.path.join(OUT, name),
        use_selection=True,
        export_format="GLB",
        export_image_format="NONE",
        export_vertex_color="ACTIVE",
        export_active_vertex_color_when_no_material=True,
        export_yup=True,
        export_apply=False,
        export_animations=False,
        export_texcoords=True,
        export_normals=True,
        export_tangents=False,
    )


close_up = [bpy.data.objects[n] for n in ("worker", "queen")]  # every hair: fetched only when somebody looks closely
write("bees_raw.glb", close_up)
write("hive_raw.glb", [o for o in bpy.data.objects if o not in close_up])

y, z = h.REC[1] + 0.0025, h.REC[2] + 0.0025
window = (-y, y, h.REC_Z - z, h.COMB_Z + 1)
places = h.cell_places(np.load(os.path.join(WORK, "tex", "brood.npy")), window)
size = dict(
    L=h.L,
    W=h.W,
    H=h.H,
    boxZ=h.BOX_Z,
    topZ=h.TOP_Z,
    hang=h.TOP_Z - 0.007,
    gap=h.FR_GAP,
    combZ=h.COMB_Z,
    combL=h.COMB_L,
    combH=h.COMB_H,
    combT=h.COMB_T,
    recZ=h.REC_Z,
    rec=h.REC,
)
json.dump(
    {"cells": [[round(q * 1e5) for q in p[:3]] + [p[3], round(p[4] * 99)] for p in places], "size": size},
    open(os.path.join(OUT, "hive.json"), "w"),
    separators=(",", ":"),
)
for o in bpy.data.objects:
    print(
        f"{o.name:14s} {len(o.data.vertices):6d} corners {sum(len(p.vertices) - 2 for p in o.data.polygons):6d} triangles  uv {len(o.data.uv_layers)}  {[m.name for m in o.data.materials if m]}"
    )

# which way the faces look: a face turned inwards would be a hole on the web
for o in shapes.values():
    away = [p for p in o.data.polygons if p.normal.x < -0.2]
    print(o.name, "faces looking back:", len(away), "of", len(o.data.polygons))
