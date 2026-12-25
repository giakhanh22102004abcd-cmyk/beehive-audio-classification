"""A worker and a queen honey bee, in millimetres, facing +Y, feet at z = 0. Built from surfaces, tubes and single hairs."""

import math
import bpy
import numpy as np
import hive as h

AMBER, BROWN, DARK, TAN = (
    np.array([0.55, 0.235, 0.045]),
    np.array([0.085, 0.040, 0.016]),
    np.array([0.022, 0.013, 0.008]),
    np.array([0.56, 0.36, 0.15]),
)


class Mesh:
    def __init__(s):
        s.v, s.f, s.c, s.m, s.uv = [], [], [], [], {}

    def add(s, v, f, c, m):
        k = len(s.v)
        s.v += [tuple(p) for p in v]
        c = np.asarray(c, float)
        s.c += [tuple(q) for q in (np.broadcast_to(c, (len(v), 3)) if c.ndim == 1 else c)]
        s.f += [tuple(i + k for i in q) for q in f]
        s.m += [m] * len(f)
        return k

    def object(s, name, mats, smooth=True):
        me = bpy.data.meshes.new(name)
        me.from_pydata(s.v, [], s.f)
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        for m in mats:
            me.materials.append(h.mat(m))
        me.polygons.foreach_set("material_index", s.m)
        me.polygons.foreach_set("use_smooth", [smooth] * len(s.f))
        a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.hstack([np.array(s.c), np.ones((len(s.c), 1))]).astype(np.float32).ravel())
        me.update()
        return o


def lathe(M, path, radii, colour, m, n=20, squash=1.0):
    """Rings along a path. ``colour(t, a)`` paints the ring at t, angle a (0 on top)."""
    path = np.asarray(path, float)
    v, c, f = [], [], []
    for i, (p, r) in enumerate(zip(path, radii)):
        d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        d /= np.linalg.norm(d) + 1e-9
        side = np.array([1.0, 0, 0])
        up = np.cross(side, d)
        up /= np.linalg.norm(up)
        for k in range(n):
            a = 2 * math.pi * k / n
            v.append(p + r * (math.sin(a) * side + squash * math.cos(a) * up))
            c.append(colour(i / (len(path) - 1), a))
    for i in range(len(path) - 1):
        for k in range(n):
            f.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    v += [path[0], path[-1]]
    c += [c[0], c[-1]]
    a, b, e = len(v) - 2, len(v) - 1, (len(path) - 1) * n
    f += [(a, (k + 1) % n, k) for k in range(n)] + [(b, e + k, e + (k + 1) % n) for k in range(n)]
    M.add(v, f, c, m)


def ball(M, centre, radii, colour, m, n=18, rings=12, shape=None):
    v, c, f = [], [], []
    for i in range(rings + 1):
        th = math.pi * i / rings
        for k in range(n):
            a = 2 * math.pi * k / n
            d = np.array([math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th)])
            q = d if shape is None else shape(d)
            v.append(np.array(centre) + q * radii)
            c.append(colour(d) if callable(colour) else colour)
    for i in range(rings):
        for k in range(n):
            f.append((i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n))
    M.add(v, f, c, m)


def tube(M, pts, radii, colour, m, n=7, flat=1.0):
    pts = np.asarray(pts, float)
    v, f = [], []
    ref = np.array([0, 0, 1.0])
    for i, (p, r) in enumerate(zip(pts, radii)):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        d /= np.linalg.norm(d) + 1e-9
        a = np.cross(d, ref)
        a = a / np.linalg.norm(a) if np.linalg.norm(a) > 1e-3 else np.array([1.0, 0, 0])
        b = np.cross(d, a)
        for k in range(n):
            t = 2 * math.pi * k / n
            v.append(p + r * (math.cos(t) * a * flat + math.sin(t) * b))
    for i in range(len(pts) - 1):
        for k in range(n):
            f.append((i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n))
    e = (len(pts) - 1) * n
    f += [tuple(range(n)), tuple(e + k for k in range(n))[::-1]]
    c = colour if callable(colour) is False else [colour(i / (len(pts) - 1)) for i in range(len(pts)) for _ in range(n)]
    M.add(v, f, np.asarray(c), m)


