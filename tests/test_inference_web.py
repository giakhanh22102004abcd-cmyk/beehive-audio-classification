import io
import json

import numpy as np
import pytest
import soundfile as sf

from beehive.config import SAMPLE_RATE, STATE_KEYS
from beehive.env import INSTANT
from beehive.inference import BUNDLE_VERSION, AudioError, HiveAnalyzer, clean_sensors, env_row, monitor, verdict

from .conftest import tone


def probs(n, state):
    p = np.full((n, 3), 0.05)
    p[:, STATE_KEYS.index(state)] = 0.9
    return p


def test_verdict_follows_the_windows_that_hold_bee_sound():
    v = verdict(probs(12, "queenright"), np.ones(12))
    assert v["status"] == "queenright" and not v["alarm"] and v["confident"] and v["p_alarm"] == pytest.approx(0.1)
    # one alarm status for both troubles; which one is more probable is only a hint
    v = verdict(probs(12, "queenless"), np.ones(12))
    assert v["status"] == "alarm" and v["alarm"] and v["lean"] == "queenless"
    v = verdict(probs(12, "rejecting"), np.ones(12))
    assert v["status"] == "alarm" and v["alarm"] and v["lean"] == "rejecting"
    mixed = np.vstack([probs(4, "queenless"), probs(8, "queenright")])
    bee = np.array([1.0] * 4 + [0.0] * 8)  # the eight calm windows are silence: only the four with bees count
    assert verdict(mixed, np.array([1.0] * 4 + [1.0] * 8))["status"] == "queenright"
    v = verdict(mixed, bee)
    assert v["status"] == "nobee" and v["nobee_share"] == pytest.approx(8 / 12, abs=1e-4) and v["lean"] is None
    v = verdict(mixed[:7], bee[:7])  # four windows with bees, three silent: judged on the four
    assert v["status"] == "alarm" and v["close_call"] == ["nobee_share"]


def test_verdict_flags_close_calls_and_empty_input():
    near = np.tile([0.45, 0.35, 0.20], (12, 1))
    v = verdict(near, np.ones(12))
    assert v["status"] == "alarm" and not v["confident"] and v["close_call"] == ["alarm_threshold"]
    assert verdict(probs(3, "queenright"), np.ones(3))["close_call"] == ["short"]
    empty = verdict(np.zeros((0, 3)), np.zeros(0))
    assert empty["status"] == "nobee" and empty["p_alarm"] is None
    strict = verdict(near, np.ones(12), {"alarm_threshold": 0.7})
    assert strict["status"] == "queenright" and strict["confident"]


def test_verdict_against_the_hives_own_mark():
    loud = np.tile([0.30, 0.45, 0.25], (12, 1))  # p_alarm 0.70: an alarm on the absolute scale
    plain = verdict(loud, np.ones(12))
    assert plain["mode"] == "absolute" and plain["alarm"] and plain["mark"] is None and plain["score"] == pytest.approx(0.70)
    assert plain["score_raw"] == pytest.approx(np.log(0.7 / 0.3), abs=1e-3)
    # this hive always reads high: its mark is as high as the reading, so nothing has changed
    same = verdict(loud, np.ones(12), mark=plain["score_raw"])
    assert same["mode"] == "own_mark" and same["status"] == "queenright" and same["score"] == pytest.approx(0.0, abs=1e-3) and same["confident"]
    # a hive that normally reads low and now reads high has moved far from its mark
    moved = verdict(loud, np.ones(12), mark=-1.5)
    assert moved["alarm"] and moved["score"] == pytest.approx(plain["score_raw"] + 1.5, abs=1e-3) and moved["threshold"] == 1.0
    near = verdict(loud, np.ones(12), mark=plain["score_raw"] - 0.8)
    assert near["status"] == "queenright" and near["close_call"] == ["alarm_threshold"]
    wary = verdict(loud, np.ones(12), {"mark_needed": True})
    assert wary["alarm"] and wary["close_call"] == ["no_mark"] and not wary["confident"]
    assert verdict(loud, np.zeros(12), mark=0.0)["score"] is None


def notebook(mark_scores, later, day="2026-06-0"):
    """Mark recordings on the 1st from 06:00, one an hour; ``later`` = (day of June, hour, score_raw)."""
    entries = [{"t": f"{day}1T{6 + i:02d}:00", "score_raw": z, "mark": True} for i, z in enumerate(mark_scores)]
    return entries + [{"t": f"{day}{d}T{h:02d}:00", "score_raw": z} for d, h, z in later]


