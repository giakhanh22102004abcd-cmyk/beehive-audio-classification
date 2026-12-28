"""The keeper's hands: a gloved right hand with its canvas sleeve, on the same twenty-five joints as the model it is made from.

The bare hand is the generic hand of the WebXR input profiles (hand/LICENSE.txt, MIT). Here it is put into leather: a skin of its own thickness over it, a sleeve
from the wrist on with its elastic and its folds, colours, and soft shadows between the fingers. Where the glove is sewn and where it creases is written beside
every vertex, for the shader to draw. The left hand is the same one in the mirror (src/hive/hands.js).
"""

import json
import struct
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "work" / "out"
LEATHER, WORN, CANVAS, BAND = (np.array(c) for c in ((0.60, 0.42, 0.20), (0.40, 0.27, 0.13), (0.72, 0.68, 0.58), (0.50, 0.45, 0.36)))   # linear light


def read(path: Path):
    """The parts of a binary glTF file that a skinned mesh needs."""
    raw = path.read_bytes()
    size = struct.unpack("<I", raw[12:16])[0]
    doc, blob = json.loads(raw[20:20 + size]), raw[28 + size:]
    kind, wide = {5121: np.uint8, 5123: np.uint16, 5126: np.float32}, {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}

    def array(i: int) -> np.ndarray:
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        n = wide[a["type"]]
        return np.frombuffer(blob, kind[a["componentType"]], a["count"] * n, start).reshape(-1, n)
    prim = doc["meshes"][0]["primitives"][0]
    got = {k: array(i) for k, i in prim["attributes"].items()}
    return doc, got, array(prim["indices"]).reshape(-1, 3).astype(int), array(doc["skins"][0]["inverseBindMatrices"])


def weld(p: np.ndarray, f: np.ndarray):
    """One vertex for all that stand at the same place: the seams of its picture are of no use here, and they would open when the skin grows."""
    key = np.round(p / 1e-6).astype(np.int64)
    _, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return first, back.reshape(-1)[f]


def normals(p: np.ndarray, f: np.ndarray) -> np.ndarray:
    n = np.zeros_like(p)
    c = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
    for k in range(3):
        np.add.at(n, f[:, k], c)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


def finer(p: np.ndarray, f: np.ndarray, *rest: np.ndarray):
    """One step of Loop's subdivision: four faces for each, so that a finger seen from close by is round. What else is known of the vertices goes along."""
    n = len(p)
    e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
    far = np.concatenate([f[:, 2], f[:, 0], f[:, 1]])   # the corner across from each edge
    edges, back, sides = np.unique(e, axis=0, return_inverse=True, return_counts=True)
    back = back.reshape(-1)
    beside, ends = np.zeros((n, n), bool), np.zeros(n, bool)
    beside[edges[:, 0], edges[:, 1]] = beside[edges[:, 1], edges[:, 0]] = True
    ends[edges[sides == 1]] = True   # where the skin is open, at the wrist
    k = beside.sum(axis=1)
    pull = np.where(k == 3, 3 / 16, 3 / (8 * np.maximum(k, 1)))

    def step(a: np.ndarray) -> np.ndarray:
        old = np.where(ends[:, None], a, (1 - k * pull)[:, None] * a + pull[:, None] * (beside.astype(float) @ a))
        across = np.zeros((len(edges), a.shape[1]))
        np.add.at(across, back, a[far])
        mid = a[edges].sum(axis=1)
        return np.vstack([old, np.where((sides == 2)[:, None], 3 / 8 * mid + across / 8, mid / 2)])
    held = p.copy()
    for _ in range(3):   # the step draws everything in a little: begin that much further out, so that the glove keeps its size
        held += 0.8 * (p - step(held)[:n])
    m = n + back.reshape(3, -1)
    a, b, c = f.T
    g = np.vstack([np.column_stack(t) for t in ((a, m[0], m[2]), (b, m[1], m[0]), (c, m[2], m[1]), (m[0], m[1], m[2]))])
    return step(held), g, *(step(x) for x in rest)


