"""Round 10 (lần 33): teach the shipped recipe about recorders it has not heard, by simulation.

Queue idea 4, from the DCASE device-robust systems (tài liệu mục 7): the winning students were
trained on audio passed through simulated devices. Here every hourly recording of the training
hives is passed through a random "recorder" twice and the features are computed again from the
audio. A recorder = a smooth frequency response (8 log-spaced nodes, sd 4 dB, limit 10 dB,
high-pass 20-120 Hz, low-pass 2.5-4 kHz) + its own noise (5-30 dB below the sound, tilt 0 to
-6 dB per octave) + in half of them soft clipping + in a third of them 8-12 bit samples.

  C0   shipped recipe (motion features, logistic C=0.01 + forest leaf 15), clean audio only
  AUG  the same recipe, fitted on clean + two simulated-recorder copies of the training hives
Test clips are always the clean ones. Three seeds. Product scoring (own mark, causal 24 h), leave
one hive out and leave one recorder out, weakest = min(loss, recovery), robust = min of the two.
Bulić (ESP32): fitted on the four hives, mean AUROC inside (hive, station), sessions 1-2 dropped.

RULE, FIXED BEFORE THE RUN (2026-12-14). AUG is ADOPTED only if ALL hold:
  1. robust(AUG) >= robust(C0) + 0.03
  2. weakest on "hive" and on "device" each >= C0 - 0.01
  3. Bulić(AUG) >= Bulić(C0) - 0.01
  4. on "device", loss inside the hive does not fall by more than 0.02 in at least 2 of the 3 hives
     that can be scored (rule 28: no gain that sits in one hive)
  5. on "device", AUG's weakest is above C0's in >= 90 % of 2000 paired day resamples
No distillation variant: soft labels and the two-class student are closed by rules 21 and 22.

Descriptive only: C0 scored on simulated-recorder copies of the TEST clips. It says how much a
changed recorder moves the shipped model at all. If it hardly moves, the microphone is not what
makes the unseen recorder hard and augmentation of this kind has nothing to teach.
"""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")
import sys, time
sys.path.insert(0, ROOT + "/src"); sys.path.insert(0, ROOT + "/scripts/experiments")
import numpy as np, pandas as pd

from beehive.audio import int16_to_float
from beehive.config import PROCESSED_DIR, SAMPLE_RATE, WINDOW_SAMPLES
from beehive.evaluation import auroc
from beehive.experiment import CONTRASTS, _clip_stats, add_scores, load_data, per_recording, ranking, unit_table
from beehive.features import Acoustic, clip_columns
from beehive.ml import fit_model, make_pipeline, proba_full
from round7_distill import K, QR, SEEDS, SHIPPED, TABLES, TMP, bulic_data, bulic_score, say, to3

AUG = TMP / "aug"; N_AUG = 2; N_BOOT = 2000


def recorders(n: int, k: int):
    """Parameters of n random recorders for copy k."""
    r = np.random.default_rng(1000 + k)
    return dict(nodes=np.clip(r.normal(0, 4, (n, 8)), -10, 10), hp=r.uniform(20, 120, n), lp=r.uniform(2500, 4000, n),
                snr=r.uniform(5, 30, n), tilt=r.uniform(-6, 0, n), clip=np.where(r.random(n) < 0.5, r.uniform(1.5, 6, n), 0.0),
                bits=np.where(r.random(n) < 1 / 3, r.integers(8, 13, n), 0))


def simulate(x, p, idx, gen):
    """x: (batch, samples) float tensor; idx: recorder of every row."""
    import torch
    dev = x.device
    f = torch.fft.rfftfreq(x.shape[1], 1.0 / SAMPLE_RATE, device=dev).clamp(min=1.0)
    t = lambda a: torch.as_tensor(a[idx], dtype=torch.float32, device=dev)
    pos = (torch.log(f / 50.0) / np.log(4000.0 / 50.0)).clamp(0, 1) * 7          # place among the 8 nodes
    lo = pos.floor().long().clamp(max=6); w = pos - lo
    nodes = t(p["nodes"])
    eq_db = nodes[:, lo] * (1 - w) + nodes[:, lo + 1] * w
    gain = 10 ** (eq_db / 20) / torch.sqrt(1 + (t(p["hp"])[:, None] / f) ** 4) / torch.sqrt(1 + (f / t(p["lp"])[:, None]) ** 4)
    y = torch.fft.irfft(torch.fft.rfft(x) * gain, n=x.shape[1])
    rms = y.pow(2).mean(1, keepdim=True).sqrt().clamp(min=1e-6)
    noise = torch.fft.rfft(torch.randn(x.shape, device=dev, generator=gen)) * (f / 1000.0) ** (t(p["tilt"])[:, None] / 6.02)
    noise = torch.fft.irfft(noise, n=x.shape[1])
    noise = noise / noise.pow(2).mean(1, keepdim=True).sqrt()
    y = y + noise * rms * 10 ** (-t(p["snr"])[:, None] / 20)
    c = t(p["clip"])[:, None]; a = c.clamp(min=1e-3) * rms
    y = torch.where(c > 0, a * torch.tanh(y / a), y)
    b = t(p["bits"])[:, None]; peak = y.abs().amax(1, keepdim=True).clamp(min=1e-6); q = peak / 2 ** (b.clamp(min=1) - 1)
    return torch.where(b > 0, torch.round(y / q) * q, y)