def test_monitor_needs_a_mark_and_then_recordings_to_compare():
    empty = monitor([])
    assert empty["status"] == "need_mark" and empty["score"] is None and not empty["confident"] and empty["title"] and empty["action"]
    assert monitor([{"t": "2026-06-01T06:00", "score_raw": 0.4}])["status"] == "need_mark"  # recordings, none of them a mark
    only_mark = monitor(notebook([-1.0, -0.8, -0.9], []))
    assert only_mark["status"] == "need_recordings" and only_mark["mark"] == pytest.approx(-0.9) and only_mark["mark_recordings"] == 3
    # entries that cannot be read are dropped, not fatal
    assert monitor([{"t": "not a time", "score_raw": 1}, {"t": "2026-06-01T06:00", "score_raw": "x"}, {"score_raw": 1.0}])["status"] == "need_mark"


def test_monitor_reads_the_daily_mean_against_the_hives_own_mark_and_two_lines():
    rules = {"monitor_threshold": 1.0, "monitor_watch": 0.5, "monitor_margin": 0.1, "monitor_min_recordings": 4, "mark_min_recordings": 3}
    mark = [-1.0, -0.8, -0.9]  # this hive reads -0.9 when it is in order
    calm = monitor(notebook(mark, [(3, h, -0.9 + 0.1 * (h % 2)) for h in range(6, 12)]), rules)
    assert calm["status"] == "queenright" and not calm["alarm"] and calm["confident"] and calm["score"] == pytest.approx(0.05)
    assert calm["recordings"] == 6 and calm["from"] == "2026-06-03T06:00" and calm["to"] == "2026-06-03T11:00"
    assert calm["threshold"] == 1.0 and calm["watch_threshold"] == 0.5 and len(calm["series"]) == 6
    watch = monitor(notebook(mark, [(3, h, -0.2) for h in range(6, 12)]), rules)
    assert watch["status"] == "watch" and not watch["alarm"] and watch["score"] == pytest.approx(0.7)
    loud = monitor(notebook(mark, [(3, h, 0.6) for h in range(6, 12)]), rules)
    assert loud["status"] == "alarm" and loud["alarm"] and loud["score"] == pytest.approx(1.5) and loud["title"]
    # only the last 24 hours count: a loud day followed by a calm one is calm again
    back = monitor(notebook(mark, [(3, h, 0.6) for h in range(6, 12)] + [(5, h, -0.9) for h in range(6, 12)]), rules)
    assert back["status"] == "queenright" and back["recordings"] == 6 and back["series"][5]["level"] == "alarm" and back["series"][-1]["level"] == "queenright"
    # without a watch line there are two levels only
    assert monitor(notebook(mark, [(3, h, -0.2) for h in range(6, 12)]), {**rules, "monitor_watch": None})["status"] == "queenright"


def test_monitor_flags_close_calls():
    rules = {"monitor_threshold": 1.0, "monitor_watch": 0.5, "monitor_margin": 0.1, "monitor_min_recordings": 4, "mark_min_recordings": 3}
    few_marks = monitor(notebook([-0.9], [(3, h, 0.6) for h in range(6, 12)]), rules)
    assert few_marks["alarm"] and few_marks["close_call"] == ["few_marks"] and not few_marks["confident"]
    few = monitor(notebook([-1.0, -0.8, -0.9], [(3, 6, 0.6), (3, 7, 0.6)]), rules)
    assert few["alarm"] and few["close_call"] == ["few_recordings"] and few["recordings"] == 2
    near = monitor(notebook([-1.0, -0.8, -0.9], [(3, h, 0.05) for h in range(6, 12)]), rules)  # daily mean 0.95, a hair under the alarm line
    assert near["status"] == "watch" and near["close_call"] == ["alarm_threshold"]
    # times with a zone are read as given; the order of the entries does not matter
    mixed = notebook([-1.0, -0.8, -0.9], [(3, h, 0.6) for h in range(6, 12)])[::-1]
    mixed[0]["t"] += "+07:00"
    assert monitor(mixed, rules)["status"] == "alarm"


def test_sensor_input_is_cleaned_and_turned_into_the_model_features():
    s = clean_sensors({"hive_temp": "34.5", "hive_humidity": "abc", "weather_temp": 999, "cloud": "", "hour": "14.5", "extra": 1})
    assert s == {"hive_temp": 34.5, "hour": 14.5}
    assert clean_sensors(None) == {}
    row = env_row({"hive_temp": 34.0, "weather_temp": 24.0, "hour": 6.0})
    names = list(INSTANT)
    assert row.shape == (len(names),) and row[names.index("temp_gap")] == pytest.approx(10.0)
    assert row[names.index("hour_sin")] == pytest.approx(1.0) and np.isnan(row[names.index("hive_humidity")])
    assert np.isnan(env_row({"hive_temp": 30.0})[names.index("hour_sin")])


