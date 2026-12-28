"""The page in a real browser, used as a keeper uses it. The other tests read the page; these open it, press its buttons and look.

    pip install -e ".[dev,browser]" && python -m playwright install --with-deps chromium
    (cd web && npm install)                      # axe-core, the rules of accessibility
    python -m pytest tests/test_in_browser.py

Without Playwright they are skipped. GitHub runs them at every push with ``TRANG_THAT=1`` (.github/workflows/tests.yml): there
a missing tool is a failure, so nobody takes a skipped test for a good page. ``TRINH_DUYET=webkit`` opens the page in the engine
of Safari, which every iPhone browser uses, and ``TRINH_DUYET=firefox`` in Firefox; GitHub runs those two as well.
"""

from __future__ import annotations

import hashlib
import json
import os
import random
import re
import shutil
import sys
import threading
import time
from datetime import datetime, timedelta
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

import pytest

MUST = os.environ.get("TRANG_THAT") == "1"
ENGINE = os.environ.get("TRINH_DUYET", "chromium")   # or webkit, firefox
try:
    from playwright.sync_api import expect, sync_playwright
except ImportError:
    if MUST:
        raise
    pytest.skip("Playwright is not installed", allow_module_level=True)

expect.set_options(timeout=30_000)   # five seconds by itself, and GitHub's machines are at times several times slower than usual
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from beehive.keeper import WORKS  # noqa: E402

STATIC, AXE = ROOT / "web" / "static", ROOT / "web" / "node_modules" / "axe-core" / "axe.min.js"
RULES = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
NOW = datetime.fromisoformat(os.environ.get("HOM_NAY", "2026-12-26T16:20"))   # the page's own today; HOM_NAY=2027-01-01T00:20 tries the first night of a year
SIZES = {"điện thoại nhỏ": (320, 568), "điện thoại": (390, 844), "điện thoại nằm ngang": (844, 390), "máy tính bảng": (820, 1180),
         "máy tính bảng nằm ngang": (1024, 768), "máy tính xách tay": (1366, 641), "màn hình lớn": (1920, 945)}
# a browser without a graphics card gets a still picture of the hive; this lets the slow software one pass for a card, to see the scene itself
CARD = """for (const P of [WebGL2RenderingContext, WebGLRenderingContext]) {
  const ask = P.prototype.getParameter;
  P.prototype.getParameter = function (n) { return n === 37446 ? 'ANGLE (NVIDIA GeForce)' : ask.call(this, n); };
}"""
LEFT = "status=2152398850"   # Firefox: a font was still on its way when the test went to another page (NS_BINDING_ABORTED)
GONE = re.compile(r"/api/yard/\S+\.wav due to access control checks")   # Safari's engine: so was a sound of the station; it says so in the words of another fault
# Safari never says that a processor draws for want of a card, so on GitHub's machines the scene would slow every test down
NO_CARD = """{
  const canvas = HTMLCanvasElement.prototype, ask = canvas.getContext;
  canvas.getContext = function (kind, ...more) { return /webgl/.test(kind) ? null : ask.call(this, kind, ...more); };
}"""


# ---------------------------------------------------------------- the page and its visitor
def until(page, words: str, arg=None, timeout: float = 30_000, **_) -> None:
    """Playwright's own wait_for_function makes code out of text inside the page, which the page's rule (Content-Security-Policy) forbids there as for anybody."""
    end = time.monotonic() + timeout / 1000
    while not page.evaluate(words, arg):
        if time.monotonic() > end:
            raise AssertionError(f"not within {timeout / 1000:g} s: {words}")
        page.wait_for_timeout(40)


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")   # so that without a network only the page's own offline copy can answer
        super().end_headers()


@pytest.fixture(scope="session")
def address():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(STATIC)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}/"
    server.shutdown()


