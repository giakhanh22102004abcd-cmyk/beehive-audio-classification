"""The introduction film: from the microphone to the message to the open hive, with the words on the picture.

    python web/scene/film/film.py                 all of it: web/static/film/
    python web/scene/film/film.py look yard 1.5   one picture of a scene, to look at: web/scene/work/film/yard-1.5.jpg
    python web/scene/film/film.py scene open      one scene again, then the film is joined from the scenes that are there
    python web/scene/film/film.py join            join, add the sound, make the small copy

Every number on the picture is read from the reports here, and the file carries a mark of all its words, so that a test can tell a film that
has fallen behind them (tests/test_film.py). The sounds are two real recordings of the hive S4. Needs ffmpeg, and web/scene/stills.py's tools.
"""

import hashlib
import json
import re
import subprocess
import sys
import threading
import time
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT, WORK = HERE.parents[2], HERE.parent / "work" / "film"
FILM = ROOT / "web" / "static" / "film" / "gioi-thieu.mp4"
FPS, SIZE = 25, (1920, 1080)
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1])]


def numbers() -> dict:
    """What the film may say, from the files the page is made of."""
    import build_page as page

    index, hives, farm = (json.loads((page.DATA / f"{n}.json").read_text(encoding="utf-8")) for n in ("index", "hives", "new_farm"))
    measured = index["model"]["measured"]
    labour = page.labour(round(1 - measured["monitor"]["levels"]["watch"]["specificity"], 2), round(page.flagged_at_new_farm(), 2))
    late = max((h["summary"]["watch"]["delay_hours"], h["id"]) for h in hives["hives"]
               if h["status"][h["baseline"].index(0)] == 0 and h["summary"]["watch"]["delay_hours"] is not None)
    built = (page.STATIC / "index.html").read_text(encoding="utf-8")
    card = re.search(r'fd-phone__card" data-st="alarm">.*?<b>(.*?)</b>.*?<p>(Vì sao: .*?)</p><p>(Làm gì: .*?)</p>', built, re.S)
    if not card:
        raise SystemExit("the page's phone has no red message any more")
    return {
        "seen": int(page.per100(measured["monitor"]["contrasts"]["all"]["auroc"])), "far": int(page.per100(farm["auroc"])),
        "saved": re.search(r"đỡ khoảng (.*?) giờ mỗi tháng", labour["LAB_KEY"])[1], "round": page.hours(40 * 12 / 60),
        "late": f"tổ {late[1]} phải {round(late[0])} giờ", "message": card.groups(), "date": re.search(r'fd-phone__date">(.*?)<', built)[1], "rules": index["rules"],
        "day": next(h for h in hives["hives"] if h["id"] == page.HERO_HIVE),
    }


