"""Keep the offline report reader usable without model or audio dependencies."""

import json
import subprocess
import sys
from pathlib import Path


def test_report_summary_offline(tmp_path):
    script = Path(__file__).resolve().parents[1] / "scripts" / "summarize_auroc.py"
    stdout = subprocess.check_output([sys.executable, "-I", "-S", str(script)], cwd=tmp_path, text=True)
    results = json.loads(stdout)
    assert set(results) == {"hive", "device", "cohort"}
    for split, expected in (("hive", 0.81), ("device", 0.69), ("cohort", 0.59)):
        row = results[split]
        assert (row["n"], row["n_alarm"]) == (1184, 417)
        assert round(row["auroc"], 2) == expected
        assert row["ci_low"] <= row["auroc"] <= row["ci_high"]