@pytest.fixture(scope="session")
def engine():
    own = {"chromium": {"args": ["--host-resolver-rules=MAP trai.test 127.0.0.1", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--lang=vi-VN"]},
           # on a machine without a card Firefox draws in 3D only where it has a screen to draw on: under xvfb-run it has one
           "firefox": {"headless": not os.environ.get("DISPLAY"), "firefox_user_prefs": {"webgl.force-enabled": True}}}.get(ENGINE, {})
    with sync_playwright() as p:
        try:
            browser = getattr(p, ENGINE).launch(**own)
        except Exception as fault:
            if MUST or "playwright install" not in str(fault):
                raise
            pytest.skip(f"no browser yet: python -m playwright install {ENGINE}")
        yield browser
        browser.close()


def set_clock(page, moment: datetime) -> None:
    """The page's clock, by the time of Viet Nam: a time without a zone would be read in the zone of the machine, and GitHub's run on another one."""
    page.clock.set_fixed_time(f"{moment.isoformat()}+07:00")


@pytest.fixture
def visitor(engine, address):
    """Opens the page at a size. Whatever a test does, at its end the page has logged no error, missed no file and called no other site."""
    pages, contexts = [], []

    def come(size=(390, 844), at="", card=False, workers="block", start=address, extra=""):
        small = size[0] < 900 or size[1] < 500
        phone = {} if ENGINE == "firefox" else {"is_mobile": small}   # Firefox has no phone to imitate, only its size and its touch
        c = engine.new_context(viewport={"width": size[0], "height": size[1]}, has_touch=small, locale="vi-VN",
                               timezone_id="Asia/Ho_Chi_Minh", reduced_motion="reduce", service_workers=workers, **phone)
        contexts.append(c)
        if card or ENGINE == "webkit":
            c.add_init_script(CARD if card else NO_CARD)
        if extra:
            c.add_init_script(extra)
        page = c.new_page()
        page.wait_for_function = partial(until, page)
        page.faults, page.address = [], start + at
        page.on("pageerror", lambda e: (ENGINE == "webkit" and GONE.search(str(e))) or page.faults.append(f"error: {e}"))
        page.on("console", lambda m: m.type == "error" and LEFT not in m.text and page.faults.append(f"console: {m.text} {m.location.get('url', '')}"))
        page.on("response", lambda r: r.status >= 400 and page.faults.append(f"{r.status}: {r.url}"))
        page.on("request", lambda r: r.url.startswith(("http:", "https:")) and not r.url.startswith(start) and page.faults.append(f"another site: {r.url}"))
        set_clock(page, NOW)
        page.goto(start + at)
        page.wait_for_function("document.querySelector('[data-today-rows]')?.children.length > 0")
        pages.append(page)
        return page

    yield come
    faults = [f for page in pages for f in page.faults]
    for c in contexts:
        c.close()
    assert not faults


# ---------------------------------------------------------------- can everything be seen and pressed
COVERED = """async () => {
  const out = [], low = innerWidth < 1024 ? 0.76 : 0.5; // on a phone the scene stays at the top: look at the lower part of the screen
  const name = (e) => (e.innerText || e.getAttribute('aria-label') || e.value || e.className || e.tagName).toString().trim().replace(/\\s+/g, ' ').slice(0, 50);
  const scrolls = (b) => /auto|scroll/.test(getComputedStyle(b).overflowY) && b.scrollHeight > b.clientHeight + 2;
  for (const e of document.querySelectorAll('header a, header button, main a[href], main button, main input:not([type=hidden]), main select, main summary')) {
    const s = getComputedStyle(e), box = e.getBoundingClientRect(), folded = e.closest('details:not([open])');
    if (box.width < 2 || box.height < 2 || s.visibility === 'hidden' || +s.opacity < 0.05 || s.pointerEvents === 'none') continue;
    if (e.closest('[hidden], [aria-hidden=true], [inert]') || (folded && !e.closest('summary'))) continue;
    for (let b = e.parentElement; b && b !== document.body; b = b.parentElement)
      if (scrolls(b)) b.scrollTop += e.getBoundingClientRect().top - b.getBoundingClientRect().top - b.clientHeight / 2 + box.height / 2;
    const r = e.getBoundingClientRect();
    let cut = false; // out of sight in a box that slides sideways: it comes into sight by sliding
    for (let b = e.parentElement; b && b !== document.body; b = b.parentElement) {
      const x = b.getBoundingClientRect(), o = getComputedStyle(b);
      if ((o.overflowX !== 'visible' || o.overflowY !== 'visible') && (r.bottom <= x.top + 1 || r.top >= x.bottom - 1 || r.right <= x.left + 1 || r.left >= x.right - 1)) cut = true;
    }
    if (cut) continue;
    if (!e.closest('header')) scrollTo(0, Math.max(0, r.top + scrollY - innerHeight * low + r.height / 2));
    await new Promise((go) => { requestAnimationFrame(go); setTimeout(go, 200); }); // Safari's engine without a screen may draw no next frame at all
    const q = [...e.getClientRects()].find((x) => x.width > 1 && x.height > 1);
    if (!q) continue;
    let bad = 0, by = '';
    for (const [a, b] of [[0.5, 0.5], [0.12, 0.5], [0.88, 0.5], [0.5, 0.15], [0.5, 0.85]]) {
      const x = q.left + q.width * a, y = q.top + q.height * b;
      if (y < 0 || y >= innerHeight) continue;
      const t = document.elementFromPoint(x, y);
      if (t && (e.contains(t) || t.contains(e) || t.closest('label')?.contains(e) || (e.id && t.closest(`label[for="${e.id}"]`)))) continue;
      bad++;
      by ||= t ? name(t) : 'the edge of the window';
    }
    if (bad) out.push(`“${name(e)}” is covered by “${by}” at ${bad} of 5 points`);
  }
  // words and pictures that stick out of the window, where nothing slides sideways to bring them in
  const wide = [], W = document.documentElement.clientWidth; // not innerWidth: a phone zooms out until the widest thing fits
  for (const e of document.querySelectorAll('main *')) {
    const own = [...e.childNodes].some((n) => n.nodeType === 3 && n.data.trim()) || /^(IMG|BUTTON|INPUT|SELECT|CANVAS|TABLE)$/.test(e.tagName), s = getComputedStyle(e);
    if (!own || !e.offsetParent || s.visibility === 'hidden' || e.closest('[aria-hidden=true], [hidden], details:not([open]) > :not(summary)')) continue;
    const r = e.getBoundingClientRect();
    if (r.width < 2 || (r.right <= W + 1 && r.left >= -1)) continue;
    let slides = false;
    for (let b = e.parentElement; b && b.tagName !== 'MAIN'; b = b.parentElement) if (getComputedStyle(b).overflowX !== 'visible') slides = true;
    if (!slides) wide.push(`“${name(e)}” reaches from ${Math.round(r.left)} to ${Math.round(r.right)} of ${W}`);
  }
  scrollTo(0, 0);
  if (document.documentElement.scrollWidth > W || innerWidth > W + 20) wide.push(`the page is ${Math.max(document.documentElement.scrollWidth, innerWidth)} px wide, the window ${W}`);
  return { out, wide };
}"""


def test_two_red_lamps_that_were_wrong_put_the_healthy_sound_in_doubt(visitor, tmp_path):
    """The lamp of a hive that is well and yet red again and again: the page asks how its healthy sound was recorded, and lets it be recorded anew."""
    page = visitor((1366, 768))
    lamps = open_notebook(page, tmp_path)
    red = next(k.split("/")[1] for k, v in lamps.items() if v["lamp"] == "alarm")
    write = """async ([name, found, days, lamps]) => {
      const D = JSON.parse(document.querySelector('#hv-data').textContent), B = await import(new URL(D.files.book, document.baseURI)), book = await B.load();
      const h = book.hives.find((x) => x.name === name);
      const well = Math.max(...h.entries.filter((e) => e.mark).map((e) => Date.parse(`${e.t}Z`)));
      h.checks = found.map((f, i) => ({ t: new Date(well + days[i] * 864e5).toISOString().slice(0, 16), found: f, st: lamps?.[i] || 'alarm', score: 0.4 }));
      await B.store(book);
    }"""
    for found, days, colours, asked, waits in (   # days after the healthy sound; before it: that sound is gone
        (["queen", "none"], [1, 2], None, 0, 0),
        (["queen", "queen"], [-9, -8], None, 0, 0),
        (["none", "queen", "queen"], [1, 12, 16], None, 0, 1),   # a new queen has just been taken: the lamp follows some days later, and the old sound stays
        (["none", "queen", "queen"], [1, 12, 21], None, 1, 0),   # but not nine days later
        (["queen", "queen", "none"], [1, 2, 9], ["alarm", "alarm", "watch"], 0, 0),   # the queen is lost since: no time to doubt the sound
        (["queen", "queen", "none", "queen"], [1, 2, 9, 20], ["alarm", "alarm", "watch", "ok"], 0, 0),
        (["queen", "queen"], [1, 2], None, 1, 0),
    ):
        page.evaluate(write, [red, found, days, colours])
        page.reload()
        page.locator("#hv-hive").select_option(label=red)
        expect(page.locator("[data-lampday]")).to_contain_text(red)
        assert (page.locator("[data-one-twice]").count(), page.locator("[data-one-healing]").count()) == (asked, waits), (found, days)
    page.locator("[data-one-twice] [data-one-micro='ask']").click()
    yes = page.locator("[data-one-micro='yes']")
    expect(yes).to_be_in_viewport()                                     # the question stands before the eyes, not folded away
    yes.click()
    expect(page.locator("[data-lampday]")).to_contain_text("0 bản, cần đủ 12")


@pytest.mark.parametrize("part", ["", "#ky-thuat"], ids=["người nuôi", "kỹ thuật"])
@pytest.mark.parametrize("size", SIZES.values(), ids=SIZES)
def test_everything_fits_and_nothing_is_covered(visitor, size, part):
    page = visitor(size, part)
    page.wait_for_load_state("networkidle")
    seen = page.evaluate(COVERED)
    assert not seen["wide"] and not seen["out"]


def test_the_test_above_sees_a_covered_button(visitor):
    """A check that never fails proves nothing: here a sheet lies over the first button, and a table is wider than the phone."""
    page = visitor((390, 844))
    page.evaluate("""() => {
      const row = document.querySelector('.fd-hero .btn--go').parentElement, d = document.createElement('div');
      row.style.position = 'relative'; // the sheet goes where the button goes, also when a letter arrives late and the page moves
      d.style.cssText = 'position:absolute;z-index:99;inset:0;pointer-events:auto';
      row.append(d);
      const w = document.createElement('div'); w.style.width = '700px'; w.textContent = 'x'; document.querySelector('main').append(w);
    }""")
    seen = page.evaluate(COVERED)
    assert any("Xem trại hôm nay" in x for x in seen["out"]) and any("of 390" in x for x in seen["wide"])


CUT = """(W) => {
  const seen = (e) => { const r = e.getBoundingClientRect(); return r.width > 1 && r.height > 1 && e.checkVisibility({ visibilityProperty: true }) && !e.closest('svg, [aria-hidden=true]'); };
  const edge = (e) => { // where the first box around it that hides what sticks out ends; nothing is lost in a box that slides sideways
    for (let b = e.parentElement; b; b = b.parentElement) {
      const o = getComputedStyle(b).overflowX;
      if (/auto|scroll/.test(o)) return Infinity;
      if (/hidden|clip/.test(o)) return b.getBoundingClientRect().right;
    }
    return W;
  };
  const over = (e) => seen(e) && e.getBoundingClientRect().right > edge(e) + 1.5;
  return [...document.querySelectorAll('body *')].filter((e) => over(e) && ![...e.children].some(over))
    .map((e) => `${e.className || e.tagName} “${(e.innerText || '').trim().replace(/\\s+/g, ' ').slice(0, 40)}”`);
}"""


def larger(times: float):
    """Every size of letters in the style sheets so many times larger, the boxes as they were."""
    def give(route):
        css = (STATIC / route.request.url.split("?")[0].split("/", 3)[3]).read_text(encoding="utf-8")
        for size in (r"(font-size:\s*(?:clamp\()?)([\d.]+)(px)", r"(font:[^;}]*?)([\d.]+)(px/)"):
            css = re.sub(size, lambda m: f"{m[1]}{float(m[2]) * times:g}{m[3]}", css)
        route.fulfill(content_type="text/css", body=css)
    return give


@pytest.mark.parametrize("width, times", [(240, 1), (280, 1), (360, 1.3), (360, 2)])
def test_large_letters_cut_nothing_off(visitor, width, times):
    """Whoever sees badly makes the pages of his phone larger: at 130 or 150 % a phone 360 wide has 280 or 240 left. A chat app's own window makes the letters
    alone larger, as the phone's are. Every word and every button must still be there."""
    page = visitor((width, 640))
    if times > 1:
        page.route("**/*.css*", larger(times))
        page.reload()
        page.wait_for_function("document.querySelector('[data-today-rows]')?.children.length > 0")
    page.wait_for_function("document.documentElement.hasAttribute('data-big')")
    cut = set()

    def look(where, press=None):
        if press:
            page.evaluate("(which) => document.querySelector(which).click()", press)
            page.wait_for_timeout(150)
        cut.update(f"{where}: {x}" for x in page.evaluate(CUT, width))

    look("first screen")
    look("round", "[data-today-walk]")
    look("why", "[data-today-rows] button[data-visit-go]")
    for step in "234":
        look(f"step {step}", f"h3 [data-step-go='{step}']")
    look("what to do", ".fd-finds button")
    look("own yard", "[data-farm='own']")
    look("trial yard", "[data-trial-on]")
    page.evaluate("document.querySelectorAll('details').forEach((d) => { d.open = true; })")
    look("everything unfolded")
    if times < 2:
        look("technical part", ".bar__parts [data-to='tech']")
    assert not cut


def test_each_square_of_the_yard_shows_what_tells_its_hive_from_the_next(visitor):
    """Keepers call them "Thùng 12" or "đàn số 7" as well as "Tổ 5"; with the first five letters alone every square of such a yard read "Thùng"."""
    page = visitor((1366, 768), "#hom-nay")
    page.click("[data-farm='own']")
    page.click("[data-trial-on]")
    page.locator("[data-trial]").wait_for()
    names = ["Thùng 11", "Thùng 12", "đàn số 7", "tổ 3", "Tổ số 5", "Cạnh gốc xoài", "<b>8</b>"]
    page.evaluate("""async (names) => {
      const D = JSON.parse(document.querySelector('#hv-data').textContent), B = await import(new URL(D.files.book, document.baseURI)), book = await B.load();
      names.forEach((name, i) => { book.hives[i].name = name; });
      await B.store(book);
    }""", names)
    page.reload()
    page.locator(".fd-plan button").first.wait_for(state="attached")
    shown = page.evaluate("Object.fromEntries([...document.querySelectorAll('.fd-plan button')].map((b) => [b.getAttribute('aria-label').split(', đèn')[0], b.textContent]))")
    assert [shown[name] for name in names] == ["11", "12", "7", "3", "5", "Cạnh ", "<b>8<"]


@pytest.mark.skipif(ENGINE != "chromium", reason="only this engine can be told to use the high-contrast colours of Windows")
def test_high_contrast_keeps_lamps_and_buttons(visitor):
    """Windows can paint every page in four colours of the reader's own; it drops grounds and shadows, and with them the lamps and the edges of the buttons."""
    page = visitor((1366, 768), "#hom-nay")
    page.emulate_media(forced_colors="active")
    of = """([which, what]) => getComputedStyle(document.querySelector(which))[what]"""
    ground = page.evaluate(of, ["body", "backgroundColor"])
    for coloured in ("[data-today-rows] .fd-lamp", ".fd-track i[data-st='alarm']", ".fd-voice__bars i[data-hot]", ".fd-key i"):
        page.locator(coloured).first.wait_for(state="attached")   # the bars of a sound come with the sound
        assert page.evaluate(of, [coloured, "forcedColorAdjust"]) == "none", coloured
    for button in ("[data-today-rows] button[data-visit-go]", "[data-farm='own']", ".fd-hero .btn--go", "[data-voice] button"):
        assert page.evaluate(of, [button, "outlineStyle"]) == "solid" and page.evaluate(of, [button, "outlineColor"]) != ground, button


# ---------------------------------------------------------------- does anything touch what it should not
TOO_CLOSE = """() => {
  const style = (e) => getComputedStyle(e), out = new Set();
  const seen = (e) => e.checkVisibility({ opacityProperty: true, visibilityProperty: true }) && !e.closest('svg, canvas, [aria-hidden=true]');
  const name = (e) => (e.innerText || e.getAttribute('aria-label') || e.value || e.className || e.tagName).toString().trim().replace(/\\s+/g, ' ').slice(0, 40);
  const drawn = (e) => !!e.closest('.fd-yard, .fd-visit__scene, .fd-hero__scene, .fd-why__band'); // names that lie over a picture on purpose
  const layer = (e) => { for (let x = e; x; x = x.parentElement) if (/fixed|sticky/.test(style(x).position)) return x; return null; }; // what stays in place while a list slides under it
  const inside = (e, r) => { // what is left of a rectangle in every box that cuts it off
    let { left, top, right, bottom } = r;
    for (let x = e.parentElement; x && x !== document.body; x = x.parentElement) {
      if (style(x).overflowX === 'visible' && style(x).overflowY === 'visible') continue;
      const q = x.getBoundingClientRect();
      left = Math.max(left, q.left); top = Math.max(top, q.top); right = Math.min(right, q.right); bottom = Math.min(bottom, q.bottom);
    }
    return right - left > 1 && bottom - top > 1 ? { left, top, right, bottom } : null;
  };
  const cage = (e) => { // the first box around it that hides what sticks out and does not slide sideways
    for (let x = e.parentElement; x && x !== document.body; x = x.parentElement) {
      if (/auto|scroll/.test(style(x).overflowX)) return null;
      if (/hidden|clip/.test(style(x).overflowX)) return x;
    }
    return null;
  };

  // the letters of every line, from a little above the middle to a little below it: not the empty part of the line
  const words = [], walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const n = walk.currentNode, e = n.parentElement, range = document.createRange();
    if (!n.data.trim() || /^(SCRIPT|STYLE|NOSCRIPT|OPTION)$/.test(e.tagName) || !seen(e) || drawn(e)) continue;
    range.selectNodeContents(n);
    const size = parseFloat(style(e).fontSize), said = n.data.trim().replace(/\\s+/g, ' ').slice(0, 40), c = cage(e), edge = c?.getBoundingClientRect(), on = layer(e);
    for (const line of range.getClientRects()) {
      const r = line.width > 1 && inside(e, line), mid = (line.top + line.bottom) / 2;
      if (!r) continue;
      if (c && style(e).textOverflow !== 'ellipsis' && (line.right > edge.right + 1.5 || line.left < edge.left - 1.5)) out.add(`“${said}” is cut off by the edge of its box`);
      words.push({ n, e, on, said, left: r.left, right: r.right, top: Math.max(r.top, mid - size * 0.42), bottom: Math.min(r.bottom, mid + size * 0.46) });
    }
  }
  const boxes = [];
  for (const e of document.querySelectorAll('main *')) {
    if (/^(IMG|OPTION|CANVAS)$/.test(e.tagName) || !seen(e) || drawn(e)) continue;
    const s = style(e), line = parseFloat(s.borderTopWidth) > 0 && parseFloat(s.borderBottomWidth) > 0 && !/, 0\\)|transparent/.test(s.borderBottomColor), r = e.getBoundingClientRect();
    if ((!line && /, 0\\)|transparent/.test(s.backgroundColor)) || r.width < 12 || r.height < 12) continue;
    const c = inside(e, r);
    if (c) boxes.push({ e, on: layer(e), ...c });
  }
  const shared = (a, b) => Math.min(a.right, b.right) - Math.max(a.left, b.left);
  for (const w of words) {
    for (const b of boxes) {
      if (b.on !== w.on) continue;
      const gap = Math.max(w.top - b.bottom, b.top - w.bottom); // below nought: the two overlap
      if (gap < 4 && shared(w, b) > 5 && !b.e.contains(w.e) && !w.e.contains(b.e)) out.add(`“${w.said}” is ${Math.round(gap)} px from the box “${name(b.e)}”`);
    }
    for (const o of words) if (o.n !== w.n && o.on === w.on && shared(w, o) > 2 && Math.min(w.bottom, o.bottom) - Math.max(w.top, o.top) > 2) out.add(`“${w.said}” runs over “${o.said}”`);
  }
  for (const e of document.querySelectorAll('main :is(button, input, select, .hv-chip)')) {
    const c = seen(e) && !drawn(e) && cage(e), r = e.getBoundingClientRect(), q = c && c.getBoundingClientRect();
    if (c && r.width < q.width * 0.92 && Math.min(q.right - r.right, r.left - q.left) < 3.5 && !e.closest('.fd-visit h3, .hv-list')) out.add(`the button “${name(e)}” touches the edge of its card`);
  }
  return [...out];
}"""
EVERYTHING = "body * { content-visibility: visible !important }"   # parts far from the screen are not laid out otherwise


def close_ones(page) -> list[str]:
    page.evaluate("document.querySelectorAll('main details').forEach((d) => { d.open = true; })")
    page.wait_for_timeout(120)
    return page.evaluate(TOO_CLOSE)


@pytest.mark.parametrize("size", [(320, 568), (390, 844), (768, 1024), (1024, 768), (1440, 900)], ids=lambda s: f"{s[0]}")
def test_words_keep_their_distance_in_every_state_of_the_page(visitor, tmp_path, size):
    pytest.importorskip("numpy")
    page = visitor(size)
    page.add_style_tag(content=EVERYTHING)
    press = lambda what: page.evaluate("(s) => [...document.querySelectorAll(s)].find((e) => e.checkVisibility())?.click()", what)  # noqa: E731
    found = {"trại ví dụ": close_ones(page)}
    press("[data-today-walk]")
    found["lượt đi"] = close_ones(page)
    press("[data-today-rows] button[data-visit-go]")
    for step, choices in (("2", [f"[data-move='{i}']" for i in range(8)]), ("3", ["[data-place='eggs']", "[data-place='sick']"]), ("4", ["[data-find='none']", "[data-find='cells']"])):
        press(f"[data-visit] h3 [data-step-go='{step}']")
        for one in choices:
            press(one)
            found[f"mở tổ, bước {step}, {one}"] = close_ones(page)
    open_notebook(page, tmp_path)
    found["trại của tôi"] = close_ones(page)
    page.evaluate("location.hash = '#ket-qua'")
    page.wait_for_function("document.querySelector('#ket-qua')?.checkVisibility()")
    found["kỹ thuật"] = close_ones(page)
    press("[data-view-btn='list']")
    found["kỹ thuật, danh sách"] = close_ones(page)
    assert not {k: v for k, v in found.items() if v}


def test_the_test_above_sees_all_four_faults(visitor):
    page = visitor((390, 844), "#ket-qua")
    page.add_style_tag(content=EVERYTHING + """
      .limits li:first-child { overflow: hidden } .limits li:first-child h4 { white-space: nowrap; font-size: 40px }
      .limits li:last-child p { margin-top: -30px !important }
      .hv-seg { padding: 0 !important }""")
    seen = " ".join(close_ones(page))
    assert [kind for kind in ("runs over", "is cut off", "touches the edge") if kind not in seen] == []
    page = visitor((390, 844))
    page.add_style_tag(content=EVERYTHING + ".fd-walk__top label { margin-bottom: -6px !important }")
    page.locator("[data-today-walk]:visible").first.click()
    assert any("Mang theo mũ lưới" in x and "px from the box" in x for x in close_ones(page))


@pytest.mark.parametrize("sun", [False, True], ids=["nền tối", "ngoài nắng"])
@pytest.mark.parametrize("part", ["", "#ky-thuat"], ids=["người nuôi", "kỹ thuật"])
@pytest.mark.parametrize("size", [(390, 844), (1366, 768)], ids=["điện thoại", "máy tính"])
def test_the_rules_of_accessibility_hold(visitor, size, part, sun):
    if not AXE.is_file():
        assert not MUST, f"{AXE} is missing"
        pytest.skip("axe-core is not installed")
    page = visitor(size, part)
    if sun:
        page.click("[data-sun]")
        assert not page.evaluate("document.getAnimations().filter((a) => a.transitionProperty).length")   # the new colours stand at once: nothing is on its way
    page.wait_for_load_state("networkidle")
    page.evaluate(AXE.read_text(encoding="utf-8"))

    def broken() -> list:
        found = page.evaluate("() => axe.run(document, { resultTypes: ['violations'] })")["violations"]
        return [(v["id"], [n["target"] for n in v["nodes"][:3]]) for v in found]

    assert not broken()
    if not part:   # and in a yard of one's own: the list, the round of the day, the card of what was done
        page.click("[data-farm='own']")
        page.click("[data-trial-on]")
        expect(page.locator("[data-trial]")).to_be_visible()
        assert not broken()
        page.click("[data-today-walk]")
        assert not broken()
        page.locator("[data-card-go='work']:visible").first.click()
        page.click("[data-work='moved']")
        assert not broken()


# ---------------------------------------------------------------- the round of a keeper
def words(page, where: str) -> str:
    return re.sub(r"\s+", " ", page.locator(where).first.inner_text())


@pytest.mark.parametrize("size", [(390, 844), (1366, 768)], ids=["điện thoại", "máy tính"])
def test_a_keeper_goes_from_the_red_hive_to_what_must_be_done(visitor, size):
    page = visitor(size)
    page.locator("[data-today-rows] [data-visit-go]").first.click()
    box = page.locator("[data-visit]")
    expect(box).to_contain_text("Vì sao")
    lead = page.locator("[data-visit-why] > p").first      # the reason stands there to be seen, not only in the text of the page
    expect(lead).to_be_visible()
    assert re.search(r"nay đàn này kêu .+ so với lúc nó còn khỏe\.", lead.inner_text())
    page.locator("[data-visit] [data-step-go='2']:visible").first.click()
    for n in range(2, 9):
        page.locator(".fd-act__go .hv-btn--go").click()
        expect(page.locator(f"[data-move='{n - 1}'][aria-current='step']")).to_be_attached()
    page.locator(".fd-act__go [data-step-go='3']").click()
    page.locator("[data-visit] .fd-visit__do [data-step-go='4']:visible").click()
    page.locator("[data-find='none']:visible").click()
    expect(box).to_contain_text("Cho một cầu có trứng")
    expect(box).to_contain_text("mở xem lại")


ANYTHING = """async ([seed, presses]) => {   // presses, moves and fills in whatever is in reach, on a way that begins with the seed
  let x = seed;
  const dice = () => (x = (x * 48271) % 2147483647) / 2147483647, one = (list) => list[Math.floor(dice() * list.length)], way = [], wrong = [];
  const note = (what) => wrong.push(`${what}, after: ${way.slice(-6).join(' > ')}`), root = document.documentElement;
  addEventListener('error', (e) => note(e.message));
  addEventListener('unhandledrejection', (e) => note(String(e.reason)));
  window.open = () => null;
  window.print = () => {};
  window.confirm = () => true;
  const reach = (e) => {
    const s = getComputedStyle(e), r = e.getBoundingClientRect();
    return !e.disabled && r.width > 1 && r.height > 1 && s.visibility !== 'hidden' && s.pointerEvents !== 'none' && !e.closest('[inert]');
  };
  while (way.length < presses && !wrong.length) {
    const all = [...(document.querySelector('dialog[open]') || document).querySelectorAll('button, summary, select, textarea, a[href^="#"], input:not([type=file])')].filter(reach), e = one(all);
    way.push(`${e.tagName} ${(e.innerText || e.getAttribute('aria-label') || e.value || e.className).trim().replace(/\\s+/g, ' ').slice(0, 40)}`);
    if (e.tagName === 'SELECT') e.selectedIndex = Math.floor(dice() * e.options.length);
    else if (e.type === 'range') e.value = +e.min + dice() * (e.max - e.min);
    else if (e.tagName === 'TEXTAREA' || /^(text|number|time|search)$/.test(e.type)) e.value = one(['', 'Tổ 5', '-3', '07:30', '99999', '<b>x</b>', 'khu Đồi/1', '0,5']);
    else e.click();
    if (/^(SELECT|INPUT|TEXTAREA)$/.test(e.tagName)) for (const kind of ['input', 'change']) e.dispatchEvent(new Event(kind, { bubbles: true }));
    await new Promise((on) => setTimeout(on, dice() < 0.2 ? 60 : 0));
    if (way.length % 10) continue;
    if (root.scrollWidth > root.clientWidth + 1) note('something sticks out at the side');
    const odd = [...document.querySelectorAll('main *')].find((n) => !n.childElementCount && /undefined|NaN|\\[object/.test(n.textContent) && n.getClientRects().length);
    if (odd) note(`"${odd.textContent.slice(0, 60)}" is to be read`);
  }
  return wrong;
}"""


@pytest.mark.skipif(not os.environ.get("BAM_BUA"), reason="BAM_BUA=1000 presses a thousand times at random; left out on GitHub, because no two walks are quite the same")
@pytest.mark.parametrize("trial", [True, False], ids=["trại thử", "trại ví dụ"])
@pytest.mark.parametrize("size", [(360, 640), (820, 1180), (1366, 768)], ids=str)
def test_whatever_is_pressed_in_whatever_order(visitor, size, trial):
    """Nothing breaks, nothing sticks out, no word of a program comes to the surface, and the page opens again afterwards. Without a graphics card, for the
    scenes drawn in software would take ten times as long as all the rest."""
    page = visitor(size, extra=NO_CARD)
    if trial:
        page.locator("[data-farm='own']").click()
        page.locator("[data-trial-on]").click()
        expect(page.locator("[data-trial]")).to_be_visible()
    assert page.evaluate(ANYTHING, [sum(size) + trial, int(os.environ["BAM_BUA"])]) == []
    page.reload()
    page.wait_for_function("document.querySelector('[data-today-sum]')?.textContent")


VOICE = """(() => {   // a phone with a Vietnamese voice; window.said keeps what it has said, and it has always just finished
  window.said = [];
  window.SpeechSynthesisUtterance = class { constructor(text) { this.text = text; } };
  Object.defineProperty(window, 'speechSynthesis', { value: { speaking: false, getVoices: () => [{ lang: 'vi-VN' }], speak: (u) => window.said.push(u.text), cancel() {}, addEventListener() {} } });
})();"""


def test_the_phone_reads_on_while_the_hands_are_in_the_hive(visitor):
    """Reading aloud is switched on once: every movement, the four places and the sheet of what to do are read as they come up, and the buttons grow."""
    page = visitor(extra=VOICE)
    page.locator("[data-today-rows] [data-visit-go]").first.click()
    page.locator("[data-visit] [data-step-go='2']:visible").first.click()
    said = lambda: page.evaluate("window.said.splice(0).join(' ')")  # noqa: E731
    say, next_ = page.locator("[data-visit-say]"), page.locator(".fd-act__go .hv-btn--go")
    height = "document.querySelector('.fd-act__go .hv-btn--go').getBoundingClientRect().height"      # a new height counts from the next frame on
    assert not said()
    say.click()
    assert re.search(r"Động tác 1\. .*Đúng khi: .*Hay sai: ", said())
    page.locator("[data-visit] h3 [data-step-go='1']").click()      # why the lamp called, with the hive's name before it, as of every hive opened from now on
    assert re.match(r"Tổ \d+, khu [A-Z]\. Ong chúa có vấn đề\. .*đàn này kêu khác .*Làm gì: Mở tổ hôm nay", said())
    page.locator("[data-today-rows] [data-visit-go]").nth(1).click()
    assert re.match(r"Tổ \d+, khu [A-Z]\. Ong chúa có vấn đề\. ", said())
    page.locator("[data-visit] h3 [data-step-go='2']").click()
    said()
    page.wait_for_function(f"{height} >= 72")
    next_.click()
    assert said().startswith("Động tác 2. Thổi khói cửa tổ.")      # the voice had finished the first one long ago
    page.locator("[data-move='3']").first.click()
    assert "3 đến 4 xăng ti mét" in said()
    page.locator("[data-visit] h3 [data-step-go='3']").click()
    assert said().startswith("Nhìn bốn chỗ.")
    page.locator("[data-place='eggs']").click()
    assert re.match(r"Trứng mới\. .*Tổ khỏe: Mỗi lỗ một que trắng", said())
    page.locator("[data-visit] h3 [data-step-go='4']").click()
    page.locator("[data-find='none']:visible").click()
    assert re.search(r"Nghi đã mất chúa\. .*Bước 1: .*Bước 3: .*mở xem lại: ", said())
    for name in ("dead", "laying"):      # two combs that only a finding shows: at the four places an ordinary one takes over
        page.locator("[data-visit] h3 [data-step-go='4']").click()
        page.locator(".fd-picked button").click()
        page.locator(f".fd-finds [data-find='{name}']").click()
        said()
        page.locator("[data-visit] h3 [data-step-go='3']").click()
        assert said().startswith("Nhìn bốn chỗ.") and page.locator("[data-comb][aria-pressed='true']").count() == 1, name
    say.click()
    page.locator("[data-visit] h3 [data-step-go='2']").click()
    assert not said()
    page.wait_for_function(f"{height} < 72")


def test_the_sheet_for_the_helpers_goes_out_as_a_picture(visitor):
    """Few keepers have a printer; what goes round in a chat is a picture. Where the phone cannot pass it on by itself, it is saved."""
    page = visitor((1366, 768))
    with page.expect_download() as got:
        page.locator("[data-sheet-share]").click()
    assert got.value.suggested_filename == "to-huong-dan-nghe-to.jpg"
    expect(page.locator("[data-share-msg]")).to_contain_text("Mở Zalo")


def test_a_sign_is_known_by_its_picture(visitor):
    """What he may find, a picture on each button; the one he chose stays beside its sheet, and the comb above shows the same thing."""
    page = visitor()
    page.locator("[data-visit] [data-step-go='4']:visible").first.click()
    names = page.locator(".fd-finds [data-find]").evaluate_all("(all) => all.map((b) => b.dataset.find)")
    assert len(names) == 8
    for name in names:
        page.locator(f".fd-finds [data-find='{name}'] img").scroll_into_view_if_needed()
    page.wait_for_function("[...document.querySelectorAll('.fd-finds img')].every((i) => i.complete && i.naturalWidth === 400)")
    shows = {}
    for name in names:
        page.locator(f".fd-finds [data-find='{name}']").click()
        assert f"/find-{name}.webp" in page.locator(".fd-picked img").get_attribute("src")
        shows[name] = re.search(r"comb-(\w+)", page.locator(".fd-visit__still").get_attribute("src"))[1]
        page.locator(".fd-picked button").click()
    assert shows == {"queen": "ok", "none": "lost", "cells": "lost", "laying": "laying", "brood": "sick", "mite": "mite", "dead": "dead", "empty": "empty"}
    if ENGINE != "webkit":
        return   # the others draw by processor here: whether they show the hive in 3D is theirs to say
    page.locator(".fd-finds [data-find='mite']").click()
    assert page.locator(".fd-verdict .fd-do").first.is_disabled()    # without 3D the picture stays a picture, with no button on it


def test_the_day_is_read_aloud_as_it_stands_on_the_page(visitor):
    """The same hives in the same order, on the list and on the round, and every instruction once; never "no need to open" of a hive whose day has come."""
    page = visitor(extra=VOICE)
    page.locator("[data-farm='own']").click()
    page.locator("[data-trial-on]").click()
    shown = lambda: page.locator("[data-today-rows] .fd-row__name b").all_inner_texts()  # noqa: E731

    def said() -> str:
        page.locator("[data-today-say]").click()
        return page.evaluate("window.said.splice(0).join(' ')")

    words = said()
    assert words.startswith(page.locator("[data-today-sum]").inner_text())
    assert re.findall(r"(Tổ \d+), Khu", words) == shown() and len(shown()) == 6
    assert words.count("Tìm ong chúa, trứng mới, mũ chúa.") == 1 and "Chưa cần mở" not in words and "đủ bản ghi" not in words
    assert re.search(r"Mở lần cuối ngày \d+ tháng \d+, \d+ giờ \d+: ", words)      # not "25/12 08:20", which a voice reads as it likes
    page.locator("[data-today-walk]").click()
    words = said()
    assert words.startswith("Lượt đi: 4 tổ") and "Bắt đầu lúc 8 giờ 30. Mang theo " in words
    assert re.findall(r"(Tổ \d+), khoảng \d+ giờ", words) == shown() and len(shown()) == 4


def walk_through(page) -> list[dict]:
    """Every hive of the yard on show, opened one after the other: its title, the days of its two sounds and what the panel says of it."""
    page.wait_for_function("document.querySelectorAll('[data-today] [data-visit-go]').length > 11")
    return page.evaluate("""async () => {
      const box = document.querySelector('[data-visit]'), text = (q) => box.querySelector(q)?.innerText.trim() || '', out = [];
      const ids = new Set([...document.querySelectorAll('[data-today] [data-visit-go]')].map((b) => b.dataset.visitGo));
      for (const id of ids) {
        document.querySelector(`[data-today] [data-visit-go="${CSS.escape(id)}"]`).click();
        await new Promise((done) => setTimeout(done, 40));
        out.push({ id, title: text('[data-visit-who] span'),
                   well: text("[data-voice='well'] span"), now: text("[data-voice='now'] span"), why: box.querySelector('[data-visit-why]').textContent });
      }
      return out;
    }""")


@pytest.mark.parametrize("farm", ["sample", "own"])
def test_a_healthy_sound_is_never_dated_after_the_alarm(visitor, farm):
    """Some hives have only one healthy recording that is not the one on show, and it is of a later day: it is heard, without a day. While a hive is being learned it has none."""
    page = visitor()
    if farm == "own":
        page.locator("[data-farm='own']").click()
        page.locator("[data-trial-on]").click()
    at = lambda said: datetime.strptime(f"2000/{said}", "%Y/%d/%m %H:%M")  # noqa: E731
    seen = walk_through(page)
    assert len(seen) == (12 if farm == "own" else 29)
    for hive in seen:
        assert hive["now"], hive
        if hive["well"] not in ("", "hôm khác"):
            before, then = at(hive["well"]), at(hive["now"])
            assert before < then or before.month - then.month > 6, hive     # over the turn of the year
    assert any(hive["well"] == "hôm khác" for hive in seen)


def test_a_hive_is_spoken_of_in_one_way(visitor):
    """What the list says of a hive, the panel that opens it says too: whoever has seen queen cells yesterday is not told to open the hive today,
    and a hive whose day has come is not one that need not be opened, whatever their lamps."""
    page = visitor(extra="navigator.clipboard.writeText = async (text) => { window.sent = text; };")
    page.locator("[data-farm='own']").click()
    page.locator("[data-trial-on]").click()
    said = {}
    for hive in walk_through(page):
        said.setdefault(hive["title"], []).append(hive["why"])
    assert {k: len(v) for k, v in said.items()} == {"Ong chúa có vấn đề": 3, "Tiếng hơi lạ": 1, "Tới hẹn xem lại": 1, "Chờ ngày hẹn": 1, "Chưa cần mở": 5, "Ghi tiếng hôm nay": 1}
    due, wait = said["Tới hẹn xem lại"][0], said["Chờ ngày hẹn"][0]
    assert "không thấy chúa" in due and "Hẹn hôm nay, mở ra xem: Trên cầu đã đánh dấu" in due and "Chưa cần mở" not in due
    assert "có mũ chúa" in wait and "Khoan mở lại. Hẹn " in wait and "Mở tổ hôm nay" not in wait
    assert all("Mở tổ hôm nay hoặc ngày mai" in why for why in said["Ong chúa có vấn đề"])
    page.click("[data-today-send]")                                  # the message to somebody else is one walk through the yard: the same hives, in the order of the round
    page.wait_for_function("window.sent")
    walk = re.findall(r"^\d+\. (Tổ \d+), khu [A-Z]: (TỚI HẸN XEM LẠI|\d+ (?:giờ|ngày) nay)", page.evaluate("window.sent"), re.M)
    page.click("[data-today-walk]")
    assert [n for n, _ in walk] == page.locator("[data-today-rows] .fd-row__name b").all_inner_texts() and dict(walk)["Tổ 8"] == "TỚI HẸN XEM LẠI"
    page.click("[data-today-walk]")
    for hive, title, how in (("thu:8", "Tới hẹn xem lại", "Hẹn hôm nay, mở ra xem: Trên cầu"), ("thu:4", "Chờ ngày hẹn", "Khoan mở lại. Hẹn ")):      # and so does its own notebook
        page.evaluate("(id) => document.querySelector(`[data-open-book='${id}']`).click()", hive)
        expect(page.locator("[data-one-say]")).to_contain_text(title)
        expect(page.locator("[data-one-say]")).to_contain_text(how)
        expect(page.locator("#so-to")).to_contain_text(re.compile(r"mở ra xem: |Hẹn \d+/\d+: "))


def notebook(name: str, now: datetime = NOW, older: int = 0, gone: str = "", dull: str = "") -> tuple[dict, dict]:
    """Three real hives as a saved notebook whose last recording is an hour old, and the lamp that Python gives each of them.
    ``older``: days by which their healthy sound is moved back. ``gone``: a hive whose bees have left six recordings ago; ``dull``: one
    that is as loud as ever, but for two days nobody has heard bees in it."""
    from beehive.station import lamp_of

    hives, lamps = {}, {}
    real = {h["id"]: h for h in json.loads((STATIC / "data" / "hives.json").read_text(encoding="utf-8"))["hives"]}
    for key, (id, last) in {"Khu A/Tổ 1": ("S1", "2022-07-10"), "Khu A/Tổ 2": ("S4", "2022-06-27"), "Khu B/Tổ 3": ("S3", "2022-06-10")}.items():
        h = real[id]
        end = next(i for i, t in enumerate(h["t"]) if t >= last)
        shift = now - timedelta(hours=1) - datetime.fromisoformat(h["t"][end])
        entries = [{"t": (datetime.fromisoformat(t) + shift - timedelta(days=older * m)).isoformat(timespec="minutes"), "mark": bool(m), "file": "", "score_raw": z}
                   for t, m, z in list(zip(h["t"], h["baseline"], h["hourly"]))[: end + 1]]
        for i, e in enumerate(reversed(entries)):
            left = key == gone and i < 6
            e["loud"] = -46.0 if left else -30.0 - i % 3
            if (left and i % 2) or (key == dull and e["t"] > (now - timedelta(days=2)).isoformat(timespec="minutes")):
                e |= {"score_raw": None, "status": "nobee"}
        hives[key], lamps[key] = {"id": id, "entries": entries, "checks": []}, lamp_of(entries, RULES, now)
    return {"app": "Nghe Tổ", "form": 1, "made": now.isoformat(timespec="minutes"), "model": name, "hives": hives}, lamps


def open_notebook(page, tmp_path, older: int = 0, checks: dict | None = None, **kind) -> dict:
    """``checks``: what the keeper wrote at the last opening of every hive under a red lamp."""
    book, lamps = notebook("thử", older=older, **kind)
    for key, lamp in lamps.items():
        book["hives"][key]["checks"] = [checks] if checks and lamp["lamp"] == "alarm" else []
    (tmp_path / "so-trai-thu.json").write_text(json.dumps(book, ensure_ascii=False), encoding="utf-8")
    page.click("[data-farm='own']")
    with page.expect_file_chooser() as chooser:
        page.locator("[data-book-open]:visible").click()
    chooser.value.set_files(tmp_path / "so-trai-thu.json")
    expect(page.locator("[data-today-msg]")).to_contain_text("Đã mở sổ")
    return lamps


def odd_yard(seed: int, hives: int = 80) -> dict:
    """A yard whose notebooks are of every shape that a year of use may leave behind: no healthy sound or half of one, gaps, silence, a wrong clock,
    openings in any order of colours and findings, names with quotes and brackets in them. The same every time."""
    r, out = random.Random(seed), {}
    for k in range(hives):
        n, well = r.choice((0, 1, 3, 9, 30, 60)), r.choice((0, 0, 1, 3, 5, 6, 12, 12, 13))
        end = NOW - timedelta(hours=r.choice((0, 1, 5, 30, 400, 3000, -40)))
        times = sorted(end - timedelta(hours=h) for h in r.sample(range(n * 2 + 1), n))
        entries = [{"t": t.isoformat(timespec="minutes"), "mark": i < well, "file": r.choice(("", f"t{i}.wav")), "score_raw": None if r.random() < 0.1 else round(r.gauss(-0.6, 0.5), 3),
                    **({"loud": round(r.uniform(-70, -20), 1)} if r.random() < 0.7 else {}), **({"status": "nobee"} if r.random() < 0.1 else {})} for i, t in enumerate(times)]
        checks = []
        back = r.choice((80, 2000))   # hours: openings of this week, or of months
        for t in sorted(NOW - timedelta(hours=r.randrange(-30, back)) for _ in range(r.choice((0, 1, 2, 3, 6, 9)))):
            checks.append({"t": t.isoformat(timespec="minutes"), "found": r.choice(("queen", "queen", "none", "cells", "laying", "brood", "mite", "dead", "empty", "unsure")),
                           "st": r.choice(("alarm", "alarm", "watch", "ok", "none", "hush")), "score": r.choice((None, 0.31)),
                           **({"way": r.randrange(3), "again": (t + timedelta(days=r.randrange(1, 30))).date().isoformat(), "ask": "Còn trứng mới không?"} if r.random() < 0.5 else {}),
                           **({"pick": 1} if r.random() < 0.1 else {})})
        for _ in range(r.choice((0, 0, 1, 1, 2, 3))):   # and what else is done to a hive in a year
            what, t = r.choice(list(WORKS)), NOW - timedelta(hours=r.choice((1, 5, 20, 23.5, 25, 60, 100, 300)))
            checks.append({"t": t.isoformat(timespec="minutes"), "found": what, "st": r.choice(("alarm", "watch", "ok", "none", "hush")), "score": None,
                           **({"way": 0, "again": (t + timedelta(days=WORKS[what].days)).date().isoformat(), "ask": WORKS[what].ask} if WORKS[what].days else {})})
        if r.random() < 0.25:
            checks.append({"t": (NOW - timedelta(hours=r.choice((2, 10, 30, 90, 200)))).isoformat(timespec="minutes"), "found": "queen", "st": "none", "score": None, "well": 1})
        checks.sort(key=lambda c: c["t"])
        name = f"Tổ {k + 1}" + r.choice(("", "", "", ' "<b>đen<b>" & \'bạn\'', " cạnh gốc xoài thứ hai bên bờ ao phía sau nhà"))
        out[r.choice(("", "Khu A/", "Khu B/", "Khu <i>Đồi</i>/")) + name] = {"entries": entries, "checks": checks, **({"bee": "noi"} if r.random() < 0.15 else {})}
    return {"app": "Nghe Tổ", "form": 1, "made": NOW.isoformat(timespec="minutes"), "model": "thử", "hives": out}


@pytest.mark.parametrize("seed", range(3))
def test_no_notebook_breaks_the_page(visitor, tmp_path, seed):
    """Every hive of an odd yard can be looked at, and visited, and the round of the day can be laid out; the visitor sees to it that nothing failed on the way."""
    book, page = odd_yard(seed), visitor((1366, 768))
    (tmp_path / "so-trai-la.json").write_text(json.dumps(book, ensure_ascii=False), encoding="utf-8")
    page.click("[data-farm='own']")
    with page.expect_file_chooser() as chooser:
        page.locator("[data-book-open]:visible").click()
    chooser.value.set_files(tmp_path / "so-trai-la.json")
    expect(page.locator("[data-today-msg]")).to_contain_text("Đã mở sổ")
    left = page.evaluate("""async () => {
      const pick = document.querySelector('#hv-hive'), out = [], rest = () => new Promise((ok) => setTimeout(ok, 30));
      const all = [...pick.options].filter((o) => o.textContent.includes('Tổ ') && !o.disabled).map((o) => [o.value, o.textContent.trim()]);
      for (const [value, name] of all) {
        pick.value = value;
        pick.dispatchEvent(new Event('change', { bubbles: true }));
        await rest();
        const day = document.querySelector('[data-lampday]').textContent;
        if (!day.includes(name) || /undefined|NaN|\\[object/.test(day)) out.push(name + ': ' + day.slice(0, 160));
      }
      const main = document.querySelector('main').innerText;
      return [all.length, out, (main.match(/.{0,40}(undefined|NaN|\\[object).{0,40}/g) || []).slice(0, 5), document.querySelectorAll('main b b').length];
    }""")
    assert left[0] == len(book["hives"]) + 4 and not left[1] and not left[2], left   # and the four of the example
    assert page.locator("[data-lampday] b b, [data-today-rows] b b, [data-today-rows] i i").count() == 0   # a name is never read as markup
    gone_wrong = page.evaluate("""async () => {
      const out = [], rest = () => new Promise((ok) => setTimeout(ok, 30)), odd = /undefined|NaN|\\[object/, n = document.querySelectorAll('[data-today-rows] [data-visit-go]').length;
      for (let i = 0; i < n; i++) {
        document.querySelectorAll('[data-today-rows] [data-visit-go]')[i].click();
        for (const step of ['1', '3', '4']) {
          await rest();
          document.querySelector(`[data-visit] h3 [data-step-go='${step}']`)?.click();
          const said = document.querySelector('[data-visit]').innerText;
          if (odd.test(said) || said.length < 40) out.push([i, step, said.slice(0, 120)]);
        }
      }
      return [n, out];
    }""")
    assert gone_wrong[0] >= 20 and not gone_wrong[1], gone_wrong
    page.get_by_role("button", name="Xếp lượt đi").first.click()
    expect(page.locator("[data-today-sum]")).to_contain_text("Lượt đi:")


def test_the_page_lights_the_lamps_that_python_lights(visitor, tmp_path):
    pytest.importorskip("numpy")
    page = visitor((1366, 768))
    lamps = open_notebook(page, tmp_path)
    assert {s["lamp"] for s in lamps.values()} == {"alarm", "ok"}
    shown = page.evaluate("""async () => {
      const D = JSON.parse(document.querySelector('#hv-data').textContent), E = await import(new URL(D.files.engine, document.baseURI)), B = await import(new URL(D.files.book, document.baseURI));
      return (await B.load()).hives.map((h) => { const v = E.monitor(h.entries, D.rules); return [`${h.zone}/${h.name}`, v.status, v.score, v.recordings]; });
    }""")
    name = {"alarm": "alarm", "ok": "queenright", "watch": "watch"}
    assert sorted(map(tuple, shown)) == sorted((k, name[s["lamp"]], s["score"], s["recordings"]) for k, s in lamps.items())
    rows = [" ".join(r.split()) for r in page.locator("[data-today-rows] > li").all_inner_texts()]
    for key, lamp in lamps.items():
        mine = [r for r in rows if key.split("/")[1] in r and "Mở ra xem" in r]
        assert len(mine) == (lamp["lamp"] == "alarm")
        assert all(lamp["why"].split(" so với")[0] in r for r in mine)   # and why, in the station's own words


def test_page_and_station_judge_odd_yards_alike(visitor):
    """960 hives of every shape: the page and the station give each the same verdict, the same score, the same counts and the same doubt."""
    pytest.importorskip("numpy")
    from beehive.inference import monitor

    page = visitor((1366, 768))
    for seed in range(12):
        hives = odd_yard(seed)["hives"]
        seen = page.evaluate("""async (hives) => {
          const D = JSON.parse(document.querySelector('#hv-data').textContent), { monitor } = await import(new URL(D.files.engine, document.baseURI));
          return Object.fromEntries(Object.entries(hives).map(([key, h]) => { const v = monitor(h.entries, D.rules); return [key, [v.status, v.recordings, v.mark_recordings, v.confident, v.series.length, v.score]]; }));
        }""", hives)
        for key, h in hives.items():
            v = monitor(h["entries"], RULES)
            assert seen[key][:5] == [v["status"], v["recordings"], v["mark_recordings"], v["confident"], len(v["series"])], (seed, key)
            assert seen[key][5] == (v["score"] if v["score"] is None else pytest.approx(v["score"], abs=1.01e-4)), (seed, key)


def test_page_and_station_put_every_hive_into_the_same_group(visitor, tmp_path):
    """480 hives of every shape, with openings, moves, honey and new queens in any order: whatever is asked of a hive in the station's morning letter is
    asked in the list on the page, in the same group. The recordings are marked as the station hands them to the page."""
    pytest.importorskip("numpy")
    from beehive import openings
    from beehive.station import BOOK, Station, lamp_of, lately

    groups = {"Tổ gần như im tiếng": "hush", "Tới hẹn xem lại": "due", "Ong chúa có vấn đề": "alarm", "Máy không nghe được tổ": "deaf", "Tiếng hơi lạ": "watch", "Chờ ngày hẹn": "wait", "vừa bị xáo động, đèn nghỉ một ngày": "rest",
              "chưa đủ bản ghi": "none", "ong nội, mở theo lịch": "native", "chưa cần mở": "ok"}
    for seed in range(6):
        book, there, yard = odd_yard(seed), {}, tmp_path / f"trai{seed}"
        for key, h in book["hives"].items():
            them = h["checks"] = [c for c in map(openings.opening, h["checks"]) if c]
            counted = [e for e in openings.counted(h["entries"], them) if e["score_raw"] is not None or e.get("status") == "nobee"]
            h["entries"] = [{k: v for k, v in e.items() if k != "box"} for e in counted]
            now = [e for e in h["entries"] if openings.renewed(them)[0] <= e["t"] <= (NOW + timedelta(hours=24)).isoformat(timespec="minutes")]
            there[key] = {"entries": [], "now": lamp_of(lately(now), RULES, NOW, native=h.get("bee") == "noi", them=them)}
        yard.mkdir()
        (yard / BOOK).write_text(json.dumps({"hives": there}, default=str), encoding="utf-8")
        (yard / openings.FILE).write_text(json.dumps({k: h["checks"] for k, h in book["hives"].items() if h["checks"]}), encoding="utf-8")
        station = {key: group for group, keys in Station(yard, SimpleNamespace(card={"rules": RULES}), now=lambda: NOW).today().items() for key in keys}

        page = visitor((1366, 768))
        (tmp_path / "so-trai-la.json").write_text(json.dumps(book, ensure_ascii=False), encoding="utf-8")
        page.click("[data-farm='own']")
        with page.expect_file_chooser() as chooser:
            page.locator("[data-book-open]:visible").click()
        chooser.value.set_files(tmp_path / "so-trai-la.json")
        expect(page.locator("[data-today-msg]")).to_contain_text("Đã mở sổ")
        page.wait_for_timeout(200)
        seen = page.evaluate("""async () => {
          const D = JSON.parse(document.querySelector('#hv-data').textContent), B = await import(new URL(D.files.book, document.baseURI)), out = {};
          let group = '';
          for (const li of document.querySelectorAll('[data-today-rows] > li'))
            if (li.classList.contains('fd-group')) group = li.firstChild.textContent.split(':')[0].trim();
            else if (li.dataset.id) out[li.dataset.id] = li.dataset.id in out ? 'twice' : group;
          for (const d of document.querySelectorAll('[data-today-rest] details:not([data-regular])')) {
            const said = d.querySelector('summary').textContent.replace(/^\\d+ tổ/, '').trim();
            for (const b of d.querySelectorAll('[data-visit-go]')) out[b.dataset.visitGo] = b.dataset.visitGo in out ? `${out[b.dataset.visitGo]} + ${said}` : said;
          }
          return (await B.load()).hives.map((h) => out[h.id]);
        }""")
        assert len(seen) == len(station) == len(book["hives"])
        for (key, group), words in zip(station.items(), (dict(zip(book["hives"], seen))[k] for k in station)):
            if group == "deaf" and there[key]["now"]["do"] == "không có bản ghi":   # a notebook brought by hand: the card is not here yet. At a station the recorder has stopped
                group = "native" if book["hives"][key].get("bee") else "none"
            assert groups.get(words) == group, (seed, key, words, there[key]["now"]["do"], book["hives"][key]["checks"][-3:])


@pytest.mark.parametrize("size", [(1366, 768), (390, 844)], ids=["máy tính", "điện thoại"])
def test_what_else_was_done_is_written_for_the_whole_yard_at_once(visitor, tmp_path, size):
    """Honey taken from every hive: their lamps rest for a day, then are what they were. The yard moved: the old healthy sound is given up, three days later
    the page calls; the queen is seen, one press begins the new healthy sound, and the first twelve recordings of the next card are it."""
    pytest.importorskip("numpy")
    page = visitor(size)
    lamps = open_notebook(page, tmp_path)
    red, total, rows = sum(s["lamp"] == "alarm" for s in lamps.values()), page.locator("[data-today-sum]"), page.locator("[data-today-rows]")
    kept = lambda: page.evaluate("""async () => { const D = JSON.parse(document.querySelector('#hv-data').textContent), B = await import(new URL(D.files.book, document.baseURI));
      return (await B.load()).hives.map((h) => [h.checks.at(-1), h.entries.filter((e) => e.mark).length]); }""")   # noqa: E731
    before = [n for _, n in kept()]

    def work(what: str, says: str) -> None:
        page.locator("[data-card-go='work']:visible").first.click()
        page.click(f"[data-work='{what}']")
        expect(page.locator("[data-work-go]")).to_be_in_viewport()
        expect(page.locator("[data-work-go]")).to_have_text(says)
        page.click("[data-work-go]")
        page.locator(".fd-card__do [data-card-close]").click()

    expect(total).to_contain_text(f"{red} tổ kêu khác lúc khỏe")
    work("honey", "Ghi cho 3 tổ")
    expect(total).to_have_text("3 tổ vừa bị xáo động, đèn nghỉ một ngày.")
    expect(rows).not_to_contain_text("Mở ra xem")
    assert [(c["found"], "again" in c, n) for c, n in kept()] == [("honey", False, n) for n in before]     # the healthy sound stays
    set_clock(page, NOW + timedelta(hours=25))
    page.reload()
    expect(total).to_contain_text(f"{red} tổ kêu khác lúc khỏe")

    work("moved", "Thôi dùng tiếng khỏe cũ, ghi cho 3 tổ")
    expect(total).to_have_text("3 tổ chờ ngày hẹn.")
    day = (NOW + timedelta(hours=25, days=WORKS["moved"].days)).date()
    assert [(c["found"], c["again"], n) for c, n in kept()] == [("moved", day.isoformat(), 0)] * 3
    set_clock(page, NOW + timedelta(hours=25, days=WORKS["moved"].days))
    page.reload()
    expect(total).to_have_text("3 tổ tới hẹn xem lại.")
    rows.locator("[data-visit-go]").first.click()
    found = page.locator("[data-visit-found]")
    expect(found).to_contain_text(WORKS["moved"].ask)
    found.locator("[data-answer='0']").click()
    expect(found).to_contain_text("Ong chúa còn, tổ yên.")                                                # no lamp had called: nothing is said of a wrong call
    found.locator("[data-find-save][data-well]").click()
    expect(found).to_contain_text("Đã lưu. Đậy nắp, để yên.")
    c, n = next(x for x in kept() if x[0]["found"] == "queen")
    assert (c["well"], c.get("again"), n) == (1, None, 0)
    day = page.locator("[data-lampday]")
    day.scroll_into_view_if_needed()
    expect(day).to_contain_text("đã có 0 trong 12 bản")
    if size[0] < 900:
        return
    opened = NOW + timedelta(hours=25, days=WORKS["moved"].days)
    folder = tmp_path / "the nho" / "Khu A" / "To 1"
    folder.mkdir(parents=True)
    for minutes in (30, *(70 + 60 * k for k in range(20))):   # one while the bees were still upset, then one an hour
        shutil.copy(STATIC / "samples" / "s4-queenright0-1.ogg", folder / f"{opened + timedelta(minutes=minutes):%Y%m%d_%H%M%S}.ogg")
    set_clock(page, opened + timedelta(hours=21))
    put_in(page, tmp_path / "the nho")
    heard(page)
    expect(day).to_contain_text("Tiếng lúc khỏe12 bản, đủ rồi")
    expect(day).to_contain_text("Bản ghi 24 giờ cuối8 bản")
    expect(page.locator("[data-today-rest]")).to_contain_text("1 tổ chưa cần mở")


@pytest.mark.parametrize("lamp_then, days, says", [("alarm", 27, "chờ ngày hẹn"), ("ok", 27, "cần mở ra xem"), ("alarm", 0, "tới hẹn xem lại")],
                         ids=["đã mở, chưa tới ngày", "đèn đỏ sau lần mở", "tới ngày"])
def test_a_hive_that_waits_for_its_day_is_not_called_every_morning(visitor, tmp_path, lamp_then, days, says):
    """Opened yesterday for its red lamp, queen cells found, to be left alone for four weeks: nobody is sent there before that day, and on that
    day somebody is. A lamp that has turned red since the opening is news, and calls all the same."""
    page = visitor((1366, 768), extra="navigator.clipboard.writeText = async (text) => { window.sent = text; };")
    day = NOW + timedelta(days=days)
    lamps = open_notebook(page, tmp_path, checks={"t": f"{NOW - timedelta(days=1):%Y-%m-%dT%H:%M}", "found": "cells", "st": lamp_then, "way": 0,
                                                  "again": f"{day:%Y-%m-%d}", "ask": "tìm trứng mới"})
    red, quiet = sum(s["lamp"] == "alarm" for s in lamps.values()), says == "chờ ngày hẹn"
    expect(page.locator("[data-today-sum]")).to_contain_text(f"{red} tổ")
    expect(page.locator("[data-today-sum]")).to_contain_text(says)
    expect(page.locator(".fd-mine b")).to_contain_text(says)             # the first line of the page says the same
    assert page.title().startswith("(") != quiet
    assert page.locator("[data-today-rows] [data-visit-go]", has_text="Mở ra xem").count() == (0 if quiet else red)
    assert page.locator("[data-today-rows] [data-wait]").count() == (red if quiet else 0)
    expect(page.locator("[data-today-walk]")).to_be_visible(visible=not quiet)     # no round for a day on which nothing is to be opened
    page.click("[data-today-send]")
    page.wait_for_function("window.sent")
    sent = page.evaluate("window.sent")
    assert ("MỞ TỔ hôm nay" in sent, "CHỜ NGÀY HẸN" in sent, "TỚI HẸN XEM LẠI" in sent) == (says == "cần mở ra xem", quiet, says == "tới hẹn xem lại")


@pytest.mark.parametrize("size", [(1366, 768), (390, 844)], ids=["máy tính", "điện thoại"])
def test_a_hive_whose_bees_have_left_is_called_first_and_for_that_reason(visitor, tmp_path, size):
    """The recorder goes on, the hum is gone: the page says so before anything else, sends the keeper to look, shows him an empty comb and the
    sheet for it, and leaves the hive alone once he has written down what he found. A hive in which nothing clear is heard shows no old colour."""
    pytest.importorskip("numpy")
    page = visitor(size, extra="navigator.clipboard.writeText = async (text) => { window.sent = text; };")
    lamps = open_notebook(page, tmp_path, gone="Khu B/Tổ 3", dull="Khu A/Tổ 1")
    assert lamps["Khu B/Tổ 3"]["hush"] and lamps["Khu A/Tổ 2"]["lamp"] == "alarm" and lamps["Khu A/Tổ 1"]["blind"]
    rows, day, silent = page.locator("[data-today-rows]"), page.locator(".fd-mine"), lamps["Khu B/Tổ 3"]["why"]
    text = lambda: " ".join(rows.inner_text().split())  # noqa: E731
    expect(day).to_contain_text("1 tổ gần như im tiếng, ra xem ngay. 1 tổ kêu khác lúc khỏe, cần mở ra xem.")
    assert "5 giờ nay tiếng ong chưa bằng một phần mười lúc khỏe" in silent
    assert text().index("Tổ gần như im tiếng: 1 tổ") < text().index(silent) < text().index("Ong chúa có vấn đề: 1 tổ")
    page.click("[data-today-send]")
    page.wait_for_function("window.sent")
    sent = page.evaluate("window.sent")
    assert f"RA XEM NGAY HÔM NAY, tổ gần như im tiếng:\n- Tổ 3, khu B: {silent}" in sent
    assert "MÁY KHÔNG NGHE ĐƯỢC TỔ, ra xem cửa tổ rồi xem máy ghi:\n- Tổ 1, khu A: máy vẫn ghi, mà từ" in sent and "Chưa đủ bản ghi" not in sent
    rows.locator("li", has_text="tiếng ong chưa bằng").locator("[data-visit-go]").click()
    why = page.locator("[data-visit-why]")
    for words in ("chưa bằng một phần mười", "Đàn đã bỏ đi hoặc đã chết", "chưa đo được"):
        expect(why).to_contain_text(words)
    expect(why.locator("> p").first).to_be_visible()
    assert "chúa" not in why.inner_text()
    page.locator("[data-visit] h3 [data-step-go='3']").click()
    expect(page.locator("[data-comb='empty']")).to_have_attribute("aria-pressed", "true")
    page.locator("[data-visit] h3 [data-step-go='4']").click()
    page.locator("[data-find='empty']:visible").click()
    page.locator("[data-way='1']").click()
    page.locator("[data-find-save]").click()
    expect(page.locator("[data-visit-found]")).to_contain_text("Đã lưu")
    expect(rows).to_contain_text("Chờ ngày hẹn: 1 tổ")
    expect(day).not_to_contain_text("gần như im tiếng")
    kept = page.evaluate("""async () => { const D = JSON.parse(document.querySelector('#hv-data').textContent), B = await import(new URL(D.files.book, document.baseURI));
      return (await B.load()).hives.find((h) => h.name === 'Tổ 3').checks.at(-1); }""")
    assert (kept["found"], kept["st"], kept["way"]) == ("empty", "hush", 1)
    # the machine does not hear the third one: no lamp, and still a hive to go and see, not one of those that wait for more recordings
    expect(page.locator("[data-today-sum]")).to_contain_text("1 tổ máy không nghe được, ra xem.")
    assert text().index("Ong chúa có vấn đề: 1 tổ") < text().index("Máy không nghe được tổ: 1 tổ") and lamps["Khu A/Tổ 1"]["why"] in text()
    expect(page.locator("[data-zone]", has_text="Khu A")).to_have_attribute("data-st", "alarm")
    expect(page.locator(".fd-plan [data-st='watch']", has_text="1")).to_have_count(1)
    rows.locator("li", has_text="không bản nào nghe rõ").locator("[data-visit-go]").click()
    expect(why).to_contain_text("không bản nào nghe rõ tiếng ong")
    expect(why).to_contain_text("Ra xem ong còn ra vào cửa tổ không")


@pytest.mark.parametrize("size", [(1366, 768), (390, 844)], ids=["máy tính", "điện thoại"])
def test_a_keeper_of_native_bees_gets_no_lamp_but_all_the_rest(visitor, tmp_path, size):
    """He says at the set-up which bees he keeps. No lamp is lit for them, whatever the model says; the page tells why, counts the days to the
    next opening, calls when a hive falls silent, and the sheets say what is different. Set back to the western bee, the lamps are there again."""
    pytest.importorskip("numpy")
    page = visitor(size, extra="navigator.clipboard.writeText = async (text) => { window.sent = text; };")
    page.click("[data-farm='own']")
    page.locator("[data-card-go='setup']:visible").first.click()
    page.locator("[data-setup-bee]").select_option("noi")
    expect(page.locator("[data-setup-native]")).to_be_visible()
    page.locator("[data-setup-go]").click()
    bees = """async () => { const D = JSON.parse(document.querySelector('#hv-data').textContent), B = await import(new URL(D.files.book, document.baseURI)); return (await B.load()).hives.map((h) => h.bee); }"""
    page.wait_for_function(f"({bees})().then((all) => all.length === 16 && all.every((b) => b === 'noi'))")
    page = visitor(size, extra="navigator.clipboard.writeText = async (text) => { window.sent = text; };")
    lamps = open_notebook(page, tmp_path, gone="Khu B/Tổ 3")
    assert lamps["Khu A/Tổ 2"]["lamp"] == "alarm" and lamps["Khu B/Tổ 3"]["hush"]
    day, rows, rest = page.locator(".fd-mine"), page.locator("[data-today-rows]"), page.locator("[data-today-rest]")
    expect(day).to_contain_text("1 tổ kêu khác lúc khỏe")
    form = page.locator("[data-book] [data-view-btn='list']")          # a phone shows the notebook in two leaves
    if form.is_visible():
        form.click()
    for name in ("Tổ 1", "Tổ 2", "Tổ 3"):
        page.locator("#hv-hive").select_option(label=name)
        page.locator("[data-bee-in]").select_option("noi")
        expect(page.locator("[data-bee-hint]")).to_be_visible()
    expect(day).to_contain_text("1 tổ gần như im tiếng, ra xem ngay.")
    expect(day).not_to_contain_text("kêu khác")
    expect(page.locator("[data-board-key]")).to_contain_text("Ong nội không có đèn")
    assert rows.locator(".fd-row").count() == 1
    expect(rest).to_contain_text("2 tổ ong nội, mở theo lịch")
    expect(rest).not_to_contain_text("chưa đủ bản ghi")
    rest.locator("[data-regular] summary").click()
    expect(rest.locator("[data-every]")).to_have_value("7")
    page.click("[data-today-send]")
    page.wait_for_function("window.sent")
    sent = page.evaluate("window.sent")
    assert "Ong nội, mở theo lịch: Tổ 1, Tổ 2." in sent and "nghi ong chúa" not in sent and "RA XEM NGAY HÔM NAY" in sent
    rest.locator("summary", has_text="ong nội").click()
    rest.locator("details", has_text="ong nội, mở theo lịch").locator("[data-visit-go]", has_text="Tổ 2").click()
    expect(page.locator("[data-visit-why]")).to_contain_text("máy không thắp đèn cho tổ này")
    page.locator("[data-visit] h3 [data-step-go='4']").click()
    for found in ("none", "cells", "laying", "brood", "mite", "dead", "empty"):
        page.locator(f"[data-find='{found}']:visible").click()
        expect(page.locator(".fd-native a").first).to_have_attribute("href", re.compile("^https://"))
        page.locator("[data-find='" + found + "']", has_text="Đổi").click()
    if form.is_visible():
        form.click()
    page.locator("#hv-hive").select_option(label="Tổ 2")
    page.locator("[data-bee-in]").select_option("")
    expect(day).to_contain_text("1 tổ kêu khác lúc khỏe")


@pytest.mark.parametrize("size", [(1366, 768), (390, 844), (320, 568)], ids=["máy tính", "điện thoại", "điện thoại nhỏ"])
def test_a_keeper_with_hives_of_his_own_meets_his_day_first(visitor, tmp_path, size):
    """He opens the page again: which hives, and where, stands above everything else, in the words of the list below. A newcomer never sees that line."""
    page = visitor(size, extra="navigator.setAppBadge = async (n) => { window.badge = n; }; navigator.clearAppBadge = async () => { window.badge = 0; };")
    line, name = page.locator(".fd-mine"), page.title()
    expect(line).to_be_hidden()
    lamps = open_notebook(page, tmp_path)
    red = sum(s["lamp"] == "alarm" for s in lamps.values())
    assert red and (page.title(), page.evaluate("window.badge")) == (f"({red}) {name}", red)     # on the tab, and on the icon of the home screen
    page.evaluate("localStorage.setItem('nghe-to:nang', 'on')")
    for after in ("off", "on"):                                       # the dark ground is looked at second
        page.goto("about:blank")
        page.goto(page.address)
        expect(line).to_contain_text("cần mở ra xem")
        said = words(page, ".fd-mine")
        assert words(page, "[data-today-sum]") in said
        first = words(page, "[data-today-rows] > .fd-row .fd-row__name b")
        assert re.search(r"Tổ \d+", said).group() == first               # the hive named first is the one the list puts first
        for key, s in lamps.items():
            zone, hive = key.split("/")
            assert (hive in said) == (s["lamp"] == "alarm") and (s["lamp"] != "alarm" or zone in said)
        box = line.bounding_box()
        assert page.evaluate("scrollY") == 0 and box["y"] + box["height"] <= size[1] * 0.62      # seen before any scrolling, and the page goes on below it
        seen = page.evaluate(COVERED)
        assert not seen["wide"] and not seen["out"]
        if AXE.is_file():
            page.evaluate(AXE.read_text(encoding="utf-8"))
            assert not page.evaluate("() => axe.run('.fd-mine', { resultTypes: ['violations'] })")["violations"]
        page.evaluate("(to) => localStorage.setItem('nghe-to:nang', to)", after)
    page.locator("[data-farm='sample']").click()                      # the example yard may stand in the list: the line still speaks of his own
    assert said == words(page, ".fd-mine")
    line.locator("a").click()
    expect(page.locator("[data-farm='own']")).to_have_attribute("aria-pressed", "true")
    expect(page.locator("[data-today-rows] > li", has_text="Mở ra xem").first).to_be_in_viewport()


def test_the_browser_itself_lets_nothing_out(engine, address):
    """The page says that no sound leaves the computer. Even code that wanted to send one could not: six roads to another site are shut by the page's own rule, and a strange
    piece of code does not run at all. Two roads no such rule can shut: taking the whole page to another address, which the reader sees, and a call from machine to
    machine (WebRTC). The page's own code uses neither."""
    page = engine.new_context(locale="vi-VN", service_workers="block").new_page()
    page.goto(address)
    until(page, "document.querySelector('[data-today-rows]')?.children.length > 0")
    got, shut = page.evaluate("""async () => {
      const shut = [], far = 'https://example.org/', sound = new Blob([new Uint8Array(64)], { type: 'audio/wav' }), wait = (ms) => new Promise((r) => setTimeout(r, ms));
      document.addEventListener('securitypolicyviolation', (e) => shut.push([e.effectiveDirective.replace(/-(elem|attr)$/, ''), e.disposition]));
      const load = (e, put) => new Promise((yes, no) => { e.onload = yes; e.onerror = no; put(e); });
      const roads = {
        fetch: () => fetch(far, { method: 'POST', body: sound, mode: 'no-cors' }),
        beacon: async () => { navigator.sendBeacon(far, sound); throw 0; },
        socket: () => new Promise((yes, no) => { const s = new WebSocket('wss://example.org/'); s.onopen = yes; s.onerror = no; }),
        picture: () => load(new Image(), (i) => { i.src = far + 'x.png?sound=1'; }),
        script: () => load(document.createElement('script'), (s) => { s.src = far + 'x.js'; document.head.append(s); }),
        form: async () => { const f = document.createElement('form'); f.action = far; f.method = 'post'; document.body.append(f); f.submit(); await wait(60); throw 0; },
        inline: async () => { const s = document.createElement('script'); s.textContent = 'window.ran = 1'; document.head.append(s); await wait(60); if (!window.ran) throw 0; },
      };
      const got = {};
      for (const [k, go] of Object.entries(roads)) {
        const before = shut.length, through = await go().then(() => true, () => false);
        await wait(60);
        got[k] = through || shut.length === before;
      }
      return [got, shut];
    }""")
    page.context.close()
    assert not any(got.values()), (got, shut)   # none got through, and each was stopped by the rule, not by a missing line
    assert {how for _, how in shut} == {"enforce"} and {what for what, _ in shut} == {"connect-src", "img-src", "script-src", "form-action"}, shut
    code = "".join(f.read_text(encoding="utf-8") for f in (ROOT / "web" / "static").rglob("*.js"))
    assert "RTCPeerConnection" not in code
    assert not re.search(r"(?<!layout\()\blocation\s*(\.href)?\s*=[^=]|location\.(assign|replace)\(|window\.open\(", code)   # layout(location = 0) is the language of graphics cards


@pytest.mark.parametrize("size", [(1366, 768), (390, 844)], ids=["máy tính", "điện thoại"])
def test_the_film_comes_when_asked_and_stops_when_closed(visitor, size):
    """Megabytes are fetched only after the press; the film then lies over the page, whole on the screen, and is left by its button, by Escape or by a tap beside it."""
    page, asked = visitor(size), []
    page.on("request", lambda r: "/film/" in r.url and asked.append(r.url.rsplit("/", 1)[1]))
    page.wait_for_timeout(400)
    assert not asked and not page.evaluate("document.querySelector('[data-film] video').poster")
    for leave in (lambda: page.click("[data-film] button"), lambda: page.keyboard.press("Escape"), lambda: page.mouse.click(4, 4)):
        page.click("[data-film-open]")
        page.wait_for_function("document.querySelector('[data-film]').open")
        box = page.evaluate("(() => { const r = document.querySelector('[data-film]').getBoundingClientRect(); return [r.left, r.top, innerWidth - r.right, innerHeight - r.bottom, r.width / innerWidth]; })()")
        assert min(box[:4]) >= 0 and box[4] > 0.7, box
        leave()
        page.wait_for_function("!document.querySelector('[data-film]').open && document.querySelector('[data-film] video').paused")
    page.wait_for_function("(() => { const v = document.querySelector('[data-film] video'); return v.src.startsWith('blob:') || (v.seekable.length && v.seekable.end(0) > 90); })()")   # this server sends no parts of a file, and yet one can skip
    assert "gioi-thieu.jpg" in asked and "gioi-thieu.mp4" in asked, asked


def test_the_seven_minutes_can_be_walked(visitor):
    """docs/xem_trong_7_phut.md on the page itself: every button that it names can be pressed, one after the other."""
    steps = [line.split(" | ")[1] for line in (ROOT / "docs" / "xem_trong_7_phut.md").read_text(encoding="utf-8").split("\n") if re.match(r"\| \d \| ", line)]
    page = visitor((1366, 768))
    for name in [b for step in steps for b in re.findall(r"\*\*([^*]+)\*\*", step)]:
        page.locator("button:visible, a:visible").filter(has_text=re.compile(rf"^\s*\d?\s*{re.escape(name)}")).first.click()
        if name == "Mở tổ, từng động tác":
            page.locator(".fd-moves [data-move='5']").click()
            assert "nắng" in words(page, "[data-visit]")
    expect(page.locator("#tron-duong")).to_be_visible()
    expect(page.locator("#ket-qua-h")).to_be_visible()


@pytest.mark.parametrize("size", [(1366, 768), (390, 844)], ids=["máy tính", "điện thoại"])
def test_a_yard_of_a_hundred_hives_stays_quick(visitor, tmp_path, size):
    """A hundred hives in eight zones, a month of hours each: every lamp stands there, and drawing the list anew, as the page
    does every minute and at every recording that comes in, is not felt."""
    def score(i: int, k: int) -> float:
        lost = 0.5 * min(1, max(0, (k - 660) / 36)) if i % 9 == 3 else 0   # every ninth hive loses its queen two and a half days ago
        return round(0.3 + 0.05 * ((k * 7 + i) % 5 - 2) + lost, 4)

    times = [(NOW - timedelta(hours=720 - k)).isoformat(timespec="minutes") for k in range(720)]
    hives = {f"Khu {'ABCDEFGH'[i * 8 // 100]}/Tổ {i + 1}": {"entries": [{"t": t, "mark": k < 12, "file": "", "score_raw": score(i, k)} for k, t in enumerate(times)], "checks": []}
             for i in range(100)}
    (tmp_path / "so-trai-lon.json").write_text(json.dumps({"app": "Nghe Tổ", "form": 1, "model": "thử", "hives": hives}, ensure_ascii=False), encoding="utf-8")
    page = visitor(size)
    page.click("[data-farm='own']")
    with page.expect_file_chooser() as chooser:
        page.locator("[data-book-open]:visible").click()
    chooser.value.set_files(tmp_path / "so-trai-lon.json")
    expect(page.locator("[data-today-msg]")).to_contain_text("72.000 bản ghi", timeout=20000)
    assert page.locator("[data-today-rows] .fd-row[data-st='alarm']").count() == sum(i % 9 == 3 for i in range(100))
    assert page.locator("[data-today-zones] button").count() == 8
    assert ("Hình vẽ 80 tổ, đủ mọi tổ đỏ và vàng; 20 tổ khác xem ở danh sách." in page.locator("[data-board-key]").inner_text()) == (size[0] < 700)   # nothing is left out unsaid
    took = page.evaluate("() => { const t = performance.now(); for (let i = 0; i < 20; i++) document.dispatchEvent(new Event('nghe-to:book')); return performance.now() - t; }")
    assert took < 2000, f"{took / 20:.0f} ms for one list"   # 190 ms when every hive was worked out anew each time, and a phone is several times slower


def test_what_was_found_stays_and_the_healthy_sound_too(visitor, tmp_path):
    """After an inspection the page keeps the first healthy sound (docs/phan_bien.md, question 28); only another microphone starts again."""
    page = visitor((390, 844))
    open_notebook(page, tmp_path)
    hive = page.locator("[data-today-rows] [data-visit-go]").first.get_attribute("data-visit-go")
    page.locator(f"[data-today-rows] [data-visit-go='{hive}']").click()
    page.locator("[data-visit] h3 [data-step-go='4']").click()
    page.locator("[data-find='queen']:visible").click()
    page.locator("[data-find-save]").click()
    expect(page.locator("[data-visit]")).to_contain_text("Đèn vẫn so với tiếng lúc khỏe ban đầu")
    page.wait_for_timeout(400)
    page.reload()
    page.wait_for_function("document.querySelector('[data-today-rows]')?.children.length > 0")
    page.click("[data-farm='own']")
    page.locator(f"[data-today-rows] [data-wait] [data-open-book='{hive}']").click()   # it stands lower now, among those that wait for their day
    own = page.locator("[data-lampday]")
    expect(own).to_contain_text("thấy chúa hoặc trứng mới")
    expect(own.locator("[data-one-rest] .hv-facts")).to_contain_text("12 bản")
    own.locator("summary").click()
    own.locator("[data-one-micro='ask']").click()
    own.locator("[data-one-micro='yes']").click()
    expect(own.locator("[data-one-rest] .hv-facts")).to_contain_text("0 bản")
    expect(own).to_contain_text("Lấy tiếng lúc khỏe")


def test_the_phone_calls_nobody_before_the_day_agreed(visitor, tmp_path):
    """A new recording of a red hive: the phone says so once. Not while the hive, opened for that very lamp, waits for its day; from that day on again."""
    page = visitor((390, 844))
    open_notebook(page, tmp_path)
    red = page.locator("[data-today-rows] .fd-row[data-st='alarm']").first.get_attribute("data-id")
    told = page.evaluate("""async (id) => { const D = JSON.parse(document.querySelector('#hv-data').textContent), B = await import(new URL(D.files.book, document.baseURI));
      const h = (await B.load()).hives.find((x) => x.id === id), day = (n) => B.localTime(Date.now() + n * 864e5);
      return [null, 27, 0].map((left) => {
        const x = { ...h, told: 'ok', checks: left == null ? [] : [{ t: day(-1), found: 'cells', st: 'alarm', way: 0, again: day(left).slice(0, 10), ask: 'Tìm trứng mới.' }] };
        document.dispatchEvent(new CustomEvent('nghe-to:entry', { detail: { hive: x } }));
        return x.told;
      }); }""", red)
    assert told == ["alarm", "ok", "alarm"]


def test_the_page_counts_the_days_to_the_regular_opening(visitor, tmp_path):
    """A green lamp does not replace it, so the page says whose turn has come, by the keeper's own schedule, and takes them along in the round."""
    page = visitor((1366, 768))
    lamps = open_notebook(page, tmp_path, older=30)
    calm = [k.split("/")[1] for k, s in lamps.items() if s["lamp"] != "alarm"]
    red = len(lamps) - len(calm)
    fold = page.locator("[data-regular]")
    expect(fold.locator("summary")).to_contain_text(f"{len(calm)} tổ tới lịch mở định kỳ")
    fold.locator("summary").click()
    assert sorted(re.match(r"Tổ \d+", w).group() for w in fold.locator(".fd-chip").all_inner_texts()) == calm
    fold.locator("[data-every]").select_option("60")
    expect(fold.locator("summary")).to_contain_text(re.compile(r"Lịch mở định kỳ còn \d+ ngày"))
    fold.locator("[data-every]").select_option("30")
    fold.locator("[data-turn]").click()
    way = page.locator("[data-today-rows] .fd-walk")
    assert way.count() == len(lamps) and "Lượt định kỳ" not in way.nth(red - 1).inner_text() and "ngày chưa mở. Lượt định kỳ" in way.nth(red).inner_text()   # red ones first
    page.evaluate(PRINTED)
    page.locator("[data-print='list']:visible").click()
    page.wait_for_function("window.printed > 0")
    assert re.search(r"Tới lịch mở định kỳ\. \d+ ngày chưa mở", page.locator(".fd-paper").text_content())   # and on paper
    way.nth(red).locator("[data-visit-go]").click()
    page.locator("[data-visit] h3 [data-step-go='4']").click()
    page.locator("[data-find='queen']:visible").click()
    page.locator("[data-find-save]").click()
    left = f"{len(calm) - 1} tổ tới lịch" if len(calm) > 1 else "Lịch mở định kỳ còn 30 ngày"
    expect(fold.locator("summary")).to_contain_text(left)
    expect(way.nth(red)).to_contain_text("Đã mở hôm nay")


@pytest.mark.parametrize("older", [0, 20])
def test_a_healthy_sound_older_than_any_tried_is_told(visitor, tmp_path, older):
    """Nothing older than 30 days was ever measured (docs/phan_bien.md, question 28): from then on the notebook of the hive says so."""
    page = visitor((1366, 768))
    open_notebook(page, tmp_path, older)
    page.locator("#hv-hive").select_option(label="Tổ 1")
    own = page.locator("[data-lampday]")
    expect(own).to_contain_text("Tổ 1")
    assert bool(re.search(r"Tiếng lúc khỏe đã 4\d ngày\. Nhóm mới thử tới 30 ngày", words(page, "[data-lampday]"))) == bool(older)
    assert "Nhóm mới thử" not in words(page, "[data-today-rows]")      # it is no reason to doubt every lamp of the yard, day after day


def test_a_healthy_sound_of_a_few_recordings_is_called_shaky(visitor, tmp_path):
    """Round 36: two healthy sounds of three recordings disagree in 48 of 100 hours, of twelve in 36. Twelve are asked for, and below six the lamp is doubted."""
    page = visitor((1366, 768))
    open_notebook(page, tmp_path)
    page.evaluate("""async () => {
      const D = JSON.parse(document.querySelector('#hv-data').textContent), B = await import(new URL(D.files.book, document.baseURI)), book = await B.load();
      for (const h of book.hives) { let k = 0; h.entries = h.entries.filter((e) => !e.mark || k++ < (h.name === 'Tổ 1' ? 3 : 6)); }
      await B.store(book);
    }""")
    page.reload()
    seen = {}
    for name in ("Tổ 1", "Tổ 2"):
        page.locator("#hv-hive").select_option(label=name)
        expect(page.locator("[data-lampday]")).to_contain_text(name)
        seen[name] = words(page, "[data-lampday]") + words(page, ".fd-one")
    assert "3 bản, cần đủ 12" in seen["Tổ 1"] and "Chưa chắc lắm: tiếng lúc khỏe mới có 3 trong 12 bản." in seen["Tổ 1"]
    assert "6 bản, cần đủ 12" in seen["Tổ 2"] and "tiếng lúc khỏe mới có" not in seen["Tổ 2"]


@pytest.mark.parametrize("size", [(1366, 768), (820, 1180), (390, 844)], ids=["máy tính", "máy bảng", "điện thoại"])
def test_the_first_screen_stands_still_while_the_days_run(visitor, size):
    """The nine days of a real hive run through the bar under the big picture: words and reason change, and nothing on the page moves for it."""
    page = visitor(size)
    seen = page.locator("[data-play-range]").evaluate("""(range) => { const bar = range.closest('.fd-play'), seen = {};
      for (let v = Number(range.min); v <= Number(range.max); v++) { range.value = v; range.dispatchEvent(new Event('input', { bubbles: true }));
        const st = bar.querySelector('[data-play-say]').dataset.st; (seen[st] ??= new Set()).add(Math.round(bar.getBoundingClientRect().height)); }
      return Object.fromEntries(Object.entries(seen).map(([k, v]) => [k, [...v]])); }""")
    assert set(seen) == {"none", "ok", "watch", "alarm"} and len({h for them in seen.values() for h in them}) == 1, seen


@pytest.mark.parametrize("part", ["", "#ky-thuat"], ids=["người nuôi", "kỹ thuật"])
def test_a_link_inside_a_sentence_can_be_told_from_it(visitor, part):
    """Question numbers in the limits and in the table of what misleads the lamp once stood there as plain grey words."""
    page = visitor((1366, 768))
    page.goto(page.url.split("#")[0] + part)
    page.evaluate("document.querySelectorAll('details').forEach((d) => (d.open = true))")
    hidden = page.evaluate("""() => [...document.querySelectorAll('main a[href]')].filter((a) => {
      const s = getComputedStyle(a);
      return a.offsetWidth && a.parentElement.textContent.trim() !== a.textContent.trim() && !s.textDecorationLine.includes('underline') && !/btn/.test(a.className) && s.borderBottomStyle === 'none';
    }).map((a) => a.textContent.trim())""")
    assert not hidden


PRINTED = "() => { window.printed = 0; window.print = () => { window.printed++; }; }"   # the browser's own print window would wait for a hand


def pages(page, path: Path) -> int:
    page.pdf(path=path, prefer_css_page_size=True)
    return len(re.findall(rb"/Type\s*/Page[^s]", path.read_bytes()))


def keeps_up(page, name: str) -> bool:
    """Does the ready-made file in docs/ carry the words that the page prints now? Its title ends in their mark (web/scene/stills.py)."""
    words = page.evaluate("document.querySelector('.fd-paper').textContent.replace(/\\s+/g, ' ').trim()")
    title, mark = re.search(rb"/Title\s*<([0-9A-Fa-f]+)>", (ROOT / "docs" / name).read_bytes()), hashlib.sha256(words.encode()).hexdigest()[:8]
    picture = name != "to-treo-o-trai.pdf" or mark.encode() in (STATIC / "img" / "to-treo.jpg").read_bytes()[:600]   # the same sheet, for a chat
    return picture and bool(title) and bytes.fromhex(title[1].decode()).decode("utf-16").endswith(mark)


# an iPhone before iOS 18.4: no Ogg, a volume that only its own buttons change, and no color-mix() on the oldest
OLD_IPHONE = """{
  const media = HTMLMediaElement.prototype, ask = media.canPlayType, play = media.play;
  media.canPlayType = function (t) { return /ogg/.test(t) ? '' : ask.call(this, t); };
  media.play = function () { return /[.]og[ga]([?]|$)/.test(this.src) ? Promise.reject(new DOMException('no such sound here', 'NotSupportedError')) : play.call(this); };
  Object.defineProperty(media, 'volume', { get: () => 1, set() {} });
  Object.defineProperty(navigator, 'userAgent', { get: () => 'Mozilla/5.0 (iPhone; CPU iPhone OS 15_8 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.6 Mobile/15E148 Safari/604.1' });
  window.asked = 0;
  const box = { persist: async () => { window.asked++; return true; }, persisted: async () => false };
  Object.defineProperty(navigator, 'storage', { get: () => box });
}"""


WAV_SECONDS = """async () => {
  const D = JSON.parse(document.querySelector('#hv-data').textContent), S = await import(new URL(D.files.sound, document.baseURI));
  const b = new DataView(await (await fetch(await S.playable(new URL(D.samples[0].file, document.baseURI).href))).arrayBuffer());
  return b.getUint32(0) === 0x52494646 ? b.getUint32(40, true) / b.getUint32(28, true) : 'no WAV file';
}"""


def play_every_way(page) -> None:
    page.locator("[data-play-sound]").click()
    note, first = page.locator(".fd-play__note"), "Đang phát tiếng thật của tổ"
    expect(note).to_contain_text(first, timeout=30_000)
    said = note.inner_text()
    page.locator("[data-play-range]").evaluate("(e) => { e.value = e.min; e.dispatchEvent(new Event('input', { bubbles: true })); }")
    expect(note).not_to_have_text(said, timeout=30_000)                # another moment of the hive, another sound, without another tap
    expect(note).to_contain_text(first)
    page.locator("[data-play-sound]").click()
    page.goto(f"{page.address}#soi")
    page.reload()
    page.click("[data-recs] [data-view-btn='list']")
    page.locator(".hv-row[data-sample]").first.click()
    player = page.locator("[data-open] .hv-audio")
    expect(player).to_have_attribute("src", re.compile("^blob:"))
    # a machine without a sound card may never begin to play, and what is asked in the page is waited for without an end
    assert player.evaluate("""(a) => Promise.race([a.play().then(() => { a.pause(); return a.duration; }),
                              new Promise((tell) => setTimeout(tell, 30000, 'no sound within half a minute'))])""") == pytest.approx(60, abs=0.1)


def test_an_old_iphone_hears_every_sound_and_is_told_where_to_keep_the_notebook(visitor, tmp_path):
    """No .ogg file plays there: the page reads it itself and plays a WAV. And Safari clears what a tab keeps, so the page says so beside the notebook."""
    page = visitor(extra=OLD_IPHONE)
    if ENGINE == "webkit":   # on Linux it plays through another library than an iPhone does, and on GitHub's machine, which has no loudspeaker,
        assert page.evaluate(WAV_SECONDS) == pytest.approx(60, abs=0.1)   # that one stopped the whole page for good: here the sound is measured, not played
    else:
        play_every_way(page)
    page.goto(f"{page.address}#hom-nay")
    page.reload()
    page.wait_for_function("document.querySelector('[data-today-rows]')?.children.length > 0")   # a tap before that would meet no code
    warning = page.locator("[data-ios]")
    expect(warning).to_be_hidden()
    open_notebook(page, tmp_path)
    expect(warning).to_contain_text("Thêm vào MH chính")
    expect(warning).to_contain_text("Sao lưu sổ")
    assert page.evaluate("window.asked") == (0 if ENGINE == "firefox" else 1)   # and the browser is asked, once, to keep it; Firefox would ask the keeper


def test_a_label_on_the_box_opens_that_very_hive(visitor, tmp_path, address):
    """A code printed for the box, read by a phone that holds the notebook, opens that hive; another phone is told what to do."""
    yard = address.replace("127.0.0.1", "trai.test")   # an address other phones could reach, as the station's is
    page = visitor((1366, 768), start=yard)
    open_notebook(page, tmp_path)
    page.evaluate(PRINTED)
    page.click("[data-more] summary")
    page.locator("[data-print='labels']:visible").click()
    page.wait_for_function("window.printed === 1")
    codes = page.eval_on_selector_all(".fd-label__code", "all => all.map((c) => [c.dataset.to, c.querySelectorAll('svg path').length])")
    assert [to.removeprefix(yard) for to, _ in codes] == ["?to=khua/to1#mo-to", "?to=khua/to2#mo-to", "?to=khub/to3#mo-to"] and all(n == 2 for _, n in codes)
    assert page.locator(".fd-label__name b").all_inner_texts() == ["1", "2", "3"]
    expect(page.locator("[data-today-msg]")).to_contain_text("3 nhãn lên 1 tờ A4")
    assert ENGINE != "chromium" or pages(page, tmp_path / "nhan.pdf") == 1   # the other two cannot print to a file
    page.goto(codes[1][0])
    expect(page.locator("[data-visit-who]")).to_contain_text("Tổ 2, khu A", timeout=20_000)
    expect(page.locator("[data-visit-miss]")).to_be_hidden()
    page.goto(f"{yard}?to=khua/to77#mo-to")
    expect(page.locator("[data-visit-miss]")).to_contain_text("chưa có sổ của tổ vừa quét", timeout=20_000)


@pytest.mark.skipif(ENGINE != "chromium", reason="only Chromium can print to a file, which is how the pages are counted")
def test_the_sheet_for_the_shed_is_one_page_and_labels_know_a_private_address(visitor, tmp_path):
    page = visitor((390, 844))
    open_notebook(page, tmp_path)
    page.evaluate(PRINTED)
    page.click("[data-more] summary")
    page.locator("[data-print='sheet']:visible").click()
    page.wait_for_function("window.printed === 1")
    sheet = page.locator(".fd-paper").text_content()
    for word in ("Đỏ", "Vàng", "Xanh", "Xám", "24 giờ khô ráo", "8. Trả lại như cũ", "Ong chết nhiều trước cửa", "gọi cán bộ thú y", "Thùng trống", "tổ gần như im tiếng", "gọi 115 ngay"):
        assert word in sheet, word
    assert keeps_up(page, "to-treo-o-trai.pdf"), "run python3 web/scene/stills.py sheet"
    assert pages(page, tmp_path / "to-treo.pdf") == 1
    page.locator("[data-print='labels']:visible").click()   # 127.0.0.1 means another machine on every phone: a code would lead nowhere
    page.wait_for_function("window.printed === 2")
    assert page.locator(".fd-label").count() == 3 and page.locator(".fd-label__code").count() == 0
    expect(page.locator("[data-today-msg]")).to_contain_text("không có mã quét")


@pytest.mark.skipif(ENGINE != "chromium", reason="only Chromium can print to a file, which is how the pages are counted")
def test_the_sheet_for_the_day_of_mounting_is_one_page_with_the_keepers_own_hives(visitor, tmp_path):
    """Everything rests on the healthy sound (rounds 34 to 36): its five conditions stand on paper, with a line for every hive."""
    page = visitor((390, 844))
    page.evaluate(PRINTED)
    page.locator("[data-print='mount']").click()
    page.wait_for_function("window.printed === 1")
    sheet = page.locator(".fd-paper").text_content()
    for word in ("Trời khô ráo", "Đã tắt máy nổ", "thấy ong chúa và trứng mới", "Ong đã phủ kín cầu có micro", "giờ trên máy đúng", "đủ 12 bản, mỗi giờ một bản", "Lẫn dù một giờ mưa to", "máy nổ dời xa gấp ba", "gọi 115 ngay"):
        assert word in sheet, word
    assert page.locator(".fd-mount__ask li").count() == 5 and page.locator(".fd-paper tbody tr").count() == 11
    assert keeps_up(page, "to-ngay-dat-may.pdf"), "run python3 web/scene/stills.py sheet"
    assert pages(page, tmp_path / "dat-may.pdf") == 1
    open_notebook(page, tmp_path)
    page.locator("[data-print='mount']").click()
    page.wait_for_function("window.printed === 2")
    lines = page.locator(".fd-paper tbody tr").evaluate_all("(rows) => rows.map((r) => [...r.cells].slice(0, 2).map((c) => c.textContent))")
    assert lines[:3] == [["Khu A", "Tổ 1"], ["Khu A", "Tổ 2"], ["Khu B", "Tổ 3"]] and len(lines) == 11


def memory_card(tmp_path: Path) -> Path:
    """Three recordings of a healthy day and eight of today, all of them real, and a file that is none."""
    folder, samples = tmp_path / "the nho" / "Khu A" / "To 1", STATIC / "samples"
    (folder / "khoe").mkdir(parents=True)
    for k in range(3):
        shutil.copy(samples / "s4-queenright0-1.ogg", folder / "khoe" / f"{NOW - timedelta(days=5, hours=k):%Y%m%d_%H%M%S}.ogg")
    for k in range(8):
        shutil.copy(samples / "s4-queenless1-1.ogg", folder / f"{NOW - timedelta(hours=k + 1):%Y%m%d_%H%M%S}.ogg")
    (folder / "ghi chu.txt").write_text("không phải bản ghi", encoding="utf-8")
    return tmp_path / "the nho"


def put_in(page, card: Path) -> None:
    page.locator("[data-card-go='pick']:visible").first.click()
    with page.expect_file_chooser() as chooser:
        page.click("[data-card-folder]")
    chooser.value.set_files(card)


def heard(page) -> None:
    page.locator("[data-card-run]").click(timeout=60_000)
    page.wait_for_selector("[data-card-stop]", state="detached", timeout=240_000)
    page.locator("[data-card] [data-card-close]:visible").last.click()


def what_the_notebook_holds(page) -> list:
    """The first hive: zone, name, recordings in all, healthy ones, those of the last day, and the lamp."""
    return page.evaluate("""async () => {
      const D = JSON.parse(document.querySelector('#hv-data').textContent), E = await import(new URL(D.files.engine, document.baseURI)), B = await import(new URL(D.files.book, document.baseURI));
      const [h] = (await B.load()).hives, v = E.monitor(h.entries, D.rules);
      return [h.zone, h.name, h.entries.length, h.entries.filter((e) => e.mark).length, v.recordings, v.status];
    }""")


@pytest.mark.parametrize("size", [(1366, 768), (390, 844)], ids=["máy tính", "điện thoại"])
def test_whoever_has_no_recordings_borrows_a_yard(visitor, tmp_path, size):
    """Twelve hives, real hours of the four real ones moved to today: each has the lamp its hour had, says so as long as it stands, is of today again on
    another day, and is gone before anything of the keeper's own comes in."""
    page = visitor(size)
    page.click("[data-farm='own']")
    page.click("[data-trial-on]")
    say, total = page.locator("[data-trial]"), page.locator("[data-today-sum]")
    expect(say).to_be_visible()
    lamps = lambda: page.evaluate("""() => { const D = JSON.parse(document.querySelector('#hv-data').textContent), kept = {};
      for (const b of document.querySelectorAll('.fd-today [data-visit-go^="thu:"][aria-label*=", đèn"]')) kept[b.dataset.visitGo] ??= b.getAttribute('aria-label').split(', ')[1];
      return [kept, Object.fromEntries(D.yard.hives.map((h) => [h.id, h.st]))]; }""")   # noqa: E731
    trials = lambda: page.evaluate("""async () => { const D = JSON.parse(document.querySelector('#hv-data').textContent), B = await import(new URL(D.files.book, document.baseURI));
      return (await B.load()).hives.map((h) => [h.id, h.trial?.of, h.entries.at(-1)?.t]); }""")   # noqa: E731
    first = "1 tổ tới hẹn xem lại. 3 tổ kêu khác lúc khỏe, cần mở ra xem. 1 tổ chờ ngày hẹn."
    expect(total).to_have_text(first)
    expect(page.locator(".fd-mine b")).to_have_text(f"Trại thử: {first}")
    shown, real = lamps()
    rings = page.locator(".fd-plan [data-visit-go][data-st='alarm']").evaluate_all("(all) => all.map((b) => b.dataset.visitGo)")
    assert sorted(rings) == ["thu:1", "thu:5", "thu:8", "thu:9"]                                         # what is to be opened, the hive whose day has come with it
    colour = {"alarm": "đèn đỏ", "watch": "đèn vàng", "ok": "đèn xanh", "none": "đèn chưa sáng"}
    assert len(shown) == 12 and all(shown[id] == colour[real[of]] for id, of, _ in trials())            # each the lamp that Python gave that very hour
    told = page.locator("[data-today-zones] span").evaluate_all("(all) => all.map((s) => s.textContent)")
    assert sum(int(t.split()[0]) for t in told if "cần mở" in t or "tới hẹn" in t) == page.locator("[data-today-rows] .hv-btn--go").count() == 4   # the cards of the zones count what the list asks to open
    page.locator("[data-today-rows] [data-id='thu:1'] [data-visit-go]").evaluate("(b) => b.click()")
    expect(page.locator("[data-visit-why] [data-voice]")).to_have_count(2)                                 # both sounds are there to hear
    set_clock(page, NOW + timedelta(days=9, hours=5))
    page.reload()
    expect(total).to_have_text(first)
    page.wait_for_function("document.querySelector('[data-today-rows]').children.length > 5")
    assert {t for _, _, t in trials()} == {(NOW + timedelta(days=9, hours=4)).isoformat(timespec="minutes")}
    page.click("[data-more] summary")
    page.click("[data-book-save]")
    expect(page.locator("[data-today-msg]")).to_contain_text("không cần sao lưu")
    if size[0] < 900:
        page.locator("[data-card-go='work']:visible").first.click()
        page.locator("[data-trial-off]").evaluate("(b) => b.click()")
        expect(page.locator("[data-card]")).to_be_hidden()                                                 # a card that speaks of hives goes with them
        expect(total).to_have_text("Trại của bạn chưa có tổ nào.")
        expect(say).to_be_hidden()
        assert trials() == []
        return
    set_clock(page, NOW)
    put_in(page, memory_card(tmp_path))                                                                    # its hive has a name that the trial has too: 'Tổ 1' of 'Khu A'
    heard(page)
    expect(say).to_be_hidden()
    assert [(id[:4] == "thu:", of) for id, of, _ in trials()] == [(False, None)]


def test_a_whole_memory_card_goes_in_at_once(visitor, tmp_path):
    """Real recordings under a recorder's own names, in folders as the guide asks for; the second time nothing is heard again."""
    card = memory_card(tmp_path)
    page = visitor((390, 844))
    page.click("[data-farm='own']")
    put_in(page, card)
    heard(page)
    zone, name, entries, marks, recordings, status = what_the_notebook_holds(page)
    assert (zone, name, entries, marks, recordings) == ("Khu A", "Tổ 1", 11, 3, 8) and status in ("queenright", "watch", "alarm")
    put_in(page, card)
    expect(page.locator("[data-card]")).to_contain_text("đã có trong sổ", timeout=60_000)
    assert page.locator("[data-card-run]").count() == 0 or page.locator("[data-card-run]").is_disabled()


@pytest.mark.parametrize("broken", ["the second", "all"])
def test_a_helper_that_cannot_start_loses_no_recording(visitor, tmp_path, broken):
    """Several helpers hear a card at once. Safari's engine without a network once gave the analysis to the first and not to the second: the card stopped after one recording."""
    page = visitor((1366, 768), extra="""(() => { Object.defineProperty(navigator, 'hardwareConcurrency', { get: () => 4 }); const Real = Worker; window.helpers = 0;
      window.Worker = class extends Real { constructor(...a) { super(...a); this.n = ++window.helpers; }
        postMessage(m, ...more) { super.postMessage(%s ? { ...m, engineUrl: m.engineUrl.replace('engine.js', 'khong-co.js') } : m, ...more); } }; })()""" % {"the second": "this.n === 2", "all": "true"}[broken])
    page.click("[data-farm='own']")
    put_in(page, memory_card(tmp_path))
    heard(page)
    assert what_the_notebook_holds(page)[2] == 11
    assert page.evaluate("window.helpers") >= (2 if broken == "the second" else 1)
    page.faults[:] = [f for f in page.faults if "khong-co.js" not in f and "Failed to load resource" not in f]


def test_a_card_full_of_broken_files_is_heard_to_its_end(visitor, tmp_path):
    """A failing card, a recorder that lost its power: one bad file spoils nothing but itself, and why it was left out is said in words."""
    from .broken import files

    folder, names = tmp_path / "the" / "To 1", {}
    folder.mkdir(parents=True)
    for k, (name, data) in enumerate(files().items()):
        path = folder / f"{NOW - timedelta(minutes=2 * k + 5):%Y%m%d_%H%M%S}.wav"
        path.write_bytes(data)
        names[path.name] = name.removesuffix(".wav")
    page = visitor((1366, 768))
    page.click("[data-farm='own']")
    put_in(page, tmp_path / "the")
    page.locator("[data-card-run]").click(timeout=60_000)
    page.wait_for_selector("[data-card-stop]", state="detached", timeout=240_000)
    card = page.locator("[data-card]")
    expect(card).to_contain_text("Xong")                       # not "Chưa nghe hết", as one such file used to leave it for good
    said = page.evaluate("() => [...document.querySelectorAll('.fd-card__skip li')].map((x) => x.textContent)")
    assert said and all(re.search("Không đọc được|ngắn hơn 1 giây|tần số lấy mẫu|thiếu phần tiếng cao|giá trị lỗi|tệp rỗng|tệp nữa", x) for x in said), said
    kept = page.evaluate("""async () => { const D = JSON.parse(document.querySelector('#hv-data').textContent), B = await import(new URL(D.files.book, document.baseURI));
      return (await B.load()).hives[0].entries.map((e) => e.file); }""")
    kept = {names[f] for f in kept}
    assert {"tot", "do dang", "thua duoi", "co phu luc", "so thuc hoi to", "tan so 16000"} <= kept and not {"tan so 100000007", "so thuc qua to", "cut 20", "chu"} & kept


@pytest.mark.parametrize("size", [(1366, 768), (390, 844)], ids=["máy tính", "điện thoại"])
def test_six_rounds_of_listening_against_the_machine(visitor, size):
    """The first round lies open without a press; nothing gives the answer away before it is given; the sounds play; the tallies at the end
    are those of the six rounds."""
    page = visitor(size, at="#ket-qua")
    stage = page.locator("[data-quiz-stage]")
    page.locator("[data-quiz]").scroll_into_view_if_needed()
    right = [0, 0, 0]
    for n in range(6):
        expect(stage).to_contain_text(f"Lượt {n + 1} trên 6")
        before = stage.inner_text()
        assert "Sổ nuôi" not in before and not re.search(r"S[1345]\b|đèn|\d\d/\d\d", before)
        if n == 0:
            for which in ("well", "now"):
                stage.locator(f"[data-ear='{which}'] button").click()
                expect(stage.locator(f"[data-ear='{which}']")).to_have_attribute("data-on", "", timeout=20_000)
        stage.locator(f"[data-say='{n % 2}']").click()
        expect(stage).to_contain_text("Sổ nuôi thật ghi:")
        for i, tick in enumerate(stage.locator("[data-right]").all()):
            right[i] += tick.get_attribute("data-right") == "true"
        assert stage.locator("[data-say]").count() == 0             # one answer a round
        stage.locator("[data-next]").click()
    expect(stage).to_contain_text("Kết quả 6 lượt")
    assert [int(x[0]) for x in stage.locator(".qz-bars b").all_inner_texts()] == right
    stage.locator("[data-again]").click()
    expect(stage).to_contain_text("Lượt 1 trên 6")


def test_a_tap_on_the_stations_message_opens_that_very_hive(visitor, tmp_path, monkeypatch):
    """From the recorder's folder to the phone: the station hears two hives and writes about one; the link in its message opens that one.
    A phone that comes over the Wi-Fi is asked for the yard's code, once."""
    for needed in ("fastapi", "uvicorn", "soundfile"):
        if not MUST:
            pytest.importorskip(needed)
    import socket
    import time

    import uvicorn

    sys.path[:0] = [str(ROOT), str(ROOT / "web")]
    import server
    from beehive import openings
    from beehive.door import keys
    from beehive.station import Station
    from beehive.trace import Tracer
    from tests import test_station

    monkeypatch.setattr(test_station, "NOW", NOW)
    test_station.fill(tmp_path, "Khu A/To 1", [0.2] * 14, last=NOW)
    test_station.fill(tmp_path, "Khu B/To 2", [0.2] * 2 + [0.9] * 12, last=NOW)
    test_station.fill(tmp_path, "Khu B/To 3", [0.2] * 12, last=NOW - timedelta(days=2))        # its recorder has stopped
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    sent: list = []
    Station(tmp_path, test_station.Reasoning(), {"phone": sent.append}, now=lambda: NOW, morning=None, page=f"http://127.0.0.1:{port}").scan()
    sent.sort(key=lambda m: m["title"])
    assert [m["title"] for m in sent] == ["Tổ 2, khu B: ong chúa có vấn đề", "Tổ 3, khu B: không có bản ghi"]
    monkeypatch.setenv("NGHE_TO_TRAI", str(tmp_path))
    monkeypatch.setenv("NGHE_TO_DIA_CHI", "http://192.168.1.23:8000")   # as scripts/tram.py learns it from the yard's network
    code, ticket = keys(tmp_path).values()
    monkeypatch.setenv("NGHE_TO_MA", code)
    monkeypatch.setenv("NGHE_TO_THE", ticket)
    inner, served = server.create_app(static_dir=STATIC, tracer=Tracer(tmp_path / "vet")), []

    async def watched(scope, receive, send):   # what the station gave out, seen at the station: not every browser reports the sounds it asks for
        async def note(message):
            if message["type"] == "http.response.start":
                served.append((scope["path"], message["status"]))
            await send(message)
        await inner(scope, receive, note if scope["type"] == "http" else send)

    app = uvicorn.Server(uvicorn.Config(watched, host="0.0.0.0", port=port, log_level="error"))
    thread = threading.Thread(target=app.run, daemon=True)
    thread.start()
    while not app.started:
        time.sleep(0.05)
    try:
        start = f"http://127.0.0.1:{port}/"
        page = visitor((390, 844), start=start, at=sent[0]["link"].removeprefix(start))
        visit = page.locator("[data-visit]")
        expect(visit).to_contain_text("Tổ 2, khu B", timeout=20_000)
        expect(visit).to_contain_text("Ong chúa có vấn đề")
        visit.locator("[data-voice='now'] button").click()   # and its recording can be heard there
        for _ in range(300):
            sounds = [status for path, status in served if path.startswith("/api/yard/") and path.endswith(".wav")]
            if sounds:
                break
            page.wait_for_timeout(100)
        assert sounds and set(sounds) <= {200, 206}, served
        page.click("[data-farm='own']")
        rows = " ".join(page.locator("[data-today-rows]").inner_text().split())
        assert "Tổ 1" not in rows and rows.index("Ong chúa có vấn đề: 1 tổ") < rows.index("Máy không nghe được tổ: 1 tổ") < rows.index("Tổ 3 · Khu B Không có bản ghi mới từ")
        page.locator("[data-door-go]").click()   # on the station's own computer: the way in for the phones, as a code and on the labels
        door = page.locator("[data-door]")
        expect(door).to_contain_text(f"Hoặc gõ http://192.168.1.23:8000 vào trình duyệt, rồi nhập mã {code[:3]} {code[3:]}")
        assert door.locator("svg path").count() == 2 and door.locator("svg").bounding_box()["width"] > 120
        page.evaluate(PRINTED)
        page.click("[data-more] summary")
        page.locator("[data-print='labels']:visible").click()
        page.wait_for_function("window.printed === 1")
        assert page.eval_on_selector_all(".fd-label__code", "all => all.map((c) => c.dataset.to)") == [f"http://192.168.1.23:8000/?to={k}#mo-to" for k in ("khua/to1", "khub/to2", "khub/to3")]

        # what is found in the hive goes to the station, and from there to every other phone: nobody opens it a second time
        page.locator("[data-visit] h3 [data-step-go='4']").click()
        page.locator("[data-find='cells']:visible").click()
        page.locator("[data-find-save]").click()
        expect(page.locator("[data-today-sum]")).to_contain_text("1 tổ chờ ngày hẹn")
        page.wait_for_function("async () => (await (await fetch('api/yard')).json()).hives.some((h) => h.checks?.length)")
        [seen] = openings.read(tmp_path)["Khu B/To 2"]
        assert (seen["found"], seen["st"], seen["again"]) == ("cells", "alarm", f"{NOW + timedelta(days=28):%Y-%m-%d}")
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("192.0.2.1", 9))       # nothing is sent: which address has this computer on its network?
            wifi = f"http://{s.getsockname()[0]}:{port}/"
        other = visitor((390, 844), start=wifi, at="?to=khub/to2#mo-to")    # the label on the box, read by a phone that was never here
        lock = other.locator("[data-lock]")
        expect(lock).to_contain_text("Trạm này có khóa")
        expect(other.locator(".fd-mine")).to_be_hidden()
        other.fill("[data-lock-ma]", f"{(int(code) + 1) % 10**6:06d}")
        lock.locator("button").click()
        expect(lock).to_contain_text("Sai mã")
        other.fill("[data-lock-ma]", f"{code[:3]} {code[3:]}")
        other.keyboard.press("Enter")
        expect(lock).to_be_hidden()
        expect(other.locator(".fd-mine b")).to_contain_text("1 tổ chờ ngày hẹn")
        expect(other.locator("[data-today-rows] [data-wait]")).to_contain_text("có mũ chúa")
        other.reload()
        other.wait_for_function("async () => (await fetch('api/yard')).ok")
        expect(lock).to_be_hidden()                                          # not asked again
        other.faults[:] = [f for f in other.faults if "401" not in f and "403" not in f]
        third = visitor((390, 844), start=wifi, at=f"?ma={code}")             # the square on the station's screen carries the code
        expect(third.locator(".fd-mine b")).to_contain_text("1 tổ chờ ngày hẹn")
        expect(third.locator("[data-lock]")).to_be_hidden()
        assert third.url == wifi and code not in third.evaluate("document.cookie")   # and leaves it behind
        third.faults[:] = [f for f in third.faults if "401" not in f]
        expect(third.locator(".fd-mine [data-cut]")).to_be_hidden()
        look, reads = "document.dispatchEvent(new Event('visibilitychange'))", server.stamp_of
        monkeypatch.setattr(server, "stamp_of", lambda *_: 1 / 0)              # the station runs, and its disk is away: the lamps on the page are of then, and it says so
        third.evaluate(look)
        expect(third.locator(".fd-mine [data-cut]")).to_contain_text("Đèn trên trang là của lúc đó", timeout=15_000)
        monkeypatch.setattr(server, "stamp_of", reads)
        third.evaluate(look)
        expect(third.locator(".fd-mine [data-cut]")).to_be_hidden()
        third.faults[:] = [f for f in third.faults if "500" not in f]
        before = [(p, list(p.faults)) for p in (page, other, third)]
        for p in (page, other):
            p.goto("about:blank")
        app.should_exit = True                                                # the station stops: a page left open says that its lamps are of then
        thread.join(10)
        third.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        expect(third.locator(".fd-mine [data-cut]")).to_contain_text(re.compile(r"Chưa nối được với trạm từ \d\d:\d\d\. Đèn trên trang là của lúc đó\."), timeout=15_000)
        third.goto("about:blank")                                             # what it could not fetch any more is no fault of the page
        for p, faults in before:
            p.faults[:] = faults
    finally:
        app.should_exit = True
        thread.join(10)


# ---------------------------------------------------------------- without a network, and with a graphics card
def test_a_yard_without_a_network_can_do_all_of_it(visitor, tmp_path):
    """Opened once at home; in the yard, with no signal, the page opens, hears a whole card and lights the lamp."""
    card = memory_card(tmp_path)
    home = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(STATIC)))   # its own, for it is taken away below
    threading.Thread(target=home.serve_forever, daemon=True).start()
    page = visitor((390, 844), workers="allow", start=f"http://127.0.0.1:{home.server_port}/")
    page.evaluate("async () => { await navigator.serviceWorker.ready; }")
    page.reload()
    page.wait_for_function("navigator.serviceWorker.controller !== null", timeout=60_000)
    home.shutdown()
    home.server_close()
    page.reload()
    page.wait_for_function("document.querySelector('[data-today-rows]')?.children.length > 0")
    page.click("[data-farm='own']")
    put_in(page, card)
    heard(page)
    assert what_the_notebook_holds(page)[2] == 11
    expect(page.locator("[data-visit]")).to_contain_text("Tổ 1, khu A")   # and the hive can be opened, movement by movement
    page.locator("[data-visit] h3 [data-step-go='2']").click()
    expect(page.locator(".fd-act__go .hv-btn--go")).to_be_visible()
    if ENGINE != "webkit":   # whose build for Linux hangs at sound
        near = page.locator("[data-loud] [data-near]")                    # a place is tried for noise beside the hive, so its three sounds came along
        for k in (0, 1):
            near.nth(k).click()
            expect(near.nth(k)).to_have_attribute("aria-pressed", "true")
        expect(near.nth(0)).to_have_attribute("aria-pressed", "false")
        near.nth(1).click()
        expect(page.locator("[data-loud] [aria-pressed='true']")).to_have_count(0)
    # the sounds of the example yard are not kept for the road. Safari's engine does not say which file is missing, and at times does not give the
    # kept analysis to the second of two helpers, whose recordings the first then hears; Firefox complains of a picture that was still on its way at a
    # reload; on Chrome every other file must be there
    page.faults[:] = [f for f in page.faults if "/samples/" not in f and (ENGINE == "chromium" or not re.search(r"service ?worker|/engine\.js", f, re.I))]


