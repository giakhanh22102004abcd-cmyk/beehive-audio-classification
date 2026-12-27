"""Round 30 (lần 54): a hive that has fallen silent. Does the loudness of its hum tell, without calling a living colony silent?

WHY. When a colony leaves its box or dies, the recorder goes on recording. Until today the station then wrote "no recording, look at the
battery", because a recording in which no bees are heard was put aside like one that never came; and the step that listens for bees
puts aside only 19 of 100 windows without them (docs/phan_bien.md, question 21), so most recordings of an empty box would even be given a
colour. Native bees (Apis cerana), which many yards of Viet Nam keep, are known for leaving their box.
One number needs no learning and is already measured for every window: how loud the band of the hum is, against the hive's own healthy
days. The power of many sources that do not keep step grows with their number, so a tenth of the power, 10 dB less, is what a tenth of the
bees would leave.

WHAT IS NOT KNOWN, AND STAYS SO. The group has no recording of a box whose bees have left. This round measures one side alone: how
often a living colony would be called silent. How surely an empty box is caught is NOT measured, and that is said wherever the notice is
described. A recorder that sets its own volume (question 29) hides the sign.

KNOWN BEFORE THIS WAS WRITTEN. Round 9: loudness against the hive's own healthy sound says nothing of the queen (AUROC 0.505; the
median of the queenless hours lies -0.2 to +1.0 dB from it). Of round 15's table of days, four rows were seen: the overall level of one
hive in Montréal was -27 dB of full scale on its first day and -20, -20 and -22 on the next three. Nothing of what follows has been
computed.

WHAT IS MEASURED.
    loudness     of a window: its level in dB, averaged over time and over the Mel bands between 150 and 600 Hz (the wing beat and its second
                 harmonic): ``level_db`` plus the mean of ``band_mean`` there. A window without any signal counts as the floor, -100 dB.
                 Of a recording: the median over its windows, so that a car or a bird does not count.
    difference   minus the median loudness of the hive's healthy recordings: the first 12 hours in California, the marks of round 15 in
                 Montréal
    silent       the last N recordings that are not healthy ones all lie D dB or more below them. A call is the moment a hive becomes silent.
Every first minute of the 1,222 recordings of SBCM (four hives) and of the 1,394 of UrBAN. All of these boxes were full of bees, with or
without a queen: every call is a wrong one.

RULES, FIXED BEFORE ANY OF THIS WAS COMPUTED (2026-12-27). D is 10 dB, from the reasoning above and not from the recordings.
  S1 N is the smallest of 3, 6, 12 and 24 with which the four hives of California are called silent at most once in all.
  S2 Montréal, another farm and another recorder, must agree: at most one call in all its hives with that N. If it does not, the next N
     is tried, up to 24. If no N holds both, no such notice goes into the product, and only the wrong words are mended.
  S3 If one does, station and page tell it by what is measured ("the hum is far softer than on its healthy days"), name what may lie behind it
     (the bees have left or died; the microphone has fallen or is sealed with propolis; its volume was changed), and send the keeper to look
     that day. They never say that the colony has left.
  S4 The number of calls, the days it was counted on and the upper end of what that allows (three over the days, when there is none) are published
     together, with the sentence that catching was not measured.
  S5 D of 6, 8, 12 and 15 dB, and how far the hum sinks in the quietest hours, are reported and decide nothing.
  S6 The model, its lines and the healthy sound do not change.
One run. No setting is changed after it. (27/12/2026, 12:04. Written after it, and changing no rule: the first run counted the days of a hive from
its first recording to its last, 184 in all; now only what was really recorded counts, 76, which makes the claim of S4 smaller.)

    python scripts/experiments/round30_silent_hive.py          # the tables, from the loudness kept in reports/tables
    python scripts/experiments/round30_silent_hive.py hear     # measure every recording again; needs the audio
    python scripts/experiments/round30_silent_hive.py check    # the counting, on made-up numbers
"""

