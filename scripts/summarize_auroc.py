"""Extract comparable AUROCs from the archived report without training a model."""
import json
from pathlib import Path


def parse_constant(token):
    # Undefined delays and post-acceptance shares in the original report.
    if token == "NaN":
        return None
    raise ValueError(f"Unexpected numeric value: {token}")


def summary(report):
    results = {}
    for split in ("hive", "device", "cohort"):
        row = report["protocols"][split]["own_mark_day"]
        lo, score, hi = (row[key] for key in ("ci_low", "auroc", "ci_high"))
        if not 0 <= lo <= score <= hi <= 1:
            raise ValueError(f"Invalid AUROC interval for {split}")
        if not 0 < row["n_alarm"] < row["n"]:
            raise ValueError(f"Invalid class counts for {split}")
        results[split] = {k: row[k] for k in ("n", "n_alarm", "auroc", "ci_low", "ci_high")}
    return results


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "reports" / "final.json"
    data = json.loads(path.read_text(encoding="utf-8"), parse_constant=parse_constant)
    print(json.dumps(summary(data), indent=2, allow_nan=False))