def test_the_hive_stands_there_in_three_dimensions(visitor):
    """With a graphics card the still picture gives way to the scene; its three signs show, and pressing one turns the hive."""
    page = visitor((1024, 700), card=True)
    canvas = page.locator("[data-hive3d] canvas")
    canvas.wait_for(state="visible", timeout=90_000)
    expect(page.locator("[data-mark3d='recorder'] span")).to_be_visible(timeout=60_000)
    before = canvas.screenshot()
    page.locator(".fd-views [data-go3d='queen']").click()
    page.wait_for_timeout(2500)
    after = canvas.screenshot()
    assert before != after and min(len(before), len(after)) > 40_000   # a picture with a hive in it does not press into a few bytes


NAMES = """() => {
  const box = (e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
  const all = (css) => [...document.querySelectorAll(css)].map((e) => [e.textContent, ...box(e)]);
  return { yard: box(document.querySelector('[data-yard3d]')), hives: all('.fd-tag:not([data-out]) > span'), zones: all('.fd-sign:not([data-out]) span') };
}"""


@pytest.mark.parametrize("size", [(390, 844), (820, 1180), (1366, 768)], ids=["điện thoại", "máy tính bảng", "máy tính"])
def test_every_name_in_the_yard_can_be_read(visitor, size):
    """A hive that calls and whose name is cut off, or lies under another, is a hive nobody finds."""
    page = visitor(size, "#hom-nay", card=True)
    page.locator("[data-yard3d][data-live]").wait_for(timeout=90_000)
    page.wait_for_timeout(1500)
    seen = page.evaluate(NAMES)
    calling = page.locator("[data-today-rows] [data-id]").count()   # the same hives as in the list beside the picture
    assert calling > 5 and len(seen["hives"]) == calling and len(seen["zones"]) == 3
    left, top, right, bottom = seen["yard"]
    names = seen["hives"] + seen["zones"]
    for name, x0, y0, x1, y1 in names:
        assert left <= x0 and x1 <= right and top <= y0 and y1 <= bottom, f"{name} is cut off"
    for k, (a, ax0, ay0, ax1, ay1) in enumerate(names):
        for b, bx0, by0, bx1, by1 in names[k + 1:]:
            assert min(ax1, bx1) - max(ax0, bx0) < 1 or min(ay1, by1) - max(ay0, by0) < 1, f"{a} lies over {b}"