def sewn(p: np.ndarray, w: np.ndarray, doc: dict, names: list[str]) -> np.ndarray:
    """Beside each vertex: how far it lies above the seam that runs around the hand between its back and its palm, and how far from the nearest bend of a finger.
    Both 0 to 1: twenty millimetres either side of the seam, ten from the bend."""
    height, bend = np.zeros(len(p)), np.full(len(p), 1.0)
    for j, i in enumerate(doc["skins"][0]["joints"]):
        a, b, c, d = doc["nodes"][i].get("rotation", [0, 0, 0, 1])
        up = np.array([2 * (a * b - c * d), 1 - 2 * (a * a + c * c), 2 * (b * c + a * d)])
        along = np.array([2 * (a * c + b * d), 2 * (b * c - a * d), 1 - 2 * (a * a + b * b)])
        q = p - np.array(doc["nodes"][i].get("translation", [0, 0, 0]))
        height += w[:, j] * (q @ up)
        if names[j].endswith(("intermediate", "distal")):
            near = np.linalg.norm(q - np.outer(q @ along, along), axis=1) < 0.017   # of this finger, not of the next one
            bend = np.where(near, np.minimum(bend, np.abs(q @ along)), bend)
    return np.column_stack([np.clip(0.5 + height / 0.04, 0, 1), np.clip(bend / 0.01, 0, 1)])


def sleeve(rings: int = 26, sides: int = 40):
    """From just behind the thumb to near the elbow: an elastic band, then canvas that hangs in folds and widens."""
    r = np.random.default_rng(4)
    phase = r.random((6, 2)) * 2 * np.pi
    v, c, a = [], [], []
    for i in range(rings):
        t = i / (rings - 1)
        y = 0.043 + 0.265 * t ** 1.25
        mid = np.array([0.0345 + 0.004 * np.sin(2.2 * t), y, 0.0108 + 0.018 * t])   # the arm leans away from the thumb a little
        half = np.array([0.0258, 0.0352]) + np.array([0.021, 0.017]) * (1 - (1 - t) ** 2.2)
        band = np.exp(-(((y - 0.049) / 0.0062) ** 2))
        for k in range(sides):
            g = 2 * np.pi * k / sides
            fold = sum(np.sin(n * g + phase[j, 0] + 5 * t * np.cos(phase[j, 1])) / n for j, n in enumerate((3, 5, 7, 9))) * 0.0032 * np.clip((y - 0.056) / 0.05, 0, 1)
            ring = 0.0016 * np.sin(150 * y + 1.4 * np.sin(2 * g + 1)) * np.exp(-(((y - 0.085) / 0.04) ** 2)) * np.clip((y - 0.058) / 0.012, 0, 1)
            gather = 0.0007 * np.sin(26 * g) * band
            grow = fold + ring + gather + 0.0012 * band
            v.append(mid + np.array([(half[0] + grow) * np.cos(g), 0, (half[1] + grow) * np.sin(g)]))
            c.append(CANVAS * (1 - band) + BAND * band)
            a.append(1 - np.clip((t - 0.42) / 0.56, 0, 1) ** 1.3)   # it fades out: nobody needs to see where the keeper stands
    f = [(i * sides + k, (i + 1) * sides + k, (i + 1) * sides + (k + 1) % sides) for i in range(rings - 1) for k in range(sides)]
    f += [(i * sides + k, (i + 1) * sides + (k + 1) % sides, i * sides + (k + 1) % sides) for i in range(rings - 1) for k in range(sides)]
    return np.array(v), np.array(f), np.array(c), np.array(a)


