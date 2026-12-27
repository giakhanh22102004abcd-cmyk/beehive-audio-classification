"""The browser's copy of the analysis (web/static/engine.js) against the Python one.

Both sides get the same samples and must give the same answer. Node runs the engine; without Node
these tests are skipped (the CI workflow has it)."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from beehive.audio import split_windows
from beehive.env import sensor_notes
from beehive.features import Acoustic, acoustic_features
from beehive.inference import RULES, HiveAnalyzer, monitor

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "web" / "static"
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="Node is not installed")

DRIVER = """
import fs from 'node:fs';
const E = await import('./engine.mjs');
const bytes = (f) => { const b = fs.readFileSync(f); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); };
const job = JSON.parse(fs.readFileSync('job.json', 'utf8')), out = {};
if (job.recordings) {
  const model = E.readModel(bytes(job.model));
  out.recordings = job.recordings.map(({ file, rate, mark, sensors }) => {
    const { picture, ...rest } = E.analyze(model, new Float32Array(bytes(file)), rate, { mark, sensors: sensors || {} });
    return { ...rest, picture: [picture.width, picture.height, picture.rgba.length] };
  });
}
if (job.features) out.features = [...new Float32Array(bytes(job.features))].length && (() => {
  const y = new Float32Array(bytes(job.features)); const rows = [];
  for (let i = 0; i + 40000 <= y.length; i += 40000) rows.push([...E.windowFeatures(y.subarray(i, i + 40000))]);
  return rows;
})();
if (job.wavs) out.wavs = job.wavs.map((f) => { const w = E.parseWav(bytes(f)); return w && { rate: w.rate, n: w.samples.length, some: [...w.samples.subarray(0, 50)] }; });
if (job.broken) {
  const model = E.readModel(bytes(job.model));
  out.broken = job.broken.map((f) => {
    const w = E.parseWav(bytes(f));
    if (!w) return 'Không đọc được';
    try { const v = E.analyze(model, w.samples, w.rate).verdict; return [v.status, v.score_raw]; } catch (e) { return E.faultOf(e).message; }
  });
}
if (job.sniff) out.sniff = job.sniff.map((f) => E.sniffRate(bytes(f)));
if (job.resample) out.resample = job.resample.map(({ file, rate }) => [...E.resample(new Float32Array(bytes(file)), rate)]);
if (job.notes) out.notes = job.notes.map((s) => E.sensorNotes(s));
if (job.monitor) out.monitor = job.monitor.map(({ entries, rules }) => E.monitor(entries, rules));
fs.writeFileSync('out.json', JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    folder = tmp_path_factory.mktemp("engine")
    shutil.copy(STATIC / "engine.js", folder / "engine.mjs")
    (folder / "driver.mjs").write_text(DRIVER, encoding="utf-8")

    def go(**job) -> dict:
        (folder / "job.json").write_text(json.dumps(job), encoding="utf-8")
        done = subprocess.run([NODE, "driver.mjs"], cwd=folder, capture_output=True, text=True, encoding="utf-8")
        assert done.returncode == 0, done.stderr
        return json.loads((folder / "out.json").read_text(encoding="utf-8"))

    go.folder = folder
    return go


OGG = """
import fs from 'node:fs';
globalThis.document = { createElement: () => ({ canPlayType: () => '' }) };   // a browser that plays no Ogg
globalThis.fetch = async (f) => new Response(fs.readFileSync(f));
const S = await import('./sound.mjs');
S.reads(process.argv[2]);
const bytes = (f) => { const b = fs.readFileSync(f); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); };
const out = [];
for (const f of process.argv.slice(3)) {
  const a = await S.readOgg(bytes(f));
  if (a) fs.writeFileSync(`${f}.f32`, Buffer.from(a.samples.buffer));
  out.push(a && [a.rate, a.samples.length]);
}
console.log(JSON.stringify(out));
"""


def test_page_and_station_say_the_same_of_a_broken_file(run, tmp_path):
    """The same lamp for what can be heard, the same words for what cannot."""
    from beehive import light
    from beehive.audio import AudioError, decode

    from .broken import files

    kept = {}
    for k, (name, data) in enumerate(files().items()):
        (tmp_path / f"{k}.wav").write_bytes(data)
        kept[name] = tmp_path / f"{k}.wav"
    page = dict(zip(kept, run(broken=[str(p) for p in kept.values()], model=str(STATIC / "model" / "nghe-to.bin"))["broken"]))
    machine, other = light.analyzer(), []
    for name, path in kept.items():
        try:
            y, sr = decode(path)
            v = machine.analyze(y, sr, with_picture=False)["verdict"]
            here = [v["status"], v["score_raw"]]
        except AudioError as fault:
            here = str(fault)
        there = page[name]
        if isinstance(here, str) or isinstance(there, str):
            same = isinstance(here, str) and isinstance(there, str) and (here == there or here.startswith(("Không đọc được", "Tệp rỗng")))   # libsndfile will not open it at all
        else:
            same = here[0] == there[0] and (here[1] is there[1] is None or abs(here[1] - there[1]) <= 0.03)
        if not same:
            other.append((name, here, there))
    assert not other, "\n" + "\n".join(map(str, other))


def test_the_pages_own_reader_of_ogg_reads_what_libvorbis_reads(tmp_path):
    """An iPhone before iOS 18.4 plays no Ogg Vorbis: there web/static/vorbis.wasm reads the file. Sample by sample it must say the same."""
    shutil.copy(STATIC / "sound.js", tmp_path / "sound.mjs")
    (tmp_path / "ogg.mjs").write_text(OGG, encoding="utf-8")
    names = ["s1-queenless1-1.ogg", "s4-rejecting2-1.ogg"]
    for n in names:
        shutil.copy(STATIC / "samples" / n, tmp_path / n)
    t = np.arange(44_100 * 7) / 44_100                                     # two channels, another rate
    sf.write(tmp_path / "hai-kenh.ogg", np.stack([0.3 * np.sin(2 * np.pi * 440 * t), 0.2 * np.sin(2 * np.pi * 225 * t) + 0.02 * np.random.default_rng(1).normal(size=len(t))], 1), 44_100, format="OGG", subtype="VORBIS")
    (tmp_path / "cut.ogg").write_bytes((tmp_path / names[0]).read_bytes()[:2000])   # a file that ends before any sound
    (tmp_path / "other.ogg").write_bytes(b"RIFF" + bytes(500))
    done = subprocess.run([NODE, "ogg.mjs", str(STATIC / "vorbis.wasm"), *names, "hai-kenh.ogg", "cut.ogg", "other.ogg"], cwd=tmp_path, capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stderr
    got = json.loads(done.stdout)
    assert got == [[8000, 480_000], [8000, 480_000], [44_100, 44_100 * 7], None, None]
    for n in (*names, "hai-kenh.ogg"):
        y = sf.read(tmp_path / n, dtype="float32", always_2d=True)[0].mean(axis=1)
        assert np.abs(np.fromfile(tmp_path / f"{n}.f32", "<f4") - y).max() < 1e-6


def raw(folder: Path, name: str, y: np.ndarray) -> str:
    np.asarray(y, "<f4").tofile(folder / name)
    return name


@pytest.fixture(scope="module")
def shipped():
    return HiveAnalyzer.load(device="cpu")


def recordings() -> dict[str, tuple[np.ndarray, int]]:
    """Real sample recordings, and the awkward ones: other rates, short, cut mid-window, silent, noise."""
    from scipy.signal import resample_poly

    picks = ("s1-queenless1-1", "s1-queenright3-1", "s3-rejecting2-2", "s4-queenright0-2", "s4-queenless1-1", "s5-queenright3-2")
    out = {k: (sf.read(STATIC / "samples" / f"{k}.ogg", dtype="float32")[0], 8000) for k in picks}
    y = out["s4-queenless1-1"][0]
    out["44.1 kHz"] = (resample_poly(y[: 20 * 8000], 441, 80).astype(np.float32), 44_100)
    out["48 kHz"] = (resample_poly(y[: 20 * 8000], 6, 1).astype(np.float32), 48_000)
    out["three seconds"] = (y[: 3 * 8000], 8000)
    out["13.4 seconds"] = (y[: int(13.4 * 8000)], 8000)
    out["two minutes and a tail"] = (np.concatenate([y, out["s1-queenright3-1"][0], y[: 20 * 8000]]), 8000)
    out["a silent stretch"] = (np.concatenate([y[: 20 * 8000], np.zeros(15 * 8000, np.float32), y[20 * 8000 : 40 * 8000]]), 8000)
    out["noise"] = (np.random.default_rng(0).normal(0, 0.05, 30 * 8000).astype(np.float32), 8000)
    return out


def test_the_browser_gives_the_same_verdict_as_python(run, shipped):
    job, expected = [], []
    for i, (name, (y, sr)) in enumerate(recordings().items()):
        mark, sensors = (0.1, {"hive_temp": 24.25, "hive_humidity": 55.0, "weather_temp": 26.3}) if i % 2 else (None, None)
        job.append({"file": raw(run.folder, f"r{i}.f32", y), "rate": sr, "mark": mark, "sensors": sensors})
        expected.append((name, shipped.analyze(y, sr, sensors=sensors, mark=mark, with_picture=False)))
    got = run(model=str(STATIC / "model" / "nghe-to.bin"), recordings=job)["recordings"]
    for (name, py), js in zip(expected, got):
        assert set(py) - {"picture", "model"} == set(js) - {"picture"}, name
        assert (js["duration_s"], js["n_windows"], js["source_sample_rate"]) == (py["duration_s"], py["n_windows"], py["source_sample_rate"]), name
        for a, b in zip(py["windows"], js["windows"]):
            assert {k: a[k] for k in ("start", "end", "label", "sure", "silent")} == {k: b[k] for k in ("start", "end", "label", "sure", "silent")}, name
            # the forest reads one column that holds only rounding noise (rule 44): this is what it is worth
            assert max(abs(a["p"][k] - b["p"][k]) for k in a["p"]) < 0.015 and abs(a["p_bee"] - b["p_bee"]) < 0.01, name
        va, vb = py["verdict"], js["verdict"]
        assert set(va) == set(vb), name
        same = ("status", "alarm", "lean", "mode", "threshold", "mark", "nobee_share", "confident", "close_call", "counts", "title", "meaning", "action", "note")
        assert {k: va[k] for k in same} == {k: vb[k] for k in same}, name
        assert (va["score"] is None and vb["score"] is None) or abs(va["score"] - vb["score"]) < 0.05, name
        assert js["sensors"] == py["sensors"] and js["mark"] == py["mark"], name
        wa, wb = py["why"], js["why"]
        assert (wa is None) == (wb is None), name
        if wa:   # the reason: the same shares and the same map, and in both languages they add up to the score
            assert np.abs(np.subtract(wa["parts"], wb["parts"])).max() < 0.02 and np.abs(np.subtract(wa["squares"], wb["squares"])).max() < 0.02, name
            assert all(abs(w["base"] + sum(w["parts"]) - v["score_raw"]) < 1e-3 for w, v in ((wa, va), (wb, vb))), name
        assert js["picture"][1] == 64 and js["picture"][2] == js["picture"][0] * 64 * 4, name


def test_the_browser_computes_the_same_features(run):
    y = np.concatenate([sf.read(STATIC / "samples" / f"{k}.ogg", dtype="float32")[0][: 10 * 8000] for k in ("s1-queenless1-1", "s4-rejecting2-1")])
    expected = acoustic_features(split_windows(y), Acoustic("cpu"))
    got = np.array(run(features=raw(run.folder, "f.f32", y))["features"], np.float64)
    assert got.shape == expected.shape == (4, 322)
    assert np.abs(got - expected).max() < 2e-3  # the largest numbers are frequencies in Hz


def test_the_model_file_is_the_shipped_bundle():
    import sys

    sys.path.insert(0, str(ROOT / "scripts"))
    from importlib import import_module

    built = import_module("09_web_model").build()
    assert built == (STATIC / "model" / "nghe-to.bin").read_bytes(), "run python scripts/09_web_model.py"


def test_the_browser_reads_and_resamples_audio_files_like_python(run):
    from scipy.signal import resample_poly

    rng = np.random.default_rng(1)
    y = np.clip(rng.normal(0, 0.2, (4000, 2)), -1, 1).astype(np.float32)
    files, expected = [], []
    for sub in ("PCM_U8", "PCM_16", "PCM_24", "PCM_32", "FLOAT", "DOUBLE"):
        path = run.folder / f"{sub}.wav"
        sf.write(path, y, 22_050, subtype=sub)
        files.append(path.name)
        expected.append(sf.read(path, dtype="float32")[0].mean(axis=1))
    sf.write(run.folder / "ext.wav", y, 48_000, format="WAVEX", subtype="PCM_24")
    files.append("ext.wav")
    expected.append(sf.read(run.folder / "ext.wav", dtype="float32")[0].mean(axis=1))
    (run.folder / "junk.wav").write_bytes(b"not audio at all" * 10)
    coded = []
    for name, rate, kw in (("a.ogg", 32_000, {"format": "OGG", "subtype": "VORBIS"}), ("a.flac", 44_100, {}), ("a.mp3", 22_050, {}), ("b.mp3", 44_100, {})):
        sf.write(run.folder / name, np.tile(y[:, 0], 10), rate, **kw)
        coded.append((name, rate))
    down = [(44_100, 441, 80), (48_000, 6, 1), (16_000, 2, 1), (11_025, 441, 320), (12_345, 2469, 1600)]
    out = run(wavs=[*files, "junk.wav"], sniff=[n for n, _ in coded], resample=[{"file": raw(run.folder, "r.f32", y[:, 0]), "rate": r} for r, _, _ in down])
    for name, want, got in zip(files, expected, out["wavs"]):
        assert got["n"] == len(want) and np.abs(np.array(got["some"]) - want[:50]).max() < 1e-6, name
    assert out["wavs"][-1] is None and out["sniff"] == [r for _, r in coded]
    for (rate, denominator, up), got in zip(down, out["resample"]):
        want = resample_poly(y[:, 0], up, denominator)
        assert len(got) == len(want) and np.abs(np.array(got) - want).max() < 1e-5, rate


def test_sensor_notes_read_the_same_in_both_languages(run):
    cases = [{"hive_temp": t, "hive_humidity": h, "weather_temp": w} for t in (12.25, 24.95, 25.0, 31.96, 34.75, 36.4, 39.05) for h in (39.5, 61.5, 88.0) for w in (8.0, 24.25, 31.0, 39.0)]
    cases += [{"hive_temp": 33.0}, {"weather_temp": 11.0}, {"hive_humidity": 70.0}, {}]
    assert run(notes=cases)["notes"] == [sensor_notes(c.get("hive_temp"), c.get("hive_humidity"), c.get("weather_temp")) for c in cases]


def test_the_daily_verdict_is_the_same_in_both_languages(run):
    rng = np.random.default_rng(4)
    books = []
    for i in range(12):
        n = int(rng.integers(0, 90))
        hours = np.cumsum(rng.exponential(2.0, n))
        entries = [{"t": str(np.datetime64("2026-06-01T06:00") + np.timedelta64(int(h * 60), "m")), "score_raw": float(rng.normal(0.4 if k > n / 2 else 0, 0.5)),
                    "mark": bool(k < i % 5), **({"parts": rng.normal(0, 0.2, 7).round(4).tolist()} if i % 3 else {})} for k, h in enumerate(hours)]
        rng.shuffle(entries)
        books.append({"entries": entries + [{"t": "khong phai gio", "score_raw": 1}], "rules": {**RULES, "monitor_threshold": 0.2366, "monitor_watch": 0.1201, "monitor_margin": 0.0487, "monitor_min_recordings": 8}})
    for book, js in zip(books, run(monitor=books)["monitor"]):
        py = monitor(book["entries"], book["rules"])
        py.pop("title"), py.pop("action")
        assert js == py
        assert (py["why"] is not None) == bool(py["series"] and "parts" in book["entries"][0])
