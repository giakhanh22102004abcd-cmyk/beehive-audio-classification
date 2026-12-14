"""Read the inference traces: the numbers to watch, or one trace by its id.

    python scripts/trace_report.py                 # last 7 days
    python scripts/trace_report.py --days 30
    python scripts/trace_report.py --id 3f2a...    # everything kept about one answer
    python scripts/trace_report.py --failed        # the failed requests, newest last
"""
import argparse
import json

import _bootstrap  # noqa: F401

from beehive.trace import Tracer, summary

ap = argparse.ArgumentParser()
ap.add_argument("--days", type=int, default=7)
ap.add_argument("--id")
ap.add_argument("--failed", action="store_true")
ap.add_argument("--dir")
a = ap.parse_args()
t = Tracer(a.dir)
show = lambda x: print(json.dumps(x, ensure_ascii=False, indent=1))
if a.id:
    show(t.find(a.id) or {"error": "không tìm thấy mã truy vết"})
elif a.failed:
    for r in t.read(a.days):
        if not r.get("ok"):
            print(r["time"], r["trace_id"], r["kind"], r["error"]["stage"], r["error"]["type"], r["error"]["message"])
else:
    show({"folder": str(t.dir), **summary(t.read(a.days))})