def shade(p: np.ndarray, n: np.ndarray, f: np.ndarray, rays: int = 64, far: float = 0.05) -> np.ndarray:
    """How much of the sky each place sees, 0 to 1, the hand held open."""
    k = np.arange(rays) + 0.5
    up, turn = np.sqrt(1 - k / rays), np.pi * (1 + 5 ** 0.5) * k
    out = np.zeros(len(p))
    v0, e1, e2 = p[f[:, 0]], p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]
    for i, (o, m) in enumerate(zip(p, n)):
        if not m.any():
            continue
        s = np.cross(m, [0, 0, 1.0] if abs(m[2]) < 0.9 else [1.0, 0, 0])
        s /= np.linalg.norm(s)
        d = (np.sqrt(1 - up ** 2) * np.cos(turn))[:, None] * s + (np.sqrt(1 - up ** 2) * np.sin(turn))[:, None] * np.cross(m, s) + up[:, None] * m
        h = np.cross(d[:, None], e2[None])
        det = np.einsum("rti,ti->rt", h, e1)
        ok = np.abs(det) > 1e-12
        inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
        t0 = (o + m * 4e-4) - v0
        u = np.einsum("rti,ti->rt", h, t0) * inv
        q = np.cross(t0, e1)
        v = np.einsum("ri,ti->rt", d, q) * inv
        t = np.einsum("ti,ti->t", q, e2)[None] * inv
        hit = np.where(ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-5) & (t < far), t, far).min(axis=1)
        out[i] = np.mean(np.clip(hit / far, 0, 1) ** 0.6)
    return out


def main() -> None:
    doc, got, f, _ = read(HERE / "hand" / "generic-hand-right.glb")
    first, f = weld(got["POSITION"].astype(float), f)
    p, joints, weights = got["POSITION"][first].astype(float), got["JOINTS_0"][first], got["WEIGHTS_0"][first].astype(float)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
    n = normals(p, f)
    names = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
    wrist = names.index("wrist")
    tip = np.array([name.endswith(("tip", "distal")) for name in names])
    end = (weights * tip[joints]).sum(axis=1)
    p = p + n * (0.0013 + 0.0011 * end)[:, None]
    colour = LEATHER * (1 - 0.55 * end[:, None]) + WORN * (0.55 * end[:, None])   # the ends of the fingers have touched wax and glue for years
    palm = np.clip(-n[:, 0], 0, 1) * np.clip((0.03 - p[:, 1]) / 0.05, 0, 1)
    colour = colour * (1 - 0.28 * palm[:, None]) + WORN * (0.28 * palm[:, None])

    sv, sf, sc, sa = sleeve()
    sky = shade(np.vstack([p, sv]), np.vstack([normals(p, f), normals(sv, sf)]), np.vstack([f, sf + len(p)]))
    dense = np.zeros((len(p), len(names)))
    np.add.at(dense, (np.repeat(np.arange(len(p)), 4), joints.reshape(-1)), weights.reshape(-1))
    p, f, colour, light, dense = finer(p, f, colour, sky[: len(p), None], dense)
    joints = np.argsort(-dense, axis=1)[:, :4]
    weights = np.take_along_axis(dense, joints, axis=1)
    weights /= weights.sum(axis=1, keepdims=True)
    seam = sewn(p, dense / dense.sum(axis=1, keepdims=True), doc, names)

    under = p[:, 1] > 0.05   # what the sleeve hides is left out
    f = f[~under[f].all(axis=1)]
    at = len(p)
    n = np.vstack([normals(p, f), normals(sv, sf)])
    p, f = np.vstack([p, sv]), np.vstack([f, sf + at])
    colour, alpha = np.vstack([colour, sc]), np.concatenate([np.ones(at), sa])
    seam = np.vstack([seam, np.ones((len(sv), 2))])
    joints = np.vstack([joints, np.tile([wrist, 0, 0, 0], (len(sv), 1))]).astype(np.uint8)
    weights = np.vstack([weights, np.tile([1.0, 0, 0, 0], (len(sv), 1))])
    colour = colour * (0.25 + 0.75 * np.concatenate([light[:, 0], sky[-len(sv):]]))[:, None]
    used = np.unique(f)
    new = np.full(len(p), -1)
    new[used] = np.arange(len(used))
    write(OUT / "hands_raw.glb", doc, p[used], n[used], np.hstack([colour, alpha[:, None]])[used], seam[used], joints[used], weights[used], new[f], names)
    print(f"hand: {len(used)} vertices, {len(f)} triangles")


