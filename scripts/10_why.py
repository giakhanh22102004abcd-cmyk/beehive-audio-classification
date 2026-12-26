"""What the shipped model listens to, and how far the reason it gives can be trusted.

    python scripts/10_why.py            # the bands and the day: data/features only, about four minutes, no audio
    python scripts/10_why.py --pieces   # also the five-second pieces and the spots to listen to; needs data/processed

The shipped recipe is fitted again with each hive left out, so every reason comes from a model that never
heard the hive it speaks about; the scores are first checked against the published ones. Then:

* ``shares``    each band's part of every hour's score (``beehive.explain``); they add up to the score;
* put back      one band returns to what it was in the hive's healthy hours, the model answers again: does the
                red lamp go out? And the other way round: only that band as heard, everything else healthy;
* plain         the words a keeper gets instead of a band ("the hum is less even"), measured on every minute;
* ladder        the same share of the most suspicious pieces, minutes, hours and days: how many are really trouble;
* pieces        the marked pieces are taken out of their minute, against as many pieces drawn at random.

Writes ``reports/why.json``, ``reports/tables/why_bands.csv`` and ``web/static/data/why.json``; with
``--pieces`` also the spots of ``web/static/samples/why`` and the reason of every sample recording of the page.
Nothing here changes the model or its lines.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import _bootstrap  # noqa: F401
from beehive.config import DATA_DIR, PREDICTIONS_DIR, REPORTS_DIR, SAMPLE_RATE, SEED, TABLES_DIR
from beehive.evaluation import auroc, group_mean
from beehive.experiment import add_scores, per_recording, smooth_by_hive
from beehive.explain import BANDS_VI, N_GROUPS, _alarm, _log_odds, coalitions, groups, shares
from beehive.features import REGIONS, clip_columns, clip_names
from beehive.ml import fit_model, make_pipeline

STATIC = Path(__file__).resolve().parents[1] / "web" / "static"
KEYS = [*(f"{lo}_{hi}" for lo, hi in REGIONS), "whole"]
WHOLE = N_GROUPS - 1
STILL_DB = 0.15     # a minute whose windows differ less than this is one short piece repeated (round 18)
CLEAR_DB = 19.0     # a call stands this far above the hum around it; the healthy minute shown has none, S4's other healthy ones at most one
RNG = 20261226


class Heard:
    """Every one-minute clip, and for each hive the model that never heard it."""

    def __init__(self) -> None:
        from check_training import load

        self.final = json.loads((REPORTS_DIR / "final.json").read_text(encoding="utf-8"))
        card = json.loads((Path(__file__).resolve().parents[1] / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
        self.alarm, self.watch = float(card["monitor_threshold"]), float(card["monitor_watch"])
        self.x, self.table = load()
        self.group, self.hive = groups(), self.table["hive"].to_numpy()
        names = np.array(clip_names())[clip_columns("motion")]
        self.repeats = self.x[:, np.char.startswith(names, "spread:band_mean_")].mean(axis=1) < STILL_DB
        y, s = self.table["y_state"].to_numpy(), self.final["setting"]
        self.models = {}
        for h in np.unique(self.hive):
            tr = self.hive != h
            self.models[h] = fit_model(make_pipeline(s["model"], s["params"], None, SEED, None), self.x[tr], y[tr], self.hive[tr])
        self.z = np.empty(self.x.shape, np.float32)
        for h, m in self.models.items():
            self.z[self.hive == h] = m[:-1].transform(self.x[self.hive == h])
        proba = np.empty((len(self.x), 3), np.float32)
        for h, m in self.models.items():
            proba[self.hive == h] = m[-1].predict_proba(self.z[self.hive == h])
        self.rec = add_scores(per_recording(self.table, proba))
        old = pd.read_csv(PREDICTIONS_DIR / "final_hive.csv").set_index("recording").loc[self.rec["recording"]]
        gap = np.abs(old["score_smooth"].to_numpy() - self.rec["score_smooth"].to_numpy()).max()
        print(f"published scores given back, worst gap {gap:.5f}; {self.repeats.sum()} of {len(self.repeats)} minutes repeat", flush=True)
        assert gap < 0.005
        self.mark = self.table["recording"].map(self.rec.set_index("recording")["baseline"]).to_numpy(bool)

    def alarm_of(self, z: np.ndarray, keep: np.ndarray | None = None) -> np.ndarray:
        """P(alarm) of scaled rows, each by the model that never heard its hive."""
        hive = self.hive if keep is None else self.hive[keep]
        out = np.empty(len(z))
        for h, m in self.models.items():
            out[hive == h] = _alarm(m, z[hive == h])
        return out

    def day(self, p: np.ndarray, rec: pd.DataFrame, clips: np.ndarray) -> np.ndarray:
        """The day score of every hour from the clips' P(alarm): mean of the hour, log-odds, minus the mark, 24-hour mean."""
        names, mean = group_mean(p[:, None], self.table["recording"].to_numpy()[clips])
        v = _log_odds(pd.Series(mean[:, 0], index=names).loc[rec["recording"]].to_numpy())
        for h in self.models:
            here = (rec["hive"] == h).to_numpy()
            v[here] -= v[here & rec["baseline"].to_numpy()].mean()
        return smooth_by_hive(rec, v, 24.0)


