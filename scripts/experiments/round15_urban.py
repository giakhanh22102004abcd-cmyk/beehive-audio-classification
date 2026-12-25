"""Round 15 (lần 38): the shipped model on a farm and a recorder it has never heard (UrBAN 2022).
An evaluation only: nothing is fitted, tuned, chosen or adopted on these recordings.

DATA. UrBAN (MuSAELab, Montréal, CC BY 4.0). A recording lasts about 15 minutes and starts every
30 minutes. ``urban_fetch.py`` keeps seconds 30 to 90 of each (one minute, the unit the model was
fitted on) from eight packs: hive 6 1-20 June and 4-12 July, hives 3690 and 3693 2-7 June and 4-12
July 2022 (the scope the user allowed on 2026-12-14). The audio is not redistributed.

LABELS, from inspections_2022.csv, read before any recording was scored (dates as in the file
names; whole days only, so a few hours of difference between file time and UTC change nothing):
  hive 6    no queen (QL)  1-6 June   2/6 "no queen cells or eggs", splits made from it; 7/6 still
                                      queenless, queen cells seen
            left out       7-14 June  queen cells, then a virgin queen; the day she appeared is unknown
            new queen (NQ) 15-20 June 14/6 "walk away splits successful. queen seen"; 20/6 queenright.
                                      Queen present, perhaps not laying yet.
            queenright(QR) 4 July     4/7 queenright, 16 frames of bees
            left out       5-11 July  the queen went (or the hive swarmed) somewhere in these days
            no queen (QL)  12 July    11/7 in the evening: queenless
  3690      QL 2-7 June (2/6 queenless, egg frame added; 7/6 10+ uncapped queen cells)
            QR 4-12 July (4/7 queenright 18 frames of bees; 11/7 and 19/7 queenright)
  3693      QL 2-7 June (2/6 queenless, no eggs; 7/6 queen cells)
            QR 4-12 July (4/7 queenright 14 frames of bees; 11/7 and 19/7 queenright); swarmed 27/6
The three June losses are one event (one day, one farm, splits made from all three); 12 July in
hive 6 is the second. Alarm (y = 1) = QL. Calm (y = 0) = QR and NQ.

THE PRODUCT, AS SHIPPED (models/nghe_to, card.json rules, no sensors): each one-minute recording
goes through HiveAnalyzer -> verdict: "nobee" if half its windows or more hold no bee sound (not
scored, as the app shows no reading for it), else score_raw = logit(alarm probability). Mark of a
hive = mean score_raw of its first 12 hours of recordings on 4 July (the first day known in order
for all three; at least 3 recordings). Daily score = ``inference.monitor``: mean of (score_raw -
mark) over the hive's other recordings of the last 24 hours. Alarm line 0.2366, watch line 0.1201.

WRITTEN BEFORE ANY RECORDING WAS SCORED (2026-12-14). Nothing below was computed when this was written.

Primary: AUROC of the daily score, the three hives pooled (one line for all, each hive against its
own mark), alarm hours against calm hours, the mark hours left out. 95 % interval: 2000 resamples
of hive-days inside each (hive, label) cell. It is a LOWER bound on the uncertainty: one farm,
three hives, two events.

Known confound, stated with every number that uses 3690 or 3693: for them, no queen is early June
and queenright is early July (both swarmed or nearly between the two). A model that tells June from
July scores well on them without hearing the queen. Only hive 6 has contrasts inside one month.

Secondary, descriptive:
  S1 the same, inside each hive; mean over hives.
  S2 per recording, no mark, no 24 hours (score_raw), pooled: the way papers score. This is the
     number set beside the published unseen-farm AUROC (0.63, Abdollahi 2026, 15-s segments, a
     private archive), with the units stated.
  S3 hive 6 inside one month, score_raw per recording:
     (a) July: 4/7 after the mark hours against 12/7 at the same clock hours (hour-matched);
     (b) June: QL 1-6/6 against NQ 15-20/6 (the "recovery" question of SBCM).
  S4 monitor replay per hive and day: share of recordings at alarm and at watch; status at the
     end of each day. False alarms = alarm share on the QR days of 3690 and 3693 after the mark;
     detection = hive 6 on 12/7.
  S5 recordings and "nobee" share per hive and label (a new microphone may read as "no bees").
  S6 placebo time, per hive: the label sequence shifted circularly along the hive's own labelled
     recordings (every shift but zero), scores kept; one-sided p of the inside-hive AUROC of the
     daily score. No combined p: the three hives share the June event.
  S7 also every recording kept (nobee included where an alarm probability exists): primary again.

Rules, fixed now:
  R1 Every number is reported, whatever it is. UrBAN is a referee for the shipped model; rule 40
     asks for 5 new dated loss events before any model change, and UrBAN gives 2, so no change
     can follow from this round. No threshold, mark rule, window or label is changed after scoring.
  R2 The README may say the product "ranks in the right direction on a new farm" only if the
     primary interval lies above 0.5 AND S3a > 0.5 AND S3b > 0.5 (hive 6, inside one month).
  R3 The README may set S2 beside the published 0.63 only with the units and the farm count; it
     may say "at the published level" only if S2 >= 0.63 and its interval lies above 0.5.
  R4 If the primary is below 0.5, the README says the product does not transfer to this farm as
     shipped. Between, it says the measurement cannot tell.
  R5 If more than half of a hive's recordings are "nobee", that hive is reported as not measurable
     by the product and left out of the primary (S7 keeps it).

ADDED AFTER THE DOWNLOAD, BEFORE ANY LABELLED SCORE WAS LOOKED AT (2026-12-14). Only the number of
recordings per day was read. 1,623 recordings were kept (3.0 GB). The packs of hive 6 are sparse:
June holds 1-4 June (121 recordings, QL) and 16-20 June (178, NQ), nothing between; July holds 7
recordings on 4 July (all inside the 12 mark hours), 39 on 11 July (left out) and 16 on 12 July (QL).
So hive 6 has no queenright recording outside its mark, and S3a cannot be computed: R2 cannot be met,
whatever the other numbers are. The July packs of 3690 and 3693 start at 15:30 and 15:15 on 4 July,
so their mark is the rest of that day (17 and 16 recordings). No rule, label or window is changed.
(The first fetch stopped at the end of a pack that has no end-of-archive blocks; urban_fetch.py now
reads a past-the-end answer as the end, and the second run found nothing missing.)

    python round15_urban.py score     run the model over the fetched recordings (cached)
    python round15_urban.py report    the tables above
    python round15_urban.py loudness  level per hive and day (added after the report was read)
"""

ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")  # the repository

