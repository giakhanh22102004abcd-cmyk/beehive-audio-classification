"""The end-to-end network under the two hard splits, then the final fit.

    python scripts/04_deep.py hive       # leave one hive out: 4 trainings
    python scripts/04_deep.py cohort     # leave one cohort out: 2 trainings
    python scripts/04_deep.py device     # leave one recorder out: 2 trainings
    python scripts/04_deep.py nuhive     # hold out one NU-Hive hive at a time: is "no bees" heard
                                         # in a hive, with a microphone, the network never met?
    python scripts/04_deep.py final      # train on every hive and save the deployed weights

    --audio-only    no sensor branch at all
    --no-nuhive     SBCM hives only (by default NU-Hive windows join the training set: they
                    teach the "no bees" head and add two more hives to the queen-state head)

The recipe is fixed before any fold runs and is the same everywhere; the held-out hive is
scored once, with the last weights. A network with the sensor branch is scored twice on the
same weights: with the sensor readings, and with them withheld (sound only).
"""

from __future__ import annotations

import argparse
import json
import time

import numpy as np
import pandas as pd

import _bootstrap  # noqa: F401
from beehive.config import DATA_DIR, MODELS_DIR, PREDICTIONS_DIR, TABLES_DIR, ensure_dirs
from beehive.deep import BACKBONE, DeepSettings, predict_network, train_network
from beehive.env import INSTANT
from beehive.experiment import load_data, per_recording, score_recordings

NUHIVE_WEIGHT = 0.5


