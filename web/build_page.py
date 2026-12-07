"""Fill the page template with the numbers this repo measured, and write web/static/index.html.

    python web/build_page.py

Reads web/static/data/index.json (scripts/06_web_samples.py), reports/results.json
(scripts/05_report.py) and one sample's audio. Nothing on the page is typed by hand: every number
comes from those files, so rerunning the pipelines and this script keeps the page honest.
"""

from __future__ import annotations

import hashlib
import html
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "web" / "page" / "index.template.html"
STATIC = ROOT / "web" / "static"
OUT = STATIC / "index.html"

SHORT = {"bee": "Bình thường", "noqueen": "Mất chúa?", "nobee": "Không có ong"}
LONG = {"bee": "bình thường", "noqueen": "nghi mất ong chúa", "nobee": "không có ong"}
FIRST = "mau-to3-0715"  # the analysis open when the page loads (it ships inline)


def vn_date(iso: str) -> str:
    y, m, d = iso.split("-")
    return f"{d}/{m}/{y}"


def wave_bars(path: Path, n: int = 56) -> str:
    """The loudness of a real sample, as n bars."""
    import soundfile as sf

    y, _ = sf.read(str(path), dtype="float32")
    y = y if y.ndim == 1 else y.mean(axis=1)
    parts = np.array_split(y, n)
    rms = np.array([np.sqrt(np.mean(p**2)) for p in parts])
    h = 18 + 82 * (rms - rms.min()) / max(float(rms.max() - rms.min()), 1e-9)
    return "".join(f'<i style="height:{v:.0f}%"></i>' for v in h)


def hero_rows(items: list[dict]) -> str:
    """Six real recordings for the hero window: the H3 queenless day first, then the others."""
    recs = [i for i in items if i["kind"] == "recording"]
    nq = [i for i in recs if i["status"] == "noqueen"][:2]
    rest = [i for i in recs if i["status"] != "noqueen"]
    pick, seen = list(nq), set()
    for i in rest:  # one per session and status, for variety
        key = (i["session"], i["status"])
        if key not in seen and len(pick) < 6:
            pick.append(i)
            seen.add(key)
    rows = []
    for i in sorted(pick, key=lambda r: (r["date"], r["time"]), reverse=True):
        tone = 2 if i["hive"] == 1 else 4
        rows.append(
            f'                <li class="ui-win__row"><span class="ui-avatar" data-tone="{tone}">T{i["hive"]}</span>'
            f'<span class="ui-win__who">Tổ {i["hive"]}</span><span class="ui-win__sub">{vn_date(i["date"])} · {i["time"]}</span>'
            f'<span class="ui-win__st hv-st" data-k="{i["status"]}">{SHORT[i["status"]]}</span></li>'
        )
    return "\n".join(rows)


def main() -> int:
    index = json.loads((STATIC / "data" / "index.json").read_text(encoding="utf-8"))
    results = json.loads((ROOT / "reports" / "results.json").read_text(encoding="utf-8"))
    items = index["items"]

    # the hero card: a "queenless?" verdict the hand labels agree with (most windows agreeing); else the
    # recording whose windows agree most with the hand labels
    right = [i for i in items if i["status"] == i["hand_status"] == "noqueen"]
    pool = right or [i for i in items if i["kind"] == "recording"]
    hero = max(pool, key=lambda i: i["windows_agree"] or 0)
    hero_rec = json.loads((STATIC / "data" / "recordings" / f"{hero['id']}.json").read_text(encoding="utf-8"))
    counts = hero_rec["analysis"]["verdict"]["counts"]
    sound = counts["bee"] + counts["noqueen"]

    speed = {s["device"]: s for s in results.get("speed", [])}
    gpu_s = speed.get("cuda", speed.get("cpu"))["seconds"]

    # the page shows only what a beekeeper uses; scores and hand labels stay in reports/ and the data files
    # "truth" is what the people who made the data wrote down for that recording, so a visitor can check each verdict
    for i in items:
        i["truth"] = i["hand_status"]
    first_truth = {"truth": next(i["truth"] for i in items if i["id"] == FIRST)}
    keep = ("id", "kind", "title", "time", "hive", "date", "from", "file", "duration_s", "status", "truth")
    first = json.loads((STATIC / "data" / "recordings" / f"{FIRST}.json").read_text(encoding="utf-8"))
    data = {
        "items": [{k: i[k] for k in keep if k in i} for i in items],
        "first": {**{k: first[k] for k in keep if k in first}, **first_truth, "analysis": first["analysis"]},
    }
    data_json = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    n = {k: sum(i["status"] == k for i in items) for k in SHORT}
    recs = [i for i in items if i["kind"] == "recording"]
    tokens = {
        "SPEED_GPU": f"{gpu_s:.0f}" if gpu_s >= 10 else f"{gpu_s:.1f}".replace(".", ","),
        "SPEED_CPU": f"{speed['cpu']['seconds']:.0f}" if "cpu" in speed else "",
        "N_ITEMS": str(len(items)),
        "N_REC": str(len(recs)),
        "N_RIGHT": str(sum(i["status"] == i["truth"] for i in recs)),
        "N_SURE": str(sum(i["confident"] for i in recs)),
        "N_SURE_RIGHT": str(sum(i["confident"] and i["status"] == i["truth"] for i in recs)),
        "N_BEE": str(n["bee"]),
        "N_NOQUEEN": str(n["noqueen"]),
        "N_NOBEE": str(n["nobee"]),
        "HERO_ROWS": hero_rows(items),
        "HERO_TITLE": f"Tổ {hero['hive']} · {vn_date(hero['date'])} · {hero['time']}",
        "HERO_ALT": f"tổ {hero['hive']} ngày {vn_date(hero['date'])}: {LONG[hero['status']]}",
        "HERO_STATUS": hero["status"],
        "HERO_STATUS_VI": SHORT[hero["status"]],
        "HERO_NQ": str(counts["noqueen"]),
        "HERO_SOUND": str(sound),
        "HERO_NB": str(counts["nobee"]),
        "HERO_N": str(len(hero_rec["analysis"]["windows"])),
        # the first 60 windows (two minutes) of that recording, one square each
        "STRIP": "".join(f'<i data-k="{w["label"]}"></i>' for w in hero_rec["analysis"]["windows"][:60]),
        "WAVE": wave_bars(STATIC / "samples" / "mau-to1-0612.ogg"),
        "DATA": data_json,
        # a new app.js gets a new address, so a browser never runs an old copy against a new page
        "APP_V": hashlib.sha1((STATIC / "app.js").read_bytes()).hexdigest()[:10],
    }
    page = TEMPLATE.read_text(encoding="utf-8")
    for k, v in tokens.items():
        page = page.replace(f"@@{k}@@", v if k in ("HERO_ROWS", "WAVE", "STRIP", "DATA", "APP_V") else html.escape(v, quote=False))
    left = sorted(set(re.findall(r"@@([A-Z_]+)@@", page)))
    if left:
        print(f"unfilled tokens: {left}", file=sys.stderr)
        return 1
    OUT.write_text(page, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e3:.0f} kB); hero {hero['id']}, "
          f"10 min in {tokens['SPEED_GPU']} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
