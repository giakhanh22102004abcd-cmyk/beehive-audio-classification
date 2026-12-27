"""The hive, part by part, at its real size in metres. Z is up, the entrance looks towards -Y.
A ten-frame Langstroth deep: 505 x 413 x 244 mm outside, frames 482 x 232 mm, 35 mm apart."""

import math
import random
import bmesh
import bpy
import numpy as np
from mathutils import Matrix

L, W, H, T = 0.505, 0.413, 0.244, 0.019
FR_L, FR_H, FR_GAP, BAR = 0.482, 0.232, 0.035, 0.019
COMB_L, COMB_H, COMB_T = 0.428, 0.200, 0.024
LEG = 0.165  # height of the stand
BOX_Z = LEG + 0.012 + 0.019  # underside of the brood box: stand, floor board, rails
TOP_Z = BOX_Z + H
WOOD, END = 0, 1
MATS = {}


def mat(name):
    if name not in MATS:
        MATS[name] = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    return MATS[name]


def obj(name, bm, mats=("wood", "end"), smooth=None):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    for m in mats:
        me.materials.append(mat(m))
    if smooth is not None:
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(smooth))
    return o


def prism(bm, poly, lo, hi, axis):
    """A flat outline pushed along one axis. ``poly`` is in the other two axes, in x, y, z order."""

    def at(p, t):
        v = list(p)
        v.insert(axis, t)
        return bm.verts.new(v)

    a, b = [at(p, lo) for p in poly], [at(p, hi) for p in poly]
    n = len(poly)
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def block(bm, x0, x1, y0, y1, z0, z1):
    prism(bm, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, 2)


def soften(o, width=0.0008, segments=2, angle=30):
    m = o.modifiers.new("soft", "BEVEL")
    m.width, m.segments, m.limit_method, m.angle_limit, m.harden_normals = width, segments, "ANGLE", math.radians(angle), False
    apply(o)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(38))
    w = o.modifiers.new("wn", "WEIGHTED_NORMAL")
    w.keep_sharp = True
    apply(o)
    return o


def apply(o):
    bpy.context.view_layer.objects.active = o
    for ob in bpy.context.selected_objects:
        ob.select_set(False)
    o.select_set(True)
    for m in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def cut(o, cutter):
    m = o.modifiers.new("cut", "BOOLEAN")
    m.operation, m.object, m.solver = "DIFFERENCE", cutter, "EXACT"
    apply(o)
    bpy.data.objects.remove(cutter, do_unlink=True)


def boards(o, grain, seed=0, scale=1.0):
    """Wood runs along ``grain`` (0 x, 1 y, 2 z); faces that cut across it show end grain. The picture is 1 m x 0.5 m, four boards."""
    rng = random.Random(seed)
    me = o.data
    uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    u0, v0 = rng.random(), rng.randrange(4) * 0.25 + rng.uniform(-0.02, 0.02)
    for p in me.polygons:
        n = p.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        across = ax == grain
        p.material_index = END if across else WOOD
        a, b = [i for i in range(3) if i != ax]
        if not across:
            g, c = grain, (a if b == grain else b)
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (
                (co[a] / 0.06 + u0, co[b] / 0.06 + v0) if across else (co[g] / scale + u0 + 0.37 * ax, co[c] / (0.5 * scale) + v0 + 0.25 * ax)
            )