import sys
import wave
from pathlib import Path

sys.path.insert(0, ROOT + "/src")
import numpy as np
import pandas as pd

AUDIO = Path(ROOT) / "data/raw/urban/audio"
CACHE = Path(ROOT) / "data/tmp/round15_scores.csv"
TABLES = ROOT + "/reports/tables/"
LABELS = {  # hive -> list of (first day, last day, label)
    "HIVE-6": [("2022-06-01", "2022-06-06", "QL"), ("2022-06-15", "2022-06-20", "NQ"),
               ("2022-07-04", "2022-07-04", "QR"), ("2022-07-12", "2022-07-12", "QL")],
    "HIVE-3690": [("2022-06-02", "2022-06-07", "QL"), ("2022-07-04", "2022-07-12", "QR")],
    "HIVE-3693": [("2022-06-02", "2022-06-07", "QL"), ("2022-07-04", "2022-07-12", "QR")],
}
MARK_DAY, MARK_HOURS = "2022-07-04", 12.0
N_BOOT = 2000


def say(msg: str) -> None:
    print(msg, flush=True)


def recordings() -> pd.DataFrame:
    rows = []
    for idx in sorted((AUDIO / "index").glob("*.csv")):
        t = pd.read_csv(idx)
        t = t[t["kept"] == "yes"]
        for m in t["member"]:
            hive = m.split("/")[0]
            stem = Path(m).stem
            path = AUDIO / hive / (stem + ".wav")
            if path.is_file():
                d, hm = stem.split("_")[:2]
                rows.append({"hive": hive, "time": pd.to_datetime(f"{d} {hm}", format="%d-%m-%Y %Hh%M"), "path": str(path)})
    rec = pd.DataFrame(rows).sort_values(["hive", "time"]).reset_index(drop=True)
    rec["label"] = rec.apply(lambda r: label_of(r["hive"], r["time"]), axis=1)
    return rec