def split(a: Heard) -> np.ndarray:
    """(hours, 7): the shares of every hour's score, minus the hive's mark."""
    out = np.zeros((len(a.rec), N_GROUPS))
    recording = a.table["recording"].to_numpy()
    for h, m in a.models.items():
        here = a.hive == h
        names, mean = group_mean(coalitions(m, a.x[here], a.group).T, recording[here])
        at = pd.Series(np.arange(len(names)), index=names)
        rows = (a.rec["hive"] == h).to_numpy()
        phi = shares(_log_odds(mean[at.loc[a.rec.loc[rows, "recording"]].to_numpy()].T))
        out[rows] = phi - phi[a.rec.loc[rows, "baseline"].to_numpy()].mean(axis=0)
        print(f"  shares of {h}", flush=True)
    return out


def bands(a: Heard, own: np.ndarray) -> tuple[pd.DataFrame, dict]:
    """The put-back test on every minute, and again without the minutes that repeat."""
    rows: list[dict] = []
    note: dict = {}
    for name, keep in (("every minute", np.ones(len(a.x), bool)), ("without the repeats", ~a.repeats)):
        clips = np.flatnonzero(keep)
        z, table = a.z[clips], a.table.iloc[clips].reset_index(drop=True)
        rec = a.rec if keep.all() else add_scores(per_recording(table, np.stack([1 - (p := a.alarm_of(z, clips)), p, 0 * p], axis=1).astype(np.float32)))
        y, scored = rec["y_alarm"].to_numpy(), ~rec["baseline"].to_numpy()
        now = a.day(a.alarm_of(z, clips), rec, clips)
        red, home = scored & (now >= a.alarm), np.empty_like(z)
        for h in a.models:
            home[a.hive[clips] == h] = z[(a.hive[clips] == h) & a.mark[clips]].mean(axis=0)
        inside = lambda v: float(np.mean([auroc(y[scored & (rec["hive"] == h)], v[scored & (rec["hive"] == h)]) for h in a.models]))  # noqa: E731
        part = np.stack([smooth_by_hive(rec, own[:, g], 24.0) for g in range(N_GROUPS)], axis=1) if keep.all() else None
        for g, key in enumerate(KEYS):
            of = a.group == g
            back = a.day(a.alarm_of(np.where(of, home, z), clips), rec, clips)
            alone = a.day(a.alarm_of(np.where(of, z, home), clips), rec, clips)
            row = {"minutes": name, "band": key, "red_hours": int(red.sum()), "put_back_goes_out": float((back[red] < a.alarm).mean()),
                   "alone_still_red": float((alone[red] >= a.alarm).mean()), "alone_auroc": float(auroc(y[scored], alone[scored])), "alone_inside_hives": inside(alone)}
            if part is not None:
                top = part.argmax(axis=1)
                row.update({"largest_in_right_red": int((top[red & (y == 1)] == g).sum()), "largest_in_wrong_red": int((top[red & (y == 0)] == g).sum()),
                            "subtracted_goes_out": float((now[red] - part[red, g] < a.alarm).mean()), "part_inside_hives": inside(part[:, g])})
            rows.append(row)
            print("  " + "  ".join(f"{k} {v:.3f}" if isinstance(v, float) else f"{k} {v}" for k, v in row.items()), flush=True)
        if keep.all():
            green = scored & (now < a.watch)
            amber = scored & ~red & ~green
            note = {"hours": int(scored.sum()), "trouble_hours": int(y[scored].sum()), "base": float(y[scored].mean()),
                    "red": int(red.sum()), "amber": int(amber.sum()), "green": int(green.sum()),
                    "trouble_when": {"alarm": float(y[red].mean()), "watch": float(y[amber].mean()), "ok": float(y[green].mean())},
                    "red_in_trouble": float(red[scored & (y == 1)].mean()), "red_in_calm": float(red[scored & (y == 0)].mean()),
                    "red_right": int(y[red].sum()), "red_wrong": int((1 - y[red]).sum())}
            # queens were taken out on purpose here, so trouble is common; where it is rarer, more red lamps are wrong
            hit, false = note["red_in_trouble"], note["red_in_calm"]
            note["right_if_trouble_is"] = {f"{b:.2f}": b * hit / (b * hit + (1 - b) * false) for b in (0.2, 0.1, 0.05)}
    return pd.DataFrame(rows), note


