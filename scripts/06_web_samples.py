"""What the web page shows without a server: real recordings and their analyses.

    python scripts/06_web_samples.py            # add --reuse to keep recordings already analysed

* Every one of the 35 NU-Hive recordings (10 minutes each) is analysed by a copy of the app's model
  refit WITHOUT that recording (five folds by recording, scripts/09_recording_folds.py), so the page
  shows what the app says about a recording it has never heard, from a hive it knows. What it says
  about a hive day it has never heard is measured in reports/ (02 step 3, 08), not shown on the page.
  Written to web/static/data/recordings/<id>.json.
* Three one-minute excerpts are also saved as audio (web/static/samples/<id>.ogg), so a visitor can
  listen to them and, with the server running, send them to the live model.
* web/static/data/index.json lists all of them, with the verdict the hand labels would give.

Needs: scripts/01_build_dataset.py, 02_pipeline_b.py and 09_recording_folds.py run first.
"""

import _bootstrap  # noqa: F401

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import soundfile as sf

from beehive.config import CLASS_KEYS, CLIP_SECONDS, MODELS_DIR, RAW_DIR, ROOT, SAMPLE_RATE, TABLES_DIR
from beehive.dataset import load_audio, parse_lab, parse_name, window_labels
from beehive.inference import BUNDLE_PATH, HiveAnalyzer, spectrogram_png, verdict

STATIC = ROOT / "web" / "static"
OUT_AUDIO = STATIC / "samples"
OUT_DATA = STATIC / "data"
EXCERPT_S = 60
N_WIN = int(EXCERPT_S / CLIP_SECONDS)
PICTURE_W = 900

# (id, session, the hand label the excerpt should be rich in, Vietnamese title). The id and title name
# only the hive and the day: the page shows what the app says, never the hand label.
SAMPLES = [
    ("mau-to1-0612", "H1_2018-06-12", "bee", "Mẫu 1 phút · Tổ 1 · 12/06/2018"),
    ("mau-to3-0715", "H3_2017-07-15", "noqueen", "Mẫu 1 phút · Tổ 3 · 15/07/2017"),
    ("mau-to1-0531", "H1_2018-05-31", "nobee", "Mẫu 1 phút · Tổ 1 · 31/05/2018"),
]


def rec_id(stem: str) -> str:
    i = parse_name(stem)
    return f"to{i.hive}-{i.date}-{i.time.replace(':', '')[:4]}"


def vn_date(iso: str) -> str:
    y, m, d = iso.split("-")
    return f"{d}/{m}/{y}"


def hand_row(lab: Path, duration: float, queen: bool) -> list:
    labels = dict(window_labels(parse_lab(lab.read_text(encoding="utf-8", errors="ignore")), duration, queen))
    n = int(np.ceil(duration / CLIP_SECONDS))
    return [labels.get(i * CLIP_SECONDS) for i in range(n)]


def hand_verdict(row: list) -> str:
    return verdict([x for x in row if x is not None])["status"]