from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(ROOT / "scripts" / "experiments")]
DATA = Path(os.environ.get("BEEHIVE_DATA_DIR", ROOT / "data"))
TABLES = ROOT / "reports" / "tables"
KEPT = TABLES / "round30_loudness.csv"
RATE, FLOOR, HUM = 8000, -100.0, (150, 600)
LEAST, MUST, ASKED, MOST = (3, 6, 12, 24), 10, (6, 8, 10, 12, 15), 1
FARMS = ("California", "Montréal")


def hum(x: np.ndarray) -> np.ndarray:
    """Loudness of windows (..., 322 numbers) in the band of the hum, dB."""
    from beehive.features import acoustic_names
    from round27_one_number import bands

    names = acoustic_names()
    return x[..., names.index("level_db")] + x[..., [names.index(f"band_mean_{b}") for b in bands(*HUM)]].mean(-1)


def minute(i: int) -> float:
    """Loudness of one first minute of SBCM."""
    from beehive.audio import resample, split_windows
    from beehive.inference import SILENT_RMS
    from beehive.light import acoustic

    y = np.array(np.load(DATA / "tmp" / "round19_first_minutes.npy", mmap_mode="r")[i]) / np.float32(32767)
    wins = split_windows(resample(y, RATE))
    out, heard = np.full(len(wins), FLOOR), np.sqrt(np.mean(wins**2, axis=1)) >= SILENT_RMS
    if heard.any():
        out[heard] = hum(acoustic(wins[heard]))
    return float(np.median(out))


def hear() -> None:
    """The loudness of every recording, kept in one table: the rest needs no audio."""
    from beehive.experiment import baseline_mask
    from check_training import FOLDER, load
    from round19_compressed_files import first_minutes
    from round22_rain_and_wind import farm_windows

    _, table = load()
    mine = table.loc[table.sort_values("clip_id").drop_duplicates("recording").index].reset_index(drop=True)
    first_minutes(mine["clip_id"].to_numpy())
    rec = pd.read_csv(FOLDER / "sbcm_recordings.csv", parse_dates=["time"]).sort_values(["hive", "time"]).reset_index(drop=True)
    rec["y_alarm"] = rec["status"].isin([1, 2]).astype(int)
    rec["healthy"] = baseline_mask(rec)
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as pool:
        loud = pd.Series(list(pool.map(minute, range(len(mine)), chunksize=16)), index=mine["recording"])
    home = rec.assign(farm=FARMS[0], loudness=rec["recording"].map(loud))
    there, x = farm_windows()
    away = there.assign(farm=FARMS[1], healthy=there["is_mark"], loudness=np.median(hum(x), axis=1))
    out = pd.concat([home, away])[["farm", "hive", "time", "healthy", "loudness"]].sort_values(["farm", "hive", "time"])
    assert out["loudness"].notna().all() and len(out) == 1222 + 1394
    out.to_csv(KEPT, index=False, float_format="%.2f", lineterminator="\n")


def calls(soft: np.ndarray, n: int) -> tuple[int, int]:
    """How often a hive becomes silent, and at how many of its recordings it is, when ``n`` soft ones in a row make it so."""
    run, begun, inside = 0, 0, 0
    for s in soft:
        run = run + 1 if s else 0
        begun += run == n
        inside += run >= n
    return begun, inside


def below(kept: pd.DataFrame) -> pd.DataFrame:
    """Every recording that is not a healthy one, and how far its hum lies from them."""
    own = kept[kept["healthy"]].groupby(["farm", "hive"])["loudness"].median().rename("own")
    out = kept[~kept["healthy"]].join(own, on=["farm", "hive"]).dropna(subset=["own"])
    return out.assign(off=out["loudness"] - out["own"]).sort_values(["farm", "hive", "time"])


