"""One A4 page for whoever judges the project: the question, the method, what was found, how far it can be trusted.

    python web/build_summary.py           fill web/page/summary.template.html and print docs/tom-tat-mot-trang.pdf (needs Playwright)
    python web/build_summary.py --check   is the committed PDF the one this would print? (the standard library is enough)

As on the web page, no figure is typed by hand: every token of the template is filled from the reports. The title of the PDF ends
in a fingerprint of the filled page, so a number that changes in the reports makes the old PDF fail the check.
"""

from __future__ import annotations

import hashlib
import html
import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_page import REPO, ROOT, STATIC, believed, last_number, per100, reasons, table, vn  # noqa: E402

TEMPLATE = ROOT / "web" / "page" / "summary.template.html"
PDF = ROOT / "docs" / "tom-tat-mot-trang.pdf"
SCALE = (0.4, 1.0)


def chart(hive: dict, rules: dict) -> str:
    """The real days of one hive the model never heard: its 24-hour score, the hour the queen was taken out, the two lines."""
    taken = datetime.fromisoformat(next(e["t"] for e in hive["events"] if e["kind"] == "queen_removed"))
    first, last = hive["baseline_hours"], taken + timedelta(hours=52)
    day = [(datetime.fromisoformat(t), v) for t, v in list(zip(hive["t"], hive["score"]))[first:] if datetime.fromisoformat(t) <= last]
    w, h, left, right, top, bottom = 310, 152, 24, 306, 16, 132
    lo, hi = -0.1, 0.6
    x = lambda t: left + (t - day[0][0]) / (last - day[0][0]) * (right - left)  # noqa: E731
    y = lambda v: bottom - (v - lo) / (hi - lo) * (bottom - top)  # noqa: E731
    crossed = {k: next((t, v) for t, v in day if t >= taken and v >= rules[r]) for k, r in (("watch", "monitor_watch"), ("alarm", "monitor_threshold"))}
    watch, alarm = y(rules["monitor_watch"]), y(rules["monitor_threshold"])
    out = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Điểm ngày của tổ {hive["id"]} vượt hai vạch sau khi bắt chúa">',
           f'<path fill="#f7d3c4" d="M{left} {top}H{right}V{alarm:.1f}H{left}z"/><path fill="#fbe9c9" d="M{left} {alarm:.1f}H{right}V{watch:.1f}H{left}z"/>',
           f'<path fill="none" stroke="#8b867e" stroke-width=".6" d="M{left} {y(0):.1f}H{right}"/>',
           *(f'<text x="{left - 4}" y="{y(v) + 3:.1f}" text-anchor="end">{vn(v, 1)}</text>' for v in (0.0, 0.2, 0.4, 0.6)),
           f'<text class="on" x="{left + 5}" y="{top + 13}">Báo động</text><text class="on" x="{left + 5}" y="{(watch + alarm) / 2 + 3:.1f}">Theo dõi</text>',
           f'<path stroke="#111" stroke-width="1" d="M{x(taken):.1f} {top - 6}V{bottom}"/><text class="on" x="{x(taken) + 5:.1f}" y="{top - 5}">bắt chúa ra</text>',
           f'<path fill="none" stroke="#111" stroke-width="1.8" stroke-linejoin="round" d="M{"L".join(f"{x(t):.1f} {y(v):.1f}" for t, v in day)}"/>']
    for t, v in crossed.values():
        hours = round((t - taken).total_seconds() / 3600)
        out.append(f'<circle cx="{x(t):.1f}" cy="{y(v):.1f}" r="4" fill="#111" stroke="#fff" stroke-width="1.4"/><text class="on" x="{x(t) + 7:.1f}" y="{y(v) + 12:.1f}">sau {hours} giờ</text>')
    for d in range((last.date() - day[0][0].date()).days + 1):
        noon = datetime.combine(day[0][0].date() + timedelta(days=d), datetime.min.time()) + timedelta(hours=12)
        if day[0][0] <= noon <= last:
            out.append(f'<text x="{x(noon):.1f}" y="{bottom + 13}" text-anchor="middle">{noon:%d/%m}</text>')
    return "".join(out) + f'</svg><figcaption style="font-size:8.6pt;color:var(--soft);line-height:1.35;margin-top:1mm">Điểm ngày của tổ {hive["id"]}, do bản mô hình chưa từng nghe tổ này chấm. Đây là tổ máy nghe rõ nhất.</figcaption>'


