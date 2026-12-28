"""Still pictures of the live scenes, taken in a browser: what the page shows before the model loads, or instead of it.

    python web/scene/stills.py            all of them, and the sheet
    python web/scene/stills.py step-3     only the ones named
    python web/scene/stills.py sheet      the sheet for the wall of the shed as the page prints it, docs/to-treo-o-trai.pdf, and as a picture for a chat
    python web/scene/stills.py lights     where the two lights are in "poster", for .fd-hero__still in field.css
"""

import hashlib
import io
import json
import subprocess
import sys
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
STATIC, SITE, WORK = HERE.parent / "static", HERE.parent / "static" / "hive", HERE / "work"
sys.path.insert(0, str(HERE.parent))
import build_page  # noqa: E402  the example yard of the page: the same lamps in the picture as in the list


def zones() -> str:
    """The example yard as the scene takes it: a lamp and a zone for every hive, and the names of the zones."""
    index, hives = (json.loads((build_page.DATA / f"{n}.json").read_text(encoding="utf-8")) for n in ("index", "hives"))
    rows = build_page.yard(index["samples"], hives["hives"], index["rules"])
    return f"hives:{json.dumps([{'state': r['st'], 'zone': r['zone']} for r in rows])},zones:{json.dumps(build_page.ZONES, ensure_ascii=False)}"


def comb(kind: str) -> tuple:
    view = "porch" if kind == "dead" else "comb"  # poisoned bees lie before the door, not on the comb
    gone = kind in ("lost", "laying", "empty")
    return ((1200, 1100), ROOM, f"mountHive(h,{{near:true,view:'{view}',comb:'{kind}',queen:{'false' if gone else 'true'},state:'{'alarm' if gone else 'ok'}'}}).then(x=>{{x.comb('{kind}');return x}})")


def move(name: str) -> tuple:
    """One of the eight movements of web/static/acts.js, caught half way, with the arrow that says where it goes."""
    return ((900, 920), ROOM, f"mountHive(h,{{near:true,view:'{name}',state:'alarm',comb:'ok',queen:true}})")


def fit(step: int) -> tuple:
    """One of the five on the day the microphone is put in: two at the table (src/bench.js), three at the hive."""
    if step < 3:
        return ((800, 640), ROOM, f"mountBench(h,{{step:'{('cage', 'cord')[step - 1]}'}})")
    return ((800, 640), ROOM, f"mountHive(h,{{near:true,view:'{('put', 'notch', 'box')[step - 3]}',state:'off',comb:'drawn',queen:false}})")


def find(kind: str, size: tuple[int, int] = (400, 250)) -> tuple:
    """What a keeper may find in the hive, close: the pictures on the buttons of web/static/acts.js (src/finds.js)."""
    return (size, ROOM, f"mountFind(h,{{find:'{kind}',high:{size[1] / size[0]:.3f}}})")


def do(what: str) -> tuple:
    """The work that follows a finding, two hands at it: the pictures in the sheets of web/static/acts.js (src/doing.js)."""
    return ((640, 400), ROOM, f"mountDoing(h,{{what:'{what}',fine:true}})")


ROOM = "#3b3128"  # the colour behind the hive in the page, .fd-visit__scene in field.css
MOVES = ("ready", "smoke", "lid", "first", "lift", "sun", "flip", "back")
FINDS = ("queen", "none", "cells", "laying", "brood", "mite", "dead", "empty")
DOING = ("eggs", "cage", "paper", "rope", "jar", "swarm")
STILL = {f"move-{k}" for k in MOVES} | {f"fit-{n}" for n in range(1, 6)} | {f"find-{k}" for k in FINDS} | {f"do-{k}" for k in DOING}  # taken as a reader sees them who asked for no motion
GRASS = ("yard", "yard-zones", "step-3", "lock", "place")  # every blade costs bytes: these are kept smaller, or a phone on a weak line waits for them