def story() -> dict:
    """Every scene with its length, the pace of the clock of its 3D, and its words: [from, to, words]."""
    n = numbers()
    day = n["day"]
    out = next(e["t"] for e in day["events"] if e["kind"] == "queen_removed")
    scenes = {
        "yard": (7.4, 1, [
            [0.4, 3.9, f"Trại 40 tổ, mở hết một lượt mất {n['round']} giờ."],
            [4.1, 7.4, "Sáng nay, mở tổ nào trước?"]]),
        "place": (10.8, 1, [
            [0.4, 3.9, "Hộp máy nằm ngoài vách.<small>Lấy thẻ nhớ, thay pin không phải mở tổ.</small>"],
            [4.1, 7.3, "Micro bọc lưới, gắn giữa khung cầu."],
            [7.5, 10.8, "Mỗi giờ nghe năm phút, cả ngày lẫn đêm."]]),
        "hear": (12.6, 1, [
            [0.4, 5.6, "Máy nhớ tiếng của chính tổ đó lúc còn khỏe."],
            [5.8, 12.6, "Mất chúa, tiếng rì kém đều, có lúc nổi lên tiếng kêu lạ.<small>Tổ S4, tiếng thật. Tổ khác khó thấy hơn: máy phải cộng cả ngày.</small>"]]),
        "lamp": (12.4, 1, [
            [0.3, 2.7, "Số đo thật của tổ S4: đèn đang xanh."],
            [2.9, 5.1, "15 giờ, bắt chúa ra để thử."],
            [5.3, 8.2, "Chiều tối, đèn vàng."],
            [8.4, 12.4, f"Trưa hôm sau, đèn đỏ.<small>Tổ S4 dễ nghe nhất; {n['late']}.</small>"]]),
        "phone": (7.8, 1, [
            [0.3, 7.8, "Điện thoại báo, đủ bốn điều.<ol class=\"four\"><li>Tổ nào, ở khu nào</li><li>Nghi chuyện gì</li><li>Vì sao</li><li>Phải làm gì</li></ol>"]]),
        "open": (18.6, 1.75, [
            [0.3, 3.7, "Đi thẳng tới tổ đó. Tám động tác, hình 3D làm mẫu."],
            [3.9, 8.6, "Phun khói, mở nắp, rút một cầu bìa cho rộng chỗ."],
            [8.8, 13.5, "Nhấc cầu giữa, nghiêng cho nắng rọi vào đáy lỗ tìm trứng."],
            [13.7, 18.6, "Hết trứng mới, lại có mũ chúa: mất chúa rồi, đàn đang tự nuôi chúa mới."]]),
        "sheet": (6.8, 1, [
            [0.3, 6.8, "Thấy gì, làm gì.<small>Tám phiếu việc: nhìn lại cho chắc, cần đồ gì, làm từng bước, ngày nào mở xem lại.</small>"]]),
        "truth": (12.4, 1, [
            [0.3, 4.9, f"Gặp tổ chưa từng nghe, máy xếp đúng {n['seen']} trên 100 lần so."],
            [5.1, 8.6, f"Sang trại khác còn {n['far']}, chưa hơn đoán mò."],
            [8.8, 12.4, "Vì vậy máy chỉ nhắc. Mở tổ mới biết chắc."]]),
        "end": (6.4, 1, []),
    }
    return {
        "scenes": {k: {"seconds": s, "pace": p, "words": w} for k, (s, p, w) in scenes.items()},
        "hives": 40, "rules": n["rules"], "message": n["message"], "date": n["date"], "ring": 0.7,
        "sounds": [
            {"title": "Lúc tổ khỏe", "when": "24/06/2022, 20:53", "file": "samples/why/calm.mp3", "from": 4, "long": 5.0, "at": 0.5},
            {"title": "Lúc máy báo", "when": "26/06/2022, 23:37", "file": "samples/why/lost1.mp3", "from": 44.4, "long": 5.0, "at": 5.8, "mark": [45.8, 48.75, 300, 480]}],
        "day": {
            "entries": [{"t": t, "score_raw": z, "mark": bool(m)} for t, z, m in zip(day["t"], day["hourly"], day["baseline"])],
            "span": ["2022-06-25T06:00", "2022-06-26T18:00"], "out": out,
            "way": [[0.4, "2022-06-25T07:00"], [2.8, out], [3.8, out], [5.2, "2022-06-25T18:02"], [6.0, "2022-06-25T18:40"], [8.4, "2022-06-26T11:49"], [11.4, "2022-06-26T17:30"]]},
        "moves": [[0.5, "smoke"], [3.0, "lid"], [6.0, "first"], [8.8, "lift"], [10.9, "sun"], [13.8, "cells"]],
        "hundreds": [
            {"title": "Tổ chưa từng nghe", "note": "4 tổ ở California, giấu từng tổ rồi chấm", "n": n["seen"], "at": 0.7, "colour": "#2fd98b"},
            {"title": "Trại khác", "note": "3 tổ ở Montréal, máy ghi khác; 50 là đoán mò", "n": n["far"], "at": 5.3, "colour": "#ffb020"}],
        "rule": "Mỗi lần so: một giờ có chuyện, một giờ yên; máy phải chỉ ra giờ có chuyện.",
        "end": f"<h1>Nghe Tổ</h1><p>Nghe tiếng đàn, nhắc mở đúng tổ.</p><p>Trại 40 tổ đỡ khoảng {n['saved']} giờ mỗi tháng. Đây là ước tính, chưa đo ở trại thật.</p>"
               "<p style=\"margin-top:44px\">Đặng Gia Khánh · Đồ án DPL302, Đại học FPT Đà Nẵng</p>"
               "<p class=\"mono\">github.com/giakhanh22102004abcd-cmyk/<br>beehive-audio-classification</p>"
               "<p style=\"margin-top:44px;font-size:26px\">Tiếng ong, ngày giờ và số đo là thật. Hình 3D là minh họa.</p>",
    }


