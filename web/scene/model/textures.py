"""Every picture the 3D hive is painted with, made from noise and geometry: no photograph, no download."""

import numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

OUT = Path(__file__).resolve().parents[1] / "work" / "tex"
OUT.mkdir(parents=True, exist_ok=True)


def noise(shape, cells, seed, octaves=1, gain=0.5):
    """Smooth noise in -1..1 that tiles; ``cells`` waves down and across."""
    rng = np.random.default_rng(seed)
    h, w = shape
    out = np.zeros(shape)
    amp, total = 1.0, 0.0
    cy, cx = cells
    for o in range(octaves):
        g = rng.uniform(-1, 1, (max(1, round(cy)), max(1, round(cx))))
        yy, xx = np.meshgrid(np.arange(h) / h * g.shape[0], np.arange(w) / w * g.shape[1], indexing="ij")
        out += amp * map_coordinates(g, [yy, xx], order=3, mode="grid-wrap")
        total += amp
        amp *= gain
        cy, cx = cy * 2, cx * 2
    return np.clip(out / total * 1.35, -1, 1)


def normal_map(height, strength):
    """Tangent-space normals (+Y up, as glTF wants) of a height in pixels."""
    dy, dx = np.gradient(np.pad(height, 2, mode="wrap"))
    dy, dx = dy[2:-2, 2:-2] * strength, dx[2:-2, 2:-2] * strength
    n = np.dstack([-dx, dy, np.ones_like(dx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5


def save(name, a):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(OUT / f"{name}.png")


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- pine boards, grain along x: 1 m x 0.5 m, four different boards one under the other
def wood(h=1024, w=2048):
    col, hei, rou = np.zeros((h, w, 3)), np.zeros((h, w)), np.zeros((h, w))
    n = 4
    bh = h // n
    light, dark = np.array([0.845, 0.665, 0.44]), np.array([0.60, 0.375, 0.19])
    for b in range(n):
        s = 100 + b * 17
        rng = np.random.default_rng(s)
        y, x = np.meshgrid(np.linspace(0, 0.125, bh), np.linspace(0, 1, w, endpoint=False), indexing="ij")
        pith = rng.uniform(0.02, 0.105) + 0.012 * noise((bh, w), (1, 3), s + 1)
        depth = rng.uniform(0.012, 0.05) + 0.018 * noise((bh, w), (1, 2), s + 2) + 0.004 * noise((bh, w), (3, 6), s + 3, 2)
        r = np.sqrt((y - pith) ** 2 + depth**2) + 0.0010 * noise((bh, w), (6, 14), s + 4, 2)
        for _ in range(rng.integers(0, 3)):  # knots push the rings aside
            kx, ky, kr = rng.uniform(0.08, 0.92), rng.uniform(0.02, 0.105), rng.uniform(0.004, 0.009)
            d = np.sqrt(((x - kx) * 0.55) ** 2 + (y - ky) ** 2)
            r += 0.010 * np.exp(-((d / (kr * 2.2)) ** 2))
        ring = (r / rng.uniform(0.0038, 0.0052)) % 1.0
        late = smooth(0.25, 0.86, ring) * (1 - smooth(0.90, 0.995, ring))
        late *= 0.72 + 0.28 * noise((bh, w), (2, 5), s + 5, 2)
        fib = noise((bh, w), (150, 9), s + 6, 2)
        fine = noise((bh, w), (250, 40), s + 7)
        tone = 0.5 + 0.5 * noise((bh, w), (1, 2), s + 8, 2)
        c = light * (1 - late[..., None] * 0.78) + dark * (late[..., None] * 0.78)
        c *= (0.93 + 0.10 * tone + 0.045 * fib + 0.02 * fine)[..., None] * rng.uniform(0.94, 1.04)
        pores = smooth(0.55, 0.95, noise((bh, w), (120, 26), s + 9))
        c *= (1 - 0.16 * pores)[..., None]
        rng2 = np.random.default_rng(s + 40)
        for _ in range(rng2.integers(0, 2)):
            kx, ky, kr = rng2.uniform(0.1, 0.9), rng2.uniform(0.025, 0.1), rng2.uniform(0.004, 0.0075)
            d = np.sqrt(((x - kx) * 0.62) ** 2 + (y - ky) ** 2) * (1 + 0.10 * noise((bh, w), (8, 40), s + 41))
            k = 1 - smooth(kr * 0.82, kr * 1.12, d)
            kc = np.array([0.36, 0.19, 0.09]) * (0.86 + 0.24 * np.cos(d / kr * 16))[..., None]
            c = c * (1 - k[..., None]) + kc * k[..., None]
        col[b * bh : (b + 1) * bh] = c
        hei[b * bh : (b + 1) * bh] = -0.55 * late + 0.30 * fib - 0.7 * pores + 0.12 * fine
        rou[b * bh : (b + 1) * bh] = 0.60 + 0.10 * late + 0.08 * fib
    save("wood_color", col)
    save("wood_normal", normal_map(gaussian_filter(hei, 0.6), 0.55))


def endgrain(n=512):
    y, x = np.meshgrid(np.linspace(0, 0.06, n), np.linspace(0, 0.06, n), indexing="ij")
    r = np.sqrt((x - 0.012) ** 2 + (y + 0.055) ** 2) + 0.0006 * noise((n, n), (4, 4), 5, 3)
    ring = (r / 0.0040) % 1
    late = smooth(0.3, 0.86, ring) * (1 - smooth(0.9, 1, ring))
    ray = noise((n, n), (6, 160), 8)
    sp = noise((n, n), (150, 150), 9)
    c = np.array([0.70, 0.50, 0.30]) * (1 - 0.6 * late[..., None]) + np.array([0.42, 0.25, 0.12]) * 0.6 * late[..., None]
    c *= (0.90 + 0.05 * ray + 0.08 * sp)[..., None]
    save("end_color", c)


# ---------------------------------------------------------------- the comb of one deep frame, cell by cell
PITCH, CW, CH = 5.35, 428.0, 200.0  # mm


def layout(seed=3, kind="brood"):
    """Centres (mm, from the comb's middle) and what each cell holds: 0 empty, 1 capped brood, 2 capped honey, 3 open honey, 4 pollen, 5 larva."""
    rng = np.random.default_rng(seed)
    rows = int(CH / (PITCH * 0.866))
    cells = []
    for j in range(rows):
        y = CH / 2 - PITCH * 0.6 - j * PITCH * 0.866
        for i in range(int(CW / PITCH) - (j % 2)):
            x = -CW / 2 + PITCH * (0.62 + i + 0.5 * (j % 2))
            u, v = x / (CW / 2), y / (CH / 2)
            wob = 0.06 * np.sin(5.1 * u + seed) + 0.05 * np.sin(9.7 * u + 1.7 * seed) + rng.normal(0, 0.035)
            e = np.hypot(u / (0.80 + wob), (v + 0.20) / (0.90 + wob))  # the brood nest: an oval low in the middle
            if kind == "honey":
                k = 2 if v > -0.35 + 1.6 * wob + 0.25 * abs(u) else 3 if v > -0.75 + wob else 0
            elif e < 0.80:
                k = 1 if rng.random() > 0.085 else (0 if rng.random() < 0.6 else 5)
            elif e < 0.91:
                k = 5 if rng.random() < 0.38 else 0
            elif e < 1.10:
                k = 4 if rng.random() < 0.72 else 0
            elif v > 0.05 + 0.12 * abs(u):
                k = 2 if rng.random() > 0.05 else 3
            else:
                k = 3 if rng.random() < 0.62 else 0
            cells.append((x, y, k, rng.random()))
    return np.array(cells)


def comb(name, cells, w=2048, h=957):
    """Colour, normals and roughness of a comb seen straight on, from the same cells as the 3D one."""
    sx, sy = w / CW, h / CH
    Y, X = np.meshgrid((np.arange(h) + 0.5) / sy, (np.arange(w) + 0.5) / sx, indexing="ij")
    X = X - CW / 2
    Y = CH / 2 - Y
    from scipy.spatial import cKDTree

    d, i = cKDTree(cells[:, :2]).query(np.dstack([X, Y]).reshape(-1, 2), k=1)
    i = i.reshape(h, w)
    dx, dy = X - cells[i, 0], Y - cells[i, 1]
    ax, ay = np.abs(dx), np.abs(dy)
    hexd = np.maximum(ax, ax * 0.5 + ay * 0.866) / (PITCH / 2)  # 0 centre, 1 the shared wall
    k, rnd = cells[i, 2].astype(int), cells[i, 3]
    wall = smooth(0.80, 0.93, hexd)
    rad = np.hypot(dx, dy) / (PITCH / 2)
    n1, n2 = noise((h, w), (4, 9), 21, 3), noise((h, w), (90, 190), 22, 2)
    shade = np.clip(0.5 + 0.55 * (dy / PITCH), 0, 1)
    wax = np.array([0.80, 0.58, 0.27]) * (0.86 + 0.18 * n1 + 0.05 * n2)[..., None]
    col = np.zeros((h, w, 3))
    hei = np.zeros((h, w))
    rou = np.full((h, w), 0.5)

    def put(m, c, z, r):
        col[m] = (c if np.ndim(c) == 3 else np.broadcast_to(c, (h, w, 3)))[m]
        hei[m] = np.broadcast_to(z, (h, w))[m]
        rou[m] = np.broadcast_to(r, (h, w))[m]

    deep = np.array([0.30, 0.165, 0.05]) * (0.55 + 0.75 * shade)[..., None]
    put(k == 0, deep, -1.0, 0.55)
    dome = np.sqrt(np.clip(1 - (rad * 0.86) ** 2, 0, 1))
    brood = np.array([0.66, 0.43, 0.20]) * (0.80 + 0.22 * dome + 0.10 * (rnd - 0.5) + 0.05 * n2)[..., None]
    put(k == 1, brood, 0.12 + 0.42 * dome, 0.78)
    cap = np.array([0.93, 0.80, 0.54]) * (0.88 + 0.10 * dome + 0.10 * (rnd - 0.5) + 0.05 * n2)[..., None]
    put(k == 2, cap, 0.02 + 0.16 * dome + 0.10 * n2, 0.46)
    glint = np.exp(-(((dx + 0.8) ** 2 + (dy - 0.9) ** 2) / 0.35))
    honey = np.array([0.72, 0.36, 0.05]) * (0.62 + 0.5 * shade)[..., None] + glint[..., None] * 0.22
    put(k == 3, honey, -0.42, 0.12)
    tint = np.stack([0.80 - 0.22 * (rnd > 0.8), 0.54 - 0.16 * (rnd > 0.6) - 0.10 * (rnd > 0.8), 0.16 - 0.02 * (rnd > 0.6)], -1)
    put(k == 4, tint * (0.72 + 0.28 * shade + 0.10 * n2)[..., None], -0.45, 0.8)
    a = np.arctan2(dy, dx)
    ringd = np.abs(rad - 0.46)
    worm = (1 - smooth(0.16, 0.24, ringd)) * (np.abs(a - 0.6) > 0.5)
    larva = deep * (1 - worm[..., None]) + np.array([0.86, 0.80, 0.68]) * worm[..., None]
    put(k == 5, larva, -0.95 + 0.45 * worm, 0.4)
    open_ = np.isin(k, (0, 3, 4, 5))
    w3 = np.where(open_, wall, wall * 0.75)[..., None]
    col = col * (1 - w3) + wax * w3
    hei = hei * (1 - wall) + 0.0 * wall + 0.05 * wall
    rou = rou * (1 - wall) + 0.45 * wall
    col *= (1 - 0.30 * smooth(0.55, 0.82, hexd) * (1 - wall) * open_)[..., None]
    save(name + "_color", col)
    save(name + "_normal", normal_map(gaussian_filter(hei, 0.9) * 6.0, 0.8))


if __name__ == "__main__":
    wood()
    endgrain()
    cells = layout(3, "brood")
    np.save(OUT / "brood.npy", cells)
    comb("brood", cells)
