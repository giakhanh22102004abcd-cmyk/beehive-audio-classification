"""Web app: upload a hive recording, get a verdict per 2-second window and for the whole file.

    python web/server.py            # http://127.0.0.1:8000

The page itself (web/static) also works without this server: it then shows the analyses of the
bundled sample recordings, read from web/static/data/.
"""

from __future__ import annotations

import json
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fastapi import FastAPI, File, HTTPException, UploadFile  # noqa: E402
from fastapi.responses import JSONResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402

from beehive.inference import AudioError, HiveAnalyzer, read_audio  # noqa: E402

STATIC_DIR = Path(__file__).resolve().parent / "static"
MAX_BYTES = 200 * 1024 * 1024
ALLOWED = (".wav", ".flac", ".ogg", ".mp3")


def create_app(load_analyzer=HiveAnalyzer.load, static_dir: Path = STATIC_DIR) -> FastAPI:
    app = FastAPI(title="Nghe tổ ong", docs_url="/api/docs", redoc_url=None)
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
        return analyzer().bundle.get("card", {})

    @app.post("/api/analyze")
    async def analyze(file: UploadFile = File(...)):
        name = (file.filename or "").lower()
        if not name.endswith(ALLOWED):
            raise HTTPException(400, "Chỉ nhận tệp WAV, FLAC, OGG hoặc MP3.")
        data = await file.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise HTTPException(413, "Tệp lớn hơn 200 MB. Hãy cắt bản ghi ngắn hơn 30 phút.")
        try:
            y, sr = read_audio(data)
            result = analyzer().analyze(y, sr)
        except AudioError as exc:
            raise HTTPException(400, str(exc)) from exc
        result["file"] = file.filename
        return JSONResponse(result)

    if static_dir.is_dir():
        app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(json.dumps({"url": f"http://127.0.0.1:{port}"}))
    uvicorn.run(app, host="127.0.0.1", port=port)
