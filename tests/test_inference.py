import io

import numpy as np
import pytest
import soundfile as sf

from beehive.config import CLIP_SAMPLES, SAMPLE_RATE
from beehive.inference import AudioError, HiveAnalyzer, read_audio, split_windows, verdict

from .conftest import tone


@pytest.fixture(scope="module")
def analyzer(model_bundle, tiny_extractor):
    return HiveAnalyzer.load(model_bundle, device="cpu", extractor=tiny_extractor)


def wav_bytes(y, sr):
    buf = io.BytesIO()
    sf.write(buf, y, sr, format="WAV", subtype="PCM_16")
    return buf.getvalue()


def test_split_windows_pads_a_last_piece_of_at_least_one_second():
    assert split_windows(np.zeros(int(5.5 * SAMPLE_RATE), np.float32)).shape == (3, CLIP_SAMPLES)
    assert split_windows(np.zeros(int(4.5 * SAMPLE_RATE), np.float32)).shape == (2, CLIP_SAMPLES)
    assert split_windows(np.zeros(100, np.float32)).shape == (0, CLIP_SAMPLES)


@pytest.mark.parametrize(
    "labels,status",
    [
        (["bee"] * 6 + ["noqueen"] * 2, "bee"),
        (["noqueen"] * 3 + ["bee"] * 2 + ["nobee"], "noqueen"),
        (["nobee"] * 5 + ["noqueen"] * 5, "nobee"),
        (["nobee"] * 4 + ["noqueen"] * 3 + ["bee"] * 3, "noqueen"),  # judged on windows with bee sound
        ([], "nobee"),
    ],
)
def test_verdict_rules(labels, status):
    assert verdict(labels)["status"] == status


def test_read_audio_rejects_empty_and_non_audio():
    with pytest.raises(AudioError):
        read_audio(b"")
    with pytest.raises(AudioError):
        read_audio(b"this is not audio at all" * 10)


def test_read_audio_mixes_stereo_to_mono():
    y = np.stack([np.ones(1600) * 0.5, np.zeros(1600)], axis=1).astype(np.float32)
    mono, sr = read_audio(wav_bytes(y, 16000))
    assert sr == 16000 and mono.ndim == 1 and np.allclose(mono, 0.25, atol=1e-3)


def test_analyze_returns_one_window_per_two_seconds(analyzer):
    rng = np.random.default_rng(3)
    y = tone(9.0, 250, 22050, rng)
    res = analyzer.analyze(y, 22050)
    assert res["n_windows"] == 5 and res["duration_s"] == pytest.approx(9.0, abs=0.01)
    assert res["windows"][-1]["end"] == pytest.approx(9.0, abs=0.01)
    for w in res["windows"]:
        assert set(w["p"]) == {"bee", "noqueen", "nobee"}
        assert sum(w["p"].values()) == pytest.approx(1.0, abs=1e-3)
    v = res["verdict"]
    assert v["status"] in ("bee", "noqueen", "nobee") and v["title"] and v["action"]
    assert res["picture"].startswith("data:image/png;base64,")


def test_analyze_marks_digital_silence_as_nobee(analyzer):
    res = analyzer.analyze(np.zeros(4 * SAMPLE_RATE, np.float32), SAMPLE_RATE, with_picture=False)
    assert [w["label"] for w in res["windows"]] == ["nobee", "nobee"]
    assert all(w["silent"] for w in res["windows"]) and res["verdict"]["status"] == "nobee"


def test_analyze_refuses_too_short_and_too_long(analyzer):
    with pytest.raises(AudioError):
        analyzer.analyze(np.zeros(SAMPLE_RATE // 2, np.float32), SAMPLE_RATE)
    with pytest.raises(AudioError):
        analyzer.analyze(np.zeros(31 * 60 * 100, np.float32), 100)


def test_bundle_version_is_checked(tmp_path, tiny_extractor):
    import joblib

    path = tmp_path / "old.joblib"
    joblib.dump({"version": 0}, path)
    with pytest.raises(ValueError):
        HiveAnalyzer.load(path, device="cpu", extractor=tiny_extractor)


def test_verdict_close_calls_are_not_confident():
    clear = verdict(["noqueen"] * 80 + ["bee"] * 20)
    assert clear["status"] == "noqueen" and clear["confident"] and clear["close_call"] == []
    near = verdict(["noqueen"] * 55 + ["bee"] * 45)
    assert near["status"] == "noqueen" and not near["confident"] and "noqueen_share" in near["close_call"]
    half_silent = verdict(["nobee"] * 45 + ["bee"] * 55)
    assert not half_silent["confident"] and "nobee_share" in half_silent["close_call"]
    assert "short" in verdict(["bee"] * 3)["close_call"]
    shaky = verdict(["bee"] * 100, sure=[False] * 60 + [True] * 40)
    assert shaky["status"] == "bee" and shaky["close_call"] == ["unsure_windows"]
    assert verdict(["bee"] * 100, sure=[True] * 100)["confident"]