def ruled() -> int:
    """How many rounds had their rules on GitHub before their first figure: the table of question 17."""
    answer = (ROOT / "docs" / "phan_bien.md").read_text(encoding="utf-8").split("\n### 17. ", 1)[1].split("\n### ", 1)[0]
    return sum(len(re.findall(r"\d+", first)) for first in re.findall(r"^\| ([\d, ]+) \|", answer, re.M))


def filled() -> str:
    """The page with every figure in its place; the fingerprint in its title is that of the rest of the page."""
    read = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))  # noqa: E731
    final, card, hives = read("reports/final.json"), read("models/nghe_to/card.json"), read("web/static/data/hives.json")["hives"]
    index, farm, rules = read("web/static/data/index.json"), read("web/static/data/new_farm.json"), card["rules"]
    unseen = {k: final["protocols"][k]["contrasts"]["all"] for k in ("hive", "device", "cohort")}
    shift = {k: float(table("round14_claims_placebo.csv", protocol=k)["p_combined"]) for k in unseen}
    at = lambda v: f"{(v - SCALE[0]) / (SCALE[1] - SCALE[0]) * 100:.1f}%"  # noqa: E731
    trials: list[tuple[str, str, float, float, float, float | None]] = [
        (name, how, unseen[k]["auroc"], unseen[k]["ci_low"], unseen[k]["ci_high"], shift[k]) for k, name, how in (
            ("hive", "Tổ chưa từng nghe", "Học ba tổ, chấm tổ còn lại"),
            ("device", "Máy ghi chưa từng nghe", "Học một máy, chấm máy kia"),
            ("cohort", "Đợt thay chúa chưa từng nghe", "Giấu cả hai tổ bị bắt chúa cùng ngày"))]
    trials.append(("Trại ở Montréal, Canada", "Trại khác, máy khác, vẫn mô hình ấy", farm["auroc"], farm["ci"][0], farm["ci"][1], None))
    rows = []
    for name, how, auroc, lo, hi, p in trials:
        clear = believed(lo, p)
        rows.append(f'<div class="row" data-clear="{clear}"><div><b>{name}</b><span>{how}</span></div>'
                    f'<div class="plot" style="--lo:{at(lo)};--hi:{at(hi)};--v:{at(auroc)};--guess:{at(0.5)}"><i></i><u></u></div>'
                    f'<div class="read"><strong>{vn(auroc)}</strong><div><b>{ {"yes": "Nhận ra được", "part": "Chưa chắc", "no": "Chưa hơn đoán mò"}[clear]}</b><span>{vn(lo)} đến {vn(hi)}</span></div></div></div>')
    levels, raw = index["model"]["measured"]["monitor"]["levels"], index["model"]["measured"]["monitor"]["raw_auroc"]
    tokens = {
        "VERSION": card["public"]["version"],
        "HIVE": vn(unseen["hive"]["auroc"]), "HIVE100": per100(unseen["hive"]["auroc"]), "RAW": vn(raw), "GUESS": vn(0.5),
        "FEATURES": str(card["public"]["n_features"]), "MARK_HOURS": str(round(rules["mark_hours"])), "DAY_HOURS": str(round(rules["monitor_hours"])),
        "OTHER": vn(float(table("round36_other_healthy_hours.csv", recordings=str(round(rules["mark_hours"])))["auroc_median"])),
        "TRIALS": str(last_number(ROOT / "reports" / "nhat_ky_huan_luyen.md", r"^\| (\d+) \|")), "RULED": str(ruled()), "QUESTIONS": str(last_number(ROOT / "docs" / "phan_bien.md", r"^### (\d+)\. ")),
        "BAND_OFF": reasons()["WHY_OUT"], "HIVES": {4: "Bốn"}[len(hives)],
        "BLIND_HIVE": vn(float(table("round29_number_chosen_blind.csv", test="hive")["auroc"])), "BLIND_DEVICE": vn(float(table("round29_number_chosen_blind.csv", test="device")["auroc"])),
        "WATCH": per100(levels["watch"]["sensitivity"]), "FALSE": per100(1 - levels["watch"]["specificity"]),
        "CHART": chart(next(x for x in hives if x["id"] == "S4"), rules), "ROWS": "".join(rows),
        "AXIS": "".join(f'<i style="left:{at(v)}">{label}</i>' for v, label in ((0.5, "0,50 đoán mò"), (0.75, "0,75"), (1.0, "1,00"))),
    }
    page = TEMPLATE.read_text(encoding="utf-8")
    for k, v in tokens.items():
        assert f"@@{k}@@" in page, f"the template does not use {k}"
        page = page.replace(f"@@{k}@@", v if k in ("CHART", "ROWS", "AXIS") else html.escape(v, quote=False))
    left = set(re.findall(r"@@([A-Z0-9_]+)@@", page)) - {"PRINT"}
    assert not left, f"unfilled: {left}"
    return page.replace("@@PRINT@@", hashlib.sha256(page.encode()).hexdigest()[:8])


