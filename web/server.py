"""Web app: upload a hive recording (and, if you have them, the sensor readings of that
moment and the hive's mark), get a reading per 5-second window and a verdict for the file.

A hive's mark is ``verdict.score_raw`` of a recording made while the hive was in order. Send
it back as ``mark`` with later recordings of the same hive, or send that recording itself as
``baseline``; the verdict then says how far the hive has moved from its own usual sound.

The verdict that counts is the one of a hive over a day: ``/api/monitor`` takes the hive's
notebook (time, ``score_raw`` and "is a mark" for each analysed recording) and returns the daily
mean against the hive's own mark, the threshold and the criteria it was judged by.

    python web/server.py            # http://127.0.0.1:8000

The page itself (web/static) also works without this server: it then analyses a recording in the
browser (web/static/engine.js), with the same model and the same rules. Served from here, the page
is marked with ``data-server="on"`` and sends recordings to this server, which keeps a trace of
every analysis. With ``NGHE_TO_TRAI`` set to the folder of a yard's station (scripts/tram.py), the
page also shows the hives that the station hears (``/api/yard``) and plays their recordings. With
``NGHE_TO_KHOA`` set as well, recorders on the yard's Wi-Fi that know this key may send their
recordings (``PUT /api/ghi/...``, may_ghi/main.py). With ``NGHE_TO_MA`` and ``NGHE_TO_THE`` set, phones
have to give the yard's code once before they see the yard or have anything analysed (src/beehive/door.py).
"""

from __future__ import annotations

import gzip
import hashlib
import hmac
import io
import json
import mimetypes
import os
import sys
import threading
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import soundfile  # noqa: E402
from fastapi import Body, Depends, FastAPI, File, Form, HTTPException, Request, UploadFile  # noqa: E402
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from starlette.datastructures import Headers  # noqa: E402
from starlette.requests import ClientDisconnect  # noqa: E402

from beehive import light, openings  # noqa: E402
from beehive.door import Door, TooMany  # noqa: E402
from beehive.inference import SENSOR_FIELDS, AudioError, HiveAnalyzer, decode, monitor  # noqa: E402
from beehive.micro import MicroError, mailbox  # noqa: E402
from beehive.station import for_page, heard_there, piece_of, sound_of, stamp_of  # noqa: E402
from beehive.trace import Tracer, fingerprint, model_identity, summary  # noqa: E402

STATIC_DIR = Path(__file__).resolve().parent / "static"
MAX_BYTES = 200 * 1024 * 1024
ALLOWED = (".wav", ".flac", ".ogg", ".mp3")
KINDS = {".webmanifest": "application/manifest+json", ".glb": "model/gltf-binary", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".wasm": "application/wasm",
         ".svg": "image/svg+xml", ".webp": "image/webp", ".jpg": "image/jpeg", ".png": "image/png", ".woff2": "font/woff2", ".ogg": "audio/ogg", ".mp3": "audio/mpeg", ".mp4": "video/mp4", ".vtt": "text/vtt"}
for _end, _kind in KINDS.items():   # Windows keeps its own list, in which another program may have called .js plain text: no browser runs that
    mimetypes.add_type(_kind, _end)
MAX_ENTRIES = 5000  # a notebook of one hive: a recording every hour for half a year
HERE = ("127.0.0.1", "::1", "localhost")
TICKET, A_YEAR = "nghe-to", 365 * 24 * 3600  # the cookie of a phone that has given the yard's code


class Careful:
    """Every answer tells the browser: take a file only for what it is said to be, show this page in no other site's frame, and tell no other site where the reader came
    from. What the page itself may do stands in the page (web/build_page.py, ``allowed``)."""

    SAID = [(b"x-content-type-options", b"nosniff"), (b"content-security-policy", b"frame-ancestors 'none'"), (b"referrer-policy", b"same-origin")]

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        async def speak(message):
            if message["type"] == "http.response.start":
                message = {**message, "headers": [*message.get("headers", []), *self.SAID]}
            await send(message)

        await self.app(scope, receive, speak if scope["type"] == "http" else send)


