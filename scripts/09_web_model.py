"""Write the shipped model as one small file that the browser reads.

    python scripts/09_web_model.py

Reads ``models/nghe_to`` (``gbm.joblib``, ``card.json``) and writes ``web/static/model/nghe-to.bin``
for ``web/static/engine.js``: the same trees, coefficients, scalers and rules, nothing refitted.

Layout: ``NGTO``, the header's length (uint32), a JSON header, then the arrays it lists as
``name: [type, offset, length]``, each starting on a multiple of eight bytes.

Two things are stored more tightly than in Python, neither of which moves an answer:

* scikit-learn and LightGBM ask ``x <= t`` of a 32-bit ``x`` and a 64-bit ``t``. The largest 32-bit
  number that is not above ``t`` splits every 32-bit ``x`` the same way, so that is what is kept.
* a leaf of the forest keeps two of its three shares, in steps of 1/65535; the third is the rest.
"""

from __future__ import annotations

import json
import struct
from pathlib import Path

import joblib
import numpy as np

import _bootstrap  # noqa: F401
from beehive.config import ALARM, NOBEE, QUEEN_STATES, STATE_KEYS
from beehive.explain import groups
from beehive.features import acoustic_names, clip_columns
from beehive.inference import BUNDLE_DIR, NO_MARK_NOTE_VI, RULES, UNSURE_NOTE_VI

OUT = Path(__file__).resolve().parents[1] / "web" / "static" / "model" / "nghe-to.bin"
TYPES = {"f8": "<f8", "f4": "<f4", "i4": "<i4", "u2": "<u2", "i2": "<i2", "u1": "<u1"}
NOISE = "mfcc_mean_0"  # zero by construction: its spread between windows is rounding noise (rule 44)


def floor32(t: np.ndarray) -> np.ndarray:
    """The largest float32 that is not above each float64 threshold."""
    t = np.asarray(t, np.float64)
    out = t.astype(np.float32)
    above = out.astype(np.float64) > t
    out[above] = np.nextafter(out[above], np.float32(-np.inf))
    return out


def forest(model) -> dict[str, np.ndarray]:
    """Every tree of the forest in flat arrays. ``left`` and ``right`` count inside their own tree:
    a node of the tree, or -(leaf + 1). ``node_start`` and ``leaf_start`` say where each tree begins."""
    node_start, leaf_start, feature, threshold, left, right, leaf = [], [], [], [], [], [], []
    n_nodes = n_leaves = 0
    for est in model.estimators_:
        t = est.tree_
        inner = t.children_left >= 0
        number = np.where(inner, np.cumsum(inner) - 1, -np.cumsum(~inner))
        if number[0] != 0:
            raise ValueError("a tree without a single question")
        node_start.append(n_nodes)
        leaf_start.append(n_leaves)
        feature.append(t.feature[inner])
        threshold.append(floor32(t.threshold[inner]))
        left.append(number[t.children_left[inner]])
        right.append(number[t.children_right[inner]])
        value = t.value[~inner, 0, :]
        leaf.append(np.round(value[:, 1:3] / value.sum(axis=1, keepdims=True) * 65535))
        n_nodes += int(inner.sum())
        n_leaves += int((~inner).sum())
    return {"node_start": np.array(node_start, np.int32), "leaf_start": np.array(leaf_start, np.int32),
            "feature": np.concatenate(feature).astype(np.uint16), "threshold": np.concatenate(threshold),
            "left": np.concatenate(left).astype(np.int16), "right": np.concatenate(right).astype(np.int16),
            "leaf": np.concatenate(leaf).astype(np.uint16).ravel()}