def plain(a: Heard) -> dict:
    """What a keeper is told instead of a band: in trouble the hum is less even, now loud, now soft. Two measures of
    that in 300-600 Hz, straight from the features: how much the loudness swings inside five seconds (``swing``), and
    how far the twelve pieces of a minute lie apart (``apart``). For each hive on its own, minutes after the mark, the
    repeated ones left out: trouble minus calm in standard deviations of the calm minutes, how often a minute of
    trouble has the larger value than a calm one (AUROC), and the same for the 24-hour mean behind the lamp."""
    names = np.array(clip_names())[clip_columns("motion")]
    recording, y = a.table["recording"].to_numpy(), a.table["y_state"].to_numpy() != 0
    out = {}
    for key, start in (("swing", "mean:band_std_"), ("apart", "spread:band_mean_")):
        cols = (a.group == 2) & np.char.startswith(names, start)
        v, row = a.x[:, cols].mean(axis=1).astype(float), {}
        assert cols.sum() > 4, start
        hour = pd.Series(v[~a.repeats]).groupby(recording[~a.repeats]).mean().reindex(a.rec["recording"]).to_numpy()
        for h in a.models:
            here, mine = (a.hive == h) & ~a.mark & ~a.repeats, (a.rec["hive"] == h).to_numpy() & np.isfinite(hour)
            calm, bad = v[here & ~y], v[here & y]
            rec = a.rec[mine].reset_index(drop=True)
            day, scored = smooth_by_hive(rec, hour[mine], 24.0), ~rec["baseline"].to_numpy()
            row[h] = {"minutes": int(here.sum()), "shift": float((bad.mean() - calm.mean()) / calm.std()), "auroc": float(auroc(y[here].astype(int), v[here])),
                      "day_auroc": float(auroc(rec["y_alarm"].to_numpy()[scored], day[scored]))}
        out[key] = row
        print(f"  {key}: " + "  ".join(f"{h} {r['shift']:+.2f} SD, {r['auroc']:.2f}, day {r['day_auroc']:.2f}" for h, r in row.items()), flush=True)
    return out


def step(y: np.ndarray, s: np.ndarray, share: float) -> dict:
    """The ``share`` most suspicious of ``s``: how many are really trouble."""
    hit = s >= np.quantile(s, 1 - share)
    return {"n": len(y), "auroc": float(auroc(y, s)), "right": float(y[hit].mean()), "in_trouble": float(hit[y == 1].mean()), "in_calm": float(hit[y == 0].mean())}


