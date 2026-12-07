"""The web server: health, model card, upload checks and a real analysis on a synthetic recording."""

from __future__ import annotations

import io
import sys
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "web"))


@pytest.fixture(scope="module")
def client(model_bundle, tiny_extractor, tmp_path_factory):
    from fastapi.testclient import TestClient

    from beehive.inference import HiveAnalyzer
    from server import create_app

    static = tmp_path_factory.mktemp("static")
    (static / "index.html").write_text("<!doctype html><title>t</title>", encoding="utf-8")
    calls = []

    def load():
        calls.append(1)
        return HiveAnalyzer.load(model_bundle, extractor=tiny_extractor, device="cpu")

    app = create_app(load_analyzer=load, static_dir=static)
    c = TestClient(app)
    c.calls = calls
    return c


def wav_bytes(seconds: float, sr: int = 16_000, freq: float = 250.0) -> bytes:
    t = np.arange(int(seconds * sr)) / sr
    y = (0.2 * np.sin(2 * np.pi * freq * t)).astype(np.float32)
    buf = io.BytesIO()
    sf.write(buf, y, sr, format="WAV", subtype="PCM_16")
    return buf.getvalue()


def test_health_and_page(client):
    assert client.get("/api/health").json() == {"ok": True}
    r = client.get("/")
    assert r.status_code == 200 and "<title>t</title>" in r.text


def test_model_card_loads_once(client):
    a = client.get("/api/model").json()
    b = client.get("/api/model").json()
    assert a == b and a["model"] == "logreg"
    assert len(client.calls) == 1


def test_analyze_wav(client):
    r = client.post("/api/analyze", files={"file": ("to-ong.wav", wav_bytes(7.0), "audio/wav")})
    assert r.status_code == 200, r.text
    j = r.json()
    assert j["file"] == "to-ong.wav"
    assert len(j["windows"]) == 4  # 7 s -> 0-2, 2-4, 4-6, 6-7 (last one padded)
    assert j["verdict"]["status"] in ("bee", "noqueen", "nobee")
    for w in j["windows"]:
        assert abs(sum(w["p"].values()) - 1) < 1e-3


def test_rejects_wrong_type(client):
    r = client.post("/api/analyze", files={"file": ("ghi-chu.txt", b"hello", "text/plain")})
    assert r.status_code == 400
    assert "WAV" in r.json()["detail"]


def test_rejects_unreadable_audio(client):
    r = client.post("/api/analyze", files={"file": ("hong.wav", b"not audio at all", "audio/wav")})
    assert r.status_code == 400
    assert r.json()["detail"]
