"""The station set up by three questions (scripts/mo_tram.py), and by a double click on Windows (mo-tram.cmd).

GitHub also runs the double click on a real Windows (``MO_TRANG=1`` in .github/workflows/tests.yml): Python is found, the station
gets a place of its own, the libraries are fetched, the questions answered, and the test message reaches a stand-in for the phone.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WINDOWS, MUST = sys.platform == "win32", os.environ.get("MO_TRANG") == "1"
sys.path.insert(0, str(ROOT / "scripts"))
import mo_tram  # noqa: E402


class Phone(BaseHTTPRequestHandler):
    """Stands in for ntfy; asked for a station's sign of life, it says it is none."""

    def do_POST(self):
        self.server.got.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        self.send_response(200 if self.server.station else 404)
        self.end_headers()
        self.wfile.write(b'{"ok": true}' if self.server.station else b"")

    def log_message(self, *a):
        pass


@pytest.fixture
def phone(monkeypatch, tmp_path):
    server = HTTPServer(("127.0.0.1", 0), Phone)
    server.got, server.station, server.address = [], False, f"http://127.0.0.1:{server.server_port}/trai-ong-thu"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    for name, value in {"NO_PROXY": "127.0.0.1", "no_proxy": "127.0.0.1", "NGHE_TO_CAI_DAT": str(tmp_path / "cai-dat"), "APPDATA": str(tmp_path / "AppData")}.items():
        monkeypatch.setenv(name, value)
    for name in ("NTFY", "KHOA", "TELEGRAM_TOKEN", "ZALO_TOKEN", "WEBHOOK", "TRAI", "MA", "THE", "DIA_CHI"):
        monkeypatch.setenv(f"NGHE_TO_{name}", "")   # so that what the setup and the station put there is gone again after the test
        monkeypatch.delenv(f"NGHE_TO_{name}")
    (tmp_path / "cai-dat").mkdir()
    (tmp_path / "cai-dat" / "tram.json").write_text(json.dumps({"kenh": server.address}), encoding="utf-8")   # else the answer would be a new channel at ntfy.sh
    yield server
    server.shutdown()


def free() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def run(monkeypatch, *words: str, answers: tuple[str, ...] = ()) -> int:
    left = list(answers)

    def told(question: str) -> str:
        print(question)
        if not left:
            raise AssertionError(f"a question too many: {question}")
        return left.pop(0)

    monkeypatch.setattr("builtins.input", told)
    monkeypatch.setattr(sys, "argv", ["mo_tram.py", *words])
    done = mo_tram.main()
    assert not left, f"never asked for: {left}"
    return done


def record(hive: Path, k: int, name: str, mark: bool = False) -> None:
    at = datetime.now() - timedelta(days=5 * mark, hours=k, minutes=10)
    path = hive / ("khoe" if mark else "") / f"{at:%Y%m%d_%H%M%S}.ogg"
    shutil.copyfile(ROOT / "web" / "static" / "samples" / f"{name}.ogg", path)
    os.utime(path, (at.timestamp(),) * 2)


def test_three_answers_and_the_phone_hears_of_the_hive_in_trouble(phone, tmp_path, monkeypatch, capsys):
    pytest.importorskip("uvicorn")
    pytest.importorskip("soundfile")
    yard, door = tmp_path / "trại ong", str(free())
    answers = (f'"{yard}"', "3", "1", "", "k", "", "c", *(("c",) if WINDOWS else ()))   # the phone shows the second test message
    assert run(monkeypatch, "--hoi-lai", "--mot-lan", "--cong", door, answers=answers) == 0
    said = capsys.readouterr().out
    assert "trai-ong-thu" in said and "tên kênh gõ đúng từng chữ chưa" in said
    assert [m["title"] for m in phone.got[:2]] == ["Nghe Tổ: tin thử"] * 2 and phone.got[0]["topic"] == "trai-ong-thu"
    assert all(m["title"].startswith("Trại hôm nay") for m in phone.got[2:])   # the list of the morning, once it is six o'clock
    assert sorted(p.relative_to(yard).as_posix() for p in yard.rglob("khoe")) == ["To 1/khoe", "To 2/khoe", "To 3/khoe"]
    settings = tmp_path / "cai-dat" / "tram.json"
    assert json.loads(settings.read_text(encoding="utf-8")) == {"kenh": phone.address, "zalo": {}, "trai": str(yard)}
    assert WINDOWS or settings.stat().st_mode & 0o077 == 0            # the channel's name is for this account only
    assert (tmp_path / "AppData").exists() == WINDOWS

    for k in range(4):
        record(yard / "To 2", k, "s3-queenright0-2", mark=True)
    for k in range(12):   # three red ones in a row, and a lamp needs eight recordings to be lit at all
        record(yard / "To 2", k, "s3-queenless1-1")
    phone.got.clear()
    assert run(monkeypatch, "--khong-hoi", "--mot-lan", "--cong", str(free())) == 0   # nothing is asked any more
    told = [m for m in phone.got if m["title"] == "Tổ 2: ong chúa có vấn đề"]
    assert len(told) == 1 and told[0]["click"].startswith("http://") and "Vì sao:" in told[0]["message"]


