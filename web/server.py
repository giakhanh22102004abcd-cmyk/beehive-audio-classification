"""Web app: upload a hive recording (and, if you have them, the sensor readings of that
moment and the hive's mark), get a reading per 5-second window and a verdict for the file.

A hive's mark is ``verdict.score_raw`` of a recording made while the hive was in order. Send
it back as ``mark`` with later recordings of the same hive, or send that recording itself as
``baseline``; the verdict then says how far the hive has moved from its own usual sound.

The verdict that counts is the one of a hive over a day: ``/api/monitor`` takes the hive's
notebook (time, ``score_raw`` and "is a mark" for each analysed recording) and returns the daily
mean against the hive's own mark, the threshold and the criteria it was judged by.

    python web/server.py            # http://127.0.0.1:8000

The page itself (web/static) also works without this server: it then shows the analyses of
the bundled recordings, read from web/static/data/.
"""

from __future__ import annotations

import json
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fastapi import Body, FastAPI, File, Form, HTTPException, UploadFile  # noqa: E402
from fastapi.responses import JSONResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402

from beehive.inference import SENSOR_FIELDS, AudioError, HiveAnalyzer, decode, monitor  # noqa: E402

STATIC_DIR = Path(__file__).resolve().parent / "static"
MAX_BYTES = 200 * 1024 * 1024
ALLOWED = (".wav", ".flac", ".ogg", ".mp3")
MAX_ENTRIES = 5000  # a notebook of one hive: a recording every hour for half a year


def create_app(load_analyzer=HiveAnalyzer.load, static_dir: Path = STATIC_DIR) -> FastAPI:
    app = FastAPI(title="Nghe Tổ", docs_url="/api/docs", redoc_url=None)
    lock = threading.Lock()
    state: dict = {}

    def analyzer() -> HiveAnalyzer:
        with lock:
            if "analyzer" not in state:
                state["analyzer"] = load_analyzer()
            return state["analyzer"]

    @app.get("/api/health")
    def health():
        return {"ok": True}

    @app.get("/api/model")
    def model():
        return analyzer().card.get("public", {})

    @app.post("/api/analyze")
    async def analyze(
        file: UploadFile = File(...),
        hive_temp: str | None = Form(None),
        hive_humidity: str | None = Form(None),
        weather_temp: str | None = Form(None),
        weather_humidity: str | None = Form(None),
        wind_speed: str | None = Form(None),
        cloud: str | None = Form(None),
        hour: str | None = Form(None),
        mark: str | None = Form(None),
        baseline: UploadFile | None = File(None),
    ):
        name = (file.filename or "").lower()
        if not name.endswith(ALLOWED):
            raise HTTPException(400, "Chỉ nhận tệp WAV, FLAC, OGG hoặc MP3.")
        data = await file.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise HTTPException(413, "Tệp lớn hơn 200 MB. Hãy cắt bản ghi ngắn hơn 30 phút.")
        given = dict(zip((*SENSOR_FIELDS, "hour"), (hive_temp, hive_humidity, weather_temp, weather_humidity, wind_speed, cloud, hour)))
        try:
            mark_value = float(mark) if mark not in (None, "") else None
        except ValueError:
            raise HTTPException(400, "Mốc của tổ phải là một con số.") from None
        if mark_value is not None and not -20 <= mark_value <= 20:
            raise HTTPException(400, "Mốc của tổ nằm ngoài khoảng hợp lệ.")
        base = None
        if baseline is not None and baseline.filename:
            if not baseline.filename.lower().endswith(ALLOWED):
                raise HTTPException(400, "Bản ghi mốc phải là tệp WAV, FLAC, OGG hoặc MP3.")
            base_bytes = await baseline.read(MAX_BYTES + 1)
            if len(base_bytes) > MAX_BYTES:
                raise HTTPException(413, "Bản ghi mốc lớn hơn 200 MB.")
        try:
            if baseline is not None and baseline.filename:
                try:
                    base = decode(base_bytes)
                except AudioError as exc:
                    raise AudioError(f"Bản ghi mốc: {exc}") from exc
            y, sr = decode(data)
            result = analyzer().analyze(y, sr, sensors=given, mark=mark_value, baseline=base)
        except AudioError as exc:
            raise HTTPException(400, str(exc)) from exc
        result["file"] = file.filename
        return JSONResponse(result)

    @app.post("/api/monitor")
    def monitor_hive(entries: list[dict] = Body(..., embed=True)):
        if len(entries) > MAX_ENTRIES:
            raise HTTPException(413, f"Sổ tổ dài hơn {MAX_ENTRIES} bản ghi.")
        return monitor(entries, analyzer().card.get("rules", {}))

    if static_dir.is_dir():
        app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(json.dumps({"url": f"http://127.0.0.1:{port}"}))
    uvicorn.run(app, host="127.0.0.1", port=port)