def count(off: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (farm, hive), g in off.groupby(["farm", "hive"]):
        gap = g["time"].diff().dt.total_seconds().dropna() / 3600
        days = gap[gap <= 2].sum() / 24   # what was really recorded: a stretch without a recording counts for nothing
        for d in ASKED:
            for n in LEAST:
                begun, inside = calls((g["off"] <= -d).to_numpy(), n)
                rows.append({"farm": farm, "hive": hive, "dB": d, "in_a_row": n, "recordings": len(g), "days": days, "calls": begun, "recordings_silent": inside})
    return pd.DataFrame(rows)


def judge(table: pd.DataFrame) -> int | None:
    """N by the rules S1 and S2, or None."""
    at = table[table["dB"] == MUST].groupby(["in_a_row", "farm"])["calls"].sum()
    return next((n for n in LEAST if all(at[n, f] <= MOST for f in FARMS)), None)


def check() -> None:
    assert calls(np.array([1, 1, 1, 0, 1, 1, 1, 1], bool), 3) == (2, 3)
    assert calls(np.array([1, 1, 0], bool), 3) == (0, 0)
    t = pd.date_range("2026-01-01", periods=40, freq="h")
    made = pd.concat([pd.DataFrame({"farm": f, "hive": h, "time": t, "healthy": np.arange(40) < 12, "loudness": -30.0}) for f in FARMS for h in "ab"], ignore_index=True)
    assert judge(count(below(made))) == 3
    lull = (made["hive"] == "a") & made["time"].dt.hour.between(1, 4) & ~made["healthy"]   # four soft hours in one night, at both farms
    assert judge(count(below(made.assign(loudness=np.where(lull, -45.0, -30.0))))) == 3    # one call at each: allowed
    both = made["time"].dt.hour.between(1, 4) & ~made["healthy"]
    assert judge(count(below(made.assign(loudness=np.where(both, -45.0, -30.0))))) == 6
    assert judge(count(below(made.assign(loudness=np.where(made["healthy"], -30.0, -45.0))))) is None
    print("the counting is right")


def main() -> None:
    kept = pd.read_csv(KEPT, parse_dates=["time"])
    off = below(kept)
    table, n = count(off), None
    n = judge(table)
    total = table.groupby(["farm", "dB", "in_a_row"], as_index=False).agg(hives=("hive", "nunique"), recordings=("recordings", "sum"), days=("days", "sum"),
                                                                         calls=("calls", "sum"), recordings_silent=("recordings_silent", "sum"))
    table.to_csv(TABLES / "round30_silent_hive_by_hive.csv", index=False, float_format="%.1f", lineterminator="\n")
    total.to_csv(TABLES / "round30_silent_hive.csv", index=False, float_format="%.1f", lineterminator="\n")
    lull = off.groupby(["farm", "hive"])["off"].describe(percentiles=[0.01, 0.05, 0.5, 0.95]).drop(columns=["mean", "std"]).reset_index()
    lull.to_csv(TABLES / "round30_how_soft.csv", index=False, float_format="%.1f", lineterminator="\n")
    print(total[total["dB"] == MUST].to_string(index=False))
    print(lull.round(1).to_string(index=False))
    mine = total[(total["dB"] == MUST) & (total["in_a_row"] == n)]
    days, wrong = mine["days"].sum(), mine["calls"].sum()
    pd.DataFrame([{"rule": "S1 and S2: recordings in a row, 10 dB softer", "found": n if n else "none", "wrong_calls": wrong if n else "", "days": round(days, 1) if n else "",
                   "at_most_in_100_days": round(300 / days, 1) if n and not wrong else ""}]).to_csv(TABLES / "round30_verdict.csv", index=False, lineterminator="\n")
    print(f"N = {n}; wrong calls {wrong} in {days:.1f} days of hives" if n else "no N holds both rules")


if __name__ == "__main__":
    {"hear": hear, "check": check}.get(next(iter(sys.argv[1:]), ""), main)()