def label_of(hive: str, t: pd.Timestamp) -> str:
    day = t.strftime("%Y-%m-%d")
    for lo, hi, lab in LABELS.get(hive, []):
        if lo <= day <= hi:
            return lab
    return "out"


def score(rec: pd.DataFrame) -> pd.DataFrame:
    """The product's reading of every recording, cached by path."""
    from beehive.inference import RULES, HiveAnalyzer, verdict

    done = pd.read_csv(CACHE) if CACHE.is_file() else pd.DataFrame(columns=["path"])
    todo = rec[~rec["path"].isin(set(done["path"]))]
    say(f"{len(done)} cached, {len(todo)} to score")
    an = HiveAnalyzer.load(device="cpu")
    rules = {**RULES, **an.card.get("rules", {})}
    out, first = [], not CACHE.is_file()
    for i, path in enumerate(todo["path"]):
        with wave.open(path) as w:
            y = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768.0
            sr = w.getframerate()
        *_, p_state, p_bee = an._windows(y, sr, None)
        v = verdict(p_state, p_bee, rules)
        out.append({"path": path, "status": v["status"], "p_alarm": v["p_alarm"], "score_raw": v["score_raw"],
                    "nobee_share": v["nobee_share"], **{f"p_{k}": v["p"][k] for k in v["p"]}})
        if len(out) == 200 or i == len(todo) - 1:
            pd.DataFrame(out).to_csv(CACHE, mode="w" if first else "a", header=first, index=False)
            first, out = False, []
            say(f"  {i + 1}/{len(todo)}")
    return pd.read_csv(CACHE)


def add_product(rec: pd.DataFrame) -> pd.DataFrame:
    """Mark, own score and the monitor's daily score per recording, as the app computes them."""
    from beehive.inference import RULES, monitor
    import json

    rules = {**RULES, **json.loads(Path(ROOT, "models/nghe_to/card.json").read_text(encoding="utf-8"))["rules"]}
    parts = []
    for hive, g in rec.groupby("hive"):
        g = g.sort_values("time").copy()
        on_mark_day = g["time"].dt.strftime("%Y-%m-%d") == MARK_DAY
        start = g.loc[on_mark_day, "time"].min()
        g["is_mark"] = on_mark_day & (g["time"] < start + pd.Timedelta(hours=MARK_HOURS)) & g["score_raw"].notna()
        entries = [{"t": t.isoformat(), "score_raw": z, "mark": m} for t, z, m in zip(g["time"], g["score_raw"], g["is_mark"]) if np.isfinite(z)]
        m = monitor(entries, rules)
        say(f"{hive}: mark {m['mark']:.3f} from {m['mark_recordings']} recordings" + ("  (fewer than 3)" if m["mark_recordings"] < 3 else ""))
        day = {pd.Timestamp(s["t"]): s for s in m["series"]}
        g["mark"] = m["mark"]
        g["score_own"] = g["score_raw"] - m["mark"]
        g["day_score"] = [day[t]["day"] if (t in day and not k) else np.nan for t, k in zip(g["time"], g["is_mark"])]
        g["level"] = [day[t]["level"] if (t in day and not k) else "" for t, k in zip(g["time"], g["is_mark"])]
        parts.append(g)
    return pd.concat(parts, ignore_index=True)


def auroc(y, s) -> float:
    from sklearn.metrics import roc_auc_score

    y, s = np.asarray(y), np.asarray(s, float)
    ok = np.isfinite(s)
    y, s = y[ok], s[ok]
    return float(roc_auc_score(y, s)) if 0 < y.sum() < len(y) else float("nan")


