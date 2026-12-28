"""The page opened on Windows by a double click (mo-trang.cmd, web/mo_trang.ps1): every file comes whole, and none from outside the page.

It needs PowerShell. GitHub runs it at every push on a real Windows with ``MO_TRANG=1`` (.github/workflows/tests.yml): there it must
not be skipped, and the page is also opened in the Edge that Windows brings along. Elsewhere it is skipped where there is no PowerShell.
"""

from __future__ import annotations

import http.client
import os
import re
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
STATIC, WINDOWS, MUST = ROOT / "web" / "static", sys.platform == "win32", os.environ.get("MO_TRANG") == "1"
SHELL = shutil.which("powershell") or shutil.which("pwsh") or os.environ.get("PWSH")
if not SHELL and not MUST:
    pytest.skip("no PowerShell here", allow_module_level=True)
KIND = {".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".webmanifest": "application/manifest+json", ".svg": "image/svg+xml",
        ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".woff2": "font/woff2", ".ogg": "audio/ogg", ".mp3": "audio/mpeg", ".mp4": "video/mp4", ".vtt": "text/vtt", ".glb": "model/gltf-binary", ".wasm": "application/wasm", ".txt": "text/plain"}


def start(port: int) -> subprocess.Popen:
    """As the double click does it, but without opening a browser."""
    if WINDOWS:
        command = ["cmd", "/c", str(ROOT / "mo-trang.cmd")]
    else:
        command = [str(SHELL), "-NoProfile", "-File", str(ROOT / "web" / "mo_trang.ps1")]
    return subprocess.Popen([*command, "-NoBrowser", "-Port", str(port)], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


def ask(port: int, path: str, method: str = "GET") -> tuple[int, str, bytes]:
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=20)
    try:
        c.request(method, path)
        r = c.getresponse()
        return r.status, r.getheader("Content-Type", ""), r.read()
    finally:
        c.close()


def stop(p: subprocess.Popen) -> None:
    if WINDOWS:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)   # the window and the shell in it
    else:
        p.kill()
    p.wait(10)


@pytest.fixture(scope="module")
def door():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    p = start(port)
    for _ in range(300):
        assert p.poll() is None, (p.stdout.read() if p.stdout else b"").decode("utf-8", "replace")
        try:
            socket.create_connection(("127.0.0.1", port), 1).close()
            break
        except OSError:
            time.sleep(0.1)
    yield port
    stop(p)


def test_every_file_of_the_page_comes_whole(door):
    files = [f for f in STATIC.rglob("*") if f.is_file()]
    assert len(files) > 100
    for f in files:
        status, kind, body = ask(door, "/" + f.relative_to(STATIC).as_posix() + "?v=1")
        assert status == 200 and body == f.read_bytes() and kind.split(";")[0] == KIND.get(f.suffix, "application/octet-stream"), f
    assert ask(door, "/")[2] == (STATIC / "index.html").read_bytes()
    status, _, body = ask(door, "/index.html", "HEAD")
    assert status == 200 and not body


def test_nothing_outside_the_page_is_given_away(door):
    for path in ("/../mo_trang.ps1", "/%2e%2e/mo_trang.ps1", "/..%5cmo_trang.ps1", "/css/../../mo_trang.ps1", "/../static-x", "/../../README.md", "/khong-co", "/css", "/C:/Windows/win.ini",
                 "/%43%3a%5cWindows%5cwin.ini", "//etc/passwd", "/%00", "/a%3cb%7c"):
        assert ask(door, path)[0] == 404, path


def test_silent_lines_do_not_hold_up_the_page(door):
    """A browser opens lines ahead of time and may never use them."""
    silent = [socket.create_connection(("127.0.0.1", door)) for _ in range(6)]
    t = time.monotonic()
    assert ask(door, "/favicon.svg")[0] == 200 and time.monotonic() - t < 2
    for s in silent:
        s.close()


def test_a_second_double_click_finds_the_page_open(door):
    p = start(door)
    out = p.communicate(timeout=60)[0].decode("utf-8", "replace")
    assert p.returncode == 0 and "Trang đã mở sẵn từ trước." in out


def test_another_program_at_the_door_is_told(tmp_path):
    with socket.socket() as other:
        other.bind(("127.0.0.1", 0))
        other.listen(1)
        other.settimeout(60)
        p = subprocess.Popen([str(SHELL), "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ROOT / "web" / "mo_trang.ps1"), "-NoBrowser", "-Port", str(other.getsockname()[1])], stdout=subprocess.PIPE)
        other.accept()[0].close()      # it answers nothing that this page would answer
        out = p.communicate(timeout=60)[0].decode("utf-8", "replace")
    assert p.returncode == 1 and "đang có chương trình khác dùng" in out


def test_the_page_lives_in_the_browser_that_windows_brings(door):
    if not MUST:
        pytest.importorskip("playwright")
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge" if WINDOWS else None)
        page, faults = browser.new_page(), []
        page.on("pageerror", lambda e: faults.append(str(e)))
        page.on("response", lambda r: r.status >= 400 and faults.append(f"{r.status}: {r.url}"))
        page.goto(f"http://127.0.0.1:{door}/")
        page.locator("[data-today-rows] > *").first.wait_for()   # not wait_for_function: the page's own rule forbids code made out of text, for a test too
        assert re.search(r"Mở tổ ra xem|Mở ra xem", page.locator("[data-today-rows]").inner_text())
        browser.close()
    assert not faults


def test_the_files_are_written_for_windows():
    """PowerShell 5.1 reads a file without this mark in the letters of the machine's country; the old command window wants its own line ends."""
    assert (ROOT / "web" / "mo_trang.ps1").read_bytes().startswith(b"\xef\xbb\xbf")
    cmd = (ROOT / "mo-trang.cmd").read_bytes()
    assert cmd.isascii() and cmd.count(b"\r\n") == cmd.count(b"\n") > 5