@pytest.fixture(scope="module")
def bundle(tmp_path_factory):
    """A real bundle folder holding an untrained network: enough to exercise every code path."""
    import torch

    from beehive.deep import BACKBONE, EnvScaler, build_network

    torch.manual_seed(0)
    path = tmp_path_factory.mktemp("bundle")
    net = build_network(len(INSTANT), pretrained=False)
    torch.save({"state_dict": {k: v.half() if v.is_floating_point() else v for k, v in net.state_dict().items()},
                "backbone": BACKBONE, "n_env": len(INSTANT), "env": EnvScaler().state()}, path / "cnn.pt")
    (path / "card.json").write_text(json.dumps({"version": BUNDLE_VERSION, "weights": {"cnn": 1.0}, "rules": {"alarm_threshold": 0.5, "bee_threshold": 1e-6},  # an untrained bee head: only digital silence is "no bees"
                                                "public": {"name": "test"}}), encoding="utf-8")
    return path


def test_analyzer_reads_a_recording_window_by_window(bundle):
    rng = np.random.default_rng(0)
    an = HiveAnalyzer.load(bundle, device="cpu")
    y = np.concatenate([tone(10.0, 250, 16_000, rng), np.zeros(7 * 16_000, np.float32)])  # 10 s of hum, 7 s of digital silence
    out = an.analyze(y, 16_000, sensors={"hive_temp": "41", "hive_humidity": 55})
    assert out["duration_s"] == 17.0 and out["n_windows"] == 4 and out["window_seconds"] == 5.0
    assert [w["start"] for w in out["windows"]] == [0.0, 5.0, 10.0, 12.0]
    last = out["windows"][-1]
    assert last["silent"] and last["label"] == "nobee" and last["p_bee"] == 0.0
    assert sum(out["verdict"]["counts"].values()) == 4 and out["verdict"]["title"] and out["verdict"]["action"]
    assert out["sensors"]["used"] and out["sensors"]["values"] == {"hive_temp": 41.0, "hive_humidity": 55.0}
    assert {n["key"]: n["level"] for n in out["sensors"]["notes"]}["hive_temp"] == "warn"
    assert out["picture"].startswith("data:image/png;base64,") and out["model"] == {"name": "test"}
    plain = an.analyze(y, 16_000, with_picture=False)
    assert plain["picture"] is None and not plain["sensors"]["used"] and plain["sensors"]["notes"] == []
    assert plain["mark"] == {"used": False, "source": None, "value": None} and plain["verdict"]["mode"] == "absolute"


def test_analyzer_compares_a_recording_with_the_hives_mark(bundle):
    rng = np.random.default_rng(1)
    an = HiveAnalyzer.load(bundle, device="cpu")
    y = tone(30.0, 250, 16_000, rng)
    first = an.analyze(y, 16_000, with_picture=False)
    mark = first["verdict"]["score_raw"]
    assert an.mark_of(y, 16_000) == pytest.approx(mark, abs=1e-3)
    again = an.analyze(y, 16_000, with_picture=False, mark=mark)
    assert again["mark"] == {"used": True, "source": "number", "value": pytest.approx(mark, abs=1e-3)}
    assert again["verdict"]["mode"] == "own_mark" and again["verdict"]["score"] == pytest.approx(0.0, abs=1e-3) and not again["verdict"]["alarm"]
    by_file = an.analyze(y, 16_000, with_picture=False, baseline=(y, 16_000))
    assert by_file["mark"]["source"] == "recording" and by_file["verdict"]["score"] == pytest.approx(0.0, abs=1e-3)
    with pytest.raises(AudioError):
        an.mark_of(np.zeros(16_000 * 10, np.float32), 16_000)


def test_analyzer_refuses_recordings_it_cannot_judge(bundle):
    an = HiveAnalyzer.load(bundle, device="cpu")
    with pytest.raises(AudioError):
        an.analyze(np.zeros(4000, np.float32), SAMPLE_RATE)
    with pytest.raises(AudioError):
        an.analyze(np.zeros(31 * 60 * 100, np.float32), 100)
    (bundle / "card.json").rename(bundle / "card.keep")
    (bundle / "card.json").write_text(json.dumps({"version": 1}), encoding="utf-8")
    try:
        with pytest.raises(ValueError):
            HiveAnalyzer.load(bundle, device="cpu")
    finally:
        (bundle / "card.json").unlink()
        (bundle / "card.keep").rename(bundle / "card.json")


