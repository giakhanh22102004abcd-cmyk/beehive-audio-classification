"""Round 7 (lần 30): knowledge distillation, scored exactly as the product is.

What is tried (sources and reasons in reports/chung_cat/tai_lieu.md):
  a TEACHER gives every training clip a soft alarm probability; the STUDENT is the shipped
  recipe (motion features, logistic C = 0.01 + random forest leaf 15, voting) fitted on
  q = 0.5 * teacher + 0.5 * hard label instead of the hard label alone.

Two teachers:
  self  the shipped recipe itself (born-again / self-distillation)
  big   five members voting: motion {logistic, forest, LightGBM} + CNN14 embedding {LightGBM,
        logistic}. The acoustic "colour" family is left out on purpose: it flips on a recorder
        it has not heard (log entry 6), and a teacher that flips teaches the flip.

Four ways to make the soft label of a training clip:
  in    the teacher is fitted on the training hives and labels the same clips (textbook)
  oof   out of hive: the clips of a training hive are labelled by a teacher fitted on the
        other training hives only (cross-fitting; what the teacher says of a hive it never heard)
  own   oof, then the hive's own first-12-hour level is taken off on the logit scale and the
        level common to the training hives is put back (the product's own-mark step)
  ctx   oof, per hourly recording, own mark, then the causal 24-hour mean: the product's final
        score, so the teacher sees a day of context that one clip does not have (privileged
        information)

Controls: C0 = shipped recipe, hard 3-state labels; C1 = the student code path with the hard
alarm label only (teacher weight 0). C1 - C0 is the cost of the code path, not of distillation.

Test = the two situations of reports/final.json, nothing of the scored hive ever seen by a
teacher or a student:
  hive    leave one hive out (three hives teach)
  device  leave one recorder out (the two hives of the other recorder teach)
Score: alarm probability per clip -> mean per hourly recording -> minus the hive's own first
12 hours -> causal 24-hour mean -> pooled AUROC of "loss" (status 0 vs 1+2) and "recovery"
(status 3 vs 1+2). weakest = min(loss, recovery); robust = min(weakest hive, weakest device).
Students are fitted with three forest seeds; the mean is what counts.
External check: every student fitted on the four SBCM hives scores the Bulić 2026 clips
(another farm, ESP32 recorder), mean AUROC inside (hive, station), sessions 1-2 dropped.

RULE, FIXED BEFORE THE RUN (2026-12-14):
  primary candidate = big/ctx. It replaces the shipped recipe only if ALL hold:
    robust(big/ctx) >= robust(C0) + 0.03
    weakest on "hive" and on "device" each >= C0 - 0.01
    Bulić >= shipped model - 0.01
  The seven other students are secondary. With four hives, the best of seven is partly luck
  (log entry 12), so a secondary that clears the same bar is recorded as a SIGNAL to confirm
  in a later pre-registered round, never adopted in this one.
  Anything inside +-0.03 of C0 is noise (log entry 27).
"""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")  # the repository

import sys, time, json
from pathlib import Path

sys.path.insert(0, ROOT + "/src")
import joblib
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from beehive.config import SEED, STATE_INDEX, STATE_KEYS
from beehive.experiment import CONTRASTS, add_scores, load_data, logit, per_recording, ranking, unit_features, unit_table
from beehive.features import clip_columns, clip_vector
from beehive.ml import N_JOBS, fit_model, make_pipeline, proba_full

TMP = Path(ROOT) / "data" / "tmp"
CACHE = TMP / "distill"
TABLES = Path(ROOT) / "reports" / "tables"
QR = STATE_INDEX["queenright"]
K = len(STATE_KEYS)
LAMBDA = 0.5
SEEDS = (SEED, SEED + 1, SEED + 2)
SHIPPED = [("motion", "logreg", {"C": 0.01}, None), ("motion", "random_forest", {"min_samples_leaf": 15}, None)]
SMALL_GBM = {"num_leaves": 7, "min_child_samples": 80}
MEMBERS = SHIPPED + [("motion", "lightgbm", SMALL_GBM, None), ("cnn14", "lightgbm", SMALL_GBM, 128), ("cnn14", "logreg", {"C": 0.01}, 128)]
TEACHERS = {"self": (0, 1), "big": (0, 1, 2, 3, 4)}
SOFT = ("in", "oof", "own", "ctx")
T0 = time.time()


def say(text: str) -> None:
    print(f"[{time.time() - T0:6.0f}s] {text}", flush=True)


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.asarray(z, dtype=float)))