def pieces(a: Heard, share: float, feats: np.ndarray, windows: pd.DataFrame) -> tuple[dict, dict, pd.DataFrame]:
    """Five-second pieces: how sure one is, and whether the marked ones carry their minute."""
    of = windows.groupby("clip_id").indices
    w = np.asarray(feats[np.stack([np.sort(of[c])[:12] for c in a.table["clip_id"]])], np.float64)     # (clips, 12, 322)
    cols, n = clip_columns("motion"), len(w)

    def rows(weight: np.ndarray) -> np.ndarray:   # the clip vector from the windows with weight 1
        total = weight.sum(axis=1, keepdims=True)
        mean = np.einsum("cwf,cw->cf", w, weight) / total
        var = np.einsum("cwf,cw->cf", w**2, weight) / total - mean**2
        return np.concatenate([mean, np.sqrt(np.maximum(var, 0))], axis=1)[:, cols].astype(np.float32)

    def answer(v: np.ndarray) -> np.ndarray:
        out = np.empty(n)
        for h, m in a.models.items():
            out[a.hive == h] = _log_odds(_alarm(m, m[:-1].transform(v[a.hive == h])))
        return out

    base = rows(np.ones((n, 12)))
    assert np.nanmax(np.abs(base - a.x) / (np.nanstd(a.x, axis=0) + 1e-9)) < 1e-2, "the audio store and data/features disagree"
    full, square, like = answer(a.x), np.zeros((n, 12, N_GROUPS), np.float32), np.zeros((n, 12))
    for i in range(12):
        left = np.ones((n, 12))
        left[:, i] = 0
        without = rows(left)
        for g in range(N_GROUPS):
            square[:, i, g] = full - answer(np.where(a.group == g, without, a.x))
        only = np.concatenate([w[:, i], np.zeros_like(w[:, i])], axis=1)[:, cols].astype(np.float32)
        spread = cols >= w.shape[2]
        like[:, i] = answer(np.where(spread, a.x, only))   # the minute, if all of it sounded like this piece
        print(f"  piece {i + 1} of 12", flush=True)

    rng, lean, flat = np.random.default_rng(RNG), full > 0, square[:, :, :WHOLE].reshape(n, -1)
    piece = full[:, None] - np.stack([answer(rows(1.0 - (np.arange(12) == i)[None].repeat(n, 0))) for i in range(12)], axis=1)

    def fall(order: np.ndarray, k: int, by_band: bool) -> float:
        if not by_band:
            left = np.ones((n, 12))
            np.put_along_axis(left, order[:, :k], 0, 1)
            return float((full - answer(rows(left)))[lean].mean())
        flat_left = np.ones((n, 12 * WHOLE))
        np.put_along_axis(flat_left, order[:, :k], 0, 1)
        squares, v = flat_left.reshape(n, 12, WHOLE), a.x.copy()
        for g in range(WHOLE):
            keep = squares[:, :, g].copy()
            keep[keep.sum(axis=1) == 0] = 1
            v[:, a.group == g] = rows(keep)[:, a.group == g]
        return float((full - answer(v))[lean].mean())

    any_piece, any_square = np.argsort(rng.random(piece.shape), axis=1), np.argsort(rng.random(flat.shape), axis=1)
    top = flat[lean].argmax(axis=1) % WHOLE
    trust = {"minutes": int(lean.sum()),
             "pieces": {str(k): {"marked": fall(np.argsort(-piece, axis=1), k, False), "random": fall(any_piece, k, False)} for k in (1, 3)},
             "squares": {str(k): {"marked": fall(np.argsort(-flat, axis=1), k, True), "random": fall(any_square, k, True)} for k in (1, 3)},
             "band_of_strongest_square": {KEYS[g]: float((top == g).mean()) for g in range(WHOLE)}}
    scored, y = ~a.mark, (a.table["y_state"].to_numpy() != 0).astype(int)
    for h in a.models:
        here = a.hive == h
        like[here] -= like[here & a.mark].mean()
    minute = full - pd.Series(full[a.mark]).groupby(a.hive[a.mark]).mean().loc[a.hive].to_numpy()
    first = {"piece": step(np.repeat(y[scored], 12), like[scored].ravel(), share), "minute": step(y[scored], minute[scored], share)}
    return first, trust, spots(a, square, full)


def spots(a: Heard, square: np.ndarray, full: np.ndarray) -> pd.DataFrame:
    """What to listen to. The three strongest squares of 300-600 Hz among all red hours in which the keeper's log
    says the queen was gone; the strongest one of the same hive once its new queen was accepted (the lamp's
    mistake); and a healthy minute of that hive, from the mark hour nearest in clock time to the first spot."""
    rec = a.rec.set_index("recording")
    t = a.table[["clip_id", "recording", "hive"]].join(rec[["time", "status", "score_smooth", "baseline"]], on="recording")
    t["row"], t["minute"], t["square"], t["piece"] = np.arange(len(t)), full, square[:, :, 2].max(axis=1), square[:, :, 2].argmax(axis=1)
    t = t[~a.repeats]
    red = t[(t["score_smooth"] >= a.alarm) & ~t["baseline"]]
    lost = red[red["status"] == 1].nlargest(3, "square").assign(kind="lost")
    hive, at = lost["hive"].iloc[0], lost["time"].iloc[0]
    wrong = red[(red["hive"] == hive) & (red["status"] == 3)].nlargest(1, "square").assign(kind="wrong")
    mark = t[t["baseline"] & (t["hive"] == hive)].copy()
    clock = lambda s: s.dt.hour * 60 + s.dt.minute  # noqa: E731
    away = (clock(mark["time"]) - (at.hour * 60 + at.minute)).abs()
    mark["away"] = np.minimum(away, 1440 - away)
    near = mark[mark["away"] == mark["away"].min()]
    calm = near.iloc[[(near["minute"] - mark["minute"].mean()).abs().argmin()]].assign(kind="calm")
    return pd.concat([calm, lost, wrong]).assign(squares=lambda d: [np.round(square[r], 3).tolist() for r in d["row"]])