def printed(pdf: bytes) -> str:
    """The title a browser wrote into a PDF."""
    found = re.search(rb"/Title\s*<([0-9A-Fa-f]+)>", pdf)
    return bytes.fromhex(found[1].decode()).decode("utf-16") if found else ""


def main() -> int:
    page = filled()
    title = html.unescape(page.split("<title>", 1)[1].split("</title>", 1)[0])
    if "--check" in sys.argv[1:]:
        same = PDF.is_file() and printed(PDF.read_bytes()) == title
        print(f"{PDF.relative_to(ROOT)} is up to date" if same else f"stale: {PDF.relative_to(ROOT)}; run python web/build_summary.py", file=sys.stdout if same else sys.stderr)
        return 0 if same else 1

    import threading
    from functools import partial
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

    from playwright.sync_api import sync_playwright

    class Here(SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Here, directory=str(STATIC)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        tab = browser.new_page()
        tab.route("**/tom-tat.html", lambda r: r.fulfill(body=page, content_type="text/html; charset=utf-8"))
        tab.goto(f"http://127.0.0.1:{server.server_port}/tom-tat.html")
        tab.evaluate("""async (where) => { const { drawn } = await import('./qr.js');
          document.querySelector('[data-code]').innerHTML = `${drawn(where, 'Mã quét mở kho mã nguồn')}<span>Mã nguồn, trang web, tài liệu</span>`;
          const i = document.querySelector('.top img'), c = document.createElement('canvas'), g = c.getContext('2d');
          await i.decode(); c.width = i.naturalWidth; c.height = i.naturalHeight; g.drawImage(i, 0, 0);
          const d = g.getImageData(0, 0, c.width, c.height); // on white paper the lamplight on the ground would be a pale square
          for (let k = 3; k < d.data.length; k += 4) if (d.data[k] < 40) d.data[k] = 0;
          g.putImageData(d, 0, 0); i.src = c.toDataURL(); await i.decode();
          await document.fonts.ready; }""", REPO)
        high = tab.evaluate("[document.body.scrollHeight, document.body.clientHeight, document.body.scrollWidth, document.body.clientWidth, document.querySelector('.end').getBoundingClientRect().bottom]")
        assert high[0] <= high[1] and high[2] <= high[3] and high[1] - high[4] >= 30, f"the page does not fit, or a printer would cut its last line: {high}"   # 30 px are 8 mm
        tab.pdf(path=PDF, prefer_css_page_size=True, print_background=True)
        if "--picture" in sys.argv[1:]:
            tab.set_viewport_size({"width": 794, "height": 1123})
            tab.screenshot(path=sys.argv[-1], scale="css")
        browser.close()
    print(PDF.relative_to(ROOT), PDF.stat().st_size // 1024, "KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