def hairs(M, rng, roots, normals, length, width, lean, colour, m, droop=0.25):
    """Single hairs: a thin blade with one bend, standing off the skin and leaning along ``lean``."""
    v, f, c = [], [], []
    for p, nrm, ln in zip(roots, normals, length):
        d = nrm + lean * 0.55 + rng.normal(0, 0.26, 3)
        d /= np.linalg.norm(d)
        s = np.cross(d, rng.normal(0, 1, 3))
        s /= np.linalg.norm(s) + 1e-9
        mid = p + d * ln * 0.55
        tip = p + d * ln + (lean * 0.6 - np.array([0, 0, 0.5])) * ln * droop
        k = len(v)
        v += [p - s * width, p + s * width, mid - s * width * 0.75, mid + s * width * 0.75, tip]
        f += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 4)]
        q = colour(p) * rng.uniform(0.72, 1.22)
        c += [q * 0.55, q * 0.55, q, q, np.minimum(q * 1.35, 1)]
    M.add(v, f, c, m)


def wing(M, root, back, out, length, breadth, m, uv0, up=0.0, flap=0.0, n=10):
    """A wing blade: a plain sheet whose outline and veins are in its picture. ``uv0`` 0 fore, 1 hind."""
    root, back, out = np.array(root, float), np.array(back, float), np.array(out, float)
    back /= np.linalg.norm(back)
    out = out - back * out.dot(back)
    out /= np.linalg.norm(out)
    nor = np.cross(back, out)
    v, f = [], []
    start = len(M.v)
    for i in range(n + 1):
        for j in range(3):
            t, s = i / n, j / 2
            v.append(root + back * length * t + out * breadth * (s - 0.30) + nor * (0.10 * math.sin(t * 9 + s * 3) * 0.5 + up * t * t))
            M.uv[start + len(v) - 1] = (t, 0.5 * uv0 + 0.5 * s)
    for i in range(n):
        for j in range(2):
            a = i * 3 + j
            f.append((a, a + 3, a + 4, a + 1))
    M.add(v, f, (1, 1, 1), m)


SKIN, EYE, FUR, WING, MARK, POLLEN = range(6)
MATS = ("bee_skin", "bee_eye", "bee_fur", "bee_wing", "bee_mark", "bee_pollen")