FARM = "Array.from({length:40},(_,i)=>({state:[3,11,22,36].includes(i)?'alarm':[7,16,29,34].includes(i)?'watch':'ok'}))"
SKY = "linear-gradient(#8fb8d4 0%, #cfe0e4 34%, #e3e9da 47%, #b9c596 56%, #7f9355 80%)"  # daylight behind a yard, as .fd-yard has it in field.css
SHOTS = {  # name: (size, see-through or what lies behind, the scene)
    "poster": ((1500, 1500), True, "mountHive(h,{view:'open',state:'off'})"),  # its two lights are drawn by the page, in the colour of the moment
    "step-1": ((1200, 900), False, "mountHive(h,{view:'recorder',state:'ok'})"),
    "step-2": ((1200, 900), False, "mountHive(h,{view:'closed',state:'ok'})"),
    "step-3": ((1200, 750), SKY, "mountYard(h,{hives:[{state:'ok'},{state:'watch'},{state:'alarm'}],across:3,spread:[1.16,1.5],el:.32,az:.5,fov:13,safe:()=>[24,70,1176,690]})"),
    "yard-zones": ((1200, 1300), SKY, f"mountYard(h,{{{zones()},el:.56,az:.18}})"),
    **{f"comb-{k}": comb(k) for k in ("ok", "lost", "laying", "sick", "mite", "dead", "empty")},  # what an opened hive can look like
    **{f"move-{k}": move(k) for k in MOVES},
    **{f"fit-{n}": fit(n) for n in range(1, 6)},
    **{f"find-{k}": find(k) for k in FINDS},
    **{f"do-{k}": do(k) for k in DOING},
    "yard": ((1200, 900), SKY, f"mountYard(h,{{hives:{FARM},el:.62,az:.5,bees:0}})"),
    "lock": ((560, 1180), SKY, "mountYard(h,{hives:[{state:'ok'},{state:'alarm'}],el:.34,az:.36,safe:()=>[20,560,540,1130]})"),
    "place": ((1200, 500), SKY, "mountPlace(h,{el:.2,az:.26,fov:14,bees:8,safe:()=>[14,120,1186,486]})"),  # an engine too near, and three times as far
    "icon": ((1024, 1024), True, "mountHive(h,{view:'closed',state:'ok',safe:()=>[90,90,934,934]})"),
}
PAGE = """<!doctype html><meta charset=utf-8><style>html,body{margin:0;background:transparent}#h{position:relative;width:100vw;height:100vh;overflow:hidden}
.h3-canvas{width:100%;height:100%;display:block}</style><div id=h></div><script type=module>import * as S from './hive/still3d.js'; window.S = S; window.ready = true;</script>"""
# Without a graphics card one large picture takes seconds, so the clock of the page is stepped by hand: the scene is put up very small,
# the bees walk for some seconds that nobody draws, and only the last moment is drawn at full size.
CLOCK = """(() => { let now = 1000, waiting = [], id = 0; performance.now = () => now;
window.requestAnimationFrame = (f) => { waiting.push([++id, f]); return id; }; window.cancelAnimationFrame = (i) => { waiting = waiting.filter((x) => x[0] !== i); };
window.step = (ms) => { now += ms; const all = waiting; waiting = []; for (const [, f] of all) f(now); }; })()"""


class Quiet(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/__still":
            body = PAGE.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/hive/still3d.js":   # the page's own scenes, and what only a picture shows
            self.send_response(200)
            self.send_header("Content-Type", "text/javascript")
            self.end_headers()
            self.wfile.write((WORK / "still3d.js").read_bytes())
        else:
            super().do_GET()

    def log_message(self, *args):
        pass


def shoot(browser, port: int, size: tuple[int, int], behind: bool | str, scene: str, still: bool = False) -> Image.Image:
    """Drawn at twice the size and made smaller, so that thin edges come out clean."""
    w, h = size
    context = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, reduced_motion="reduce" if still else "no-preference")
    context.add_init_script(CLOCK)
    page = context.new_page()
    page.goto(f"http://127.0.0.1:{port}/__still")
    page.wait_for_function("window.ready", polling=100)
    clear = behind is True
    page.evaluate(f"document.documentElement.style.background = '{'transparent' if clear else behind or '#141312'}'")
    page.evaluate(f"""(async () => {{ const h = document.getElementById('h'); h.style.width = h.style.height = '40px'; window.x = await S.{scene}; if (x.ready) await x.ready; window.up = true; }})()""")
    page.wait_for_function("window.up", polling=200, timeout=120_000)
    time.sleep(0.5)
    page.evaluate("""() => { const h = document.getElementById('h'), draw = x.renderer.render; x.renderer.render = () => {}; h.style.width = h.style.height = '';
        x.resize(); for (let i = 0; i < 240; i++) step(33); x.renderer.render = draw; x.still_frame(9000); }""")
    picture = Image.open(io.BytesIO(page.screenshot(omit_background=clear, timeout=240_000))).convert("RGBA" if clear else "RGB")
    context.close()
    return picture.resize(size, Image.LANCZOS)


def melt(picture: Image.Image, width: float = 0.14) -> Image.Image:
    """The lit ground fades out before the picture ends, left, right and below, so that no edge shows on the page; the hive itself, which is
    solid, stays whole."""
    w, h = picture.size

    def ramp(n: int, both: bool) -> list[int]:
        far = [min(1.0, (min(i, n - 1 - i) if both else n - 1 - i) / (width * n)) for i in range(n)]
        return [round(255 * t * t * (3 - 2 * t)) for t in far]

    across, down = Image.new("L", (w, 1)), Image.new("L", (1, h))
    across.putdata(ramp(w, True))
    down.putdata(ramp(h, False))
    alpha = picture.getchannel("A")
    soft = ImageChops.multiply(ImageChops.multiply(alpha, across.resize((w, h))), down.resize((w, h)))
    picture.putalpha(Image.composite(alpha, soft, alpha.point([255 if v > 200 else 0 for v in range(256)])))
    return picture