def mark(tale: dict | None = None) -> str:
    """Eight letters that change with any word or number of the film."""
    t = tale or story()
    said = [t["message"], t["rule"], t["end"], t["hundreds"], t["sounds"], t["day"], t["rules"], {k: [s["seconds"], s["words"]] for k, s in t["scenes"].items()}]
    return hashlib.sha256(json.dumps(said, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:8]


CLOCK = """(() => { let t = 1000, id = 0, mute = false; const q = new Map(); performance.now = () => t;
window.requestAnimationFrame = (f) => { q.set(++id, f); return id; }; window.cancelAnimationFrame = (i) => q.delete(i);
for (const k of ['drawElements', 'drawElementsInstanced', 'drawArrays', 'drawArraysInstanced']) { const o = WebGL2RenderingContext.prototype[k];
  WebGL2RenderingContext.prototype[k] = function (...a) { if (!mute) return o.apply(this, a); }; }
window.step = (ms, quiet) => { mute = !!quiet; t += ms; const c = [...q.values()]; q.clear(); for (const f of c) f(t); mute = false; }; })()"""


def open_scene(browser, port: int, name: str, tale: dict):
    context = browser.new_context(viewport={"width": SIZE[0], "height": SIZE[1]}, locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh")
    context.add_init_script(CLOCK)
    context.add_init_script(f"window.FILM = {json.dumps(tale, ensure_ascii=False)}")
    page = context.new_page()
    page.on("pageerror", lambda e: print("page error:", e, flush=True))
    page.goto(f"http://127.0.0.1:{port}/__film?scene={name}")
    page.wait_for_function("window.up", polling=300, timeout=180_000)
    time.sleep(0.4)
    page.evaluate("for (let i = 0; i < 160; i++) step(33, true)")   # the bees have been about for a while
    return context, page


def go_on(page, t: float, pace: float, drawn: bool = True) -> None:
    ms = 1000 / FPS * pace
    parts = max(1, round(ms / 24))
    page.evaluate(f"frame({t}); for (let i = 1; i < {parts}; i++) step({ms / parts}, true); step({ms / parts}, {'false' if drawn else 'true'})")


def look(browser, port: int, tale: dict, name: str, seconds: list[float]) -> None:
    pace, last = tale["scenes"][name]["pace"], 0
    context, page = open_scene(browser, port, name, tale)
    for s in sorted(seconds):
        for i in range(last, round(s * FPS)):
            go_on(page, i / FPS, pace, drawn=False)
        last = round(s * FPS)
        go_on(page, s, pace)
        page.screenshot(path=WORK / f"{name}-{s:g}.jpg", type="jpeg", quality=90, timeout=240_000)
    context.close()


def shoot(browser, port: int, tale: dict, name: str) -> None:
    """One scene, one encoded file; a file that is there is whole."""
    seconds, pace = tale["scenes"][name]["seconds"], tale["scenes"][name]["pace"]
    context, page = open_scene(browser, port, name, tale)
    half = WORK / f"{name}.half.mp4"
    encoder = subprocess.Popen(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
         "-crf", "17", "-pix_fmt", "yuv420p", "-color_range", "tv", "-vf", "scale=out_range=tv", "-video_track_timescale", "12800", str(half)], stdin=subprocess.PIPE)
    began, count = time.time(), round(seconds * FPS)
    for i in range(count):
        go_on(page, i / FPS, pace)
        encoder.stdin.write(page.screenshot(type="jpeg", quality=93, timeout=240_000))
        if i % 50 == 0:
            print(f"  {name} {i}/{count}  {time.time() - began:.0f} s", flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise SystemExit(f"ffmpeg failed on {name}")
    half.rename(WORK / f"{name}.mp4")
    context.close()


def sound(tale: dict, seconds: float) -> list[str]:
    """What ffmpeg mixes: the healthy hum from the start, the sound of the hive without its queen from the moment it is played, a bell with the message."""
    starts, at = {}, 0.0
    for name, s in tale["scenes"].items():
        starts[name] = at
        at += s["seconds"]
    well, ill = tale["sounds"]
    hear, lamp, phone, sheet = starts["hear"], starts["lamp"], starts["phone"], starts["sheet"]
    turn = hear + ill["at"]
    out = lamp + 2.8
    quiet, loud = 1.1, 5.2
    calm = STATIC / well["file"]
    lost = STATIC / ill["file"]

    def part(i: int, source_from: float, start: float, stop: float, gain: float, into: float = 0.5, off: float = 0.5) -> str:
        long = stop - start
        return (f"[{i}:a]atrim={source_from:.3f}:{source_from + long:.3f},asetpts=PTS-STARTPTS,afade=t=in:d={into},afade=t=out:st={long - off:.3f}:d={off},"
                f"volume={gain},aresample=48000,adelay={round(start * 1000)}:all=1[p{part.n}]")

    pieces = []
    for args in ((0, 10, 0, hear + 0.25, quiet, 1.2, 0.4), (0, well["from"] - 0.4, hear + well["at"] - 0.4, turn - 0.1, loud, 0.35, 0.3),
                 (1, ill["from"], turn, turn + ill["long"] + 0.4, loud, 0.06, 0.6),
                 (0, 12, lamp + 0.1, out + 0.2, quiet * 1.4, 0.5, 0.4), (1, 8, out, sheet - 0.2, quiet * 1.2, 0.6, 1.4), (0, 14, sheet, seconds, quiet, 1.2, 2.6)):
        part.n = len(pieces)
        pieces.append(part(*args))
    bell = "+".join(f"{g}*sin(2*PI*{f}*t)*exp(-{d}*t)" for g, f, d in ((0.16, 1174.7, 4.5), (0.1, 1760, 5.5), (0.04, 3520, 9)))
    pieces.append(f"aevalsrc='{bell}':s=48000:d=1.6,adelay={round((phone + tale['ring']) * 1000)}:all=1[p{len(pieces)}]")
    mix = "".join(f"[p{i}]" for i in range(len(pieces)))
    graph = ";".join([*pieces, f"{mix}amix=inputs={len(pieces)}:normalize=0,highpass=f=70,alimiter=limit=0.84:level=false,apad,atrim=0:{seconds:.3f}[a]"])
    return ["-i", str(calm), "-i", str(lost), "-filter_complex", graph]


def subtitles(tale: dict) -> str:
    """The words of the picture as a text of their own, for whoever listens or searches."""
    def stamp(s: float) -> str:
        return f"{int(s // 60):02d}:{s % 60:06.3f}"

    rows, at = ["WEBVTT", ""], 0.0
    for s in tale["scenes"].values():
        for a, b, words in s["words"] or [[0.2, s["seconds"], tale["end"]]]:
            lines = [re.sub(r"<[^>]+>", "", x).strip() for x in re.split(r"<br>(?=beehive)|</?(?:small|li|ol|p|h1)[^>]*>", words)]
            rows += [f"{stamp(at + a)} --> {stamp(at + b)}", *(x for x in lines if x), ""]
        at += s["seconds"]
    return "\n".join(rows)


def join(tale: dict) -> None:
    FILM.parent.mkdir(exist_ok=True)
    names = list(tale["scenes"])
    (WORK / "list.txt").write_text("".join(f"file '{n}.mp4'\n" for n in names))
    seconds = sum(round(s["seconds"] * FPS) / FPS for s in tale["scenes"].values())
    run = partial(subprocess.run, check=True, cwd=WORK)
    quiet = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    run([*quiet, "-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", "silent.mp4"])
    args = sound(tale, seconds)
    run([*quiet, *args, "-map", "[a]", "-c:a", "aac", "-b:a", "96k", "-ac", "1", "sound.m4a"])
    tags = ["-metadata", "title=Nghe Tổ, phim giới thiệu", "-metadata", f"comment=words {mark(tale)}", "-movflags", "+faststart"]
    both = ["-i", "silent.mp4", "-i", "sound.m4a", "-map", "0:v", "-map", "1:a", "-c:a", "copy", "-c:v", "libx264", "-pix_fmt", "yuv420p"]
    run([*quiet, *both, "-preset", "medium", "-crf", "21", *tags, "full.mp4"])   # for a large screen; it stays out of the repository
    run([*quiet, *both, "-preset", "veryslow", "-crf", "28", "-vf", "scale=1280:720:flags=lanczos", *tags, str(FILM)])
    run([*quiet, "-ss", "3.2", "-i", "silent.mp4", "-frames:v", "1", "-vf", "scale=1280:720:flags=lanczos", "-q:v", "4", str(FILM.with_suffix(".jpg"))])
    FILM.with_suffix(".vtt").write_text(subtitles(tale), encoding="utf-8")
    print(f"{seconds:.1f} s; {(WORK / 'full.mp4').stat().st_size / 1e6:.1f} MB in full, {FILM.name} {FILM.stat().st_size / 1e6:.1f} MB")


def main(args: list[str]) -> None:
    from playwright.sync_api import sync_playwright

    import stills

    global STATIC
    STATIC = stills.STATIC
    WORK.mkdir(parents=True, exist_ok=True)
    tale = story()
    if args[:1] == ["join"]:
        return join(tale)
    subprocess.run(["npx", "--no-install", "esbuild", "src/engine.js", "--bundle", "--format=esm", "--minify", "--target=es2021",
                    f"--outfile={stills.WORK / 'still3d.js'}", "--log-level=warning"], check=True, cwd=stills.HERE)

    class Film(stills.Quiet):
        def do_GET(self):
            own = {"/__film": ("film.html", "text/html; charset=utf-8"), "/film.js": ("film.js", "text/javascript")}
            here = own.get(self.path.partition("?")[0])
            if self.path.startswith("/film-sheet.png"):
                here = (WORK / "sheet.png", "image/png")
            if not here:
                return super().do_GET()
            body = (HERE / here[0]).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", here[1])
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Film, directory=str(STATIC)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        if not (WORK / "sheet.png").is_file() or args[:1] != ["look"]:
            sheet(browser, server.server_port)
        if args[:1] == ["look"]:
            look(browser, server.server_port, tale, args[1], [float(x) for x in args[2:]])
        else:
            for name in args[1:] if args[:1] == ["scene"] else tale["scenes"]:
                shoot(browser, server.server_port, tale, name)
        browser.close()
    if args[:1] != ["look"]:
        join(tale)


def sheet(browser, port: int) -> None:
    """The page's own sheet of what to do when the comb says that the queen is gone, as a phone shows it."""
    context = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="vi-VN", reduced_motion="reduce", service_workers="block", bypass_csp=True)
    page = context.new_page()
    page.goto(f"http://127.0.0.1:{port}/index.html#mo-to")
    page.wait_for_function("document.querySelector('[data-today-rows]')?.children.length > 0")
    for press in ("h3 [data-step-go='4']", "[data-find='cells']"):
        page.wait_for_selector(press, state="attached")
        page.evaluate("(s) => document.querySelector(s).click()", press)
    page.wait_for_selector(".fd-picked")
    page.add_style_tag(content=".bar, .fd-visit__scene, .fd-visit h3, .fd-visit__pick {display:none!important}")
    box = page.evaluate("""() => { const r = (s) => document.querySelector(s).getBoundingClientRect(), top = r('.fd-picked'), all = r('.fd-visit__side');
      return {x: all.x, y: top.y + scrollY - 14, width: all.width, height: all.bottom - top.y - 60}; }""")
    page.screenshot(path=WORK / "sheet.png", full_page=True, clip=box)
    context.close()


if __name__ == "__main__":
    main(sys.argv[1:])
