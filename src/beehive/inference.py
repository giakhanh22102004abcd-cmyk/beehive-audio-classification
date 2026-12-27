"""Analyse one hive recording: a reading per 5-second window, a verdict for the whole
recording with what the beekeeper should do, and a plain-language reading of the sensors.

Used by the web app (``web/server.py``) and the station, both through ``light.analyzer``, and by ``scripts/07_web_data.py``.

The deployed bundle is a folder::

    models/nghe_to/
        card.json     what was trained, on what, thresholds, measured scores
        gbm.joblib    trees on the hand-made sound features: ``state`` (queen state, per window
                      or per one-minute clip), ``bee`` (bees heard or not, per window)
        cnn.pt        the end-to-end network (optional)

Each model gives three queen-state probabilities per window; with two models they are
averaged with the weights written in the card.

Two ways to reach a verdict for one recording:

* ``absolute``  the alarm probability of the recording against one threshold;
* ``own_mark``  the same number minus the hive's *mark*: what the model said about this very
  hive on a day it was known to be in order. A model reads a hive it has never heard too
  high or too low by a constant amount (another box, another microphone); the mark removes
  that amount. On hives the model never heard this is the mode that carries the result.

And one for a hive over a day (``monitor``): the mean of the own-mark scores of the last 24
hours against one threshold. The alarm score follows the daily cycle of the colony, so a single
recording says little; this daily mean is what the published numbers measure.
"""

from __future__ import annotations

import base64
import io
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

from .audio import MIN_SECONDS, AudioError, decode, resample, split_windows, to_mono, window_starts
from .config import ALARM, MODELS_DIR, NOBEE, QUEEN_STATES, SAMPLE_RATE, STATE_INDEX, STATE_KEYS, WINDOW_SECONDS
from .env import INSTANT, instant_features, sensor_notes
from .explain import N_GROUPS, of_day, why
from .hush import loudness

BUNDLE_DIR = MODELS_DIR / "nghe_to"
BUNDLE_VERSION = 2
MAX_SECONDS = 30 * 60
SILENT_RMS = 1e-4  # digital silence or a dead microphone
CLIP_WINDOWS = 12  # a one-minute clip, the unit the tree model was fitted on
SENSOR_FIELDS = ("hive_temp", "hive_humidity", "weather_temp", "weather_humidity", "wind_speed", "cloud")
SENSOR_RANGE = {"hive_temp": (-20, 70), "hive_humidity": (0, 100), "weather_temp": (-30, 60), "weather_humidity": (0, 100),
                "wind_speed": (0, 60), "cloud": (0, 100)}

RULES = {"bee_threshold": 0.5, "nobee_share": 0.5, "alarm_threshold": 0.5, "margin": 0.1, "min_windows": 6, "sure_window": 0.6,
         "own_threshold": 1.0, "own_margin": 0.5, "mark_needed": False,
         # the monitor: the mean own-mark score of the last ``monitor_hours`` hours against one threshold
         "monitor_threshold": 1.0, "monitor_watch": None, "monitor_margin": 0.25, "monitor_hours": 24.0, "monitor_min_recordings": 4,
         "mark_min_recordings": 3}
UNSURE_NOTE_VI = "Máy chưa chắc về kết luận này. Hãy ghi âm thêm một lần nữa, lúc khác trong ngày, rồi so sánh trước khi quyết định."
NO_MARK_NOTE_VI = ("Tổ này chưa có bản ghi mốc. Với tổ máy chưa từng nghe, kết luận không có mốc chỉ để tham khảo: "
                   "hãy ghi một bản lúc tổ đang ổn, đặt làm mốc, rồi so các lần ghi sau với nó.")

MONITOR_VI = {
    "need_mark": ("Chưa có mốc của tổ", "Hãy ghi âm lúc tổ đang ổn (vừa kiểm tra, thấy chúa và trứng mới) và đánh dấu các bản ghi đó là mốc."),
    "need_recordings": ("Đã có mốc, chưa có bản ghi để so", "Ghi âm tiếp các ngày sau; kết luận của mỗi ngày là trung bình các bản ghi trong 24 giờ."),
    "queenright": ("Tổ ổn định so với mốc", "Không cần mở tổ. Tiếp tục ghi âm theo lịch."),
    "watch": ("Cần theo dõi", "Âm thanh đã lệch khỏi mốc nhưng chưa tới vạch báo động. Ghi âm đều thêm 1–2 ngày; nếu điểm còn tăng thì mở tổ kiểm tra."),
    "alarm": (ALARM.label_vi, ALARM.action_vi),
}

