"""How old may the healthy sound of a hive become before its lamp can no longer be trusted?

A count over what is published, nothing is fitted, tried or chosen: the hourly scores of models that never heard the hive
(reports/predictions/final_hive.csv), read as the product reads them (the first 12 hours are the healthy sound, mean of the last 24
hours, at least 8 recordings, the two shipped lines). The calm hours are sorted by the days since the healthy sound was recorded,
and apart by which queen is in the hive: hours under the first queen show what time alone does; under a new one the colony itself
has changed too.

    python scripts/experiments/healthy_sound_age.py          # writes reports/tables/healthy_sound_age.csv
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from beehive.inference import monitor  # noqa: E402

BINS = ((0, 3), (3, 7), (7, 14), (14, 31))   # days since the healthy sound; the oldest scored hour is 30.2 days old
QUEEN = {0: "first queen", 3: "new queen, accepted"}


def main() -> None:
    rules = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    rec = pd.read_csv(ROOT / "reports" / "predictions" / "final_hive.csv", parse_dates=["time"]).sort_values(["hive", "time"])
    hours = []
    for hive, g in rec.groupby("hive"):
        mark = g["baseline"].astype(bool)
        series = monitor([{"t": str(t), "score_raw": z, "mark": bool(m)} for t, z, m in zip(g["time"], g["score_raw"], mark)], rules)["series"]
        later = g[~mark]
        assert len(series) == len(later)
        old = (later["time"] - g.loc[mark, "time"].max()).dt.total_seconds() / 86400
        hours += [{"hive": hive, "days": d, "status": s, "lit": x["level"] != "queenright", "score": x["score"]}
                  for d, s, x in zip(old, later["status"], series) if x["recordings"] >= rules["monitor_min_recordings"]]
    h = pd.DataFrame(hours)
    rows = []
    for status, queen in QUEEN.items():
        for lo, hi in BINS:
            here = h[(h["status"] == status) & (h["days"] >= lo) & (h["days"] < hi)]
            for hive, g in [("all", here), *here.groupby("hive")] if len(here) else []:
                rows.append({"queen": queen, "from_day": lo, "to_day": hi, "hive": hive, "hours": len(g), "lit": g["lit"].mean(), "day_score": g["score"].mean()})
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "reports" / "tables" / "healthy_sound_age.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(out.round(3).to_string(index=False))
    print("\nthe last scored hour, in days since the healthy sound: " + ", ".join(f"{hive} {d:.1f}" for hive, d in h.groupby("hive")["days"].max().items()))


if __name__ == "__main__":
    main()