def handhold(face_axis, side):
    """A scooped grip, 105 mm wide, deepest at its top edge, round at both ends as the cutter leaves it."""
    bm = bmesh.new()
    w, seg, straight, turns = 0.0525, 12, 0.66, 9
    pts = [(-0.0105 + 0.021 * i / seg, 0) for i in range(seg + 1)]
    outline = [(z, 0.0025 + 0.0085 * math.sin(math.pi * min(1, (i / seg)) ** 0.7 * 0.5) if 0 < i < seg else 0) for i, (z, _) in enumerate(pts)] + [
        (0.0105, -0.01),
        (-0.0105, -0.01),
    ]
    zc, faceat = BOX_Z + H * 0.70, (W if face_axis == 0 else L) / 2
    ends = []
    end = [(straight + (1 - straight) * math.sin(a), max(0.035, math.cos(a))) for a in (math.pi / 2 * i / turns for i in range(turns + 1))]
    for s, k in [(-x, k) for x, k in reversed(end)] + end:  # a half circle at each end
        ring = []
        for z, d in outline:
            dd = d * k if d > 0 else d
            p = [0, 0, zc + z * k]
            p[face_axis], p[1 - face_axis] = side * (faceat - dd), s * w
            ring.append(bm.verts.new(p))
        ends.append(ring)
    n = len(outline)
    for r, q in zip(ends, ends[1:]):
        for i in range(n):
            bm.faces.new((r[i], r[(i + 1) % n], q[(i + 1) % n], q[i]))
    bm.faces.new(ends[0][::-1])
    bm.faces.new(ends[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("grip")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("grip", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def brood_box():
    n, gap = 13, 0.00018
    f = H / n
    walls = []

    def teeth(half, keep):  # the outline of a wall whose ends carry fingers: ``keep`` says which ones reach the outside
        right = []
        for i in range(n):
            e = half - (0 if i % 2 == keep else T)
            right += [(e, BOX_Z + i * f + (gap if i else 0)), (e, BOX_Z + (i + 1) * f - (gap if i < n - 1 else 0))]
        return right + [(-x, z) for x, z in reversed(right)]

    for name, ax, half, face, keep in (
        ("front", 1, W / 2, -L / 2, 0),
        ("back", 1, W / 2, L / 2 - T, 0),
        ("left", 0, L / 2, -W / 2, 1),
        ("right", 0, L / 2, W / 2 - T, 1),
    ):
        bm = bmesh.new()
        prism(bm, teeth(half, keep), face, face + T, ax)
        o = obj("box_" + name, bm)
        if ax == 1:  # the step the frames hang on
            c = bmesh.new()
            y0, y1 = (face + T - 0.0095, face + T + 0.01) if face < 0 else (face - 0.01, face + 0.0095)
            block(c, -W / 2 + T, W / 2 - T, y0, y1, TOP_Z - 0.0165, TOP_Z + 0.01)
            k = obj("rest", c)
            cut(o, k)
        cut(o, handhold(1 if ax == 1 else 0, -1 if face < 0 else 1))
        soften(o, 0.0007, 2)
        boards(o, 0 if ax == 1 else 1, seed=10 + len(walls))
        walls.append(o)
    return walls


def join(name, objs):
    for ob in bpy.context.selected_objects:
        ob.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = name
    objs[0].data.name = name
    return objs[0]


def plank(name, x0, x1, y0, y1, z0, z1, grain, seed, soft=0.001, mats=("wood", "end")):
    bm = bmesh.new()
    block(bm, x0, x1, y0, y1, z0, z1)
    o = obj(name, bm, mats)
    soften(o, soft, 2)
    boards(o, grain, seed)
    return o


def floor_and_stand():
    z = LEG
    parts = [plank("floor", -W / 2, W / 2, -L / 2 - 0.062, L / 2, z, z + 0.012, 0, 31)]
    r = z + 0.012
    parts += [
        plank("rail_l", -W / 2, -W / 2 + 0.022, -L / 2, L / 2, r, r + 0.0192, 1, 32),
        plank("rail_r", W / 2 - 0.022, W / 2, -L / 2, L / 2, r, r + 0.0192, 1, 33),
        plank("rail_b", -W / 2 + 0.022, W / 2 - 0.022, L / 2 - 0.022, L / 2, r, r + 0.0192, 0, 34),
    ]
    bm = bmesh.new()
    a, w = 0.075, W / 2 - 0.023
    prism(
        bm,
        [(-w, r + 0.0002), (-a, r + 0.0002), (-a, r + 0.0095), (a, r + 0.0095), (a, r + 0.0002), (w, r + 0.0002), (w, r + 0.0192), (-w, r + 0.0192)],
        -L / 2 + 0.004,
        -L / 2 + 0.022,
        1,
    )
    red = obj("reducer", bm)
    soften(red, 0.0008)
    boards(red, 0, 35)
    parts.append(red)
    s = [
        plank("beam_l", -0.175, -0.135, -0.27, 0.25, z - 0.062, z - 0.0002, 1, 41, 0.002),
        plank("beam_r", 0.135, 0.175, -0.27, 0.25, z - 0.062, z - 0.0002, 1, 42, 0.002),
    ]
    for i, y in enumerate((-0.215, 0.195)):
        s.append(plank(f"cross{i}", -0.1348, 0.1348, y - 0.018, y + 0.018, z - 0.055, z - 0.008, 0, 43 + i, 0.0015))
    for i, (x, y) in enumerate(((-0.196, -0.215), (0.196, -0.215), (-0.196, 0.195), (0.196, 0.195))):
        s.append(plank(f"leg{i}", x - 0.0208, x + 0.0208, y - 0.0215, y + 0.0215, 0, z - 0.008, 2, 50 + i, 0.002))
    return join("floor", parts), join("stand", s)


def frame():
    """One frame, hanging at the origin: z = 0 is the top of its bar, its comb looks along X."""
    top = BAR
    bm = bmesh.new()
    h = FR_L / 2
    lug = 0.0165
    prism(
        bm,
        [(-h, -0.0095), (-h, 0), (h, 0), (h, -0.0095), (h - lug, -0.0095), (h - lug, -top), (-h + lug, -top), (-h + lug, -0.0095)],
        -0.0135,
        0.0135,
        0,
    )
    bar = obj("bar", bm)
    soften(bar, 0.0010)
    boards(bar, 1, 61)
    parts = [bar]
    for i, s in enumerate((-1, 1)):
        y1, y0 = s * (h - lug), s * (h - lug - 0.0095)
        bm = bmesh.new()
        prism(
            bm,
            [
                (-0.0175, -0.0045),
                (0.0175, -0.0045),
                (0.0175, -0.088),
                (0.0140, -0.100),
                (0.0140, -FR_H),
                (-0.0140, -FR_H),
                (-0.0140, -0.100),
                (-0.0175, -0.088),
            ],
            min(y0, y1),
            max(y0, y1),
            1,
        )
        o = obj(f"side{i}", bm)
        soften(o, 0.0008)
        boards(o, 2, 62 + i)
        parts.append(o)
    e = h - lug - 0.0095
    bm = bmesh.new()
    block(bm, -0.0095, 0.0095, -e, e, -FR_H, -FR_H + 0.0095)
    o = obj("sill", bm)
    soften(o, 0.0008)
    boards(o, 1, 64)
    parts.append(o)
    return join("frame", parts)


COMB_Z = -BAR - 0.0015 - COMB_H / 2  # the comb's middle, under the top bar


def comb(name, material, seed=1, window=None, sides=(1, -1)):
    """Two waxy faces with a soft swell, closed round the edge. ``window`` (y0, y1, z0, z1) leaves a hole for the recorder."""
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6.3, 6)
    ny, nz = 48, 22
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    rims = []

    def swell(y, z):
        return 0.0009 * (math.sin(21 * y + ph[0]) + math.sin(33 * z + ph[1]) + 0.6 * math.sin(47 * y + 25 * z + ph[2]))

    for s in sides:
        g = [[None] * (nz + 1) for _ in range(ny + 1)]
        for i in range(ny + 1):
            for j in range(nz + 1):
                y, z = -COMB_L / 2 + COMB_L * i / ny, -COMB_H / 2 + COMB_H * j / nz
                edge = min(i, ny - i, 3) / 3 * min(j, nz - j + 3, 2) / 2
                x = s * (COMB_T / 2 * (0.62 + 0.38 * edge**0.6) + swell(y, z) * edge)
                g[i][j] = bm.verts.new((x, y, COMB_Z + z))
        for i in range(ny):
            for j in range(nz):
                yc, zc = -COMB_L / 2 + COMB_L * (i + 0.5) / ny, COMB_Z - COMB_H / 2 + COMB_H * (j + 0.5) / nz
                if window and window[0] < yc < window[1] and window[2] < zc < window[3]:
                    continue
                q = (g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1])
                q = q if s > 0 else q[::-1]
                f = bm.faces.new(q)
                for loop in f.loops:
                    loop[uv].uv = ((s * loop.vert.co.y / COMB_L + 0.5), (loop.vert.co.z - COMB_Z) / COMB_H + 0.5)
        rims.append(g)
    if len(rims) == 2:
        a, b = rims

        def strip(p, q):
            for (u, v), (m, n) in zip(zip(p, p[1:]), zip(q, q[1:])):
                f = bm.faces.new((u, m, n, v))
                for loop in f.loops:
                    loop[uv].uv = (0.004, 0.99)

        strip([a[i][0] for i in range(ny + 1)], [b[i][0] for i in range(ny + 1)])
        strip([b[i][nz] for i in range(ny + 1)], [a[i][nz] for i in range(ny + 1)])
        strip(b[0], a[0])
        strip(a[ny], b[ny])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    o = obj(name, bm, (material,), smooth=60)
    return o


def rounded(bm, x, y, z, r, seg=5):
    """A box with round corners seen along X, centred at the origin."""
    pts = []
    for cx, cy, a0 in ((y - r, z - r, 0), (-y + r, z - r, 90), (-y + r, -z + r, 180), (y - r, -z + r, 270)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90 * k / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    prism(bm, pts, -x, x, 0)


def move(o, m):
    o.data.transform(m)
    o.data.update()
    return o


REC = (0.0100, 0.0500, 0.0500)  # half sizes of the microphone's frame in the comb: 20 x 100 x 100 mm, as the keeper's guide asks for
REC_Z = -BAR - 0.002 - REC[2]
SLAT, PITCH, WIRE = 0.0085, 0.0032, 0.00023  # its wood; the steel cloth: three wires a centimetre, and half their thickness


def rod(bm, radius, length, matrix, segments=20, tip=None, caps=True):
    bmesh.ops.create_cone(bm, cap_ends=caps, segments=segments, radius1=radius, radius2=radius if tip is None else tip, depth=length, matrix=matrix)


def microphone():
    """What hangs in the middle comb: a small wooden frame with steel cloth on both faces, too fine for a bee to get through, and in the
    middle of it a clip-on microphone on its lead. The cloth is a part of its own: its wires are finer than a dot of the baked shadows."""
    x, y, z = REC
    d, s, top = x - 2 * WIRE, SLAT, SLAT + 0.0045  # the upper slat is wider: the name is burnt into it, above the cloth
    parts = [
        plank("mic_up", -d, d, -y, y, z - top, z, 1, 71, 0.0006),
        plank("mic_down", -d, d, -y, y, -z, -z + s, 1, 72, 0.0006),
        plank("mic_l", -d, d, -y, -y + s, -z + s + 0.0001, z - top - 0.0001, 2, 73, 0.0006),
        plank("mic_r", -d, d, y - s, y, -z + s + 0.0001, z - top - 0.0001, 2, 74, 0.0006),
    ]
    at = lambda h: Matrix.Translation((0, 0, h))  # noqa: E731
    bm = bmesh.new()  # the microphone's bright can, 9.7 mm across as the capsules in the shops are
    rod(bm, 0.00485, 0.0085, at(0.0), 32)
    can = obj("mic_can", bm, ("steel",))
    soften(can, 0.0005, 3)
    bm = bmesh.new()  # black: the felt over its mouth, the sleeve of the lead, the lead up to the slat
    rod(bm, 0.0041, 0.0006, at(-0.0045), 28)
    rod(bm, 0.0030, 0.0070, at(0.0077), 20, tip=0.0018)
    rod(bm, 0.0013, z - top - 0.0105, at((z - top + 0.0105) / 2), 12)
    lead = obj("mic_lead", bm, ("mic",), smooth=40)
    parts += [can, lead]

    e, low, high = y - 0.0036, -z + 0.0036, z - 0.0090
    bm = bmesh.new()
    x0, x1, w = d, d + 5 * WIRE, 0.0035
    for face in (1, -1):
        for k in range(int(2 * e / PITCH) + 1):
            across = -int(2 * e / PITCH) * PITCH / 2 + k * PITCH
            rod(bm, WIRE, high - low, Matrix.Translation((face * (d + WIRE), across, (high + low) / 2)), 6, caps=False)
        for k in range(int((high - low) / PITCH) + 1):
            rod(bm, WIRE, 2 * e, Matrix.Translation((face * (d + 3 * WIRE), 0, low + 0.0006 + k * PITCH)) @ Matrix.Rotation(math.pi / 2, 4, "X"), 6, caps=False)
        for a in (-0.032, 0.0, 0.032):  # staples hold it to the wood
            for h in (high - 0.0016, -z + s / 2):
                block(bm, *sorted((face * x0, face * x1)), a - w, a + w, h - 0.00035, h + 0.00035)
            for b in (y - s / 2, -y + s / 2):
                block(bm, *sorted((face * x0, face * x1)), b - 0.00035, b + 0.00035, a - w - 0.003, a + w - 0.003)
    cloth = obj("mic_cloth", bm, ("cloth",), smooth=70)
    for o in [*parts, cloth]:
        move(o, Matrix.Translation((0, 0, REC_Z)))
    rec = join("recorder", parts)
    cloth.name = "recorder_cloth"
    return rec, cloth


def lamp_box():
    """The small box on the outside wall: battery, memory card and the only lamp."""
    bm = bmesh.new()
    rounded(bm, 0.0135, 0.046, 0.032, 0.010)
    a = obj("side_box", bm, ("case",))
    soften(a, 0.003, 4, 40)
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=40,
        radius1=0.0088,
        radius2=0.0088,
        depth=0.0016,
        matrix=Matrix.Translation((0.0138, 0.022, 0.0)) @ Matrix.Rotation(math.pi / 2, 4, "Y"),
    )
    ring = obj("ring", bm, ("steel",))
    soften(ring, 0.0005, 2)
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=36,
        radius1=0.0070,
        radius2=0.0056,
        depth=0.0030,
        matrix=Matrix.Translation((0.0152, 0.022, 0.0)) @ Matrix.Rotation(math.pi / 2, 4, "Y"),
    )
    lens = obj("side_lamp", bm, ("lamp",))
    soften(lens, 0.0009, 3, 30)
    bm = bmesh.new()
    for k in range(5):
        block(bm, 0.01352, 0.01368, -0.031 + 0.006 * k, -0.0285 + 0.006 * k, -0.011, 0.011)
    vents = obj("vents", bm, ("hole",))
    side = join("side_box", [a, ring, vents])
    at = Matrix.Translation((W / 2 + 0.0137, 0.085, BOX_Z + 0.150))
    move(side, at)
    move(lens, at)
    return side, lens


