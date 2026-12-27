"""The station and the web server hear with numpy alone (src/beehive/light.py). The model was trained with torch, scikit-learn and
LightGBM; both ways must give the same answer. Where those libraries are absent, as on a small computer at a yard, the light way
is held to the answers they gave, kept in ``tests/mau_nghe.json``:

    python tests/test_light.py        writes that file again (needs requirements.txt)
"""

from __future__ import annotations

import base64
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from beehive import light  # noqa: E402
from beehive.audio import polyphase, split_windows  # noqa: E402

SAMPLES, KEPT = ROOT / "web" / "static" / "samples", ROOT / "tests" / "mau_nghe.json"
HEAVY = ("torch", "torchaudio", "sklearn", "lightgbm", "scipy", "pandas", "joblib", "matplotlib", "PIL")
WHOLE = all(importlib.util.find_spec(k) for k in HEAVY)
needs_all = pytest.mark.skipif(not WHOLE, reason="the training libraries are not here")


def answer(model, name: str) -> dict:
    a = model.analyze(*sf.read(SAMPLES / f"{name}.ogg", dtype="float32"), with_picture=False)
    return {"status": a["verdict"]["status"], "score_raw": a["verdict"]["score_raw"], "counts": a["verdict"]["counts"], "parts": a["why"]["parts"]}


@pytest.fixture(scope="module")
def model():
    return light.analyzer()


def test_the_light_station_says_what_the_training_libraries_say(model):
    kept = json.loads(KEPT.read_text(encoding="utf-8"))
    assert sorted(kept) == sorted(f.stem for f in SAMPLES.glob("*.ogg")) and len({k["status"] for k in kept.values()}) == 2
    for name, was in kept.items():
        now = answer(model, name)
        assert (now["status"], now["counts"]) == (was["status"], was["counts"]), name
        assert abs(now["score_raw"] - was["score_raw"]) < 0.03 and np.abs(np.subtract(now["parts"], was["parts"])).max() < 0.02, name


@needs_all
def test_the_kept_answers_are_those_of_today(model):
    """Same lamp and same labels on any processor. The score itself moves in the second decimal from one kind of processor to
    another (up to 0.023 with every instruction set tried): one of the numbers the trees read is nothing but torch's rounding."""
    from beehive.inference import HiveAnalyzer

    kept, whole = json.loads(KEPT.read_text(encoding="utf-8")), HiveAnalyzer.load(device="cpu")
    for name in list(kept)[::4]:
        now, was = answer(whole, name), kept[name]
        assert (now["status"], now["counts"]) == (was["status"], was["counts"]) and abs(now["score_raw"] - was["score_raw"]) < 0.05, f"{name}: {now} / {was}"


@needs_all
def test_every_number_the_model_reads_is_the_same():
    from beehive.features import Acoustic, LogMel, acoustic_features, acoustic_names

    y = np.concatenate([sf.read(SAMPLES / f"{k}.ogg", dtype="float32")[0] for k in ("s1-queenless1-1", "s3-rejecting2-1", "s5-queenright0-1")])
    waves = np.concatenate([split_windows(y), split_windows(np.random.default_rng(0).normal(0, 0.1, 80_000).astype(np.float32))])
    was, now = acoustic_features(waves, Acoustic("cpu")), light.acoustic(waves)
    noise = acoustic_names().index("mfcc_mean_0")   # zero by construction, so torch leaves its rounding there and this leaves nothing
    assert np.abs(was[:, noise]).max() < 1e-3 and np.isnan(now[:, noise]).all()
    was, now = np.delete(was, noise, 1), np.delete(now, noise, 1)
    assert (np.abs(was - now) / was.std(axis=0)).max() < 1e-3
    import torch

    assert np.abs(LogMel("cpu")(torch.from_numpy(waves)).numpy() - light.log_mel(waves)).max() < 1e-2


@needs_all
@pytest.mark.parametrize("rate", [44_100, 48_000, 16_000, 22_050, 11_025, 4_000, 12_345])
def test_another_sampling_rate_is_changed_as_scipy_does(rate):
    from math import gcd

    from scipy.signal import resample_poly

    y, g = np.random.default_rng(rate).normal(0, 0.2, rate * 3 + 7).astype(np.float32), gcd(rate, 8000)
    was, now = resample_poly(y, 8000 // g, rate // g), polyphase(y, 8000 // g, rate // g)
    assert was.shape == now.shape and np.abs(was - now).max() < 1e-6


def test_the_drawing_is_an_image_of_the_whole_recording(model):
    address = model.analyze(*sf.read(SAMPLES / "s1-queenless1-1.ogg", dtype="float32"))["picture"]
    raw = base64.b64decode(address.removeprefix("data:image/png;base64,"))
    assert raw[:8] == b"\x89PNG\r\n\x1a\n" and (int.from_bytes(raw[16:20], "big"), int.from_bytes(raw[20:24], "big")) == (1200, 64) and raw[-8:-4] == b"IEND"
    if WHOLE:
        import io

        from PIL import Image

        rgb = np.asarray(Image.open(io.BytesIO(raw)).convert("RGB"), float)
        assert rgb[-32:].mean() > 1.2 * rgb[:16].mean()   # the hum of a hive lies low, and low is at the bottom


def test_the_station_and_the_server_ask_for_no_heavy_library():
    """Whatever is installed: a station that starts, hears and serves its page must not load one of them."""
    code = f"""
import sys
sys.path[:0] = [{str(ROOT / 'src')!r}, {str(ROOT / 'web')!r}]
import soundfile as sf
from beehive import light, station, micro
light.analyzer().analyze(*sf.read({str(SAMPLES / 's4-queenless1-1.ogg')!r}, dtype='float32'), sensors={{'hour': 9, 'hive_temp': 34}})
try:
    import server
except ImportError as e:
    assert e.name in ('fastapi', 'starlette', 'multipart'), e
print([k for k in {HEAVY!r} if k in sys.modules])
"""
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip() == "[]"


if __name__ == "__main__":
    from beehive.inference import HiveAnalyzer

    whole = HiveAnalyzer.load(device="cpu")
    rows = {f.stem: answer(whole, f.stem) for f in sorted(SAMPLES.glob("*.ogg"))}
    KEPT.write_text("{\n" + ",\n".join(f" {json.dumps(k)}: {json.dumps(v)}" for k, v in rows.items()) + "\n}\n", encoding="utf-8")
    print(f"wrote {KEPT} ({len(rows)} recordings)")