class Packed(StaticFiles):
    """The files of the page, with its words and programs packed: over the weak Wi-Fi of a yard they were more than half of the first visit. Pictures,
    sounds, letters and films are packed by nature. Each file is packed once, and again when it has changed on the disk. A file asked for by the
    print of its content (``?v=``, web/build_page.py) can never be another one: the phone keeps it, and does not ask again."""

    WORDS, MOST = (".js", ".css", ".json", ".svg", ".webmanifest", ".wasm"), 1_000_000   # bytes: what a small computer packs without keeping the others waiting

    def __init__(self, **kw):
        super().__init__(**kw)
        self.done: dict[str, tuple[int, bytes]] = {}

    def file_response(self, full_path, stat_result, scope, status_code=200):
        whole, asked = super().file_response(full_path, stat_result, scope, status_code), Headers(scope=scope)
        path, kept = str(full_path), {"Cache-Control": "public, max-age=31536000, immutable"} if scope["query_string"].startswith(b"v=") else {}
        whole.headers.update(kept)
        if whole.status_code != 200 or not path.endswith(self.WORDS) or stat_result.st_size > self.MOST or "gzip" not in asked.get("accept-encoding", "") or "range" in asked:
            return whole
        when, body = self.done.get(path, (0, b""))
        if when != stat_result.st_mtime_ns:
            body = gzip.compress(Path(path).read_bytes(), 6, mtime=0)
            self.done[path] = (stat_result.st_mtime_ns, body)
        return Response(body, media_type=whole.media_type, headers={"ETag": f"W/{whole.headers['etag']}", "Last-Modified": whole.headers["last-modified"],
                                                                   "Content-Encoding": "gzip", "Vary": "Accept-Encoding", **kept})


