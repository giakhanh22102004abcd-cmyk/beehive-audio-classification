"""The yard's code (src/beehive/door.py, web/server.py): who gets in, who does not, and that a recorder and the station's own computer need none."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from beehive import door
from beehive.light import analyzer
from beehive.station import Station
from beehive.trace import Tracer

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "web"), str(ROOT / "tests")]
from test_hush import NOW, Ear, yard_of  # noqa: E402

PRIVATE = ("/api/yard", "/api/stats", "/api/trace/abc", "/api/model", "/api/yard/To%201/2026-07-10_09-00.wav")


def test_the_code_is_kept_and_changed_only_when_asked(tmp_path):
    first = door.keys(tmp_path)
    assert len(first["ma"]) == 6 and first["ma"].isdigit() and len(first["the"]) >= 32
    assert door.keys(tmp_path) == first and door.spaced("048213") == "048 213"
    second = door.keys(tmp_path, fresh=True)
    assert second["the"] != first["the"] and door.keys(tmp_path) == second
    for broken in ("", "{}", '{"ma": "12", "the": "x"}', '{"ma": 123456, "the": "' + "x" * 40 + '"}', "[1]"):
        (tmp_path / door.FILE).write_text(broken, encoding="utf-8")
        assert len(door.keys(tmp_path)["ma"]) == 6                                       # a spoilt file makes a new code, never an open door
    assert len({door.keys(tmp_path, fresh=True)["ma"] for _ in range(40)}) > 30


def test_wrong_codes_run_out():
    """Ten wrong ones in ten minutes shut the door for everybody new, the right code included; later it opens again."""
    t = [0.0]
    d = door.Door("482913", "ticket", clock=lambda: t[0])
    assert d.let_in("482 913") and d.let_in(" 482913\n") and not d.let_in("482914") and not d.let_in("") and not d.let_in("４８２９１３")
    for _ in range(7):
        t[0] += 1
        assert not d.let_in("000000")
    with pytest.raises(door.TooMany) as shut:
        d.let_in("482913")
    assert 590 < shut.value.wait <= 600
    t[0] = door.WINDOW + 0.5
    assert d.let_in("482913")
    assert d.knows("ticket") and not d.knows("") and not d.knows("tickeT")


@pytest.fixture
def yard(tmp_path, monkeypatch):
    """The page of a yard's station with a code, and visitors to it: from this computer, from phones, from elsewhere."""
    from fastapi.testclient import TestClient

    import server

    folder = yard_of(tmp_path / "trai", {"To 1": [(-31.0, True)] * 5})
    Station(folder, Ear(), {}, now=lambda: NOW, morning=None).scan()
    keys = door.keys(folder)
    for name, value in {"NGHE_TO_TRAI": str(folder), "NGHE_TO_MA": keys["ma"], "NGHE_TO_THE": keys["the"], "NGHE_TO_KHOA": "khoa-may-ghi"}.items():
        monkeypatch.setenv(name, value)
    app = server.create_app(analyzer, ROOT / "web" / "static", Tracer(tmp_path / "vet"), now=lambda: NOW)
    visit = lambda host="192.168.1.20", url="http://192.168.1.5:8000": TestClient(app, base_url=url, client=(host, 40000))   # noqa: E731
    visit.keys, visit.folder = keys, folder
    return visit


def test_a_phone_gives_the_code_once(yard, capsys):
    phone = yard()
    assert phone.get("/").status_code == 200 and phone.get("/api/health").json() == {"ok": True}     # the page itself is public, and holds nothing of the yard
    for path in PRIVATE:
        r = phone.get(path)
        assert (r.status_code, r.headers["x-khoa"]) == (401, "ma") and "Tổ 1" not in r.text and yard.keys["ma"] not in r.text, path
    assert phone.put("/api/mo/To 1", json={"t": "2026-07-10T09:00", "found": "queen", "st": "ok"}).status_code == 401
    assert phone.post("/api/monitor", json={"entries": []}).status_code == 401
    assert phone.post("/api/analyze", files={"file": ("a.wav", b"RIFF", "audio/wav")}).status_code == 401
    wrong = f"{(int(yard.keys['ma']) + 1) % 10**6:06d}"
    r = phone.post("/api/vao", json={"ma": wrong})
    assert r.status_code == 403 and "Sai mã" in r.json()["detail"] and not r.cookies and "192.168.1.20 nhập sai mã" in capsys.readouterr().out
    assert phone.post("/api/vao", content=json.dumps({"ma": yard.keys["ma"]}), headers={"Content-Type": "text/plain"}).status_code == 415    # what a form on another website could send
    for odd in ("[]", "{}", "not json", '{"ma": null}'):
        assert phone.post("/api/vao", content=odd, headers={"Content-Type": "application/json"}).status_code in (400, 403)
    r = phone.post("/api/vao", json={"ma": door.spaced(yard.keys["ma"])})
    cookie = r.headers["set-cookie"].lower()
    assert r.status_code == 200 and "httponly" in cookie and "samesite=lax" in cookie and "max-age=31536000" in cookie and yard.keys["ma"] not in cookie
    seen = phone.get("/api/yard").json()
    assert [h["name"] for h in seen["hives"]] == ["Tổ 1"] and "ma" not in seen                        # the code is not handed on
    assert phone.put("/api/mo/To 1", json={"t": "2026-07-10T09:00", "found": "queen", "st": "ok"}).json() == {"moi": True}
    file = seen["hives"][0]["entries"][-1]["file"]
    assert phone.get(f"/api/yard/To 1/{file}").content[:4] == b"RIFF"
    assert yard("192.168.1.21").get("/api/yard").status_code == 401                                  # another phone is asked for itself