def test_the_hands_do_every_movement(visitor):
    """No cover, frame or smoker moves by itself: at each of the movements the hands that do it are there, and none where nothing is to be held."""
    page = visitor((1024, 700), card=ENGINE == "webkit")   # Safari's engine is otherwise kept from drawing in 3D, NO_CARD above
    seen = page.evaluate("""async () => {
      const D = JSON.parse(document.querySelector('#hv-data').textContent), here = document.createElement('div');
      here.style.cssText = 'position:fixed;left:0;top:0;width:60px;height:60px';
      document.body.append(here);
      const { mountHive } = await import(new URL(`hive/hive3d.js${D.files.hive}`, document.baseURI)), said = {},
        hive = await mountHive(here, { base: 'hive/', tag: D.files.hive, near: true, view: 'ready' });
      await hive.ready;
      for (const view of 'ready smoke lid first lift sun flip back comb closed put notch box'.split(' ')) {
        hive.go(view);
        await new Promise((done) => { requestAnimationFrame(() => requestAnimationFrame(done)); });
        said[view] = hive.hands().join(' ');
      }
      return said;
    }""")
    both = "left right"
    assert seen == {"ready": "", "smoke": "right", "lid": both, "first": both, "lift": both, "sun": both, "flip": both, "back": "right", "comb": both, "closed": "",
                    "put": both, "notch": "right", "box": "right"}