__all__ = ["AudioError", "HiveAnalyzer", "clean_sensors", "decode", "env_row", "monitor", "raw_score", "spectrogram_png", "verdict"]


def minutes(n: int) -> list[int]:
    """Where the one-minute clips of ``n`` windows begin, and their end; a tail of less than half a minute
    joins the minute before it."""
    cuts = list(range(0, n, CLIP_WINDOWS))
    if len(cuts) > 1 and n - cuts[-1] < CLIP_WINDOWS // 2:
        cuts.pop()
    return [*cuts, n]


def raw_score(p_alarm: float) -> float:
    """The alarm probability on the logit scale, where the offset of an unknown hive is additive."""
    p = min(max(float(p_alarm), 1e-4), 1 - 1e-4)
    return float(np.log(p / (1 - p)))


def clean_sensors(sensors: dict | None) -> dict:
    """Keep the known sensor fields that hold a plausible number; drop everything else."""
    out: dict = {}
    for key in SENSOR_FIELDS:
        v = (sensors or {}).get(key)
        if v is None or v == "":
            continue
        try:
            v = float(v)
        except (TypeError, ValueError):
            continue
        lo, hi = SENSOR_RANGE[key]
        if np.isfinite(v) and lo <= v <= hi:
            out[key] = v
    try:
        hour = float((sensors or {}).get("hour", "nan"))
        if 0 <= hour < 24:
            out["hour"] = hour
    except (TypeError, ValueError):
        pass
    return out


def env_row(sensors: dict) -> np.ndarray:
    """The INSTANT feature vector of one recording (NaN where a reading is missing)."""
    import pandas as pd

    row = {k: sensors.get(k, np.nan) for k in SENSOR_FIELDS}
    hour = sensors.get("hour")
    row["time"] = pd.Timestamp("2000-01-01") + pd.Timedelta(hours=hour) if hour is not None else pd.NaT
    return instant_features(pd.DataFrame([row]))[list(INSTANT)].to_numpy(np.float32)[0]


def verdict(p_state: np.ndarray, p_bee: np.ndarray, rules: dict | None = None, mark: float | None = None) -> dict:
    """Whole-recording verdict from the window probabilities.

    * ``nobee`` when at least half of the windows hold no bee sound;
    * otherwise the state probabilities of the windows with bee sound are averaged and
      ``p_alarm = 1 - P(queenright)``.
    * without a ``mark`` the alarm is raised when ``p_alarm`` reaches ``alarm_threshold``;
      with one, when ``raw_score(p_alarm) - mark`` reaches ``own_threshold``.
    * the status is ``queenright``, ``alarm`` or ``nobee``. ``lean`` says which of the two
      troubles (``queenless`` or ``rejecting``) is the more probable one; on hives the model
      never heard it cannot tell them apart reliably, so the status does not name one.

    ``confident`` is False for a close call: the score near its threshold, a very short
    recording, a share of silent windows near one half, or (if the rules ask for a mark)
    no mark at all.
    """
    r = {**RULES, **(rules or {})}
    p_state = np.asarray(p_state, float).reshape(-1, len(STATE_KEYS))
    p_bee = np.asarray(p_bee, float).reshape(-1)
    n = len(p_bee)
    has_bee = p_bee >= r["bee_threshold"]
    nobee_share = float(1.0 - has_bee.mean()) if n else 1.0
    mean = p_state[has_bee].mean(axis=0) if has_bee.any() else np.full(len(STATE_KEYS), np.nan)
    p_alarm = float(1.0 - mean[STATE_INDEX["queenright"]]) if has_bee.any() else float("nan")
    judged = n > 0 and nobee_share < r["nobee_share"]
    mode = "own_mark" if mark is not None else "absolute"
    score = threshold = margin = float("nan")
    if judged:
        if mark is not None:
            score, threshold, margin = raw_score(p_alarm) - float(mark), float(r["own_threshold"]), float(r["own_margin"])
        else:
            score, threshold, margin = p_alarm, float(r["alarm_threshold"]), float(r["margin"])
    close = []
    if not judged:
        status = "nobee"
    elif score >= threshold:
        status = "alarm"
    else:
        status = "queenright"
    if n < r["min_windows"]:
        close.append("short")
    if n and abs(nobee_share - r["nobee_share"]) < 0.1:
        close.append("nobee_share")
    if judged and abs(score - threshold) < margin:
        close.append("alarm_threshold")
    if judged and mark is None and r["mark_needed"]:
        close.append("no_mark")
    return {
        "status": status,
        "alarm": status == "alarm",
        "lean": ("queenless" if mean[STATE_INDEX["queenless"]] >= mean[STATE_INDEX["rejecting"]] else "rejecting") if judged else None,
        "mode": mode,
        "p": {k: (round(float(mean[i]), 4) if np.isfinite(mean[i]) else None) for i, k in enumerate(STATE_KEYS)},
        "p_alarm": round(p_alarm, 4) if np.isfinite(p_alarm) else None,
        "score_raw": round(raw_score(p_alarm), 4) if np.isfinite(p_alarm) else None,
        "score": round(float(score), 4) if judged else None,
        "threshold": round(threshold, 4) if judged else None,
        "mark": round(float(mark), 4) if mark is not None else None,
        "nobee_share": round(nobee_share, 4),
        "confident": not close,
        "close_call": close,
    }