def agreement(windows: list, hand: list):
    pairs = [(w["label"], h) for w, h in zip(windows, hand) if h is not None]
    return round(float(np.mean([a == b for a, b in pairs])), 4) if pairs else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reuse", action="store_true", help="keep web/static/data/recordings/<id>.json already written")
    args = ap.parse_args()

    bundle = joblib.load(BUNDLE_PATH)
    res = pd.read_csv(TABLES_DIR / "pipeline_b.csv")
    row = res.sort_values("val_f1", ascending=False).iloc[0]
    assert row["model"] == bundle["model_name"], "the bundle and pipeline_b.csv disagree; rerun 02_pipeline_b.py"
    best = {"k": int(row["k"]), "params": json.loads(row["params"])}
    base = HiveAnalyzer.load()

    fold_of: dict[str, Path] = {}
    for f in sorted((MODELS_DIR / "leave_recording_out").glob("fold*.joblib")):
        got = joblib.load(f)
        assert (got["model_name"], got["k"], got["params"]) == (row["model"], best["k"], best["params"]), "rerun 09_recording_folds.py"
        for r in got["recordings"]:
            fold_of[r] = f
    unseen: dict[Path, HiveAnalyzer] = {}

    def analyzer_without(recording: str) -> HiveAnalyzer:
        """The app's model refit without this recording (and the other recordings of its fold)."""
        f = fold_of[recording]
        if f not in unseen:
            unseen[f] = HiveAnalyzer(bundle={**bundle, "pipeline": joblib.load(f)["pipeline"]}, extractor=base.extractor, device=base.device)
        return unseen[f]

    (OUT_DATA / "recordings").mkdir(parents=True, exist_ok=True)
    OUT_AUDIO.mkdir(parents=True, exist_ok=True)
    index = []

    # the 35 full recordings --------------------------------------------------------------
    raw = RAW_DIR / "nuhive"
    for lab in sorted(raw.glob("*.lab")):
        wav = lab.with_suffix(".wav")
        if not wav.is_file():
            continue
        info = parse_name(wav.stem)
        rid = rec_id(wav.stem)
        done = OUT_DATA / "recordings" / f"{rid}.json"
        if args.reuse and done.is_file():
            old = json.loads(done.read_text(encoding="utf-8"))
            index.append({k: v for k, v in old.items() if k not in ("hand_labels", "analysis")})
            continue
        audio = load_audio(wav)
        duration = len(audio) / SAMPLE_RATE
        hand = hand_row(lab, duration, info.queen)
        result = analyzer_without(wav.stem).analyze(audio, SAMPLE_RATE, with_picture=False)
        result["picture"] = spectrogram_png(audio, width=PICTURE_W)
        result.pop("model", None)
        item = {
            "id": rid,
            "kind": "recording",
            "title": f"Tổ {info.hive} · {vn_date(info.date)}",
            "time": info.time[:5],
            "hive": int(info.hive),
            "date": info.date,
            "session": info.session,
            "queen": info.queen,
            "recording": wav.stem,
            "duration_s": result["duration_s"],
            "status": result["verdict"]["status"],
            "confident": result["verdict"]["confident"],
            "hand_status": hand_verdict(hand),
            "windows_agree": agreement(result["windows"], hand),
        }
        (OUT_DATA / "recordings" / f"{rid}.json").write_text(
            json.dumps({**item, "hand_labels": hand, "analysis": result}, ensure_ascii=False), encoding="utf-8"
        )
        index.append(item)
        print(f"{rid}: {item['status']} (hand {item['hand_status']}), windows agree {item['windows_agree']}")

    # three one-minute excerpts with audio -------------------------------------------------
    samples = []
    for sid, session, want, title in SAMPLES:
        best_span = None
        for lab in sorted(raw.glob("*.lab")):
            wav = lab.with_suffix(".wav")
            if not wav.is_file() or parse_name(wav.stem).session != session:
                continue
            info = parse_name(wav.stem)
            hand = hand_row(lab, sf.info(str(wav)).duration, info.queen)
            for s in range(0, len(hand) - N_WIN):
                part = hand[s : s + N_WIN]
                score = (sum(h == want for h in part), sum(h is not None for h in part), -s)
                if best_span is None or score > best_span[0]:
                    best_span = (score, wav, s, part)
        _, wav, s, part = best_span
        info = parse_name(wav.stem)
        start = s * CLIP_SECONDS
        audio = load_audio(wav)[int(start * SAMPLE_RATE) : int((start + EXCERPT_S) * SAMPLE_RATE)]
        path = OUT_AUDIO / f"{sid}.ogg"
        # libsndfile's Vorbis encoder crashes the process on one big write; feed it one second at a time
        with sf.SoundFile(str(path), "w", SAMPLE_RATE, 1, format="OGG", subtype="VORBIS") as f:
            for i in range(0, len(audio), SAMPLE_RATE):
                f.write(audio[i : i + SAMPLE_RATE])
        decoded, sr = sf.read(str(path), dtype="float32")  # analyse what a visitor would send
        result = analyzer_without(wav.stem).analyze(decoded, sr, with_picture=False)
        result["picture"] = spectrogram_png(decoded, sr, width=PICTURE_W)
        result.pop("model", None)
        mm, ss = divmod(int(start), 60)
        item = {
            "id": sid,
            "kind": "sample",
            "title": title,
            "time": info.time[:5],
            "hive": int(info.hive),
            "date": info.date,
            "session": session,
            "queen": info.queen,
            "recording": wav.stem,
            "from": f"{mm:02d}:{ss:02d}",
            "file": f"samples/{sid}.ogg",
            "duration_s": result["duration_s"],
            "status": result["verdict"]["status"],
            "confident": result["verdict"]["confident"],
            "hand_status": hand_verdict(part),
            "windows_agree": agreement(result["windows"], part),
        }
        (OUT_DATA / "recordings" / f"{sid}.json").write_text(
            json.dumps({**item, "hand_labels": part, "analysis": result}, ensure_ascii=False), encoding="utf-8"
        )
        samples.append(item)
        print(f"{sid}: {wav.stem} from {start:.0f}s -> {item['status']} (hand {item['hand_status']}), "
              f"agree {item['windows_agree']}, {path.stat().st_size / 1e6:.2f} MB")

    card = dict(bundle.get("card", {}))
    payload = {
        "classes": list(CLASS_KEYS),
        "model": card,
        "note": "each analysis was made by the app's model refit without that recording (five folds by recording)",
        "items": samples + index,
    }
    (OUT_DATA / "index.json").write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    right = sum(i["status"] == i["hand_status"] for i in index)
    print(f"recordings: verdict equals the hand-label verdict for {right}/{len(index)}")
    sure = [i for i in index if i["confident"]]
    print(f"given as sure: {len(sure)}, right {sum(i['status'] == i['hand_status'] for i in sure)}")
    size = sum(p.stat().st_size for p in (OUT_DATA / "recordings").glob("*.json"))
    print(f"wrote {len(index) + len(samples)} analyses, {size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