def to3(p_alarm: np.ndarray) -> np.ndarray:
    """Alarm probability -> the three-column layout the scoring code reads."""
    out = np.zeros((len(p_alarm), K), np.float32)
    out[:, QR] = 1.0 - p_alarm
    out[:, STATE_INDEX["queenless"]] = p_alarm
    return out


class Lab:
    def __init__(self):
        data = load_data()
        self.table = unit_table(data, "clip")
        self.X = {f: unit_features(data, f, "clip")[0] for f in ("motion", "cnn14")}
        self.y = self.table["y_state"].to_numpy().astype(int)
        self.alarm = (self.y != QR).astype(float)
        self.hive = self.table["hive"].to_numpy()
        device = self.table.drop_duplicates("hive").set_index("hive")["device"].to_dict()
        self.hives = sorted(device)
        self.folds = {
            "hive": [((h,), tuple(o for o in self.hives if o != h)) for h in self.hives],
            "device": [(tuple(h for h in self.hives if device[h] == d), tuple(h for h in self.hives if device[h] != d))
                       for d in sorted(set(device.values()))],
        }
        CACHE.mkdir(parents=True, exist_ok=True)

    # ---- teachers -------------------------------------------------------------------------
    def member(self, mi: int, train: tuple, seed: int = SEED) -> np.ndarray:
        """Alarm probability of every clip from member ``mi`` fitted on the hives in ``train``."""
        path = CACHE / f"m{mi}_{'-'.join(train)}_s{seed}.npy"
        if path.exists():
            return np.load(path)
        family, model, params, pca = MEMBERS[mi]
        tr = np.isin(self.hive, train)
        t0 = time.time()
        pipe = fit_model(make_pipeline(model, params, pca, seed), self.X[family][tr], self.y[tr], self.hive[tr])
        p = 1.0 - proba_full(pipe, self.X[family], K)[:, QR]
        np.save(path, p.astype(np.float32))
        say(f"  member {mi} {family}/{model} on {'+'.join(train)} seed {seed}: {time.time() - t0:.0f}s")
        return p

    def teacher(self, name: str, train: tuple, seed: int = SEED) -> np.ndarray:
        return np.mean([self.member(mi, train, seed) for mi in TEACHERS[name]], axis=0)

    def soft_labels(self, name: str, train: tuple) -> dict:
        """The four soft labels of the clips of the training hives (rows in table order)."""
        rows = np.isin(self.hive, train)
        hv = self.hive[rows]
        p_oof = np.empty(rows.sum())
        for t in train:
            rest = tuple(h for h in train if h != t)
            p_oof[hv == t] = self.teacher(name, rest)[rows][hv == t]
        out = {"in": self.teacher(name, train)[rows], "oof": p_oof}
        sub = self.table[rows].reset_index(drop=True)
        rec = add_scores(per_recording(sub, to3(p_oof)))
        is_base = sub["recording"].isin(set(rec.loc[rec["baseline"], "recording"])).to_numpy()
        z = logit(p_oof)
        level = {h: z[(hv == h) & is_base].mean() for h in train}
        out["own"] = sigmoid(z - np.array([level[h] for h in hv]) + np.mean(list(level.values())))
        common = np.mean([rec.loc[(rec["hive"] == h) & rec["baseline"], "score_raw"].mean() for h in train])
        smooth = rec.set_index("recording")["score_smooth"] + common
        out["ctx"] = sigmoid(sub["recording"].map(smooth).to_numpy())
        return out

    # ---- students -------------------------------------------------------------------------
    def student(self, train: tuple, q: np.ndarray, seeds=SEEDS, extra: np.ndarray | None = None) -> dict:
        """Fit the shipped recipe on soft labels ``q`` (probability of alarm per training clip).
        A soft label is two weighted copies of the clip, one per class; the two classes carry
        the same total weight. Returns the alarm probability of every SBCM clip per seed, and
        of ``extra`` (another feature matrix, same columns) under the key ("extra", seed)."""
        tr = np.isin(self.hive, train)
        prep = Pipeline([("impute", SimpleImputer(strategy="median", keep_empty_features=True)), ("scale", StandardScaler())])
        Xs = prep.fit_transform(self.X["motion"][tr])
        Xall = prep.transform(self.X["motion"])
        n = len(q)
        w = np.r_[q * n / (2 * q.sum()), (1 - q) * n / (2 * (1 - q).sum())]
        keep = w > 0
        X2, y2, w2 = np.vstack([Xs, Xs])[keep], np.r_[np.ones(n), np.zeros(n)][keep], w[keep]
        lr = LogisticRegression(C=0.01, max_iter=2000).fit(X2, y2, sample_weight=w2)
        leaf = int(round(15 * keep.sum() / n))  # 15 clips per leaf, whether a clip is one row or two
        out = {}
        Xe = None if extra is None else prep.transform(extra)
        for seed in seeds:
            rf = RandomForestClassifier(n_estimators=400, min_samples_leaf=leaf, max_features="sqrt", n_jobs=N_JOBS,
                                        random_state=seed).fit(X2, y2, sample_weight=w2)
            both = lambda M: (lr.predict_proba(M)[:, 1] + rf.predict_proba(M)[:, 1]) / 2
            out[seed] = both(Xall)
            if Xe is not None:
                out[("extra", seed)] = both(Xe)
        return out

    # ---- scoring --------------------------------------------------------------------------
    def monitor(self, p_alarm: np.ndarray) -> dict:
        rec = add_scores(per_recording(self.table, to3(p_alarm)))
        out = {}
        for c in CONTRASTS:
            r = ranking(rec, "score_smooth", ci=False, contrast=c)
            out[c], out[f"{c}_within"] = r["auroc"], r["auroc_within_hive"]
        out["weakest"] = min(out["loss"], out["recovery"])
        return out