def nuhive_check(data, table, env_values, sbcm, weight, settings, device, name) -> None:
    """Train on the four SBCM hives plus one NU-Hive hive, test on the other NU-Hive hive."""
    import torch
    from sklearn.metrics import balanced_accuracy_score, roc_auc_score

    from beehive.evaluation import group_mean

    hive = table["hive"].to_numpy()
    rows_out = []
    for g in sorted(pd.unique(hive[~sbcm])):
        test = np.flatnonzero(~sbcm & (hive == g))
        train = np.flatnonzero(sbcm | (~sbcm & (hive != g)))
        net, scaler, _ = train_network(data.store.audio, table, env_values, train, settings, device, row_weight=weight)
        p, b = predict_network(net, scaler, data.store.audio, table["start"].to_numpy()[test], env_values[test], device, use_env=False)
        t = table.iloc[test]
        y_bee = t["bee"].to_numpy()
        has = y_bee == 1
        names, mean = group_mean(p[has], t["recording"].to_numpy()[has])
        y_rec = t[has].drop_duplicates("recording").set_index("recording").loc[names, "y_state_rec"].to_numpy()
        row = {"held_out": g, "windows": len(test), "bee_auroc": roc_auc_score(y_bee, b), "bee_balanced_accuracy": balanced_accuracy_score(y_bee, b >= 0.5),
               "bee_sensitivity": float((b[has] >= 0.5).mean()), "nobee_specificity": float((b[~has] < 0.5).mean()),
               "recordings": len(names), "queenless_auroc_recordings": roc_auc_score((y_rec == 1).astype(int), mean[:, 1]) if len(set(y_rec)) > 1 else float("nan")}
        rows_out.append(row)
        print(row, flush=True)
        del net
        torch.cuda.empty_cache()
    pd.DataFrame(rows_out).to_csv(TABLES_DIR / f"deep_nuhive_{name}.csv", index=False, float_format="%.4f")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["hive", "cohort", "device", "nuhive", "final"])
    ap.add_argument("--audio-only", action="store_true")
    ap.add_argument("--no-nuhive", action="store_true")
    ap.add_argument("--epochs", type=int, default=DeepSettings().epochs)
    ap.add_argument("--tag", default="")
    args = ap.parse_args()

    import torch

    ensure_dirs()
    if (DATA_DIR / "tmp" / "deep_stop").exists():  # lets a queued chain of runs be called off
        print("data/tmp/deep_stop exists: not starting")
        return
    device = "cuda" if torch.cuda.is_available() else "cpu"
    data = load_data()
    table = data.table
    env_values = data.env[list(INSTANT)].to_numpy(np.float32)
    sbcm = (table["dataset"] == "sbcm").to_numpy()
    nuhive = ~sbcm if not args.no_nuhive else np.zeros(len(table), bool)
    weight = np.where(sbcm, 1.0, NUHIVE_WEIGHT)
    settings = DeepSettings(epochs=args.epochs, use_env=not args.audio_only)
    name = ("cnn_audio" if args.audio_only else "cnn_fusion") + ("_sbcm" if args.no_nuhive else "") + args.tag
    audio = data.store.audio

    if args.mode == "final":
        rows = np.flatnonzero(sbcm | nuhive)
        t0 = time.time()
        net, scaler, history = train_network(audio, table, env_values, rows, settings, device, row_weight=weight)
        out = MODELS_DIR / f"{name}.pt"
        torch.save({"state_dict": {k: v.half() if v.is_floating_point() else v for k, v in net.state_dict().items()},
                    "backbone": BACKBONE, "n_env": net.n_env, "env": scaler.state() if scaler else None,
                    "settings": settings.__dict__, "history": history}, out)
        print(f"saved {out} ({out.stat().st_size / 1e6:.1f} MB) in {time.time() - t0:.0f}s")
        return

    if args.mode == "nuhive":
        nuhive_check(data, table, env_values, sbcm, weight, settings, device, name)
        return

    groups = table[args.mode].to_numpy()
    held = sorted(pd.unique(groups[sbcm]))
    variants = ["sound"] if args.audio_only else ["sensors", "sound"]
    proba = {v: np.full((len(table), 3), np.nan, np.float32) for v in variants}
    bee = np.full(len(table), np.nan, np.float32)
    histories = {}
    keep = DATA_DIR / "tmp" / "deep_folds"  # a finished fold survives a crash of a later one
    keep.mkdir(parents=True, exist_ok=True)
    for g in held:
        test = np.flatnonzero(sbcm & (groups == g))
        train = np.flatnonzero((sbcm & (groups != g)) | nuhive)
        done = keep / f"{name}_{args.mode}_{g}_e{args.epochs}.npz"
        if done.exists():
            z = np.load(done, allow_pickle=True)
            for v in variants:
                proba[v][test] = z[v]
            bee[test] = z["bee"]
            histories[str(g)] = json.loads(str(z["history"]))
            print(f"[{args.mode}={g}] read from {done.name}", flush=True)
            continue
        print(f"[{args.mode}={g}] train {len(train)} windows, test {len(test)}", flush=True)
        t0 = time.time()
        net, scaler, history = train_network(audio, table, env_values, train, settings, device, row_weight=weight)
        histories[str(g)] = history
        starts = table["start"].to_numpy()[test]
        for v in variants:
            p, b = predict_network(net, scaler, audio, starts, env_values[test], device, use_env=(v == "sensors"))
            proba[v][test] = p
            bee[test] = b
        fold: dict = {"bee": bee[test], "history": json.dumps(history), **{v: proba[v][test] for v in variants}}
        np.savez(done, **fold)
        rec = per_recording(table.iloc[test].reset_index(drop=True), proba[variants[0]][test])
        s = score_recordings(rec)
        print(f"[{args.mode}={g}] alarm AUROC {s['alarm_auroc']:.3f} queenless {s['queenless_auroc']:.3f} "
              f"state bal.acc {s['state_balanced_accuracy']:.3f} bee>0.5 {float((bee[test] > 0.5).mean()):.3f} {time.time() - t0:.0f}s", flush=True)
        del net
        torch.cuda.empty_cache()

    rows = np.flatnonzero(sbcm)
    sub = table.iloc[rows].reset_index(drop=True)
    summary = []
    for v in variants:
        rec = per_recording(sub, proba[v][rows])
        rec["fold"] = rec[args.mode].astype(str)
        tag = f"dl_{name}_{v}_{args.mode}"
        rec.to_csv(PREDICTIONS_DIR / f"{tag}.csv", index=False, float_format="%.5f")
        np.save(PREDICTIONS_DIR / f"{tag}_windows.npy", proba[v][rows].astype(np.float16))
        row = {"model": name, "input": v, "protocol": args.mode, **score_recordings(rec, ci=True)}
        summary.append(row)
        print(f"{name} / {v} / {args.mode}: alarm AUROC {row['alarm_auroc']:.3f} [{row['alarm_auroc_ci_low']:.3f}, {row['alarm_auroc_ci_high']:.3f}] "
              f"queenless {row['queenless_auroc']:.3f} state bal.acc {row['state_balanced_accuracy']:.3f}")
    path = TABLES_DIR / "deep.csv"
    old = pd.read_csv(path) if path.exists() else pd.DataFrame()
    new = pd.DataFrame(summary)
    if len(old):
        key = old["model"] + "/" + old["input"] + "/" + old["protocol"]
        old = old[~key.isin(new["model"] + "/" + new["input"] + "/" + new["protocol"])]
    pd.concat([old, new]).to_csv(path, index=False, float_format="%.4f")
    (TABLES_DIR / f"deep_history_{name}_{args.mode}.json").write_text(json.dumps(histories, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