def test_the_station_itself_is_not_asked_and_nobody_can_pretend_to_be_it(yard):
    for name in ("127.0.0.1", "localhost"):
        here = yard("127.0.0.1", f"http://{name}:8000").get("/api/yard")
        assert here.status_code == 200 and here.json()["ma"] == yard.keys["ma"]                      # its screen shows the code to the phones
    assert yard("192.168.1.66", "http://127.0.0.1:8000").get("/api/yard").status_code == 401         # says it is this computer, and is not
    assert yard("127.0.0.1", "http://trang-la.example:8000").get("/api/yard").status_code == 401     # another website whose name was turned to this computer
    assert yard("127.0.0.1").get("/api/yard").status_code == 401
    assert yard().get("/api/yard", headers={"X-Forwarded-For": "127.0.0.1", "Host": "localhost"}).status_code == 401


def test_a_recorder_goes_by_its_own_key(yard):
    recorder = yard("192.168.1.40")
    assert recorder.get("/api/gio", headers={"X-Khoa": "khoa-may-ghi"}).json() == {"gio": NOW.isoformat(timespec="seconds")}
    assert recorder.get("/api/gio", headers={"X-Khoa": "sai"}).status_code == 401
    assert recorder.get("/api/yard", headers={"X-Khoa": "khoa-may-ghi"}).status_code == 401


def test_too_many_wrong_codes_shut_out_new_phones_only(yard):
    known, new = yard(), yard("192.168.1.30")
    assert known.post("/api/vao", json={"ma": yard.keys["ma"]}).status_code == 200
    for i in range(door.TRIES):
        assert new.post("/api/vao", json={"ma": f"x{i}"}).status_code == 403
    r = new.post("/api/vao", json={"ma": yard.keys["ma"]})
    assert r.status_code == 429 and int(r.headers["retry-after"]) > 500 and "Chờ 10 phút" in r.json()["detail"]
    assert known.get("/api/yard").status_code == 200


def test_without_a_code_the_page_is_open_as_before(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    import server

    for name in ("NGHE_TO_MA", "NGHE_TO_THE"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("NGHE_TO_TRAI", str(tmp_path))
    c = TestClient(server.create_app(analyzer, ROOT / "web" / "static", Tracer(tmp_path / "vet")), base_url="http://192.168.1.5:8000", client=("192.168.1.20", 40000))
    assert c.get("/api/yard").json()["hives"] == [] and c.post("/api/vao", json={"ma": "1"}).json() == {"vao": True}


def test_every_route_of_the_yard_stands_behind_the_door(yard):
    """A new route is behind the code, or is named here with its reason."""
    import server
    from fastapi.routing import APIRoute

    free = {"/", "/index.html",            # the page: public, and the same for everybody
            "/api/health", "/api/vao",     # is somebody there; and the door itself
            "/api/gio", "/api/ghi/{key:path}/{file}"}   # recorders, by a key of their own
    app = server.create_app(analyzer, ROOT / "web" / "static")
    routes = {r.path: [d.call.__name__ for d in r.dependant.dependencies] for r in app.routes if isinstance(r, APIRoute)}
    assert {path for path, needs in routes.items() if "guest" not in needs} == free and len(routes) > len(free)


def test_every_answer_asks_the_browser_to_be_careful(yard):
    """Whatever is asked for, and whoever asks: a file is taken only for what it is said to be, no other site may show the page in a frame of its own, none learns the address."""
    said = {"x-content-type-options": "nosniff", "content-security-policy": "frame-ancestors 'none'", "referrer-policy": "same-origin"}
    phone, own = yard(), yard("127.0.0.1", "http://127.0.0.1:8000")
    for r in (phone.get("/"), phone.get("/nav.js"), phone.get("/khong-co"), phone.get("/api/health"), phone.get(PRIVATE[0]), own.get(PRIVATE[0])):
        assert {k: r.headers.get(k) for k in said} == said, r.url


def test_every_file_of_the_page_is_said_to_be_what_it_is(yard):
    """A browser runs no script that is called plain text, and Windows may call it that (web/server.py, KINDS). So every kind of file the page has is named there."""
    import server

    static, phone = ROOT / "web" / "static", yard()
    ends = {f.suffix for f in static.rglob("*") if f.is_file()} - {".txt", ".html", ".bin"}   # these three are right everywhere, or only read by the page's own code
    assert ends <= set(server.KINDS), ends - set(server.KINDS)
    for end in ends:
        f = min((f for f in static.rglob(f"*{end}")), key=lambda f: f.stat().st_size)
        r = phone.get("/" + f.relative_to(static).as_posix())
        assert r.status_code == 200 and r.headers["content-type"].split(";")[0] == server.KINDS[end], f.name