def create_app(load_analyzer=light.analyzer, static_dir: Path = STATIC_DIR, tracer: Tracer | None = None, now: Callable[[], datetime] = datetime.now) -> FastAPI:
    app = FastAPI(title="Nghe Tổ", docs_url="/api/docs", redoc_url=None)
    app.add_middleware(Careful)
    lock = threading.Lock()
    state: dict = {}
    tracer = tracer or Tracer()
    code, ticket = os.environ.get("NGHE_TO_MA", ""), os.environ.get("NGHE_TO_THE", "")
    lock_ = Door(code, ticket) if code and ticket else None

    def at_home(request: Request) -> bool:
        """The computer that runs the station, asked for by its own name: a page of another website cannot pretend to be that."""
        return request.client is not None and request.client.host in HERE and request.url.hostname in HERE

    def guest(request: Request) -> None:
        """Let in: everybody where the yard has no code, else its own computer, and phones that have given the code."""
        if lock_ and not lock_.knows(request.cookies.get(TICKET, "")) and not at_home(request):
            raise HTTPException(401, "Trạm này có khóa. Nhập mã sáu số ở màn hình máy trạm.", headers={"X-Khoa": "ma"})

    inside = [Depends(guest)]

    @app.post("/api/vao")
    async def come_in(request: Request):
        """The yard's code from a new phone. Only JSON is taken, which a page of another website cannot send here."""
        if lock_ is None:
            return {"vao": True}
        if not request.headers.get("content-type", "").startswith("application/json") or int(request.headers.get("content-length") or 0) > 200:
            raise HTTPException(415, "Chỉ nhận JSON.")
        try:
            given = str(json.loads(await request.body())["ma"])
        except (ValueError, KeyError, TypeError):
            raise HTTPException(400, "Không đọc được mã.") from None
        try:
            right = lock_.let_in(given)
        except TooMany as many:
            raise HTTPException(429, f"Đã có nhiều lần nhập sai. Chờ {-(-many.wait // 60)} phút rồi thử lại.", headers={"Retry-After": str(many.wait)}) from None
        if not right:
            print(f"Trang của trại: {request.client.host if request.client else 'một máy lạ'} nhập sai mã.", flush=True)
            raise HTTPException(403, "Sai mã. Xem lại sáu số ở màn hình máy trạm.")
        answer = JSONResponse({"vao": True})
        answer.set_cookie(TICKET, ticket, max_age=A_YEAR, httponly=True, samesite="lax")
        return answer

    def analyzer() -> HiveAnalyzer:
        with lock:
            if "analyzer" not in state:
                state["analyzer"] = load_analyzer()
                state["model"] = model_identity(state["analyzer"].card, light.MODEL if load_analyzer is light.analyzer else None)
            return state["analyzer"]

    def traced(span, stage_of):
        """Close a trace whatever happened; a refused request is traced with the stage that refused it."""
        span.set(model=state.get("model"))
        return tracer.finish(span)

    @app.get("/api/stats", dependencies=inside)
    def stats(days: int = 7):
        """Numbers to watch over the last days: requests, failures by stage, speed, answers given."""
        return {**summary(tracer.read(max(1, min(days, 90)))), "trace_write_errors": tracer.write_errors, "tracing": tracer.enabled}

    @app.get("/api/trace/{trace_id}", dependencies=inside)
    def trace(trace_id: str):
        found = tracer.find(trace_id)
        if found is None:
            raise HTTPException(404, "Không tìm thấy mã truy vết này.")
        return found

    @app.get("/api/health")
    def health():
        return {"ok": True}

    @app.get("/api/model", dependencies=inside)
    def model():
        return analyzer().card.get("public", {})

    @app.post("/api/analyze", dependencies=inside)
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
        span, stage = tracer.start("analyze"), "validate"
        try:
            name = (file.filename or "").lower()
            if not name.endswith(ALLOWED):
                raise HTTPException(400, "Chỉ nhận tệp WAV, FLAC, OGG hoặc MP3.")
            data = await file.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                raise HTTPException(413, "Tệp lớn hơn 200 MB. Hãy cắt bản ghi ngắn hơn 30 phút.")
            span.set(input={"audio": fingerprint(data), "bytes": len(data), "format": name.rsplit(".", 1)[-1]})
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
                span.record["input"]["baseline_audio"] = fingerprint(base_bytes)
            try:
                if baseline is not None and baseline.filename:
                    stage = "decode_baseline"
                    try:
                        with span.step(stage):
                            base = decode(base_bytes)
                    except AudioError as exc:
                        raise AudioError(f"Bản ghi mốc: {exc}") from exc
                stage = "decode"
                with span.step(stage):
                    y, sr = decode(data)
                stage = "load_model"
                with span.step(stage):
                    model = analyzer()
                stage = "analyze"
                with span.step(stage):
                    result = model.analyze(y, sr, sensors=given, mark=mark_value, baseline=base)
            except AudioError as exc:
                raise HTTPException(400, str(exc)) from exc
            span.result(result)
        except HTTPException as exc:
            span.fail(stage, exc, exc.status_code)
            span.record["error"]["message"] = str(exc.detail)[:300]
            exc.headers = {**(exc.headers or {}), "X-Trace-Id": traced(span, stage)}
            raise
        except Exception as exc:  # a fault of ours: keep where it happened, then let the server answer 500
            span.fail(stage, exc, 500)
            traced(span, stage)
            raise
        result["file"] = file.filename
        result["trace_id"] = traced(span, stage)
        return JSONResponse(result, headers={"X-Trace-Id": result["trace_id"]})

    @app.post("/api/monitor", dependencies=inside)
    def monitor_hive(entries: list[dict] = Body(..., embed=True)):
        if len(entries) > MAX_ENTRIES:
            raise HTTPException(413, f"Sổ tổ dài hơn {MAX_ENTRIES} bản ghi.")
        span = tracer.start("monitor")
        try:
            with span.step("monitor"):
                out = monitor(entries, analyzer().card.get("rules", {}))
        except Exception as exc:
            span.fail("monitor", exc, 500)
            traced(span, "monitor")
            raise
        span.set(input={"entries": len(entries)},
                 output={k: out.get(k) for k in ("status", "score", "mark", "confident", "close_call", "threshold", "recordings")})
        out["trace_id"] = traced(span, "monitor")
        return out

    @app.get("/api/yard", dependencies=inside)
    def yard(request: Request):
        """The hives heard by the station of this yard (scripts/tram.py), for the page to show; empty without one. A page
        asks every minute and mostly has the newest notebook already: then it is told so (304) and sent nothing."""
        folder = os.environ.get("NGHE_TO_TRAI")
        stamp = stamp_of(Path(folder)) if folder else ""
        headers = {"ETag": stamp, "Cache-Control": "no-cache", "Vary": "Accept-Encoding"} if stamp else {}
        if stamp and stamp == request.headers.get("if-none-match", "").removeprefix("W/"):
            return Response(status_code=304, headers=headers)
        found = {"hives": for_page(Path(folder)) if folder else [], "door": os.environ.get("NGHE_TO_DIA_CHI", ""),   # door: where the phones of this Wi-Fi find the page
                 **({"ma": code} if lock_ and at_home(request) else {})}
        body = json.dumps(found, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        if len(body) > 10_000 and "gzip" in request.headers.get("accept-encoding", ""):
            body, headers = gzip.compress(body, 5), {**headers, "Content-Encoding": "gzip"}
        return Response(body, media_type="application/json", headers=headers)

    @app.get("/api/yard/{hive:path}/{file}", dependencies=inside)
    def yard_sound(hive: str, file: str, giay: int | None = None):
        """One recording of the station, to listen to; only files written in its notebook are served. A hive in a zone is 'Khu A/To 1'.
        ``giay``: only the five minutes that begin at that second, of a file that runs for hours."""
        folder = os.environ.get("NGHE_TO_TRAI")
        path = sound_of(Path(folder), hive, file) if folder else None
        if path is None:
            raise HTTPException(404, "Trạm không còn tệp này.")
        if giay is None:
            return FileResponse(path)
        try:
            y, rate = piece_of(path, max(0, giay))
        except AudioError as exc:
            raise HTTPException(404, str(exc)) from exc
        out = io.BytesIO()
        soundfile.write(out, y, rate, format="WAV", subtype="PCM_16")
        return Response(out.getvalue(), media_type="audio/wav")

    @app.put("/api/mo/{hive:path}", dependencies=inside)
    async def opened(hive: str, request: Request):
        """What a keeper found in a hive, told by the page he wrote it on: the other phones of the yard and the station's morning
        message know it from then on. Only JSON is taken, which a page of another website cannot send here."""
        folder = os.environ.get("NGHE_TO_TRAI")
        if not folder or not heard_there(Path(folder), hive):
            raise HTTPException(404, "Trạm không nghe tổ này.")
        if not request.headers.get("content-type", "").startswith("application/json"):
            raise HTTPException(415, "Chỉ nhận JSON.")
        if int(request.headers.get("content-length") or 0) > 2_000 or len(body := await request.body()) > 2_000:
            raise HTTPException(413, "Dài quá.")
        try:
            told = openings.opening(json.loads(body))
        except ValueError:
            told = None
        if told is None:
            raise HTTPException(400, "Không đọc được lần mở tổ này.")
        return {"moi": openings.add(Path(folder), hive, told)}

    def door(request: Request) -> Path:
        """The folder of the yard, for a recorder that knows the yard's key."""
        folder, wanted = os.environ.get("NGHE_TO_TRAI"), os.environ.get("NGHE_TO_KHOA")
        if not folder or not wanted:
            raise HTTPException(403, "Trạm chưa mở cửa nhận tiếng. Đặt biến NGHE_TO_KHOA rồi chạy lại trạm.")
        if not hmac.compare_digest(request.headers.get("x-khoa", "").encode(), wanted.encode()):
            raise HTTPException(401, "Sai khóa của trạm.")
        return Path(folder)

    @app.get("/api/gio")
    def clock(request: Request):
        """The time of this computer: every recorder of the yard sets its own clock by it. A recorder asks this before it
        sends anything, so a wrong key is told here, not after ten megabytes."""
        door(request)
        return {"gio": now().isoformat(timespec="seconds")}

    @app.put("/api/ghi/{key:path}/{file}")
    async def take_in(key: str, file: str, request: Request):
        """One recording from a recorder on the yard's Wi-Fi, into the folder of its hive, where the station finds it. Only
        with the yard's key, never over a recording that is there, and under its name only when it has come whole."""
        folder = door(request)
        try:
            path = mailbox(folder, key, file)
        except MicroError as exc:
            raise HTTPException(400, str(exc)) from exc
        size = int(request.headers.get("content-length") or 0)
        if not 44 < size <= MAX_BYTES:
            raise HTTPException(413, "Tệp rỗng hoặc quá lớn.")
        if path.exists():   # it came before, and only the answer was lost. Heard to its end: a recorder reads no answer while it speaks
            async for _ in request.stream():
                pass
            return {"nhan": path.name}
        path.parent.mkdir(parents=True, exist_ok=True)
        part, came = path.with_suffix(".tam"), 0
        try:
            with part.open("wb") as f:
                async for piece in request.stream():
                    if not came and piece[:4] != b"RIFF":
                        raise HTTPException(400, "Đây không phải tệp WAV.")
                    came += f.write(piece)
            if came != size:
                raise HTTPException(400, "Tệp tới thiếu.")
            part.replace(path)
        except ClientDisconnect:   # the recorder went out of reach: it will send all of it again
            raise HTTPException(400, "Máy ghi ngắt giữa chừng.") from None
        finally:
            part.unlink(missing_ok=True)
        return {"nhan": path.name}

    @app.get("/", include_in_schema=False)
    @app.get("/index.html", include_in_schema=False)
    def page(request: Request):
        """The page as it is on disk, told that a server is behind it. A phone that has this very page already is told so, and sent nothing."""
        try:
            text = (static_dir / "index.html").read_text(encoding="utf-8")
        except FileNotFoundError:
            raise HTTPException(404, "Chưa có trang. Chạy: python web/build_page.py") from None
        body = text.replace("<html ", '<html data-server="on" ', 1).encode()
        stamp = f'"{hashlib.sha256(body).hexdigest()[:24]}"'
        headers = {"Cache-Control": "no-cache", "ETag": f"W/{stamp}", "Vary": "Accept-Encoding"}
        if stamp in request.headers.get("if-none-match", ""):
            return Response(status_code=304, headers=headers)
        if "gzip" in request.headers.get("accept-encoding", ""):
            body, headers = gzip.compress(body, 6, mtime=0), {**headers, "Content-Encoding": "gzip"}
        return HTMLResponse(body, headers=headers)

    if static_dir.is_dir():
        app.mount("/", Packed(directory=static_dir, html=True), name="static")
    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(json.dumps({"url": f"http://127.0.0.1:{port}"}))
    uvicorn.run(app, host="127.0.0.1", port=port)