def build_features(data) -> list:
    """Clip matrices (clips, 644) for the clean audio recomputed here and for each recorder copy."""
    AUG.mkdir(parents=True, exist_ok=True)
    paths = [AUG / "clip_clean.npy"] + [AUG / f"clip_aug{k}.npy" for k in range(N_AUG)]
    if all(p.exists() for p in paths):
        return [np.load(p) for p in paths]
    import torch
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    t = data.table[data.table["dataset"] == "sbcm"].reset_index(drop=True)
    starts, clip = t["start"].to_numpy(), t["clip_id"].to_numpy()
    rec_code = pd.factorize(t["recording"])[0]
    params = [recorders(rec_code.max() + 1, k) for k in range(N_AUG)]
    ex = Acoustic(dev); gen = torch.Generator(device=dev).manual_seed(7)
    out = [np.empty((len(t), ex.n_features), np.float32) for _ in paths]
    t0 = time.time()
    with torch.inference_mode():
        for s in range(0, len(t), 256):
            i = np.arange(s, min(len(t), s + 256))
            x = torch.from_numpy(int16_to_float(data.store.batch(starts[i]))).to(dev)
            out[0][i] = ex(x).float().cpu().numpy()
            for k in range(N_AUG):
                out[k + 1][i] = ex(simulate(x, params[k], rec_code[i], gen)).float().cpu().numpy()
            if s % (256 * 60) == 0:
                say(f"  features {s}/{len(t)} on {dev} ({time.time() - t0:.0f}s)")
    mats = [_clip_stats(m, np.arange(len(t)), clip, spread=True) for m in out]
    for p, m in zip(paths, mats):
        np.save(p, m)
    return mats


def weakest_of(rec, col="score_smooth"):
    return min(ranking(rec, col, ci=False, contrast=c)["auroc"] for c in ("loss", "recovery"))