def calls(y: np.ndarray) -> list[tuple[float, float, int]]:
    """Tones between 300 and 600 Hz that stand clear of the hum: (from, to, Hz), at least a quarter of a second long.
    A description of what is there to hear, for the words beside the picture; the model does not use it."""
    from scipy.signal import stft

    f, t, z = stft(y, SAMPLE_RATE, nperseg=512, noverlap=432, nfft=2048)
    db = 10 * np.log10(np.abs(z) ** 2 + 1e-12)
    band, around = (f >= 300) & (f <= 600), (f >= 200) & (f <= 800)
    clear, hz = db[band].max(axis=0) - np.median(db[around], axis=0) >= CLEAR_DB, f[band][db[band].argmax(axis=0)]
    out, i, gap = [], 0, 6      # a call may fade for up to 60 ms
    while i < len(clear):
        j = i
        while clear[i] and clear[j + 1 : j + 1 + gap].any():
            j += 1 + int(np.flatnonzero(clear[j + 1 : j + 1 + gap])[-1])
        if clear[i] and t[j] - t[i] >= 0.25 and clear[i : j + 1].mean() > 0.7:
            out.append((round(float(t[i]), 1), round(float(t[j]), 1), int(round(float(np.median(hz[i : j + 1][clear[i : j + 1]]))))))
        i = j + 1
    return out


def samples(a: Heard, feats: np.ndarray, windows: pd.DataFrame) -> dict:
    """The reason of every sample recording of the page: the model that never heard its hive, on the recording as it
    was before the page's OGG copy was made. Also what that copy does to a score, since phones compress sound too."""
    import soundfile as sf

    from beehive.explain import why
    from beehive.features import Acoustic, acoustic_features
    from beehive.audio import split_windows

    of, tool, gaps, moved = windows.groupby("clip_id").indices, Acoustic("cpu"), [], []
    times = a.table["recording"].map(a.rec.set_index("recording")["time"]).dt.strftime("%Y-%m-%dT%H:%M")
    for path in sorted((STATIC / "data" / "samples").glob("*.json")):
        s = json.loads(path.read_text(encoding="utf-8"))
        mine = a.table[(a.hive == s["hive"]) & (times == s["time"])]["clip_id"].to_numpy()
        x = np.asarray(feats[np.sort(of[mine[min(2, len(mine) - 1)]])])            # as scripts/07_web_data.py picks it
        bee = np.array([w["p_bee"] >= 0.5 for w in s["analysis"]["windows"]])
        said, model = s["analysis"]["verdict"]["score_raw"], a.models[s["hive"]]
        total = lambda r: r["base"] + sum(r["parts"])  # noqa: E731
        reason = why(model, x, bee, [0, len(x)])
        gaps.append(abs(total(reason) - said))
        y, _ = sf.read(STATIC / s["file"], dtype="float32")
        moved.append(total(why(model, acoustic_features(split_windows(y), tool), bee, [0, len(x)])) - total(reason))
        s["analysis"]["why"] = reason
        write(path, s, separators=(",", ":"))
    assert max(gaps) < 0.01, "a sample's shares do not add up to the score it shows"
    print(f"{len(gaps)} sample recordings: base + shares against the score shown, worst gap {max(gaps):.4f}; the OGG copy moves a score by {np.median(np.abs(moved)):.3f} (median), {np.mean(moved):+.3f} on average")
    return {"recordings": len(moved), "median_move": float(np.median(np.abs(moved))), "mean_move": float(np.mean(moved)), "largest_move": float(np.abs(moved).max())}