def bee(name, queen=False, detail=2, seed=1, pollen=False, flying=False, wings=True):
    """``detail`` 2 for a close look (hairs, segments), 1 for the many, 0 for the far ones."""
    rng = np.random.default_rng(seed)
    M = Mesh()
    up = 2.75 if not flying else 0
    d2 = detail == 2
    n = (9, 13, 26)[detail]
    C = np.array([0, 0, up])
    thorax = np.array([1.95, 2.15, 1.80])
    skin_t = lambda d: BROWN * (0.9 + 0.4 * max(d[2], 0))
    coat = lambda d: (
        np.array([0.30, 0.180, 0.075]) * (0.62 + 0.42 * max(d[2], 0) + 0.34 * math.sin(31 * d[0] + 17 * d[1]) * math.sin(27 * d[1] - 23 * d[2]))
    )
    ball(M, C, thorax * (1 if d2 else 1.10), skin_t if d2 else coat, SKIN if d2 else FUR, n, (6, 9, 16)[detail])
    # the abdomen: six plates, each lying over the next
    segs = 6
    alen = 10.6 if queen else 6.9
    rmax = 1.98 if queen else 2.12
    steps = (1, 3, 7)[detail]
    ts = [(k + j / steps * 0.97) / segs for k in range(segs) for j in range(steps + (1 if d2 else 0))] + [1.0]
    ts = sorted(set(round(t, 4) for t in ts))
    shape = (lambda t: (0.42 + 1.55 * t**0.62) * (1 - t) ** 0.42 * 0.93) if not queen else (lambda t: (0.42 + 1.25 * t**0.5) * (1 - t) ** 0.40 * 0.98)
    drop = 1.0 if not queen else 0.7
    path, rad = [], []
    for t in ts:
        path.append(C + np.array([0, -1.75 - alen * t, -0.15 - drop * t**1.5 * 1.25 - 0.10]))
        k = t * segs
        rad.append(max(0.05, rmax * shape(t) * (1 + (0.030 * ((k % 1) - 0.4) if d2 and 0 < t < 0.99 else 0))))

    def band(t, a):
        k = min(int(t * segs + 1e-6), segs - 1)
        u = t * segs - k
        belly = 0.5 - 0.5 * math.cos(a)
        if queen:
            base = AMBER * 0.62 * (1 - 0.55 * u) + BROWN * 0.35
            edge = 1 - 0.45 * h_smooth(0.72, 0.95, u)
            c = base * edge * (0.9 if k < 4 else 0.66)
        else:
            lead = (0.78, 0.62, 0.48, 0.24, 0.14, 0.08)[k]
            w = h_smooth(lead - 0.10, lead + 0.10, u)
            c = AMBER * (1.0 - 0.10 * k) * (1 - w) + DARK * w
            if k == 0:
                c = c * 0.75
        return c * (1 - 0.25 * belly) + TAN * 0.22 * belly

    lathe(M, path, rad, band, SKIN, n, 0.93)
    path, rad = np.array(path), np.array(rad)
    tube(M, [C + (0, -1.5, 0.1), C + (0, -2.2, -0.05)], [0.55, 0.50], BROWN, SKIN, 8)
    # the head, wide between the eyes and narrow at the mouth
    H = C + np.array([0, 2.75, -0.55])
    face = lambda d: d * np.array([1 - 0.30 * h_smooth(0.15, -1, d[2]), 1, 1])
    ball(M, H, (1.72, 0.86, 1.55), lambda d: DARK * 1.6 + BROWN * 0.5 * max(0, d[1]), SKIN, n, (5, 8, 14)[detail], face)
    for s in (-1, 1):
        ball(M, H + (s * 1.36, -0.02, 0.18), (0.50, 0.74, 1.14), (0.010, 0.007, 0.006), EYE, (7, 10, 18)[detail], (5, 7, 12)[detail])
        if detail:
            a0 = H + np.array([s * 0.36, 0.72, 0.15])
            a1 = a0 + (s * 0.62, 0.55, 0.95)
            a2 = a1 + (s * 0.30, 1.05, -0.35)
            a3 = a2 + (s * 0.22, 0.95, -0.95)
            tube(M, [a0, a0 * 0.5 + a1 * 0.5, a1], [0.13, 0.10, 0.10], DARK * 1.4, SKIN, 6)
            tube(M, [a1, a1 * 0.5 + a2 * 0.5 + (0, 0, 0.08), a2, a3], [0.12, 0.145, 0.145, 0.10], DARK * 1.4 + 0.01, SKIN, 7)
            tube(M, [H + (s * 0.55, 0.42, -1.15), H + (s * 0.30, 0.62, -1.62), H + (s * 0.05, 0.55, -1.88)], [0.26, 0.22, 0.08], BROWN * 1.3, SKIN, 6)
    if d2:
        for x, y, z in ((0, 0.10, 1.50), (-0.30, -0.05, 1.42), (0.30, -0.05, 1.42)):
            ball(M, H + (x, y, z), (0.12, 0.12, 0.10), (0.015, 0.01, 0.01), EYE, 8, 6)
        tube(M, [H + (0, 0.55, -1.5), H + (0, 0.45, -2.1)], [0.22, 0.10], BROWN, SKIN, 7)
    # legs: hip, thigh, shin, foot
    if flying:
        legs = (
            ((0.9, 1.1), (1.5, 1.9, -1.9), (1.2, 0.8, -2.8), (1.1, -0.1, -3.1)),
            ((1.0, 0.0), (2.0, -0.3, -2.1), (1.7, -1.7, -2.9), (1.5, -2.6, -3.2)),
            ((0.9, -1.1), (1.9, -2.3, -1.9), (1.7, -4.1, -2.8), (1.4, -5.3, -3.2)),
        )
    else:
        legs = (
            ((0.95, 1.15), (2.35, 2.25, -0.95), (3.05, 3.25, -2.35), (3.35, 4.25, -2.68)),
            ((1.05, 0.05), (2.95, 0.05, -0.55), (4.15, -0.35, -2.30), (4.85, -0.75, -2.68)),
            ((0.95, -1.15), (2.75, -2.55, -0.45), (3.75, -4.35, -2.05), (4.05, -5.75, -2.66)),
        )
    ln = 1.10 if queen else 1.0
    for s in (-1, 1):
        for q, (hip, knee, ankle, toe) in enumerate(legs):
            first = len(M.v)
            leg_id = 1 + q + (3 if s > 0 else 0)
            j = rng.normal(0, 0.16, 6) if not flying else np.zeros(6)
            a = C + (s * hip[0], hip[1], -1.25)
            b = C + (s * knee[0] * ln, knee[1] * ln + j[0], knee[2])
            c = C + (s * ankle[0] * ln, ankle[1] * ln + j[1], ankle[2])
            e = C + (s * toe[0] * ln, toe[1] * ln + j[1], toe[2])
            w = 1.28 if q == 2 and not queen else 1.0
            col = BROWN * 1.05 if not queen else BROWN * 1.7 + AMBER * 0.12
            nn = (3, 5, 8)[detail]
            if detail == 0:
                tube(M, [a, b, c, e], [0.24, 0.24, 0.18, 0.08], col, SKIN, 3)
                mark(M, first, leg_id, a, e)
                continue
            tube(M, [a, a * 0.5 + b * 0.5 + (0, 0, 0.06), b], [0.22, 0.30, 0.21], col, SKIN, nn)
            tube(M, [b, b * 0.55 + c * 0.45, c * 0.88 + b * 0.12, c], [0.19, 0.25 * w, 0.33 * w, 0.20], col * 0.9, SKIN, nn, 0.62 if q == 2 else 0.85)
            tube(M, [c, c * 0.62 + e * 0.38, c * 0.55 + e * 0.45, e], [0.19 * w, 0.21 * w, 0.10, 0.07], col * 1.1, SKIN, nn)
            if pollen and q == 2:
                ball(
                    M,
                    b * 0.36 + c * 0.64 + (s * 0.26, 0, 0.12),
                    (0.62, 0.95, 0.66),
                    lambda d: np.array([0.78, 0.44, 0.055]) * (0.85 + 0.15 * math.sin(9 * d[0] + 7 * d[1])),
                    POLLEN,
                    (6, 9, 16)[detail],
                    (5, 7, 11)[detail],
                )
            mark(M, first, leg_id, a, e)
    if wings:
        for s in (-1, 1):
            wl = 0.98 if queen else 1.0
            if flying:
                continue
            wing(M, C + (s * 0.95, -0.55, 1.42), (s * 0.30, -1, -0.09), (s, 0.30, -0.10), 9.0 * wl, 3.0, WING, 0, 0.35)
            wing(M, C + (s * 1.0, -0.95, 1.22), (s * 0.40, -1, -0.13), (s, 0.40, -0.10), 6.2 * wl, 2.4, WING, 1, 0.10)
    if queen:
        ball(M, C + (0, 0.05, 1.55), (0.98, 0.98, 0.36), (0.95, 0.66, 0.02), MARK, 26, 10)
    if d2:  # the coat

        def scatter(count, centre, radii, keep):
            out = []
            while len(out) < count:
                d = rng.normal(0, 1, 3)
                d /= np.linalg.norm(d)
                if keep(d):
                    out.append(d)
            d = np.array(out)
            nr = d / np.array(radii)
            nr /= np.linalg.norm(nr, axis=1, keepdims=True)
            return np.array(centre) + d * radii, nr

        cnt = 900 if queen else 2100
        r, q = scatter(cnt, C, thorax, lambda d: d[2] > -0.75 and not (queen and d[2] > 0.72))
        hairs(
            M,
            rng,
            r,
            q,
            rng.uniform(0.42, 0.92, cnt) * (0.62 if queen else 1),
            0.024,
            np.array([0, -0.35, 0.05]),
            lambda p: TAN * (1.0 + 0.10 * p[2] / 3),
            FUR,
        )
        cnt = 480
        r, q = scatter(cnt, H, (1.6, 0.86, 1.5), lambda d: abs(d[0]) < 0.72 and d[1] > -0.5)
        hairs(M, rng, r, q, rng.uniform(0.20, 0.44, cnt), 0.016, np.array([0, 0.1, 0.25]), lambda p: TAN * 0.95, FUR)
        roots, nors, lens = [], [], []
        for _ in range(400 if queen else 1000):  # a pale fringe at the front of each plate, a longer tuft on the first
            k = rng.integers(0, segs - 1)
            t = (k + (rng.uniform(0.02, 0.24) if k else rng.uniform(0.05, 0.7))) / segs
            i = min(np.searchsorted(ts, t), len(ts) - 1)
            a = rng.normal(0, 1.15)
            p = path[i] + rad[i] * np.array([math.sin(a), 0, 0.93 * math.cos(a)])
            roots.append(p)
            nors.append(np.array([math.sin(a), 0, math.cos(a)]))
            lens.append(rng.uniform(0.30, 0.62) if k == 0 else rng.uniform(0.14, 0.30))
        hairs(M, rng, roots, nors, lens, 0.014, np.array([0, -1.5, 0]), lambda p: TAN * 1.05, FUR)
    o = M.object(name, MATS)
    uv = o.data.uv_layers.new(name="UVMap")
    for loop in o.data.loops:
        if loop.vertex_index in M.uv:
            uv.data[loop.index].uv = M.uv[loop.vertex_index]
    return o