def covers():
    z = TOP_Z
    bm = bmesh.new()
    block(bm, -W / 2, W / 2, -L / 2, L / 2, z + 0.0090, z + 0.0148)
    ply = obj("ply", bm, ("ply", "end"))
    c = bmesh.new()
    bmesh.ops.create_cone(
        c,
        cap_ends=True,
        segments=48,
        radius1=0.018,
        radius2=0.018,
        depth=0.05,
        matrix=Matrix.Translation((0, 0, z + 0.012)) @ Matrix.Diagonal((1, 2.6, 1, 1)),
    )
    cut(ply, obj("hole_c", c))
    soften(ply, 0.0006)
    boards(ply, 1, 71)
    rim = [  # boards that touch reach into each other by a hair: a gap of a hair breaks up into a dotted line from afar
        plank("rim0", -W / 2, -W / 2 + 0.019, -L / 2, L / 2, z + 0.0002, z + 0.0092, 1, 72, 0.0004),
        plank("rim1", W / 2 - 0.019, W / 2, -L / 2, L / 2, z + 0.0002, z + 0.0092, 1, 73, 0.0004),
        plank("rim2", -W / 2 + 0.0188, W / 2 - 0.0188, -L / 2, -L / 2 + 0.019, z + 0.0002, z + 0.0092, 0, 74, 0.0004),
        plank("rim3", -W / 2 + 0.0188, W / 2 - 0.0188, L / 2 - 0.019, L / 2, z + 0.0002, z + 0.0092, 0, 75, 0.0004),
    ]
    inner = join("inner_cover", [ply] + rim)
    w, long, t = W / 2 + 0.023, L / 2 + 0.023, 0.018
    z0, z1 = z - 0.034, z + 0.030
    lid = [
        plank("lid0", -w, -w + t, -long, long, z0, z1, 1, 81, 0.0012),
        plank("lid1", w - t, w, -long, long, z0, z1, 1, 82, 0.0012),
        plank("lid2", -w + t - 0.0002, w - t + 0.0002, -long, -long + t, z0, z1, 0, 83, 0.0012),
        plank("lid3", -w + t - 0.0002, w - t + 0.0002, long - t, long, z0, z1, 0, 84, 0.0012),
        plank("lid4", -w + t, w - t, -long + t, long - t, z + 0.0162, z1 - 0.001, 1, 85, 0.0008),
    ]
    bm = bmesh.new()
    g = 0.0016
    w2, l2 = w + g, long + g
    block(bm, -w2, w2, -l2, l2, z1 - 0.026, z1 + 0.0018)
    sheet = obj("tin", bm, ("tin",))
    soften(sheet, 0.0042, 4, 30)
    bm = bmesh.new()
    bm.from_mesh(sheet.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.9 and f.calc_area() > 0.01], context="FACES")
    bm.to_mesh(sheet.data)
    bm.free()
    m = sheet.modifiers.new("thick", "SOLIDIFY")
    m.thickness, m.offset = 0.0009, -1
    apply(sheet)
    uv = sheet.data.uv_layers.new(name="UVMap") if not sheet.data.uv_layers else sheet.data.uv_layers[0]
    for p in sheet.data.polygons:
        for li in p.loop_indices:
            c = sheet.data.vertices[sheet.data.loops[li].vertex_index].co
            uv.data[li].uv = (c.y + c.z * 0.7, c.x + c.z * 0.7)
    return inner, join("lid", lid), sheet