def lights(browser, port: int) -> None:
    """The brightest green left when the unlit picture is taken from the lit one, in per cent of the side."""
    size, clear, scene = SHOTS["poster"]
    off = shoot(browser, port, size, clear, scene).convert("RGB")
    lit = shoot(browser, port, size, clear, scene.replace("'off'", "'ok'")).convert("RGB")
    more = ImageChops.subtract(lit.getchannel("G"), off.getchannel("G")).filter(ImageFilter.GaussianBlur(4))
    side = size[0]
    for _ in range(2):
        top = more.getextrema()[1]
        spot = more.point([255 if v >= top * 0.9 else 0 for v in range(256)]).getbbox()
        x, y = (spot[0] + spot[2]) / 2, (spot[1] + spot[3]) / 2
        print(f"left: {100 * x / side:.2f}%; top: {100 * y / side:.2f}%   (strength {top})")
        more.paste(0, (int(x - 90), int(y - 90), int(x + 90), int(y + 90)))


def sheet(browser, port: int, which: str = "sheet", name: str = "to-treo-o-trai.pdf") -> None:
    """The page's own sheets (web/static/paper.js), for a keeper who has no page open yet. The title ends in a mark of the words on the
    sheet, so that a test can tell a file that has fallen behind the page (tests/test_in_browser.py)."""
    context = browser.new_context(locale="vi-VN", reduced_motion="reduce", bypass_csp=True, device_scale_factor=2)   # the page itself forbids code made out of text, by which this waits
    context.add_init_script("window.print = () => { window.printed = true; }")
    page = context.new_page()
    page.goto(f"http://127.0.0.1:{port}/index.html")
    page.wait_for_function("document.querySelector('[data-today-rows]')?.children.length > 0")
    page.evaluate("(which) => document.querySelector(`[data-print=${which}]`).click()", which)
    page.wait_for_function("window.printed", timeout=60_000)
    page.evaluate("""() => Promise.all([...document.querySelectorAll('.fd-paper img')].map((i) => {
      const c = document.createElement('canvas'); c.width = 400; c.height = Math.round(400 * i.naturalHeight / i.naturalWidth);
      const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(i, 0, 0, c.width, c.height); i.src = c.toDataURL('image/jpeg', 0.86); return i.decode(); }))""")  # 450 dots an inch are enough
    words = page.evaluate("document.querySelector('.fd-paper').textContent.replace(/\\s+/g, ' ').trim()")
    heading = page.evaluate("document.querySelector('.fd-paper h1').textContent")
    mark = hashlib.sha256(words.encode()).hexdigest()[:8]
    page.evaluate("(title) => { document.title = title; }", f"Nghe Tổ · {heading} · {mark}")
    if which == "sheet":   # as a picture, to be sent in a chat: the page's button for those who help in the yard
        page.emulate_media(media="print")
        page.set_viewport_size({"width": 794, "height": 1123})
        room = page.add_style_tag(content=".fd-paper{box-sizing:border-box;width:794px;min-height:1123px;padding:44px 53px;background:#fff}")
        picture = Image.open(io.BytesIO(page.screenshot(clip={"x": 0, "y": 0, "width": 794, "height": 1123}))).convert("RGB").resize((1240, 1754), Image.LANCZOS)
        target = STATIC / "img" / "to-treo.jpg"
        picture.save(target, quality=76, optimize=True, comment=mark.encode())
        print(target.name, target.stat().st_size)
        room.evaluate("(e) => e.remove()")
    target = HERE.parents[1] / "docs" / name
    page.pdf(path=target, prefer_css_page_size=True)
    print(target.name, target.stat().st_size)
    context.close()


def main(names: list[str]) -> None:
    subprocess.run(["npx", "--no-install", "esbuild", "src/engine.js", "--bundle", "--format=esm", "--minify", "--target=es2021", f"--outfile={WORK / 'still3d.js'}", "--log-level=warning"], check=True, cwd=HERE)
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(STATIC)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        if names == ["lights"]:
            lights(browser, server.server_port)
        if not names or "sheet" in names:
            sheet(browser, server.server_port)
            sheet(browser, server.server_port, "mount", "to-ngay-dat-may.pdf")
        for name in [] if names == ["lights"] else [n for n in names if n != "sheet"] or (() if names else SHOTS):
            size, clear, scene = SHOTS[name]
            if name == "find-queen":   # her eggs or herself: either will do, so the picture shows both
                picture = Image.new("RGB", size, ROOM)
                for left, half in ((0, "eggs"), (size[0] // 2 + 2, "queen")):
                    picture.paste(shoot(browser, server.server_port, *find(half, (size[0] // 2 - 2, size[1])), still=True), (left, 0))
            else:
                picture = shoot(browser, server.server_port, size, clear, scene, name in STILL)
            if name == "poster":
                picture = melt(picture)
            target = WORK / "icon.webp" if name == "icon" else SITE / f"{name}.webp"
            if name in GRASS and size[0] == 1200:
                picture = picture.resize((960, size[1] * 4 // 5), Image.LANCZOS)
            picture.save(target, quality=62 if name in GRASS else 80 if name[:3] in ("com", "mov", "do-") else 84, method=6)
            print(target.name, target.stat().st_size)
            if name == "poster":  # the first screen of a phone on a weak line: a quarter of the bytes
                small = SITE / "poster-s.webp"
                picture.resize((760, 760), Image.LANCZOS).save(small, quality=82, method=6)
                print(small.name, small.stat().st_size)
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1:])
