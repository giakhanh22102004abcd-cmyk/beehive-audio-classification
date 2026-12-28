"""How the station hands out the page (web/server.py, ``Packed``): packed, once, and never an old one."""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "web"))
import server  # noqa: E402


def test_the_page_comes_packed_and_only_once():
    """Over the Wi-Fi of a yard: words and programs packed, pictures and films as they are, and nothing at all when the phone has it already."""
    app, static = TestClient(server.create_app()), server.STATIC_DIR
    small = whole = 0
    for path in sorted(p for p in static.rglob("*") if p.is_file() and p.name != "index.html" and p.suffix != ".mp4"):
        got = app.get("/" + path.relative_to(static).as_posix())
        packed = got.headers.get("content-encoding") == "gzip"
        assert got.status_code == 200 and got.content == path.read_bytes() and packed == (path.name.endswith(server.Packed.WORDS) and path.stat().st_size <= server.Packed.MOST), path
        if path.suffix in (".js", ".css"):
            small, whole = small + int(got.headers["content-length"]), whole + path.stat().st_size
        again = app.get("/" + path.relative_to(static).as_posix(), headers={"If-None-Match": got.headers["etag"]})
        assert again.status_code == 304 and not again.content, path
    assert small < whole * 0.4
    page = app.get("/")
    assert page.headers["content-encoding"] == "gzip" and 'data-server="on"' in page.text and int(page.headers["content-length"]) < len(page.content) / 3
    again = app.get("/", headers={"If-None-Match": page.headers["etag"]})
    assert again.status_code == 304 and not again.content
    asked = re.findall(r'(?:src|href)="((?!https?:)[^"#?]+\?v=\w+)"', page.text)
    assert len(asked) > 5 and all("immutable" in app.get(f"/{a}").headers["cache-control"] for a in asked)      # called by its content: never asked for again
    assert "cache-control" not in app.get("/app.js").headers and page.headers["cache-control"] == "no-cache"
    plain = {"Accept-Encoding": "identity"}
    assert app.get("/", headers=plain).content == page.content and "content-encoding" not in app.get("/app.js", headers=plain).headers
    film = app.get("/film/gioi-thieu.mp4", headers={"Range": "bytes=0-99"})
    assert film.status_code == 206 and len(film.content) == 100 and "content-encoding" not in film.headers


def test_a_file_that_has_changed_is_packed_anew(tmp_path):
    (tmp_path / "a.js").write_text("let a = 1;", encoding="utf-8")
    app = TestClient(server.create_app(static_dir=tmp_path))
    first = app.get("/a.js")
    (tmp_path / "a.js").write_text("let a = 22;", encoding="utf-8")
    os.utime(tmp_path / "a.js", (2e9, 2e9))
    assert (first.text, app.get("/a.js", headers={"If-None-Match": first.headers["etag"]}).text) == ("let a = 1;", "let a = 22;")