def main() -> None:
    data = load_data()
    table = unit_table(data, "clip")
    clean_new, *augs = build_features(data)
    cols = clip_columns("motion")
    stored = np.load(PROCESSED_DIR / "clip_acoustic.npy")
    say(f"clean features recomputed here against the store: largest difference {np.abs(clean_new - stored).max():.4f}, "
        f"lowest column correlation {min(np.corrcoef(clean_new[:, j], stored[:, j])[0, 1] for j in cols if stored[:, j].std() > 0):.5f}")
    X = stored[:, cols]; XA = [a[:, cols] for a in augs]
    moved = np.abs(XA[0] - X).mean(0) / (X.std(0) + 1e-9)
    say(f"a simulated recorder moves a motion feature by {np.median(moved):.2f} of its spread (median over features; 90th centile {np.percentile(moved, 90):.2f})")
    y = table["y_state"].to_numpy().astype(int); hive = table["hive"].to_numpy()
    device = table.drop_duplicates("hive").set_index("hive")["device"].to_dict(); hives = sorted(device)
    folds = {"hive": [((h,), tuple(o for o in hives if o != h)) for h in hives],
             "device": [(tuple(h for h in hives if device[h] == d), tuple(h for h in hives if device[h] != d)) for d in sorted(set(device.values()))]}

    def fit(tr, seed, aug):
        Xt = np.vstack([X[tr]] + [a[tr] for a in XA]) if aug else X[tr]
        rep = 1 + N_AUG if aug else 1
        return [fit_model(make_pipeline(m, prm, pca, seed), Xt, np.tile(y[tr], rep), np.tile(hive[tr], rep)) for _, m, prm, pca in SHIPPED]

    alarm = lambda pipes, M: np.mean([1.0 - proba_full(p, M, K)[:, QR] for p in pipes], axis=0)
    names = {"C0 clean": (False, X), "AUG clean + 2 recorders": (True, X), "C0 heard through a simulated recorder": (False, XA[0])}
    rows, smooth = [], {}
    for protocol, fs in folds.items():
        P = {n: {s: np.empty(len(y)) for s in SEEDS} for n in names}
        for test, train in fs:
            te, tr = np.isin(hive, test), np.isin(hive, train)
            for seed in SEEDS:
                pipes = {False: fit(tr, seed, False), True: fit(tr, seed, True)}
                for n, (aug, M) in names.items():
                    P[n][seed][te] = alarm(pipes[aug], M[te])
            say(f"  {protocol}: test {'+'.join(test)} done")
        for n in names:
            recs = []
            for seed in SEEDS:
                rec = add_scores(per_recording(table, to3(P[n][seed])))
                row = {"model": n, "protocol": protocol, "seed": seed, **{c: ranking(rec, "score_smooth", ci=False, contrast=c)["auroc"] for c in CONTRASTS}}
                row["weakest"] = min(row["loss"], row["recovery"])
                for h, g in rec[~rec["baseline"] & rec["status"].isin((0, 1, 2))].groupby("hive"):
                    row[f"loss_{h}"] = auroc(g["y_alarm"].to_numpy(), g["score_smooth"].to_numpy())
                rows.append(row); recs.append(rec)
            base = recs[0].copy(); base["score_smooth"] = np.mean([r["score_smooth"].to_numpy() for r in recs], axis=0)
            smooth[(n, protocol)] = base
            got = pd.DataFrame(rows[-len(SEEDS):])
            say(f"{n:38s} {protocol:6s}: loss {got['loss'].mean():.3f} recovery {got['recovery'].mean():.3f} weakest {got['weakest'].mean():.3f} (sd {got['weakest'].std():.3f})")
    runs = pd.DataFrame(rows); runs.to_csv(TABLES / "round10_recorder_aug_runs.csv", index=False, float_format="%.4f")

    a, b = smooth[("C0 clean", "device")], smooth[("AUG clean + 2 recorders", "device")]
    days, inv = np.unique(a["day"].to_numpy(), return_inverse=True); members = [np.flatnonzero(inv == i) for i in range(len(days))]
    rng = np.random.default_rng(0); diff = []
    for _ in range(N_BOOT):
        idx = np.concatenate([members[i] for i in rng.integers(0, len(days), len(days))])
        d = weakest_of(b.iloc[idx]) - weakest_of(a.iloc[idx])
        if np.isfinite(d): diff.append(d)
    diff = np.array(diff); share = float((diff > 0).mean())
    say(f"paired bootstrap device: AUG above C0 in {share:.1%}; difference median {np.median(diff):+.3f} [{np.percentile(diff, 2.5):+.3f}, {np.percentile(diff, 97.5):+.3f}]")

    meta, Xb = bulic_data(); Xb = Xb[:, cols]; every = np.ones(len(y), bool); ext = {False: [], True: []}
    for seed in SEEDS:
        for aug in (False, True):
            ext[aug].append(bulic_score(meta, alarm(fit(every, seed, aug), Xb)))
    say(f"Bulić: C0 {np.mean(ext[False]):.3f}  AUG {np.mean(ext[True]):.3f}  (per seed {np.round(ext[False], 3)} / {np.round(ext[True], 3)})")

    hcols = sorted(c for c in runs.columns if c.startswith("loss_S"))
    mean = runs.groupby(["model", "protocol"], sort=False)[["loss", "recovery", "weakest", *hcols]].mean()
    print(mean.round(3).to_string(), flush=True)
    w = mean["weakest"].unstack("protocol"); robust = w.min(axis=1)
    c0, au = "C0 clean", "AUG clean + 2 recorders"
    per_hive = (mean.loc[(au, "device"), hcols] - mean.loc[(c0, "device"), hcols]).dropna()
    checks = {"1 robust +0.03": robust[au] >= robust[c0] + 0.03,
              "2 no situation worse by 0.01": all(w.loc[au, p] >= w.loc[c0, p] - 0.01 for p in folds),
              "3 Bulić not worse by 0.01": np.mean(ext[True]) >= np.mean(ext[False]) - 0.01,
              "4 holds in 2 of 3 hives": int((per_hive >= -0.02).sum()) >= 2,
              "5 device above in 90% of resamples": share >= 0.90}
    out = pd.DataFrame({"hive_weakest": w["hive"], "device_weakest": w["device"], "robust": robust})
    out.loc[c0, "bulic"], out.loc[au, "bulic"] = np.mean(ext[False]), np.mean(ext[True])
    out["bootstrap_share_device"] = [np.nan, share, np.nan][: len(out)] if list(out.index)[1] == au else np.nan
    out.reset_index().to_csv(TABLES / "round10_recorder_aug.csv", index=False, float_format="%.4f")
    print(out.round(3).to_string(), flush=True)
    print("change of loss inside each hive, device:", per_hive.round(3).to_dict(), flush=True)
    for k, v in checks.items():
        print(f"  {k}: {'pass' if v else 'FAIL'}", flush=True)
    print("VERDICT:", "ADOPT (ask the owner)" if all(checks.values()) else "NOT ADOPTED: keep shipped recipe", flush=True)


if __name__ == "__main__":
    main()