def test_a_tree_bundle_reads_a_recording_one_minute_at_a_time(tmp_path):
    import joblib

    from beehive.features import Acoustic, acoustic_features, clip_columns, clip_vector
    from beehive.ml import make_pipeline

    rng = np.random.default_rng(3)
    waves = np.stack([tone(5.0, f, 8000, rng) for f in (180, 220, 260, 300, 340, 380) for _ in range(4)])
    x = acoustic_features(waves, Acoustic("cpu"))
    cols = clip_columns("motion")
    clips = np.stack([clip_vector(x[i : i + 4])[cols] for i in range(0, len(x), 4)])
    state = make_pipeline("logreg").fit(clips, [0, 0, 1, 1, 2, 2])
    bee = make_pipeline("logreg").fit(np.vstack([x, rng.normal(size=x.shape) * 50]), [1] * len(x) + [0] * len(x))
    joblib.dump({"state": state, "bee": bee, "unit": "clip", "family": "motion"}, tmp_path / "gbm.joblib")
    (tmp_path / "card.json").write_text(json.dumps({"version": BUNDLE_VERSION, "rules": {"bee_threshold": 1e-6, "mark_needed": True}}), encoding="utf-8")
    an = HiveAnalyzer.load(tmp_path, device="cpu")
    assert an.net is None
    out = an.analyze(np.concatenate([tone(60.0, 200, 8000, rng), tone(70.0, 360, 8000, rng)]), 8000, with_picture=False)
    p = [w["p"]["queenright"] for w in out["windows"]]
    assert out["n_windows"] == 26 and len(set(p[:12])) == 1 and len(set(p[12:])) == 1 and p[0] != p[12]  # the 10-second tail joined minute two
    assert out["verdict"]["close_call"][-1] == "no_mark" and "bản ghi mốc" in out["verdict"]["note"]
    marked = an.analyze(tone(20.0, 200, 8000, rng), 8000, with_picture=False, mark=0.0)
    assert marked["verdict"]["mode"] == "own_mark" and "no_mark" not in marked["verdict"]["close_call"]


def wav(seconds=5.5, sr=16_000):
    buf = io.BytesIO()
    sf.write(buf, tone(seconds, 250, sr, np.random.default_rng(0)), sr, format="WAV", subtype="PCM_16")
    return buf.getvalue()


@pytest.fixture(scope="module")
def client(bundle, tmp_path_factory):
    import sys
    from pathlib import Path

    from fastapi.testclient import TestClient

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "web"))
    import server

    static = tmp_path_factory.mktemp("static")
    (static / "index.html").write_text('<!doctype html><html lang="vi"><h1>Nghe Tổ</h1></html>', encoding="utf-8")
    (static / "app.js").write_text("// page code", encoding="utf-8")
    from beehive.trace import Tracer

    tracer = Tracer(tmp_path_factory.mktemp("traces"), enabled=True)
    c = TestClient(server.create_app(lambda: HiveAnalyzer.load(bundle, device="cpu"), static, tracer))
    c.tracer = tracer
    return c


def test_api_analyses_an_upload_with_and_without_sensors(client):
    assert client.get("/api/health").json() == {"ok": True}
    assert client.get("/api/model").json() == {"name": "test"}
    page = client.get("/").text
    assert "Nghe Tổ" in page and '<html data-server="on" lang="vi">' in page  # so the page sends recordings here instead of reading them itself
    assert client.get("/index.html").text == page and client.get("/app.js").text == "// page code"
    r = client.post("/api/analyze", files={"file": ("to3.wav", wav(), "audio/wav")})
    body = r.json()
    assert r.status_code == 200 and body["file"] == "to3.wav" and body["n_windows"] == 1 and not body["sensors"]["used"]
    r = client.post("/api/analyze", files={"file": ("to3.wav", wav(), "audio/wav")}, data={"hive_temp": "35.2", "hive_humidity": "61", "hour": "9"})
    assert r.json()["sensors"]["values"] == {"hive_temp": 35.2, "hive_humidity": 61.0}
    mark = body["verdict"]["score_raw"]
    r = client.post("/api/analyze", files={"file": ("to3.wav", wav(), "audio/wav")}, data={"mark": str(mark)})
    assert r.json()["verdict"]["mode"] == "own_mark" and r.json()["verdict"]["score"] == pytest.approx(0.0, abs=1e-3)
    r = client.post("/api/analyze", files={"file": ("to3.wav", wav(), "audio/wav"), "baseline": ("moc.wav", wav(), "audio/wav")})
    assert r.json()["mark"]["source"] == "recording" and r.json()["verdict"]["score"] == pytest.approx(0.0, abs=1e-3)
    assert client.post("/api/analyze", files={"file": ("to3.wav", wav(), "audio/wav")}, data={"mark": "abc"}).status_code == 400
    r = client.post("/api/analyze", files={"file": ("to3.wav", wav(), "audio/wav"), "baseline": ("moc.wav", b"junk", "audio/wav")})
    assert r.status_code == 400 and r.json()["detail"].startswith("Bản ghi mốc")


