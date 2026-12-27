"""One line per inference, so that every answer the product gave can be found again.

A trace says which model answered (name, version, hash of the model file and of the rules),
what it was given (a hash of the audio bytes, its length and rate; never the sound, the file
name or the sensor values), each step with its duration, and what came out (status, scores,
the mark, close calls, share of windows per label). Errors are traced too.

Lines go to ``<dir>/suy_luan-YYYY-MM-DD.jsonl``, one file per day, files older than
``keep_days`` are removed. ``BEEHIVE_TRACE_DIR`` moves the folder, ``BEEHIVE_TRACE=0`` turns
tracing off. Writing a trace never breaks an analysis: a failure to write is counted, not raised.
"""

from __future__ import annotations

import hashlib
import json
import os
import threading
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .config import DATA_DIR

SCHEMA = 1
PREFIX = "suy_luan-"
VERDICT_KEYS = ("status", "alarm", "lean", "mode", "p_alarm", "score_raw", "score", "threshold", "mark", "nobee_share", "confident", "close_call")


def fingerprint(data: bytes) -> str:
    """Short hash of an upload: the same file gives the same trace input, nothing can be read back."""
    return hashlib.sha256(data).hexdigest()[:16]


def model_identity(card: dict, bundle: Path | None = None) -> dict:
    """What answered: public name and version, hash of the rules, hash of each model file (``bundle`` is their folder, or the one file)."""
    public = card.get("public", {})
    out = {"name": public.get("name"), "version": public.get("version"), "bundle_version": card.get("version"),
           "rules": hashlib.sha256(json.dumps(card.get("rules", {}), sort_keys=True).encode()).hexdigest()[:12]}
    if bundle is not None:
        for f in [Path(bundle)] if Path(bundle).is_file() else sorted(Path(bundle).glob("*")):
            if f.suffix in (".joblib", ".pt", ".bin") and f.is_file():
                h = hashlib.sha256()
                with open(f, "rb") as fh:
                    for chunk in iter(lambda: fh.read(1 << 20), b""):
                        h.update(chunk)
                out[f.name] = h.hexdigest()[:12]
    return out


class Span:
    """One inference being traced. Steps are timed with ``with span.step("decode")``."""

    def __init__(self, kind: str):
        self.id = uuid.uuid4().hex[:16]
        self.kind = kind
        self.started = time.perf_counter()
        self.record: dict = {"schema": SCHEMA, "trace_id": self.id, "time": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                             "kind": kind, "ok": True, "steps": {}}

    @contextmanager
    def step(self, name: str):
        t0 = time.perf_counter()
        try:
            yield
        finally:
            self.record["steps"][name] = round((time.perf_counter() - t0) * 1000, 1)

    def set(self, **fields) -> None:
        self.record.update(fields)

    def fail(self, stage: str, exc: BaseException, status: int | None = None) -> None:
        self.record.update(ok=False, error={"stage": stage, "type": type(exc).__name__, "message": str(exc)[:300], "http_status": status})

    def result(self, result: dict) -> None:
        """Keep the part of an analysis that explains the verdict."""
        v = result.get("verdict", {})
        self.record["input"] = {**self.record.get("input", {}), "duration_s": result.get("duration_s"),
                                "sample_rate": result.get("source_sample_rate"), "n_windows": result.get("n_windows")}
        self.record["output"] = {**{k: v.get(k) for k in VERDICT_KEYS}, "p": v.get("p"), "counts": v.get("counts"),
                                 "unsure_share": v.get("unsure_share"), "mark_source": result.get("mark", {}).get("source"),
                                 "sensors_used": result.get("sensors", {}).get("used")}


class Tracer:
    def __init__(self, directory: Path | None = None, keep_days: int = 90, enabled: bool | None = None):
        self.dir = Path(directory or os.environ.get("BEEHIVE_TRACE_DIR") or DATA_DIR / "traces")
        self.keep_days = keep_days
        self.enabled = os.environ.get("BEEHIVE_TRACE", "1") != "0" if enabled is None else enabled
        self.lock = threading.Lock()
        self.write_errors = 0
        self._cleaned: str | None = None

    def start(self, kind: str) -> Span:
        return Span(kind)

    def finish(self, span: Span) -> str:
        span.record["ms"] = round((time.perf_counter() - span.started) * 1000, 1)
        if self.enabled:
            day = span.record["time"][:10]
            try:
                with self.lock:
                    self.dir.mkdir(parents=True, exist_ok=True)
                    with open(self.dir / f"{PREFIX}{day}.jsonl", "a", encoding="utf-8") as fh:
                        fh.write(json.dumps(span.record, ensure_ascii=False, default=str) + "\n")
                    if self._cleaned != day:
                        self._cleaned = day
                        self._clean(day)
            except OSError:
                self.write_errors += 1
        return span.id

    def _clean(self, today: str) -> None:
        limit = (datetime.fromisoformat(today) - timedelta(days=self.keep_days)).strftime("%Y-%m-%d")
        for f in self.dir.glob(f"{PREFIX}*.jsonl"):
            if f.stem[len(PREFIX):] < limit:
                f.unlink(missing_ok=True)

    # ---- reading back -----------------------------------------------------------------------
    def read(self, days: int = 7) -> list[dict]:
        if not self.dir.is_dir():
            return []
        out = []
        for f in sorted(self.dir.glob(f"{PREFIX}*.jsonl"))[-days:]:
            for line in f.read_text(encoding="utf-8").splitlines():
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    continue  # a line cut short by a crash
        return out

    def find(self, trace_id: str, days: int = 400) -> dict | None:
        return next((r for r in reversed(self.read(days)) if r.get("trace_id") == trace_id), None)


def summary(records: list[dict]) -> dict:
    """Numbers to watch: how many, how many failed and where, how slow, what was answered."""
    def pct(values, q):
        v = sorted(values)
        return round(v[min(len(v) - 1, int(q * len(v)))], 1) if v else None

    ok = [r for r in records if r.get("ok")]
    analyses = [r for r in ok if r.get("kind") == "analyze" and "output" in r]
    status: dict[str, int] = {}
    errors: dict[str, int] = {}
    models: dict[str, int] = {}
    for r in ok:
        s = (r.get("output") or {}).get("status")
        if s:
            status[s] = status.get(s, 0) + 1
    for r in records:
        if not r.get("ok"):
            e = r.get("error", {})
            key = f"{e.get('stage')}: {e.get('type')}"
            errors[key] = errors.get(key, 0) + 1
        m = r.get("model") or {}
        key = f"{m.get('version')} / {m.get('gbm.joblib', m.get('rules'))}"
        models[key] = models.get(key, 0) + 1
    n = len(analyses)
    share = lambda f: round(sum(1 for r in analyses if f(r["output"])) / n, 4) if n else None
    scores = [r["output"]["score_raw"] for r in analyses if r["output"].get("score_raw") is not None]
    ms = [r["ms"] for r in records if "ms" in r]
    return {"requests": len(records), "failed": len(records) - len(ok), "errors": errors, "status": status, "models": models,
            "ms_median": pct(ms, 0.5), "ms_p95": pct(ms, 0.95),
            "share_not_confident": share(lambda o: not o.get("confident")), "share_no_mark": share(lambda o: "no_mark" in (o.get("close_call") or [])),
            "share_nobee": share(lambda o: o.get("status") == "nobee"),
            "score_raw_mean": round(sum(scores) / len(scores), 4) if scores else None,
            "first": records[0]["time"] if records else None, "last": records[-1]["time"] if records else None}
