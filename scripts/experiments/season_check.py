"""Every model of the zoo, read the same way: does it hear the queen, or the season?

The label "in order" covers two periods of a hive: the first days, with the original queen (status 0),
and the last weeks, with the accepted new queen (status 3). A model that only tells early summer from
late summer scores well on "trouble against in order" without hearing any queen. So each model's daily
score (own mark, 24-hour mean) is ranked four times, on each of the three hard splits:

    all              trouble (1, 2) against in order (0, 3)
    loss             trouble against the original queen (0)
    recovery         trouble against the accepted new queen (3)
    early_vs_late    0 against 3, both in order: 0.5 is the ideal, 1 is a pure calendar

    python scripts/experiments/season_check.py     # needs the reports/predictions/ of 03_ml.py and 04_deep.py

Nothing is trained here. Python's standard library only. Writes reports/tables/season_check.csv.
"""

from __future__ import annotations

import csv
import math
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from check_report import auroc, score  # noqa: E402

SPLITS = ("hive", "device", "cohort")
QUESTIONS = ("all", "loss", "recovery", "early_vs_late")


def hours(path: Path) -> dict[str, list[dict]]:
    hives: dict[str, list[dict]] = {}
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            p = min(max(1 - float(r["p_queenright"]), 1e-4), 1 - 1e-4)
            hives.setdefault(r["hive"], []).append({"t": datetime.fromisoformat(r["time"]), "status": int(r["status"]), "raw": math.log(p / (1 - p))})
    for rows in hives.values():
        rows.sort(key=lambda r: r["t"])
    return hives


def four_questions(path: Path) -> dict[str, float]:
    rows = score(hours(path))
    calm_early, calm_late, trouble = ([r["day_score"] for r in rows if r["status"] in k] for k in ((0,), (3,), (1, 2)))
    return dict(zip(QUESTIONS, (auroc(calm_early + calm_late, trouble), auroc(calm_early, trouble), auroc(calm_late, trouble), auroc(calm_late, calm_early))))


def main() -> None:
    folder, out = ROOT / "reports" / "predictions", []
    for path in sorted(folder.glob("ml_*_hive.csv")) + sorted(folder.glob("dl_*_hive.csv")):
        model = path.name[: -len("_hive.csv")]
        out += [{"model": model, "split": s, **four_questions(p)} for s in SPLITS if (p := folder / f"{model}_{s}.csv").is_file()]
    with (ROOT / "reports" / "tables" / "season_check.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["model", "split", *QUESTIONS], lineterminator="\n")
        w.writeheader()
        w.writerows({k: v if isinstance(v, str) else f"{v:.4f}" for k, v in r.items()} for r in out)
    by = {(r["model"], r["split"]): r for r in out}
    print(f"{'':28s}" + "".join(f"{s:^29s}" for s in SPLITS) + "\n" + f"{'model':28s}" + "  all  loss  reco  0vs3      " * 3)
    for m in sorted({r["model"] for r in out}, key=lambda m: -min(by[m, s][q] for s in SPLITS if (m, s) in by for q in ("loss", "recovery"))):
        print(f"{m:28s}" + "".join("".join(f"{by[m, s][q]:5.2f} " for q in QUESTIONS) + "     " if (m, s) in by else " " * 29 for s in SPLITS))


if __name__ == "__main__":
    main()