def write_spots(found: pd.DataFrame) -> list[dict]:
    import soundfile as sf

    folder, clips = STATIC / "samples" / "why", pd.read_csv(DATA_DIR / "processed" / "clips.csv").set_index("clip_id")
    folder.mkdir(parents=True, exist_ok=True)
    store, out = np.memmap(DATA_DIR / "processed" / "audio_8k.i16", "<i2", "r"), []
    for i, r in enumerate(found.itertuples()):
        c, name = clips.loc[r.clip_id], f"{r.kind}{'' if r.kind != 'lost' else i}"
        y, at = np.asarray(store[c["offset"] : c["offset"] + c["n_samples"]], np.float32) / 32767.0, int(r.piece) * 5
        sf.write(folder / f"{name}.mp3", y, SAMPLE_RATE, format="MP3")      # every phone decodes it
        found_here = [v for v in calls(y) if r.kind == "calm" or (v[1] > at and v[0] < at + 5)]
        out.append({"id": name, "kind": r.kind, "file": f"samples/why/{name}.mp3", "hive": r.hive, "time": pd.Timestamp(r.time).strftime("%Y-%m-%dT%H:%M"),
                    "status": int(r.status), "at": at, "adds": round(float(r.square), 2), "day": round(float(r.score_smooth), 3), "calls": found_here,
                    "squares": [[round(float(v), 2) for v in row] for row in r.squares]})
    return out


def write(path: Path, value, **kw) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, allow_nan=False, **kw) + ("\n" if kw.get("indent") else ""), encoding="utf-8", newline="\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pieces", action="store_true", help="also the five-second pieces; needs data/processed")
    args = ap.parse_args()
    kept = json.loads((REPORTS_DIR / "why.json").read_text(encoding="utf-8")) if (REPORTS_DIR / "why.json").is_file() else {}
    page = json.loads((STATIC / "data" / "why.json").read_text(encoding="utf-8")) if (STATIC / "data" / "why.json").is_file() else {}
    a = Heard()
    own = split(a)
    gap = np.abs(own.sum(axis=1) - a.rec["score_own"].to_numpy()).max()
    print(f"the seven shares add up to the hour's score, worst gap {gap:.1e}")
    even = plain(a)
    table, note = bands(a, own)
    table.to_csv(TABLES_DIR / "why_bands.csv", index=False, float_format="%.4f", lineterminator="\n")
    scored = ~a.rec["baseline"].to_numpy()
    share, y = note["red"] / note["hours"], a.rec["y_alarm"].to_numpy()[scored]
    ladder = {**{k: v for k, v in kept.get("ladder", {}).items() if k in ("piece", "minute")},
              "hour": step(y, a.rec["score_own"].to_numpy()[scored], share), "day": step(y, a.rec["score_smooth"].to_numpy()[scored], share)}
    trust, copies, examples = kept.get("pieces"), kept.get("ogg_copies"), page.get("spots", [])
    if args.pieces:
        store = np.load(DATA_DIR / "processed" / "feat_acoustic.npy", mmap_mode="r"), pd.read_csv(DATA_DIR / "processed" / "windows.csv")
        copies = samples(a, *store)
        first, trust, found = pieces(a, share, *store)
        ladder, examples = {**first, **ladder}, write_spots(found)

    def digits(v):
        return {k: digits(x) for k, x in v.items()} if isinstance(v, dict) else round(v, 4) if isinstance(v, float) else v

    write(REPORTS_DIR / "why.json", digits({
        "what": "Leave-one-hive-out models of the shipped recipe. Shares: Shapley's rule over seven groups of features. See scripts/10_why.py.",
        "lamp": note, "plain": even, "shares_add_up_to": float(gap), "repeated_minutes": int(a.repeats.sum()), "minutes": len(a.repeats),
        "ladder": {k: ladder[k] for k in ("piece", "minute", "hour", "day") if k in ladder}, "pieces": trust, "ogg_copies": copies}), indent=1)
    write(STATIC / "data" / "why.json", {"bands": [list(b) for b in BANDS_VI], "hives": {h: np.round(own[(a.rec["hive"] == h).to_numpy()] * 1000).astype(int).tolist() for h in a.models},
                                         "spots": examples}, separators=(",", ":"))
    print("wrote reports/why.json, reports/tables/why_bands.csv, web/static/data/why.json" + (" and the samples' reasons" if args.pieces else ""))


if __name__ == "__main__":
    main()