def test_api_turns_bad_uploads_into_plain_messages(client):
    assert client.post("/api/analyze", files={"file": ("notes.txt", b"hello", "text/plain")}).status_code == 400
    r = client.post("/api/analyze", files={"file": ("broken.wav", b"not audio", "audio/wav")})
    assert r.status_code == 400 and "Không đọc được" in r.json()["detail"]
    r = client.post("/api/analyze", files={"file": ("short.wav", wav(0.3), "audio/wav")})
    assert r.status_code == 400 and "ngắn hơn 1 giây" in r.json()["detail"]


def test_api_gives_the_daily_verdict_of_a_hive_notebook(client):
    entries = notebook([-1.0, -0.8, -0.9], [(3, h, 0.6) for h in range(6, 12)])
    r = client.post("/api/monitor", json={"entries": entries})
    body = r.json()
    # the test bundle keeps the default rules: alarm line 1.0, no watch line, at least four recordings a day
    assert r.status_code == 200 and body["status"] == "alarm" and body["score"] == pytest.approx(1.5) and body["confident"]
    assert body["mark"] == pytest.approx(-0.9) and len(body["series"]) == 6 and body["series"][0]["recordings"] == 1
    assert client.post("/api/monitor", json={"entries": []}).json()["status"] == "need_mark"
    assert client.post("/api/monitor", json={"entries": "x"}).status_code == 422
    assert client.post("/api/monitor", json={"entries": [{"t": "2026-06-01T06:00", "score_raw": 0.0}] * 5001}).status_code == 413


def test_every_inference_leaves_a_trace_that_can_be_found_again(client):
    r = client.post("/api/analyze", files={"file": ("to3.wav", wav(), "audio/wav")}, data={"hive_temp": "35.24681"})
    tid = r.json()["trace_id"]
    assert r.headers["X-Trace-Id"] == tid
    t = client.get(f"/api/trace/{tid}").json()
    assert t["ok"] and t["kind"] == "analyze" and t["output"]["status"] == r.json()["verdict"]["status"]
    assert t["output"]["score_raw"] == r.json()["verdict"]["score_raw"] and t["output"]["sensors_used"]
    assert set(t["steps"]) == {"decode", "load_model", "analyze"} and t["ms"] > 0 and t["model"]["rules"]
    # the same sound gives the same fingerprint; neither the file name nor a sensor value is kept
    again = client.post("/api/analyze", files={"file": ("khac.wav", wav(), "audio/wav")}).json()["trace_id"]
    assert client.get(f"/api/trace/{again}").json()["input"]["audio"] == t["input"]["audio"]
    text = "".join(f.read_text(encoding="utf-8") for f in client.tracer.dir.glob("*.jsonl"))
    assert "to3.wav" not in text and "35.24" not in text  # digits no duration can end in
    # a refused upload is traced with the step that refused it
    bad = client.post("/api/analyze", files={"file": ("broken.wav", b"not audio", "audio/wav")})
    t = client.get(f"/api/trace/{bad.headers['X-Trace-Id']}").json()
    assert not t["ok"] and t["error"]["stage"] == "decode" and t["error"]["http_status"] == 400
    m = client.post("/api/monitor", json={"entries": []}).json()
    assert client.get(f"/api/trace/{m['trace_id']}").json()["output"]["status"] == "need_mark"
    stats = client.get("/api/stats").json()
    assert stats["failed"] >= 1 and stats["errors"]["decode: HTTPException"] >= 1 and stats["status"]["need_mark"] >= 1
    assert client.get("/api/trace/khongco").status_code == 404


def test_tracing_can_be_switched_off_and_old_days_are_removed(tmp_path):
    from beehive.trace import Tracer

    off = Tracer(tmp_path / "off", enabled=False)
    off.finish(off.start("analyze"))
    assert not (tmp_path / "off").exists()
    t = Tracer(tmp_path / "on", keep_days=30, enabled=True)
    t.dir.mkdir()
    (t.dir / "suy_luan-2020-01-01.jsonl").write_text("{}\n", encoding="utf-8")
    tid = t.finish(t.start("analyze"))
    assert not (t.dir / "suy_luan-2020-01-01.jsonl").exists() and t.find(tid)["trace_id"] == tid