BOTH, ONE = "left right", "right"
WORK = {"eggs": BOTH, "cage": ONE, "paper": BOTH, "rope": ONE, "jar": ONE, "swarm": BOTH}   # the pictures of a sheet that can be pressed, web/scene/src/doing.js


def test_a_picture_of_the_work_can_be_pressed(visitor):
    """The hands do it over the comb, the button there closes it, Escape too; and one scene more never stays behind: a phone allows only a few."""
    page = visitor(card=True)
    # with a processor drawing the scenes, nothing stands still long enough for Playwright's finger in Firefox and Safari: there the press comes without it
    press = (lambda what: what.click()) if ENGINE == "chromium" else (lambda what: what.dispatch_event("click"))
    press(page.locator("[data-visit] [data-step-go='4']:visible").first)
    page.locator("[data-visit] canvas").wait_for(timeout=90_000)
    canvases = "document.querySelectorAll('[data-visit] canvas').length"
    before = page.evaluate(canvases)
    press(page.locator(".fd-finds [data-find='mite']"))
    picture = page.locator(".fd-verdict .fd-do:visible").first
    expect(picture).to_be_enabled()
    for close in (lambda: press(page.locator("[data-work-shut]")), lambda: page.keyboard.press("Escape")):
        press(picture)
        expect(page.locator(".fd-visit__work[data-live] canvas")).to_have_count(1, timeout=90_000)
        assert page.locator(".fd-visit__work p").inner_text() == picture.get_attribute("data-name")
        assert page.evaluate("(() => { const b = document.querySelector('.fd-visit__work').getBoundingClientRect(); return b.bottom > 200 && b.top < innerHeight; })()")
        close()
        expect(page.locator(".fd-visit__work")).to_have_count(0)
        assert page.evaluate(canvases) == before
        expect(picture).to_be_focused()    # who goes by the keyboard is back at the picture


def test_hands_do_all_the_work_of_the_sheets(visitor):
    """Each of the six scenes stands up by itself, with the hands that the work takes, and gives its part of the graphics card back at once."""
    page = visitor((1024, 700), card=ENGINE == "webkit")
    seen = page.evaluate("""async (all) => {
      const D = JSON.parse(document.querySelector('#hv-data').textContent), said = {},
        { mountDoing } = await import(new URL(`hive/hive3d.js${D.files.hive}`, document.baseURI));
      for (const what of all) {
        const here = document.createElement('div');
        here.style.cssText = 'position:fixed;left:0;top:0;width:60px;height:60px';
        document.body.append(here);
        const work = await mountDoing(here, { base: 'hive/', tag: D.files.hive, what });
        await work.ready;
        await new Promise((done) => { requestAnimationFrame(() => requestAnimationFrame(done)); });
        said[what] = [work.hands().sort().join(' '), here.querySelectorAll('canvas').length];
        const context = work.renderer.getContext();
        work.close();
        said[what].push(here.querySelectorAll('canvas').length, context.isContextLost());
        here.remove();
      }
      return said;
    }""", list(WORK))
    assert seen == {what: [hands, 1, 0, True] for what, hands in WORK.items()}