def boot(t: pd.DataFrame, col: str, seed: int = 0) -> tuple[float, float]:
    """95 % interval resampling hive-days inside each (hive, label) cell."""
    rng = np.random.default_rng(seed)
    t = t.assign(day=t["time"].dt.strftime("%Y-%m-%d"))
    cells = [[g2 for _, g2 in g.groupby("day")] for _, g in t.groupby(["hive", "label"])]
    vals = []
    for _ in range(N_BOOT):
        parts = [days[j] for days in cells for j in rng.integers(0, len(days), len(days))]
        b = pd.concat(parts)
        vals.append(auroc(b["y"], b[col]))
    return float(np.nanpercentile(vals, 2.5)), float(np.nanpercentile(vals, 97.5))


def placebo(t: pd.DataFrame, col: str) -> float:
    t = t.sort_values("time")
    y, s = t["y"].to_numpy(), t[col].to_numpy()
    obs = auroc(y, s)
    null = np.array([auroc(np.roll(y, k), s) for k in range(1, len(y))])
    return float((1 + np.sum(null >= obs)) / (len(null) + 1))


def report(rec: pd.DataFrame) -> None:
    rec = rec.copy()
    rec["day"] = rec["time"].dt.strftime("%Y-%m-%d")
    # S5 and R5
    s5 = rec.groupby(["hive", "label"]).agg(recordings=("path", "size"), nobee=("status", lambda s: float((s == "nobee").mean()))).reset_index()
    say(s5.to_string(index=False))
    nobee = rec.groupby("hive")["status"].apply(lambda s: float((s == "nobee").mean()))
    measurable = [h for h in nobee.index if nobee[h] <= 0.5]
    for h in nobee.index:
        if h not in measurable:
            say(f"R5: {h} has {nobee[h]:.0%} nobee recordings, not measurable by the product; out of the primary")
    kept = rec[(rec["status"] != "nobee")]
    prod = add_product(kept[kept["hive"].isin(measurable)])
    rows = []

    def row(name, t, col, extra=""):
        t = t[t["label"].isin(["QL", "QR", "NQ"])].assign(y=lambda d: (d["label"] == "QL").astype(int))
        t = t[np.isfinite(t[col])]
        a = auroc(t["y"], t[col])
        lo, hi = boot(t, col) if t["y"].nunique() == 2 else (np.nan, np.nan)
        rows.append({"measure": name, "auroc": a, "ci_low": lo, "ci_high": hi, "alarm_n": int(t["y"].sum()), "calm_n": int((1 - t["y"]).sum()),
                     "hives": t["hive"].nunique(), "note": extra})
        say(f"{name:38s} AUROC {a:.3f} [{lo:.3f}; {hi:.3f}]  alarm {int(t['y'].sum())} calm {int((1 - t['y']).sum())} {extra}")

    no_mark = prod[~prod["is_mark"]]
    row("primary: daily score, pooled", no_mark, "day_score", "3690/3693: June against July")
    for h, g in no_mark.groupby("hive"):
        row(f"S1 inside {h}", g, "day_score")
        p = placebo(g[g["label"].isin(["QL", "QR", "NQ"])].assign(y=lambda d: (d["label"] == "QL").astype(int)).dropna(subset=["day_score"]), "day_score")
        rows[-1]["placebo_p"] = p
        say(f"   S6 placebo p {p:.3f}")
    s1 = np.nanmean([r["auroc"] for r in rows if r["measure"].startswith("S1")])
    rows.append({"measure": "S1 mean inside hives", "auroc": s1})
    say(f"S1 mean inside hives {s1:.3f}")
    row("S2 per recording, no mark, pooled", prod, "score_raw", "papers' way; mark hours kept (no mark is used)")
    h6 = no_mark[no_mark["hive"] == "HIVE-6"]
    a = h6[(h6["day"] == MARK_DAY)]
    clock = set(a["time"].dt.strftime("%H:%M"))
    b = h6[(h6["day"] == "2022-07-12") & h6["time"].dt.strftime("%H:%M").isin(clock)]
    row("S3a hive 6 July, 4/7 vs 12/7 same hours", pd.concat([a, b]), "score_raw", f"{len(clock)} clock times")
    row("S3b hive 6 June, QL vs NQ", h6[h6["label"].isin(["QL", "NQ"]) & (h6["time"] < pd.Timestamp("2022-07-01"))], "score_raw")
    all_rec = add_product(rec[rec["score_raw"].notna()])
    row("S7 primary with nobee recordings kept", all_rec[~all_rec["is_mark"]], "day_score")
    pd.DataFrame(rows).to_csv(TABLES + "round15_urban_summary.csv", index=False, float_format="%.4f")
    # S4 monitor replay per hive and day
    days = prod[~prod["is_mark"]].groupby(["hive", "day"]).agg(
        label=("label", "first"), recordings=("time", "size"), mean_own=("score_own", "mean"),
        alarm_share=("level", lambda s: float((s == "alarm").mean())), watch_share=("level", lambda s: float(s.isin(["alarm", "watch"]).mean())),
        end_score=("day_score", "last"), end_level=("level", "last")).reset_index()
    days = days.merge(rec.groupby(["hive", "day"])["status"].apply(lambda s: float((s == "nobee").mean())).rename("nobee").reset_index(), how="left")
    days.to_csv(TABLES + "round15_urban_days.csv", index=False, float_format="%.4f")
    say(days.to_string(index=False))
    qr = days[(days["label"] == "QR") & (days["hive"] != "HIVE-6")]
    say(f"S4 false alarms: alarm share on QR days of 3690/3693 = {np.average(qr['alarm_share'], weights=qr['recordings']):.3f}, "
        f"watch share {np.average(qr['watch_share'], weights=qr['recordings']):.3f}")
    d12 = days[(days["hive"] == "HIVE-6") & (days["day"] == "2022-07-12")]
    if len(d12):
        say(f"S4 detection: hive 6 on 12/7 ends at {d12['end_score'].iloc[0]:.3f} ({d12['end_level'].iloc[0]}), alarm share {d12['alarm_share'].iloc[0]:.2f}")
    prod.drop(columns=["path"]).to_csv(TABLES + "round15_urban_recordings.csv", index=False, float_format="%.4f")