def boosted(model) -> dict[str, np.ndarray]:
    """The LightGBM trees of the bee gate, in the same form."""
    root: list[int] = []
    feature: list[int] = []
    threshold: list[float] = []
    left: list[int] = []
    right: list[int] = []
    value: list[float] = []

    def add(node: dict) -> int:
        if "leaf_value" in node:
            value.append(node["leaf_value"])
            return -len(value)
        if node["decision_type"] != "<=":
            raise ValueError(f"unexpected split {node['decision_type']!r}")
        at = len(feature)
        feature.append(node["split_feature"])
        threshold.append(node["threshold"])
        left.append(0)
        right.append(0)
        left[at] = add(node["left_child"])
        right[at] = add(node["right_child"])
        return at

    dump = model.booster_.dump_model()
    if not dump["objective"].startswith("binary"):
        raise ValueError(f"unexpected objective {dump['objective']!r}")
    for tree in dump["tree_info"]:
        root.append(add(tree["tree_structure"]))
    return {"bee_root": np.array(root, np.int16), "bee_feature": np.array(feature, np.uint16), "bee_threshold": floor32(np.array(threshold)),
            "bee_left": np.array(left, np.int16), "bee_right": np.array(right, np.int16), "bee_value": np.array(value, np.float64)}


def pack(head: dict, arrays: dict[str, np.ndarray]) -> bytes:
    short = {np.dtype(v): k for k, v in TYPES.items()}
    index, body, at = {}, [], 0
    for name, a in arrays.items():
        a = np.ascontiguousarray(a)
        raw = a.astype(TYPES[short[a.dtype]]).tobytes()
        index[name] = [short[a.dtype], at, int(a.size)]
        pad = -len(raw) % 8
        body.append(raw + b"\0" * pad)
        at += len(raw) + pad
    text = json.dumps({**head, "arrays": index}, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
    text += b" " * (-len(text) % 8)
    return b"NGTO" + struct.pack("<I", len(text)) + text + b"".join(body)


def build() -> bytes:
    from matplotlib import colormaps

    card = json.loads((BUNDLE_DIR / "card.json").read_text(encoding="utf-8"))
    bundle = joblib.load(BUNDLE_DIR / "gbm.joblib")
    if bundle["unit"] != "clip" or bundle["family"] != "motion":
        raise SystemExit("engine.js reads a one-minute 'motion' model only")
    state, bee = bundle["state"], bundle["bee"]
    vote = state.named_steps["clf"]
    linear, trees = vote.estimators_
    if vote.voting != "soft" or vote.weights is not None or list(vote.classes_) != [0, 1, 2]:
        raise SystemExit("engine.js expects two members with one equal vote each on the three states")
    columns = clip_columns(bundle["family"])
    names = acoustic_names()
    arrays = {
        "columns": columns.astype(np.uint16),
        "median": state.named_steps["impute"].statistics_.astype(np.float64), "mean": state.named_steps["scale"].mean_.astype(np.float64),
        "scale": state.named_steps["scale"].scale_.astype(np.float64),
        "coef": linear.coef_.astype(np.float64).ravel(), "intercept": linear.intercept_.astype(np.float64), **forest(trees),
        "bee_median": bee.named_steps["impute"].statistics_.astype(np.float64), "bee_mean": bee.named_steps["scale"].mean_.astype(np.float64),
        "bee_scale": bee.named_steps["scale"].scale_.astype(np.float64), **boosted(bee.named_steps["clf"]),
        "magma": np.round(colormaps["magma"](np.arange(256))[:, :3] * 255).astype(np.uint8).ravel(),
    }
    head = {
        "format": 1, "model": card["public"]["name"], "version": card["public"]["version"], "states_order": list(STATE_KEYS),
        "forest_trees": len(trees.estimators_), "bee_trees": int(bee.named_steps["clf"].booster_.num_trees()),
        "noise_columns": [int(i) for i, c in enumerate(columns) if c == len(names) + names.index(NOISE)],
        "groups": groups(bundle["family"]).tolist(),   # which band of the sound each column belongs to: for the reason of an answer
        "rules": {**RULES, **card["rules"]},
        "states": {s.key: {"label": s.label_vi, "meaning": s.meaning_vi, "action": s.action_vi} for s in (*QUEEN_STATES, ALARM, NOBEE)},
        "notes": {"unsure": UNSURE_NOTE_VI, "no_mark": NO_MARK_NOTE_VI},
    }
    return pack(head, arrays)


def main() -> None:
    data = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(data)
    print(f"wrote {OUT} ({len(data) / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