def write(path: Path, doc: dict, p, n, colour, seam, joints, weights, f, names) -> None:
    """A glTF file of its own: the joints stand where they stood, each on its own, as in the file they come from."""
    nodes = [{"name": x, **{k: doc["nodes"][i][k] for k in ("translation", "rotation") if k in doc["nodes"][i]}} for x, i in zip(names, doc["skins"][0]["joints"])]
    inverse = []
    for x in nodes:
        a, b, c, w = x.get("rotation", [0, 0, 0, 1])
        r = np.array([[1 - 2 * (b * b + c * c), 2 * (a * b - c * w), 2 * (a * c + b * w)], [2 * (a * b + c * w), 1 - 2 * (a * a + c * c), 2 * (b * c - a * w)],
                      [2 * (a * c - b * w), 2 * (b * c + a * w), 1 - 2 * (a * a + b * b)]])
        m = np.eye(4)
        m[:3, :3], m[:3, 3] = r.T, -r.T @ np.array(x.get("translation", [0, 0, 0]))
        inverse.append(m.T)
    parts = [(p.astype("<f4"), 5126, "VEC3", 34962), (n.astype("<f4"), 5126, "VEC3", 34962), ((np.clip(colour, 0, 1) * 65535).round().astype("<u2"), 5123, "VEC4", 34962),
             (seam.astype("<f4"), 5126, "VEC2", 34962), (joints.astype("u1"), 5121, "VEC4", 34962), ((weights / weights.sum(axis=1, keepdims=True)).astype("<f4"), 5126, "VEC4", 34962),
             (f.astype("<u2").reshape(-1, 1), 5123, "SCALAR", 34963), (np.array(inverse, "<f4").reshape(-1, 16), 5126, "MAT4", None)]
    blob, views, accessors = b"", [], []
    for a, kind, shape, target in parts:
        blob += b"\0" * (-len(blob) % 4)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": a.nbytes, **({"target": target} if target else {})})
        accessors.append({"bufferView": len(views) - 1, "componentType": kind, "count": len(a), "type": shape, **({"normalized": True} if kind == 5123 and shape == "VEC4" else {}),
                          **({"min": a.min(axis=0).tolist(), "max": a.max(axis=0).tolist()} if len(accessors) == 0 else {})})
        blob += a.tobytes()
    k = len(nodes)
    gltf = {"asset": {"version": "2.0", "generator": "web/scene/model/hands.py", "copyright": "hand: Amazon (WebXR input profiles), MIT"}, "scene": 0,
            "scenes": [{"nodes": [k + 1]}], "nodes": [*nodes, {"name": "hand", "mesh": 0, "skin": 0}, {"name": "arm", "children": list(range(k + 1))}],
            "materials": [{"name": "glove", "alphaMode": "BLEND", "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 0.8}}],
            "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2, "TEXCOORD_0": 3, "JOINTS_0": 4, "WEIGHTS_0": 5}, "indices": 6, "material": 0}]}],
            "skins": [{"joints": list(range(k)), "inverseBindMatrices": 7}], "buffers": [{"byteLength": len(blob)}], "bufferViews": views, "accessors": accessors}
    text = json.dumps(gltf, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    blob += b"\0" * (-len(blob) % 4)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)) + struct.pack("<II", len(text), 0x4E4F534A) + text + struct.pack("<II", len(blob), 0x004E4942) + blob)


if __name__ == "__main__":
    main()