def _parts(v) -> list[float]:
    """The shares a notebook entry carries, or nothing for one written before they existed."""
    ok = isinstance(v, (list, tuple)) and len(v) == N_GROUPS and all(isinstance(x, (int, float)) and np.isfinite(x) for x in v)
    return [float(x) for x in v] if ok else []


def _moment(t) -> datetime:
    """The time of a notebook entry as the clock at the yard showed it, whatever zone was written beside it."""
    at = t if isinstance(t, datetime) else datetime.fromisoformat(str(t))
    if at != at:
        raise ValueError("no time")
    return at.replace(tzinfo=None)


def monitor(entries: list[dict], rules: dict | None = None) -> dict:
    """The verdict of one hive over a day, from its notebook. This is what the published
    numbers measure; a single recording is only one entry of it.

    ``entries`` are the analysed recordings of the hive: ``t`` (time, ISO), ``score_raw``
    (``verdict.score_raw`` of that analysis) and ``mark`` (true for a recording made while the
    hive was known to be in order). The mark of the hive is the mean score of its mark
    recordings. The daily score is the mean of ``score_raw - mark`` over the other recordings
    in the ``monitor_hours`` hours that end with the latest one. It is read against two lines:
    ``monitor_watch`` (lower: more of the trouble caught, more false rings) and
    ``monitor_threshold`` (the alarm).

    ``status`` is ``need_mark``, ``need_recordings``, ``queenright``, ``watch`` or ``alarm``.
    ``confident`` is False for a close call: fewer mark recordings or fewer recordings in the
    day than the rules ask for, or a score near the threshold. ``series`` replays the notebook:
    for every recording after the mark, its own score and the daily mean up to that moment.
    ``why`` splits the daily score over the bands of the sound (``explain.of_day``) when every
    recording it rests on carries its ``parts``; without them it is None."""
    r = {**RULES, **(rules or {})}
    rows = []
    for e in entries or []:
        try:
            t, z = _moment(e["t"]), float(e["score_raw"])
        except (KeyError, TypeError, ValueError):
            continue
        if not np.isfinite(z):
            continue
        rows.append((t, z, bool(e.get("mark")), _parts(e.get("parts"))))
    rows.sort(key=lambda row: row[0])
    marks = [z for _, z, m, _ in rows if m]
    later = [(t, z) for t, z, m, _ in rows if not m]
    hours = timedelta(hours=float(r["monitor_hours"]))
    alarm_line = float(r["monitor_threshold"])
    watch_line = min(float(r["monitor_watch"]), alarm_line) if r.get("monitor_watch") is not None else alarm_line

    def level(mean: float) -> str:
        return "alarm" if mean >= alarm_line else "watch" if mean >= watch_line else "queenright"

    out: dict = {"status": "need_mark", "alarm": False, "mark": None, "mark_recordings": len(marks), "score": None,
           "threshold": round(alarm_line, 4), "watch_threshold": round(watch_line, 4), "hours": float(r["monitor_hours"]), "recordings": 0,
           "from": None, "to": None, "confident": False, "close_call": [], "why": None, "series": []}
    if marks:
        mark = float(np.mean(marks))
        out["mark"], out["status"] = round(mark, 4), "need_recordings"
        start = 0   # the first recording of the day that ends with this one
        for i, (t, z) in enumerate(later):
            while later[start][0] <= t - hours:
                start += 1
            day = [zz - mark for _, zz in later[start : i + 1]]
            mean = float(np.mean(day))
            out["series"].append({"t": t.strftime("%Y-%m-%dT%H:%M"), "score": round(z - mark, 4), "day": round(mean, 4),
                                  "recordings": len(day), "level": level(mean)})
        if later:
            last = out["series"][-1]
            day_times = [tt for tt, _ in later if tt > later[-1][0] - hours]
            heard = [v for tt, _, m, v in rows if not m and tt > later[-1][0] - hours]
            healthy = [v for _, _, m, v in rows if m]
            if all(heard) and all(healthy):
                out["why"] = of_day(heard, healthy)
            close = []
            if len(marks) < r["mark_min_recordings"]:
                close.append("few_marks")
            if last["recordings"] < r["monitor_min_recordings"]:
                close.append("few_recordings")
            if min(abs(last["day"] - alarm_line), abs(last["day"] - watch_line)) < r["monitor_margin"]:
                close.append("alarm_threshold")
            out.update({"status": last["level"], "alarm": last["level"] == "alarm", "score": last["day"], "recordings": last["recordings"],
                        "from": day_times[0].strftime("%Y-%m-%dT%H:%M"), "to": day_times[-1].strftime("%Y-%m-%dT%H:%M"),
                        "confident": not close, "close_call": close})
    out["title"], out["action"] = MONITOR_VI[out["status"]]
    return out