def test_no_question_without_answers_and_one_station_at_a_door(phone, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(mo_tram, "libraries", lambda: True)
    opened: list[str] = []
    monkeypatch.setattr(mo_tram.webbrowser, "open", opened.append)
    assert mo_tram.already(free()) == "" and mo_tram.already(phone.server_port) == "other"
    assert run(monkeypatch, "--khong-hoi", "--cong", str(phone.server_port)) == 1 and "chương trình khác" in capsys.readouterr().err
    phone.station = True
    assert run(monkeypatch, "--khong-hoi", "--cong", str(phone.server_port)) == 0 and opened == []
    assert run(monkeypatch, "--cong", str(phone.server_port)) == 0 and opened == [f"http://127.0.0.1:{phone.server_port}/"]
    assert "Trạm đang chạy rồi" in capsys.readouterr().out
    (tmp_path / "cai-dat" / "tram.json").unlink()
    assert run(monkeypatch, "--khong-hoi") == 1 and "Chưa đặt trạm" in capsys.readouterr().err


def test_a_channel_is_hard_to_guess_and_easy_to_type(phone, tmp_path, monkeypatch, capsys):
    pytest.importorskip("soundfile")
    (tmp_path / "cai-dat" / "tram.json").unlink()
    names = set()
    for _ in range(20):
        monkeypatch.setattr("builtins.input", lambda question: "0")   # no message wanted: nothing is sent, nothing is kept
        assert mo_tram.the_phone("") == ""
        names.add(next(line.strip() for line in capsys.readouterr().out.splitlines() if "trai-ong-" in line))
    assert len(names) == 20 and all(len(n) == len("trai-ong-") + 10 and set(n[9:]) <= set(mo_tram.LETTERS) for n in names) and not phone.got


def test_the_libraries_never_go_into_the_computers_own_python(monkeypatch, capsys):
    monkeypatch.setattr(mo_tram.importlib.util, "find_spec", lambda name: None)
    monkeypatch.setattr(sys, "prefix", sys.base_prefix)
    monkeypatch.setattr(mo_tram.subprocess, "run", lambda *a, **k: pytest.fail("installed"))
    assert not mo_tram.libraries() and "requirements-tram.txt" in capsys.readouterr().err


@pytest.mark.skipif(not (WINDOWS and MUST), reason="the double click belongs to Windows")
def test_a_double_click_sets_the_station_up_on_windows(phone, tmp_path):
    yard, env = tmp_path / "trại ong", {**os.environ, "PIP_NO_INPUT": "1"}
    click = ["cmd", "/c", str(ROOT / "mo-tram.cmd")]
    done = subprocess.run([*click, "--hoi-lai", "--mot-lan", "--cong", str(free())], input=f"{yard}\n2\n1\n\nc\nc\n".encode(), capture_output=True, env=env, timeout=600)
    out = done.stdout.decode("utf-8", "replace") + done.stderr.decode("utf-8", "replace")
    assert done.returncode == 0, out
    assert phone.got[0]["title"] == "Nghe Tổ: tin thử" and "Đã nhớ" in out, out
    assert (yard / "To 2" / "khoe").is_dir() and (ROOT / ".venv-tram" / "Scripts" / "python.exe").exists()
    starts = tmp_path / "AppData" / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup" / "Nghe To tram.cmd"
    assert starts.read_text(encoding="utf-8").splitlines()[-1] == f'start "Nghe To" /min "{ROOT / "mo-tram.cmd"}" --khong-hoi'
    again = subprocess.run([*click, "--khong-hoi", "--mot-lan", "--cong", str(free())], stdin=subprocess.DEVNULL, capture_output=True, env=env, timeout=120)
    assert again.returncode == 0 and "Trạm nghe" in again.stdout.decode("utf-8", "replace"), again.stdout.decode("utf-8", "replace")

    # left to itself, as after a morning's start: the page answers, and Windows notes that this program keeps the computer awake
    def awake():
        said = subprocess.run(["powercfg", "/requests"], capture_output=True, text=True).stdout
        return "python" in said.split("SYSTEM:")[1].split("AWAYMODE:")[0].lower()

    assert not awake()
    port = free()
    station = subprocess.Popen([*click, "--khong-hoi", "--cong", str(port)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
    try:
        until = time.time() + 90
        while time.time() < until and not (mo_tram.already(port) == "station" and awake()):
            time.sleep(1)
        assert mo_tram.already(port) == "station" and awake()
    finally:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(station.pid)], capture_output=True)


def test_every_python_that_the_double_click_takes_has_its_libraries(monkeypatch, capsys):
    """mo-tram.cmd, its last resort, mo_tram.NEWEST and requirements-tram.txt agree on the versions, and a later one is told what to do."""
    from packaging.requirements import Requirement

    cmd = (ROOT / "mo-tram.cmd").read_text(encoding="ascii")
    named = {tuple(map(int, v.split("."))) for v in re.search(r"in \(([\d. ]+)\) do", cmd)[1].split()}
    low, high = (tuple(map(int, v.split(", "))) for v in re.search(r"not \((3, \d+)\) <= sys\.version_info\[:2\] <= \((3, \d+)\)", cmd).groups())
    assert named == {(3, n) for n in range(low[1], high[1] + 1)} and high == mo_tram.NEWEST and f"tu 3.{low[1]} den 3.{high[1]}" in cmd
    needed = [Requirement(x) for x in (ROOT / "requirements-tram.txt").read_text(encoding="utf-8").splitlines() if x and not x.startswith("#")]
    for major, minor in named:
        here = [r.name.replace("-", "_") for r in needed if not r.marker or r.marker.evaluate({"python_version": f"{major}.{minor}"})]
        assert sorted(here) == sorted(mo_tram.NEEDS), minor
    monkeypatch.setattr(mo_tram.importlib.util, "find_spec", lambda name: None)
    monkeypatch.setattr(sys, "prefix", "/of-its-own")
    monkeypatch.setattr(mo_tram.subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(a, 1))
    for version, word in (((3, 16, 0), "Cài Python 3.13"), ((3, 13, 1), "Xem lại mạng")):
        monkeypatch.setattr(sys, "version_info", version)
        assert not mo_tram.libraries() and word in capsys.readouterr().err


def test_the_double_click_is_written_for_windows():
    cmd = (ROOT / "mo-tram.cmd").read_bytes()
    assert cmd.isascii() and cmd.count(b"\r\n") == cmd.count(b"\n") > 5


def test_a_yard_has_one_station(phone, tmp_path, monkeypatch, capsys):
    """Two of them would send every message twice and write over each other's notebook."""
    pytest.importorskip("uvicorn")
    pytest.importorskip("soundfile")
    from beehive.alone import alone

    yard, door = tmp_path / "trại", str(free())
    (yard / "To 1").mkdir(parents=True)
    (tmp_path / "cai-dat" / "tram.json").write_text(json.dumps({"kenh": phone.address, "trai": str(yard)}), encoding="utf-8")
    other = alone(yard)
    assert other and run(monkeypatch, "--khong-hoi", "--mot-lan", "--cong", door) == 1
    assert "Đã có một trạm đang nghe" in capsys.readouterr().err and not phone.got and not (yard / "so-tram.json").exists()
    other.close()   # as when its window is closed, or the power has failed
    assert run(monkeypatch, "--khong-hoi", "--mot-lan", "--cong", door) == 0
    assert (yard / "so-tram.json").exists()


def test_whatever_stands_at_the_door_is_said_in_words(tmp_path, monkeypatch, capsys):
    """Another program may hold the port, and it may not even speak HTTP."""
    pytest.importorskip("numpy")   # the station's own program needs its libraries; the double click fetches them (above), this test does not
    import tram

    for name in ("NO_PROXY", "no_proxy"):
        monkeypatch.setenv(name, "127.0.0.1")
    with socket.create_server(("127.0.0.1", 0)) as taken:
        def talk():
            for _ in range(2):   # one to see whether anybody is there, one to ask who
                caller, _ = taken.accept()
                with caller:
                    caller.settimeout(1)
                    try:
                        caller.recv(4096)
                        caller.sendall(b"220 xin chao\r\n\r\n")
                    except OSError:
                        pass
        threading.Thread(target=talk, daemon=True).start()
        port = taken.getsockname()[1]
        assert mo_tram.already(port) == "other"
        with pytest.raises(SystemExit, match=f"Cổng {port} đang có chương trình khác dùng"):
            tram.web(tmp_path, port)
    assert "NGHE_TO_TRAI" not in os.environ or os.environ["NGHE_TO_TRAI"] != str(tmp_path)