# ------------------------------------------------------------------ one comb, cell by cell
def cell_shapes(P=5.35e-3):
    """The five things a cell can look like, facing +X, centred at the origin of the comb's surface."""
    import bee as B

    R = P / math.sqrt(3)
    hexa = lambda r, x: [np.array((x, r * math.sin(math.pi / 3 * k), r * math.cos(math.pi / 3 * k))) for k in range(6)]
    wax, mid, deep, out = np.array([0.80, 0.53, 0.20]), np.array([0.52, 0.27, 0.065]), np.array([0.15, 0.062, 0.012]), {}

    def shell(rings, name, centre=None, mats="cells"):
        M = B.Mesh()
        v, c, f = [], [], []
        for pts, col in rings:
            v += pts
            c += [col] * 6
        for i in range(len(rings) - 1):
            for k in range(6):
                f.append((i * 6 + k, i * 6 + (k + 1) % 6, (i + 1) * 6 + (k + 1) % 6, (i + 1) * 6 + k)[::-1])
        if centre is not None:
            v.append(np.array((centre[0], 0, 0)))
            c.append(centre[1])
            e = (len(rings) - 1) * 6
            f += [(len(v) - 1, e + (k + 1) % 6, e + k) for k in range(6)]
        M.add(v, f, np.array(c), 0)
        o = M.object(name, (mats,), smooth=True)
        o.data.set_sharp_from_angle(angle=math.radians(52))
        return o

    out["open"] = shell(
        [
            (hexa(R, -0.0002), wax * 0.80),
            (hexa(R - 0.00018, 0.00012), wax * 1.06),
            (hexa(R - 0.00044, 0.0), wax),
            (hexa(R - 0.00030, -0.0014), mid),
            (hexa(R - 0.00022, -0.0075), deep),
        ],
        "cell_open",
        (-0.0088, deep * 0.7),
    )

    def dome(name, rings, top):
        M = B.Mesh()
        v, c, f = [], [], []
        n = 12
        for r, x, col, square in rings:  # ``square`` 1 follows the hexagon, 0 a circle
            for k in range(n):
                t = math.pi / 6 * k
                edge = r if k % 2 == 0 else r * (math.cos(math.pi / 6) * square + 1 - square)
                q = r * (1 - square) + edge * square
                v.append(np.array((x, q * math.sin(t), q * math.cos(t))))
                c.append(col)
        for i in range(len(rings) - 1):
            for k in range(n):
                f.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k)[::-1])
        v.append(np.array((top[0], 0, 0)))
        c.append(top[1])
        e = (len(rings) - 1) * n
        f += [(len(v) - 1, e + (k + 1) % n, e + k) for k in range(n)]
        M.add(v, f, np.array(c), 0)
        return M.object(name, ("cells",))

    out["brood"] = dome(
        "cell_brood",
        [
            (R, -0.0003, wax * 0.46, 1),
            (R * 0.91, 0.00012, np.array([0.40, 0.205, 0.072]), 0.75),
            (R * 0.70, 0.00078, np.array([0.465, 0.25, 0.095]), 0.2),
            (R * 0.38, 0.00116, np.array([0.51, 0.285, 0.112]), 0),
        ],
        (0.00126, np.array([0.52, 0.295, 0.118])),
    )
    out["honey"] = dome(
        "cell_honey",
        [
            (R, -0.0002, wax * 0.78, 1),
            (R * 0.92, 0.00010, np.array([0.79, 0.60, 0.32]), 0.85),
            (R * 0.66, 0.00040, np.array([0.86, 0.68, 0.40]), 0.3),
            (R * 0.34, 0.00034, np.array([0.88, 0.71, 0.43]), 0),
        ],
        (0.00040, np.array([0.88, 0.72, 0.44])),
    )
    M = B.Mesh()
    v = hexa(R - 0.00030, 0.0) + hexa((R) * 0.55, -0.0003) + [np.array((-0.00036, 0, 0))]
    f = [(k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k)[::-1] for k in range(6)] + [(12, 6 + (k + 1) % 6, 6 + k) for k in range(6)]
    M.add(v, f, (1, 1, 1), 0)
    out["fill"] = M.object("cell_fill", ("cell_fill",))
    M = B.Mesh()
    a = np.linspace(-2.5, 2.2, 12)
    B.tube(M, [(0, 0.00125 * math.cos(t), 0.00125 * math.sin(t)) for t in a], [0.00035] + [0.00068] * 10 + [0.0004], (0.80, 0.74, 0.62), 0, 7)
    out["larva"] = M.object("cell_larva", ("cell_larva",))
    return out


def cell_places(layout, window=None):
    """(x, y, z, kind, random) of every cell on the +X face, in the frame's own metres; the recorder's window is left out."""
    out = []
    for u, v, k, r in layout:
        y, z = u / 1000, COMB_Z + v / 1000
        if window and window[0] < y < window[1] and window[2] < z:
            continue
        out.append((COMB_T / 2 + 0.0009 * (math.sin(21 * y) + math.sin(33 * z)), y, z, int(k), float(r)))
    return out