def spectrogram_png(db: np.ndarray, width: int = 1200, height: int = 96) -> str:
    """Whole-recording Log-Mel picture (base64 PNG) from the windows' (n, mels, frames) dB."""
    from matplotlib import colormaps
    from PIL import Image

    full = np.concatenate(list(db), axis=1) if len(db) else np.full((64, 8), -80.0)
    img = np.clip((full + 80.0) / 80.0, 0.0, 1.0)[::-1]
    rgba = (colormaps["magma"](img) * 255).astype(np.uint8)
    pic = Image.fromarray(rgba, "RGBA").convert("RGB").resize((width, height), Image.Resampling.BILINEAR)
    buf = io.BytesIO()
    pic.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


@dataclass
class HiveAnalyzer:
    card: dict
    device: str = "cpu"
    net: object = None
    scaler: object = None
    gbm: dict | None = None
    hears: Callable[[np.ndarray], np.ndarray] | None = None   # another way to the 322 numbers, and to the picture: light.py
    draws: Callable[[np.ndarray], str] | None = None
    _tools: dict = field(default_factory=dict)

    @classmethod
    def load(cls, path: Path = BUNDLE_DIR, device: str | None = None) -> "HiveAnalyzer":
        import torch

        path = Path(path)
        card = json.loads((path / "card.json").read_text(encoding="utf-8"))
        if card.get("version") != BUNDLE_VERSION:
            raise ValueError(f"model bundle version {card.get('version')} != {BUNDLE_VERSION}; retrain")
        device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        net = scaler = gbm = None
        if (path / "cnn.pt").is_file():
            from .deep import EnvScaler, build_network

            blob = torch.load(path / "cnn.pt", map_location="cpu", weights_only=True)
            net = build_network(blob["n_env"], pretrained=False, backbone=blob["backbone"])
            net.load_state_dict({k: v.float() if v.is_floating_point() else v for k, v in blob["state_dict"].items()})
            net = net.to(device).eval()
            scaler = EnvScaler.from_state(blob["env"]) if blob.get("env") else None
        if (path / "gbm.joblib").is_file():
            import joblib

            gbm = joblib.load(path / "gbm.joblib")
        if net is None and gbm is None:
            raise ValueError(f"no model found in {path}")
        return cls(card=card, device=device, net=net, scaler=scaler, gbm=gbm)

    # -- per-window models ----------------------------------------------------------
    def _logmel(self):
        if "logmel" not in self._tools:
            from .features import LogMel

            self._tools["logmel"] = LogMel(self.device)
        return self._tools["logmel"]

    def _picture(self, wins: np.ndarray) -> str:
        import torch

        with torch.inference_mode():
            return spectrogram_png(self._logmel()(torch.from_numpy(wins).to(self.device)).float().cpu().numpy())

    def _acoustic(self):
        if "acoustic" not in self._tools:
            from .features import Acoustic

            self._tools["acoustic"] = Acoustic("cpu")
        return self._tools["acoustic"]

    def _gbm_state(self, x: np.ndarray, env: np.ndarray | None) -> np.ndarray:
        """State probabilities per window from the tree model. A ``clip`` model reads up to a
        minute at a time (the mean and the spread of its windows) and every window of that
        minute gets the minute's answer; a ``window`` model answers each window by itself."""
        gbm = self.gbm or {}
        model = gbm["state"]
        if gbm.get("unit", "window") == "window":
            if gbm.get("uses_env"):
                e = np.full((len(x), len(INSTANT)), np.nan, np.float32) if env is None else np.repeat(np.asarray(env, np.float32)[None], len(x), 0)
                x = np.hstack([x, e])
            return model.predict_proba(x)
        from .features import clip_columns, clip_vector

        cols = clip_columns(gbm.get("family", "acoustic"))
        cuts = minutes(len(x))
        out = np.empty((len(x), len(STATE_KEYS)), np.float32)
        for lo, hi in zip(cuts[:-1], cuts[1:]):
            out[lo:hi] = model.predict_proba(clip_vector(x[lo:hi])[cols][None])[0]
        return out

    def window_probabilities(self, waves: np.ndarray, env: np.ndarray | None) -> tuple[np.ndarray, np.ndarray]:
        """(state probabilities (n, 3), bee probability (n,)) for float waveforms at 8 kHz."""
        weights = self.card.get("weights", {"cnn": 1.0, "gbm": 1.0})
        states, bees, w_state, w_bee = [], [], [], []
        if self.net is not None:
            from .deep import predict_waves

            ps, pb = predict_waves(self.net, self.scaler, waves, env, self.device)
            states.append(ps)
            w_state.append(weights.get("cnn", 1.0))
            bees.append(pb)
            w_bee.append(1.0)
        if self.gbm is not None:
            from .features import acoustic_features

            x = self._tools["heard"] = self.hears(waves) if self.hears else acoustic_features(waves, self._acoustic())   # kept for ``_why``
            if self.gbm.get("state") is not None:
                states.append(self._gbm_state(x, env))
                w_state.append(weights.get("gbm", 1.0))
            if self.gbm.get("bee") is not None and self.net is None:
                bees.append(self.gbm["bee"].predict_proba(x)[:, 1])
                w_bee.append(1.0)
        p_state = np.average(np.stack(states), axis=0, weights=w_state)
        p_bee = np.average(np.stack(bees), axis=0, weights=w_bee) if bees else np.ones(len(waves))
        return p_state.astype(np.float32), p_bee.astype(np.float32)

    def _why(self, silent: np.ndarray, bee: np.ndarray, state_model=None) -> dict | None:
        """The reason of the recording just read (``explain.why``), its squares in step with every window. Only for
        the shipped kind of model: trees on one-minute clips, alone."""
        gbm = self.gbm or {}
        model = state_model if state_model is not None else gbm.get("state")
        if self.net is not None or model is None or gbm.get("unit") != "clip" or silent.all():
            return None
        x = self._tools["heard"]
        out = why(model, x, bee[~silent], minutes(len(x)), gbm.get("family", "acoustic"))
        if out:
            squares = [[0.0] * N_GROUPS for _ in silent]
            for i, row in zip(np.flatnonzero(~silent), out["squares"]):
                squares[i] = row
            out["squares"] = squares
        return out

    # -- one recording --------------------------------------------------------------
    def _windows(self, y: np.ndarray, sr: int, env: np.ndarray | None):
        """Cut one recording into windows and read each: (windows, start seconds, silent, state p, bee p)."""
        y = resample(to_mono(np.asarray(y, np.float32)), sr, SAMPLE_RATE)
        seconds = len(y) / SAMPLE_RATE
        if seconds < MIN_SECONDS:
            raise AudioError("Bản ghi ngắn hơn 1 giây, chưa đủ để phân tích.")
        if seconds > MAX_SECONDS:
            raise AudioError(f"Bản ghi dài {seconds / 60:.0f} phút; giới hạn là {MAX_SECONDS // 60} phút mỗi lần.")
        wins = split_windows(y)
        starts = np.asarray(window_starts(len(y)), float) / SAMPLE_RATE
        silent = np.sqrt(np.mean(wins**2, axis=1)) < SILENT_RMS
        p_state = np.zeros((len(wins), len(STATE_KEYS)), np.float32)
        p_bee = np.zeros(len(wins), np.float32)
        if (~silent).any():
            p_state[~silent], p_bee[~silent] = self.window_probabilities(wins[~silent], env)
        return wins, starts, seconds, silent, p_state, p_bee

    def mark_of(self, y: np.ndarray, sr: int) -> float:
        """The mark of a hive from a recording made while the hive was in order."""
        rules = {**RULES, **self.card.get("rules", {})}
        *_, p_state, p_bee = self._windows(y, sr, None)
        v = verdict(p_state, p_bee, rules)
        if v["score_raw"] is None or v["status"] == "nobee":
            raise AudioError("Bản ghi mốc không có tiếng ong rõ, chưa dùng làm mốc được. Hãy ghi lại gần cửa tổ hơn.")
        return v["score_raw"]

    def analyze(self, y: np.ndarray, sr: int, sensors: dict | None = None, with_picture: bool = True,
                mark: float | None = None, baseline: tuple[np.ndarray, int] | None = None,
                state_probabilities: np.ndarray | None = None, state_model=None) -> dict:
        """``mark`` is a number kept from an earlier analysis of the same hive (its
        ``verdict.score_raw``); ``baseline`` is (samples, rate) of such a recording, read here.
        ``state_probabilities`` (3,) replaces the model's answer for every window with bee
        sound: the bundled examples are shown with what a model that had never heard their
        hive said, not with the shipped model that was fitted on them. ``state_model`` is that
        model itself; the reason of the answer is then its reason."""
        sensors = clean_sensors(sensors)
        has_env = any(k in sensors for k in SENSOR_FIELDS)
        reads = self.net is not None or (self.gbm or {}).get("uses_env")   # the shipped model hears only
        env = env_row(sensors) if reads and (has_env or "hour" in sensors) else None
        rules = {**RULES, **self.card.get("rules", {})}
        mark_source = "number" if mark is not None else None
        if baseline is not None:
            mark, mark_source = self.mark_of(*baseline), "recording"
        wins, starts, seconds, silent, p_state, p_bee = self._windows(y, sr, env)
        if state_probabilities is not None:
            p_state[~silent] = np.asarray(state_probabilities, np.float32)
        windows = []
        for i in range(len(wins)):
            bee = bool(p_bee[i] >= rules["bee_threshold"])
            top = int(p_state[i].argmax())
            windows.append({
                "start": round(float(starts[i]), 2),
                "end": round(float(min(starts[i] + WINDOW_SECONDS, seconds)), 2),
                "label": STATE_KEYS[top] if bee else NOBEE.key,
                "p": {k: round(float(p_state[i, j]), 4) for j, k in enumerate(STATE_KEYS)},
                "p_bee": round(float(p_bee[i]), 4),
                "sure": bool((p_state[i, top] >= rules["sure_window"]) if bee else (p_bee[i] <= 1 - rules["sure_window"]) or silent[i]),
                "silent": bool(silent[i]),
            })
        v = verdict(p_state, p_bee, rules, mark)
        info = {s.key: s for s in (*QUEEN_STATES, ALARM, NOBEE)}[v["status"]]
        note = ""
        if "no_mark" in v["close_call"]:
            note = NO_MARK_NOTE_VI
        elif not v["confident"]:
            note = UNSURE_NOTE_VI
        labels = [w["label"] for w in windows]
        keys = [*STATE_KEYS, NOBEE.key]
        reason = self._why(silent, p_bee >= rules["bee_threshold"], state_model) if state_probabilities is None or state_model is not None else None
        picture = None
        if with_picture:
            picture = self.draws(wins) if self.draws else self._picture(wins)
        heard = self._tools.get("heard") if self.gbm is not None and not silent.all() else None
        return {
            "loudness": loudness(heard, silent) if heard is not None or silent.all() else None,
            "duration_s": round(seconds, 2),
            "n_windows": len(windows),
            "window_seconds": WINDOW_SECONDS,
            "source_sample_rate": int(sr),
            "verdict": {
                **v,
                "counts": {k: labels.count(k) for k in keys},
                "title": info.label_vi,
                "meaning": info.meaning_vi,
                "action": info.action_vi,
                "note": note,
                "unsure_share": round(float(np.mean([not w["sure"] for w in windows])), 4) if windows else 0.0,
            },
            "mark": {"used": mark is not None, "source": mark_source, "value": v["mark"]},
            "sensors": {"used": has_env, "values": {k: sensors[k] for k in SENSOR_FIELDS if k in sensors},
                        "notes": sensor_notes(sensors.get("hive_temp"), sensors.get("hive_humidity"), sensors.get("weather_temp"))},
            "windows": windows,
            "why": reason,
            "picture": picture,
            "model": self.card.get("public", {}),
        }