def mark(M, first, leg, hip, toe):
    reach = np.linalg.norm((toe - hip)[:2])
    for i in range(first, len(M.v)):
        M.uv[i] = (leg / 8, min(1.0, float(np.linalg.norm((np.array(M.v[i]) - hip)[:2]) / reach)))


def h_smooth(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def wing_picture(path, w=1024, hh=512):
    """Fore wing in the lower half, hind wing in the upper: outline and veins drawn as lines, alpha in the last channel."""
    from PIL import Image, ImageDraw, ImageFilter

    S = 3
    a = np.zeros((hh, w, 4), np.float32)

    def draw(outline, veins, y0, bh):
        W_, H_ = w * S, bh * S
        pt = lambda p: (p[0] * W_, (1 - p[1]) * H_)
        mask = Image.new("L", (W_, H_), 0)
        ImageDraw.Draw(mask).polygon([pt(p) for p in outline], fill=255)
        line = Image.new("L", (W_, H_), 0)
        d = ImageDraw.Draw(line)
        for pts, ww in veins + [(outline + outline[:1], 3.0)]:
            d.line([pt(p) for p in pts], fill=255, width=int(ww * S), joint="curve")
        m = np.asarray(mask.resize((w, bh), Image.LANCZOS), np.float32) / 255
        veins = np.asarray(line.filter(ImageFilter.GaussianBlur(S * 0.6)).resize((w, bh), Image.LANCZOS), np.float32) / 255
        veins = np.clip(veins * 1.3, 0, 1) * m
        yy, xx = np.mgrid[0:bh, 0:w]
        film = 0.5 + 0.5 * np.sin(xx / w * 21 + yy / bh * 9)
        c = np.stack([0.62 + 0.10 * film, 0.56 + 0.06 * film, 0.48 - 0.02 * film], -1)
        a[y0 : y0 + bh, :, :3] = c * (1 - veins[..., None]) + np.array([0.17, 0.085, 0.03]) * veins[..., None]
        a[y0 : y0 + bh, :, 3] = m * (0.20 + 0.72 * veins)

    def curve(p, n=40):  # through the points, smoothly
        from scipy.interpolate import splprep, splev

        t, _ = splprep(np.array(p, float).T, s=0, k=min(3, len(p) - 1))
        return list(zip(*splev(np.linspace(0, 1, n), t)))

    fore = curve(
        [
            (0.0, 0.30),
            (0.10, 0.40),
            (0.35, 0.62),
            (0.62, 0.86),
            (0.84, 0.97),
            (0.97, 0.80),
            (0.995, 0.58),
            (0.90, 0.30),
            (0.66, 0.10),
            (0.36, 0.08),
            (0.12, 0.18),
            (0.0, 0.26),
        ],
        120,
    )
    V = [
        (curve([(0.0, 0.29), (0.30, 0.50), (0.55, 0.74), (0.70, 0.90)]), 5.5),
        (curve([(0.0, 0.27), (0.28, 0.40), (0.50, 0.55), (0.72, 0.66), (0.86, 0.86)]), 4.0),
        (curve([(0.0, 0.25), (0.25, 0.25), (0.50, 0.30), (0.74, 0.40)]), 3.6),
        (curve([(0.0, 0.24), (0.2, 0.15), (0.40, 0.13), (0.60, 0.14)]), 3.0),
        ([(0.30, 0.41), (0.36, 0.26)], 3),
        ([(0.50, 0.55), (0.54, 0.31)], 3),
        ([(0.60, 0.61), (0.70, 0.38)], 3),
        ([(0.44, 0.52), (0.47, 0.64)], 2.6),
        (curve([(0.54, 0.31), (0.66, 0.24), (0.78, 0.26)]), 2.6),
        (curve([(0.70, 0.38), (0.80, 0.42), (0.90, 0.40)]), 2.4),
        (curve([(0.72, 0.66), (0.84, 0.64), (0.95, 0.60)]), 2.6),
        (curve([(0.64, 0.80), (0.72, 0.90), (0.80, 0.94)]), 4.0),
    ]
    hind = curve([(0.0, 0.45), (0.2, 0.62), (0.5, 0.80), (0.78, 0.86), (0.97, 0.66), (0.93, 0.42), (0.68, 0.18), (0.34, 0.12), (0.08, 0.28)], 100)
    U = [
        (curve([(0.0, 0.44), (0.35, 0.60), (0.70, 0.72), (0.90, 0.72)]), 3.6),
        (curve([(0.0, 0.42), (0.35, 0.40), (0.62, 0.44), (0.88, 0.50)]), 3.2),
        (curve([(0.1, 0.34), (0.35, 0.24), (0.6, 0.24)]), 2.8),
        ([(0.46, 0.64), (0.50, 0.42)], 2.6),
    ]
    draw(fore, V, hh // 2, hh // 2)
    draw(hind, U, 0, hh // 2)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    im.save(path)