def loudness() -> None:
    """ADDED AFTER THE REPORT WAS READ (description only): the level of every kept minute (RMS, dBFS)
    per hive and day, next to the product's "nobee" share, to see whether the June/July split of a
    hive is also a change of recording level."""
    rec = recordings()
    lv = []
    for path in rec["path"]:
        with wave.open(path) as w:
            y = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768.0
        lv.append(20 * np.log10(np.sqrt(np.mean(y**2)) + 1e-9))
    rec["dbfs"] = lv
    s = pd.read_csv(CACHE)[["path", "status", "score_raw"]]
    rec = rec.merge(s, on="path")
    rec["day"] = rec["time"].dt.strftime("%Y-%m-%d")
    t = rec.groupby(["hive", "day"]).agg(label=("label", "first"), recordings=("path", "size"), dbfs_median=("dbfs", "median"),
                                        nobee=("status", lambda x: float((x == "nobee").mean())), score_raw_median=("score_raw", "median")).reset_index()
    t.to_csv(TABLES + "round15_urban_loudness.csv", index=False, float_format="%.3f")
    say(t.to_string(index=False))
    for h, g in rec.dropna(subset=["score_raw"]).groupby("hive"):
        say(f"{h}: Spearman(level, score_raw) = {g['dbfs'].corr(g['score_raw'], method='spearman'):.2f}")


def main() -> None:
    what = sys.argv[1] if len(sys.argv) > 1 else "report"
    rec = recordings()
    say(f"{len(rec)} recordings on disk: " + ", ".join(f"{h} {n}" for h, n in rec.groupby("hive").size().items()))
    if what == "score":
        score(rec)
        return
    if what == "loudness":
        loudness()
        return
    s = pd.read_csv(CACHE)
    rec = rec.merge(s, on="path", how="inner")
    report(rec)


if __name__ == "__main__":
    main()