def bulic_data():
    d = np.load(TMP / "bulic_feats.npz", allow_pickle=True)
    meta = pd.DataFrame.from_records(d["meta"])
    X = np.stack([clip_vector(f) for f in d["feats"]])
    return meta, X


def bulic_score(meta: pd.DataFrame, p: np.ndarray) -> float:
    """Mean AUROC inside each (hive, station) of the Bulić farm; the two bad sessions dropped."""
    m = meta.assign(p=p)
    m = m[~m["session"].isin([1, 2])]
    inside = [roc_auc_score(g["ql"], g["p"]) for _, g in m.groupby(["hive", "station"]) if g["ql"].nunique() == 2]
    return float(np.mean(inside))


def main() -> None:
    lab = Lab()
    n = len(lab.table)
    rows = []

    def record(name, teacher, soft, protocol, seed, p, reference=None):
        m = lab.monitor(p)
        row = {"model": name, "teacher": teacher or "", "soft": soft or "", "protocol": protocol, "seed": seed, **m}
        if reference is not None:  # how closely the student follows what its teacher says of the unheard hive
            row["follows_teacher"] = float(spearmanr(p, reference).statistic)
        rows.append(row)
        pd.DataFrame(rows).to_csv(TABLES / "round7_distill_runs.csv", index=False, float_format="%.4f")
        return m

    # controls and teachers used as models (a teacher fitted on the training hives scores the hive left out)
    as_model = {}
    for tname in TEACHERS:
        for protocol, folds in lab.folds.items():
            for seed in (SEEDS if tname == "self" else (SEED,)):
                p = np.empty(n)
                for test, train in folds:
                    te = np.isin(lab.hive, test)
                    p[te] = lab.teacher(tname, train, seed)[te]
                as_model[(tname, protocol, seed)] = p
                name = "C0 shipped recipe (hard labels)" if tname == "self" else "teacher big used as the model"
                m = record(name, "", "", protocol, seed, p)
                say(f"{name:34s} {protocol:6s} seed {seed}: loss {m['loss']:.3f} recovery {m['recovery']:.3f} weakest {m['weakest']:.3f}")

    # how good is each kind of soft label, before any student: AUROC against the hard label, inside training hives
    quality = []
    for tname in TEACHERS:
        for protocol, folds in lab.folds.items():
            for test, train in folds:
                soft = lab.soft_labels(tname, train)
                tr = np.isin(lab.hive, train)
                for s, q in soft.items():
                    inside = [roc_auc_score(lab.alarm[tr][lab.hive[tr] == h], q[lab.hive[tr] == h]) for h in train]
                    quality.append({"teacher": tname, "soft": s, "protocol": protocol, "held_out": "+".join(test),
                                    "auroc_pooled": roc_auc_score(lab.alarm[tr], q), "auroc_within_hive": float(np.mean(inside)),
                                    "mean_abs_gap_to_hard": float(np.abs(q - lab.alarm[tr]).mean())})
    quality = pd.DataFrame(quality)
    quality.to_csv(TABLES / "round7_distill_teachers.csv", index=False, float_format="%.4f")
    say("soft labels against hard labels (mean over folds):\n" + quality.groupby(["teacher", "soft", "protocol"])[
        ["auroc_pooled", "auroc_within_hive", "mean_abs_gap_to_hard"]].mean().round(3).to_string())

    # students
    variants = [("C1 student path, hard alarm label", None, None)] + [(f"{t}/{s}", t, s) for t in TEACHERS for s in SOFT]
    for name, tname, s in variants:
        for protocol, folds in lab.folds.items():
            path = CACHE / f"student_{name.split(' ')[0].replace('/', '-')}_{protocol}.npz"
            if path.exists():
                got = dict(np.load(path))
                preds = {seed: got[str(seed)] for seed in SEEDS}
            else:
                preds = {seed: np.empty(n) for seed in SEEDS}
                for test, train in folds:
                    tr, te = np.isin(lab.hive, train), np.isin(lab.hive, test)
                    q = lab.alarm[tr] if tname is None else LAMBDA * lab.soft_labels(tname, train)[s] + (1 - LAMBDA) * lab.alarm[tr]
                    fitted = lab.student(train, q)
                    for seed in SEEDS:
                        preds[seed][te] = fitted[seed][te]
                np.savez(path, **{str(seed): preds[seed] for seed in SEEDS})
            for seed in SEEDS:
                ref = None if tname is None else as_model[(tname, protocol, SEED)]
                m = record(name, tname, s, protocol, seed, preds[seed], ref)
            say(f"{name:34s} {protocol:6s}: " + " ".join(f"{k} {np.mean([r[k] for r in rows[-len(SEEDS):]]):.3f}" for k in ("loss", "recovery", "weakest")))

    # external farm: every student fitted on the four SBCM hives
    meta, Xb = bulic_data()
    Xb = Xb[:, clip_columns("motion")]
    shipped = joblib.load(ROOT + "/models/nghe_to/gbm.joblib")
    ext = [{"model": "shipped model file", "bulic": bulic_score(meta, 1 - shipped["state"].predict_proba(Xb)[:, QR])}]
    everything = tuple(lab.hives)
    for name, tname, s in variants:
        q = lab.alarm if tname is None else LAMBDA * lab.soft_labels(tname, everything)[s] + (1 - LAMBDA) * lab.alarm
        fitted = lab.student(everything, q, extra=Xb)
        ext.append({"model": name, "bulic": float(np.mean([bulic_score(meta, fitted[("extra", seed)]) for seed in SEEDS]))})
        say(f"Bulić {name:34s} {ext[-1]['bulic']:.3f}")
    ext = pd.DataFrame(ext)

    # summary and decision
    runs = pd.DataFrame(rows)
    mean = runs.groupby(["model", "protocol"], sort=False)[["all", "loss", "recovery", "weakest", "loss_within", "recovery_within"]].mean()
    sd = runs.groupby(["model", "protocol"], sort=False)["weakest"].std().rename("weakest_sd")
    wide = mean.join(sd).unstack("protocol")
    wide.columns = [f"{b}_{a}" for a, b in wide.columns]
    wide["robust"] = wide[["hive_weakest", "device_weakest"]].min(axis=1)
    wide = wide.reset_index().merge(ext, on="model", how="left")
    c0 = wide[wide["model"].str.startswith("C0")].iloc[0]
    ship_b = float(ext.loc[ext["model"] == "shipped model file", "bulic"].iloc[0])
    wide.loc[wide["model"].str.startswith("C0"), "bulic"] = ship_b

    def clears(r) -> bool:
        return bool(r["robust"] >= c0["robust"] + 0.03 and r["hive_weakest"] >= c0["hive_weakest"] - 0.01
                    and r["device_weakest"] >= c0["device_weakest"] - 0.01 and r["bulic"] >= ship_b - 0.01)

    wide["gain_robust"] = wide["robust"] - c0["robust"]
    wide["verdict"] = ""
    for i, r in wide.iterrows():
        if r["model"] == "big/ctx":
            wide.loc[i, "verdict"] = "ADOPT (primary cleared the rule)" if clears(r) else "LOSS: keep shipped recipe"
        elif "/" in r["model"]:
            wide.loc[i, "verdict"] = "SIGNAL: confirm in a new round" if clears(r) else "no gain"
    cols = ["model", "hive_loss", "hive_recovery", "hive_weakest", "device_loss", "device_recovery", "device_weakest", "robust",
            "gain_robust", "hive_weakest_sd", "device_weakest_sd", "hive_loss_within", "device_loss_within", "bulic", "verdict"]
    wide[cols].to_csv(TABLES / "round7_distill.csv", index=False, float_format="%.4f")
    print(wide[cols].to_string(index=False, float_format="%.3f"), flush=True)
    json.dump({"lambda": LAMBDA, "seeds": list(SEEDS), "members": [[f, m, p, c] for f, m, p, c in MEMBERS], "teachers": {k: list(v) for k, v in TEACHERS.items()}},
              open(CACHE / "setting.json", "w"), indent=1)
    say("done")


if __name__ == "__main__":
    main()
