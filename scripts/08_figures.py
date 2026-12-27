"""Figures for the README and the write-up, drawn from the tables of the earlier steps.

    python scripts/08_figures.py            # all of them
    python scripts/08_figures.py results    # one or more by name

Every figure reads ``reports/tables``, ``reports/predictions/final_hive.csv`` and
``reports/final.json``, all kept in this repository; nothing is measured here. (``three_steps`` also
draws the spectrogram of one sample recording of the web page.) One figure answers one question: its
title is the answer, the line under it says how to read it.

Colours: queenright and the first series blue, queenless and the second series orange, a new queen
not yet accepted and the third series aqua. A series is also told apart by its marker, so a print in
grey still reads. The dashed line at 0.5 is always a guess.
"""

from __future__ import annotations

import json
import sys
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.artist import Artist
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.font_manager import fontManager
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from matplotlib.patheffects import withStroke
from matplotlib.ticker import MaxNLocator

import _bootstrap  # noqa: F401
from beehive.config import FIGURES_DIR, PREDICTIONS_DIR, REPORTS_DIR, TABLES_DIR, ensure_dirs
from beehive.misleads import LIMIT, ranked

BLUE, ORANGE, AQUA, GREY = "#257de0", "#f47230", "#00b894", "#8a94a3"
INK, MUTED, GRID = "#1c2430", "#5d6878", "#e3e7ec"
MARKER = {BLUE: "o", ORANGE: "D", AQUA: "s", GREY: "o"}
WIDTH, TITLE, BASE, SMALL = 8.0, 13, 10, 9  # inches, points: about 1.8 px a point on a GitHub page
SPLIT_VI = {"random": "Phút ngẫu nhiên", "recording": "Giờ chưa nghe", "day": "Ngày chưa nghe", "hive": "Tổ chưa nghe",
            "cohort": "Tổ và đợt chưa nghe", "device": "Máy ghi chưa nghe"}
SPLITS = tuple(SPLIT_VI)
MODEL_VI = {"logreg": "Hồi quy logistic", "svm_rbf": "SVM (RBF)", "random_forest": "Rừng ngẫu nhiên", "xgboost": "XGBoost", "lightgbm": "LightGBM"}
NUMBER = [*"không một hai ba bốn năm sáu bảy tám chín mười".split(), "mười một", "mười hai", "mười ba"]
INSTALLED = {f.name for f in fontManager.ttflist}

plt.rcParams.update({
    "font.family": [f for f in ("Inter", "Segoe UI", "DejaVu Sans") if f in INSTALLED], "font.size": BASE, "axes.labelsize": BASE, "xtick.labelsize": SMALL, "ytick.labelsize": BASE,
    "legend.fontsize": SMALL, "text.color": INK, "axes.labelcolor": MUTED, "axes.edgecolor": GRID, "xtick.color": MUTED, "ytick.color": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.grid": True, "axes.grid.axis": "x", "axes.axisbelow": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "xtick.major.size": 0, "ytick.major.size": 0, "legend.frameon": False, "savefig.dpi": 200,
})


def vn(x: float, digits: int = 2) -> str:
    """A number as Vietnamese writes it: a comma for the decimals, a real minus sign."""
    return f"{x:.{digits}f}".replace(".", ",").replace("-", "−")


def signed(x: float) -> str:
    return ("+" if x > 0 else "") + vn(x)


def sheet(height: float, title: str, how: str, legend: list | None = None, rows: int = 1, cols: int = 1, left: float = 2.0, right: float = 0.35,
          bottom: float = 0.62, head: float = 0.0, **kw):
    """A figure whose title block and margins are set in inches, so all of them line up: the answer,
    how to read it (one or two lines), an optional legend row, then the plot."""
    lines = how.count("\n") + 1
    fig, ax = plt.subplots(rows, cols, figsize=(WIDTH, height), **kw)
    fig.text(0.14 / WIDTH, 1 - 0.14 / height, title, ha="left", va="top", fontsize=TITLE, fontweight=600)
    fig.text(0.14 / WIDTH, 1 - 0.47 / height, how, ha="left", va="top", fontsize=BASE, color=MUTED, linespacing=1.4)
    top = 0.47 + 0.205 * lines + 0.12
    if legend:
        fig.legend(handles=legend, loc="upper left", bbox_to_anchor=(0.08 / WIDTH, 1 - top / height), ncol=len(legend), handletextpad=0.5, columnspacing=1.5, borderaxespad=0.2, handlelength=1.5)
        top += 0.3
    fig.subplots_adjust(left=left / WIDTH, right=1 - right / WIDTH, bottom=bottom / height, top=1 - (top + 0.1 + head) / height, hspace=0.32, wspace=0.12)
    return fig, ax


def beside(fig, x: float, y: float, title: str, text: str) -> None:
    """A row's name and what it means, in the left margin; x and y in inches from the figure's top left.
    Each line is placed by itself, so accents do not push the lines apart."""
    height = fig.get_figheight()
    fig.text(x / WIDTH, 1 - (y + 0.16) / height, title, ha="left", va="baseline", fontsize=BASE + 1, fontweight=600)
    for i, line in enumerate(text.split("\n")):
        fig.text(x / WIDTH, 1 - (y + 0.40 + 0.185 * i) / height, line, ha="left", va="baseline", fontsize=SMALL, color=MUTED)


def key(colour: str, label: str, line: bool = False, hollow: bool = False):
    return Line2D([], [], color=colour, marker=MARKER[colour], ms=7, mfc="white" if hollow else colour, mew=1.6, lw=1.6 if line else 0, label=label)


def save(fig, name: str) -> None:
    fig.savefig(FIGURES_DIR / f"{name}.png", facecolor="white")
    FIGURES[name] = fig
    print(f"  {name}.png")


FIGURES: dict[str, plt.Figure] = {}
CLEAR: dict[str, Any] = {"path_effects": [withStroke(linewidth=3, foreground="white")]}  # a number that may stand on a line keeps clear of it


def auroc_axis(ax, lo: float = 0.25, hi: float = 1.0, ticks=(0.25, 0.5, 0.75, 1.0), label: str = "AUROC", guess: bool = True) -> None:
    ax.set_xlim(lo - 0.02, hi + 0.02)
    ax.set_xticks(ticks, [vn(t) for t in ticks])
    ax.axvline(0.5, color=MUTED, lw=1, ls=(0, (4, 3)), zorder=1)
    if guess:
        ax.annotate("đoán mò", (0.5, 1), xycoords=("data", "axes fraction"), xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=SMALL, color=MUTED)
    ax.set_xlabel(label)


def dot(ax, x: float, y: float, colour: str, hollow: bool = False, z: float = 4) -> None:
    ax.plot(x, y, MARKER[colour], ms=8, color=colour, mfc="white" if hollow else colour, mew=1.8, zorder=z)


def rows_of(ax, labels: list[str], bold: tuple[int, ...] = ()) -> None:
    ax.set_yticks(range(len(labels)), labels)
    ax.set_ylim(len(labels) - 0.5, -0.5)
    for i, t in enumerate(ax.get_yticklabels()):
        if i in bold:
            t.set_fontweight(600)


# ------------------------------------------------------------------ the results in one picture
def farm_summary() -> pd.DataFrame:
    return pd.read_csv(TABLES_DIR / "round15_urban_summary.csv").set_index("measure")


def belief(ci_low: float, p_shift: float | None) -> tuple[str, str]:
    """How far a trial can be believed: (marker fill, words). Two tests have to agree: the 95 % interval
    lies above a guess, and the score follows the queen's real dates better than shifted ones
    (``round14_claims.py``, whose rule set p <= 0.10 before it was run)."""
    passed = int(ci_low > 0.5) + int(p_shift is not None and p_shift <= 0.10)
    return (("none", "Chưa hơn đoán mò"), ("left", "Chưa chắc"), ("full", "Nhận ra được"))[passed]


def results(final: dict) -> None:
    farm = farm_summary().loc["primary: daily score, pooled"]
    shift = pd.read_csv(TABLES_DIR / "round14_claims_placebo.csv").groupby("protocol")["p_combined"].first()
    trials = [(name, how, b["auroc"], b["ci_low"], b["ci_high"], p) for name, how, b, p in (
        ("Tổ chưa từng nghe", "học ba tổ, chấm tổ còn lại", final["protocols"]["hive"]["own_mark_day"], shift["hive"]),
        ("Máy ghi chưa từng nghe", "học một máy, chấm máy kia cùng kiểu", final["protocols"]["device"]["own_mark_day"], shift["device"]),
        ("Đợt thay chúa chưa từng nghe", "giấu cả hai tổ bị bắt chúa cùng ngày", final["protocols"]["cohort"]["own_mark_day"], shift["cohort"]),
        ("Trại mới ở Montréal, Canada", "trại khác, máy khác, mô hình giữ nguyên", farm, None))]
    fig, ax = sheet(3.9, "Nhận ra được trên tổ lạ, chưa chắc hoặc chưa được ở ba phép thử khó hơn",
                    "AUROC của điểm ngày, thanh là khoảng ước lượng 95%. Chấm đặc: khoảng nằm trên 0,50 và điểm bám ngày bắt\nchúa thật hơn các ngày dịch đi (p ≤ 0,10). Nửa đặc: chỉ được một trong hai điều. Rỗng: không được điều nào.", left=2.95, right=1.75, bottom=0.6, head=0.12)
    for i, (name, how, v, lo, hi, p) in enumerate(trials):
        fill, words = belief(lo, p)
        colour = GREY if fill == "none" else BLUE
        ax.plot([lo, hi], [i, i], color=colour, lw=5, alpha=0.35, solid_capstyle="round", zorder=2)
        ax.plot(v, i, "o", ms=9, color=colour, mfc="white" if fill == "none" else colour, mfcalt="white", fillstyle="left" if fill == "left" else "full", mew=1.8, zorder=4)
        ax.annotate(name, (0, i), xycoords=("axes fraction", "data"), xytext=(-198, 5), textcoords="offset points", va="center", fontweight=600)
        ax.annotate(how, (0, i), xycoords=("axes fraction", "data"), xytext=(-198, -9), textcoords="offset points", va="center", fontsize=SMALL, color=MUTED)
        ax.annotate(vn(v), (1, i), xycoords=("axes fraction", "data"), xytext=(10, 6), textcoords="offset points", va="center", fontsize=TITLE, fontweight=600, color=MUTED if fill == "none" else INK)
        ax.annotate(words, (1, i), xycoords=("axes fraction", "data"), xytext=(10, -9), textcoords="offset points", va="center", fontsize=SMALL, color=MUTED)
    ax.set_yticks([])
    ax.set_ylim(3.5, -0.5)
    auroc_axis(ax, 0.4, 1.0, (0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0), "AUROC: trong 100 lần so, máy xếp đúng bao nhiêu")
    save(fig, "results")


# ------------------------------------------------------------------ how a reminder is made, on a real hive
def spectrogram(path, seconds: float = 60.0) -> tuple[np.ndarray, tuple]:
    """Level in dB of one recording, 0 to 4 kHz: the front end's own 64-ms frames, 20 ms apart."""
    import soundfile

    y, sr = soundfile.read(path, always_2d=True)
    y = y.mean(axis=1)[: int(seconds * sr)]
    n, hop = round(0.064 * sr), round(0.020 * sr)
    frames = np.lib.stride_tricks.sliding_window_view(y, n)[::hop] * np.hanning(n)
    db = 10 * np.log10(np.abs(np.fft.rfft(frames, axis=1)) ** 2 + 1e-12).T
    keep = np.fft.rfftfreq(n, 1 / sr) <= 4000
    return db[keep], (0, len(y) / sr, 0, 4)


def three_steps(final: dict) -> None:
    hive, sample, listened = "S4", "s4-queenless1-1", "26/06 lúc 08:49"
    lines = json.loads((REPORTS_DIR.parent / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    watch, alarm = lines["monitor_watch"], lines["monitor_threshold"]
    g = pd.read_csv(PREDICTIONS_DIR / "final_hive.csv", parse_dates=["time"]).query("hive == @hive").sort_values("time").reset_index(drop=True)
    out, back = g["time"][g["status"] == 1].iloc[0], g["time"][g["status"] == 2].iloc[0]  # queen taken out; a new one put in
    g = g[g["time"] < back]
    scored = g[~g["baseline"].astype(bool)]
    after = scored[scored["time"] >= out]
    first = {name: after[after["score_smooth"] >= line].iloc[0] for name, line in (("watch", watch), ("alarm", alarm))}
    wait = {name: round((row["time"] - out).total_seconds() / 3600) for name, row in first.items()}

    height, x0, x1 = 7.0, 2.95, 7.72
    fig = plt.figure(figsize=(WIDTH, height))
    fig.text(0.14 / WIDTH, 1 - 0.14 / height, "Ba bước từ tiếng ong tới lời nhắc", ha="left", va="top", fontsize=TITLE, fontweight=600)
    fig.text(0.14 / WIDTH, 1 - 0.47 / height, f"Ví dụ thật: tổ {hive}, tháng 6/2022, do mô hình chưa từng nghe tổ này chấm. Đây là tổ máy nghe rõ nhất;\ntổ S1 bị bắt chúa cùng chiều hôm đó mà khoảng hai ngày sau mới có lời nhắc đầu tiên.",
             ha="left", va="top", fontsize=BASE, color=MUTED, linespacing=1.4)
    tops, tall = (1.42, 3.1, 5.02), (1.2, 1.35, 1.5)
    axes = [fig.add_axes((x0 / WIDTH, 1 - (t + h) / height, (x1 - x0) / WIDTH, h / height)) for t, h in zip(tops, tall)]
    words = (("1. Nghe", "Mỗi giờ ghi một đoạn. Mỗi phút\nthành 522 con số tả tiếng ong\ndao động ra sao, rồi thành một\nđiểm: càng cao càng đáng ngờ."),
             ("2. So với chính nó", "Mỗi tổ có tiếng riêng. Lấy 12 giờ\nđầu, lúc tổ còn ổn, làm mốc rồi\ntrừ mốc khỏi mọi điểm sau đó.\nTừng giờ vẫn còn nhảy nhiều."),
             ("3. Gộp cả ngày rồi nhắc", f"Lấy trung bình 24 giờ gần nhất, đọc\ntheo hai vạch của sản phẩm: từ {vn(watch)}\nlà theo dõi, từ {vn(alarm)} là báo động.\nLúc đó sổ nhắc người nuôi mở tổ."))
    for (name, text), t in zip(words, tops):
        beside(fig, 0.14, t - 0.03, name, text)

    listen, hourly, daily = axes
    db, extent = spectrogram(REPORTS_DIR.parent / "web" / "static" / "samples" / f"{sample}.ogg")
    lo, hi = np.percentile(db, (20, 99.7))
    listen.imshow(db, origin="lower", aspect="auto", extent=extent, vmin=lo, vmax=hi, cmap=LinearSegmentedColormap.from_list("sound", ("#ffffff", "#9cc3f3", BLUE, "#0d2f5c")), interpolation="antialiased")
    listen.set_xticks([0, 15, 30, 45, 60], ["0", "15", "30", "45", "60 giây"])
    listen.get_xticklabels()[-1].set_horizontalalignment("right")
    listen.set_yticks([0, 2, 4], ["0", "2 kHz", "4 kHz"])
    listen.set_title(f"Phổ âm của một phút ghi trong tổ, {listened}", loc="left", fontsize=SMALL, color=MUTED, pad=5)

    mark = g[g["baseline"].astype(bool)]
    for ax in (hourly, daily):
        ax.axvspan(mark["time"].iloc[0], mark["time"].iloc[-1] + pd.Timedelta(hours=1), fc="white", ec=GREY, hatch="////", lw=0, alpha=0.55, zorder=1)
        ax.axvline(out, color=INK, lw=1.2, zorder=2)
        ax.set_xlim(g["time"].iloc[0], g["time"].iloc[-1] + pd.Timedelta(hours=1))
        days = pd.date_range(g["time"].iloc[0].normalize() + pd.Timedelta(days=1), g["time"].iloc[-1].normalize(), freq="1D")
        ax.set_xticks(days, [f"{d:%d/%m}" for d in days])
        ax.yaxis.set_major_formatter(lambda v, _: vn(v, 1))
    hourly.axhline(0, color=MUTED, lw=1, ls=(0, (4, 3)), zorder=2)
    hourly.plot(g["time"], g["score_own"], "o", ms=4.5, color=BLUE, mec="white", mew=0.6, zorder=3)
    hourly.set_ylim(-1.15, 1.75)
    hourly.set_yticks([-1, 0, 1])
    hourly.set_title("Điểm từng giờ, đã trừ mốc", loc="left", fontsize=SMALL, color=MUTED, pad=5)
    hourly.annotate("12 giờ\nlàm mốc", (mark["time"].iloc[0], 1.62), xytext=(5, 0), textcoords="offset points", va="top", fontsize=SMALL, linespacing=1.2, zorder=6, **CLEAR)
    hourly.annotate("bắt chúa ra", (out, 1.62), xytext=(5, 0), textcoords="offset points", va="top", fontsize=SMALL, fontweight=600, zorder=6, **CLEAR)

    top, start, end = 0.62, mark["time"].iloc[-1] + pd.Timedelta(hours=1), g["time"].iloc[-1] + pd.Timedelta(hours=1)
    daily.fill_between([start, end], watch, alarm, color=ORANGE, alpha=0.13, lw=0, zorder=0.5)
    daily.fill_between([start, end], alarm, top, color=ORANGE, alpha=0.3, lw=0, zorder=0.5)
    daily.plot(scored["time"], scored["score_smooth"], color=INK, lw=2, zorder=4)
    for name in ("watch", "alarm"):
        at = (first[name]["time"], first[name]["score_smooth"])
        daily.plot(*at, "o", ms=8, color=INK, mec="white", mew=1.4, zorder=5)
        daily.annotate(f"sau {wait[name]} giờ", at, xytext=(7, -7), textcoords="offset points", va="top", fontsize=SMALL, fontweight=600, zorder=6)
    daily.set_ylim(-0.17, top)
    daily.set_yticks([0, 0.2, 0.4, 0.6])
    daily.set_title("Điểm ngày: trung bình 24 giờ gần nhất", loc="left", fontsize=SMALL, color=MUTED, pad=5)
    for y, text in (((alarm + top) / 2, "Báo động"), ((watch + alarm) / 2, "Theo dõi"), (-0.11, "Ổn")):
        daily.annotate(text, (start, y), xytext=(6, 0), textcoords="offset points", ha="left", va="center", fontsize=SMALL, fontweight=600, zorder=6)
    for ax in axes:
        ax.grid(visible=False)
        ax.tick_params(axis="both", labelsize=SMALL, colors=MUTED)
    for ax in (hourly, daily):
        ax.grid(axis="y", visible=True)
    save(fig, "three_steps")


# ------------------------------------------------------------------ the two levels, in hours a keeper can count
def per_hundred(final: dict) -> None:
    block = final["protocols"]["hive"]
    levels = [(name, round(b["operating_point"]["sensitivity"] * 100), round((1 - b["operating_point"]["specificity"]) * 100)) for name, b in (("theo dõi", block["watch"]), ("báo động", block))]
    each = sorted((r["caught_share"], r["hive"]) for r in block["watch"]["replay"])
    good, bad = BLUE, ORANGE
    square: dict[str, Any] = {"marker": "s", "ls": "", "ms": 7, "mew": 1.3}
    names = [Line2D([], [], color=good, label="nhắc đúng", **square), Line2D([], [], color=bad, mfc="white", label="bỏ sót", **square),
             Line2D([], [], color=bad, label="nhắc nhầm", **square), Line2D([], [], color=GREY, mfc="white", label="để yên, đúng", **square)]
    fig, axes = sheet(4.35, f"Trong 100 giờ có vấn đề, mức theo dõi nhắc được {levels[0][1]}, mức báo động {levels[1][1]}",
                      f"Mỗi ô là một giờ. Ô tô kín là lúc máy nhắc; màu cam là chỗ máy sai. Bốn tổ gộp lại, mỗi tổ do mô hình chưa từng nghe\ntổ đó chấm. Từng tổ khác nhau nhiều: mức theo dõi nhắc được {each[0][0]:.0%} số giờ có vấn đề ở {each[0][1]}, {each[-1][0]:.0%} ở {each[-1][1]}.",
                      names, rows=2, cols=2, left=1.75, right=0.3, bottom=0.42, head=0.3)
    for col, (level, caught, nagged) in enumerate(levels):
        for row, (n, on, off) in enumerate(((caught, good, bad), (nagged, bad, GREY))):
            ax = axes[row][col]
            for k in range(100):
                x, y = divmod(k, 5)
                filled = k < n
                ax.add_patch(Rectangle((x + 0.11, y + 0.11), 0.78, 0.78, fc=on if filled else "white", ec=on if filled else off, lw=1.1, alpha=1 if filled else 0.75))
            ax.set_xlim(0, 20)
            ax.set_ylim(5, 0)
            ax.set_aspect("equal", anchor="W")
            ax.axis("off")
            ax.annotate(f"{n} nhắc đúng, {100 - n} bỏ sót" if row == 0 else f"{n} nhắc nhầm, {100 - n} để yên", (0, 0), xycoords="axes fraction", xytext=(1, -5), textcoords="offset points", va="top", fontsize=BASE)
        axes[0][col].set_title(f"Mức {level}", loc="left", fontsize=BASE, fontweight=600, pad=8)
    for row, (name, how) in enumerate((("100 giờ có vấn đề", "mất chúa, hoặc chúa mới\nchưa được nhận"), ("100 giờ yên ổn", "có chúa cũ, hoặc đã nhận\nchúa mới"))):
        beside(fig, 0.14, (1 - axes[row][0].get_position().y1) * fig.get_figheight() - 0.03, name, how)
    save(fig, "per_hundred")


# ------------------------------------------------------------------ the four hives, hour by hour
BAND = {0: (BLUE, 0.14), 1: (ORANGE, 0.22), 2: (AQUA, 0.2), 3: (BLUE, 0.14)}


def timeline(final: dict) -> None:
    rec = pd.read_csv(PREDICTIONS_DIR / "final_hive.csv", parse_dates=["time"]).sort_values(["hive", "time"])
    block = final["protocols"]["hive"]
    hives = sorted(rec["hive"].unique())
    names: list[Artist] = [Patch(fc=c, alpha=a + 0.12, lw=0, label=n) for (c, a), n in ((BAND[0], "Có chúa"), (BAND[1], "Mất chúa"), (BAND[2], "Chúa mới chưa được nhận"))]
    names += [Patch(fc="white", ec=GREY, hatch="////", lw=0, label="Giờ làm mốc"), Line2D([], [], color=INK, lw=1, ls=(0, (1, 2)), label="Vạch theo dõi"),
              Line2D([], [], color=INK, lw=1, ls=(0, (5, 3)), label="Vạch báo động")]
    fig, axes = sheet(8.4, "Sau khi mất chúa, S3, S4 và S5 có lúc vượt vạch báo động, S1 thì không",
                      "Đường đen là điểm ngày của tổ, do mô hình chưa từng nghe tổ đó chấm. Nền màu là ghi chép của người nuôi.\nHai vạch của mỗi tổ được đặt từ ba tổ còn lại.",
                      names, rows=len(hives), left=0.75, right=1.55, bottom=0.4)
    for ax, hive in zip(axes, hives):
        g = rec[rec["hive"] == hive].reset_index(drop=True)
        t, status, base = g["time"].to_numpy(), g["status"].to_numpy(), g["baseline"].to_numpy().astype(bool)
        change = np.flatnonzero((np.diff(status) != 0) | (np.diff(t) > np.timedelta64(3, "h"))) + 1
        for a, b in zip([0, *change], [*change, len(g)]):
            colour, alpha = BAND[int(status[a])]
            ax.axvspan(t[a], t[b - 1] + np.timedelta64(1, "h"), color=colour, alpha=alpha, lw=0, zorder=1)
        ax.axvspan(t[base][0], t[base][-1] + np.timedelta64(1, "h"), fc="white", ec=GREY, hatch="////", lw=0, zorder=1.5)
        y = np.where(base, np.nan, g["score_smooth"].to_numpy(float))
        for part in np.split(np.arange(len(g)), np.flatnonzero(np.diff(t) > np.timedelta64(3, "h")) + 1):
            ax.plot(t[part], y[part], color=INK, lw=1.7, zorder=3)
        ax.axhline(block["thresholds"][hive], color=INK, lw=1, ls=(0, (5, 3)), zorder=2)
        ax.axhline(block["watch"]["thresholds"][hive], color=INK, lw=1, ls=(0, (1, 2)), zorder=2)
        caught = {k: next(r["caught_share"] for r in b["replay"] if r["hive"] == hive) for k, b in (("watch", block["watch"]), ("alarm", block))}
        ax.annotate(f"Tổ {hive}", (1, 0.86), xycoords="axes fraction", xytext=(10, 0), textcoords="offset points", fontweight=600, va="center")
        ax.annotate(f"theo dõi bắt {caught['watch']:.0%}\nbáo động bắt {caught['alarm']:.0%}\nsố giờ có vấn đề", (1, 0.5), xycoords="axes fraction", xytext=(10, 0), textcoords="offset points",
                    fontsize=SMALL, color=MUTED, va="center", linespacing=1.4)
        ax.grid(axis="x", visible=False)
        ax.grid(axis="y", visible=True)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5, steps=[1, 2, 5, 10]))
        ax.yaxis.set_major_formatter(lambda v, _: vn(v, 1))
        ax.tick_params(axis="y", labelsize=SMALL, colors=MUTED)
        days = pd.date_range(g["time"].iloc[0].normalize() + pd.Timedelta(days=1), g["time"].iloc[-1].normalize(), freq="4D" if len(g) > 300 else "1D")
        ax.set_xticks(days, [f"{d:%d/%m}" for d in days])
        ax.margins(x=0.005, y=0.12)
    fig.text(0.16 / WIDTH, 0.5, "Điểm so với mốc của tổ", rotation=90, va="center", ha="left", color=MUTED)
    save(fig, "timeline")


# ------------------------------------------------------------------ the farm the model never heard
def new_farm(final: dict) -> None:
    rec = pd.read_csv(TABLES_DIR / "round15_urban_recordings.csv", parse_dates=["time"])
    summary = farm_summary()
    card = json.loads((REPORTS_DIR.parent / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    days = sorted(rec["time"].dt.normalize().unique())
    # the recorded days stand side by side; a gap of days that were not recorded takes half a day of paper
    at, x = {}, 0.0
    for a, b in zip(days, [*days[1:], None]):
        at[a] = x
        x += 1.0 if b is None or (b - a).days == 1 else 1.5
    kind = {"QL": (ORANGE, 0.22), "QR": (BLUE, 0.14), "NQ": (BLUE, 0.14)}
    names = [Patch(fc=ORANGE, alpha=0.34, lw=0, label="Mất chúa"), Patch(fc=BLUE, alpha=0.26, lw=0, label="Có chúa"), Patch(fc="white", ec=GREY, hatch="////", lw=0, label="Giờ làm mốc"),
             Line2D([], [], color=INK, lw=1, ls=(0, (1, 2)), label="Vạch theo dõi"), Line2D([], [], color=INK, lw=1, ls=(0, (5, 3)), label="Vạch báo động")]
    fig, axes = sheet(6.4, "Trại mới: một tổ xếp đúng gần hết, hai tổ xếp ngược chiều",
                      "Điểm ngày của mô hình phát hành trên ba tổ UrBAN 2022, nhãn theo biên bản kiểm tra tổ. Điểm phải cao ở nền cam.\nTổ 3690 mất chúa vào tháng 6 và có chúa vào tháng 7, nên chưa biết máy nghe ra chúa hay nghe ra mùa.",
                      names, rows=3, left=0.75, right=1.55, bottom=0.4, sharex=True, sharey=True)
    for ax, hive in zip(axes, ("HIVE-3690", "HIVE-3693", "HIVE-6")):
        g = rec[rec["hive"] == hive].sort_values("time")
        place = g["time"].dt.normalize().map(at) + (g["time"] - g["time"].dt.normalize()) / pd.Timedelta(days=1)
        for day, d in g.groupby(g["time"].dt.normalize()):
            label = d["label"].iloc[-1]
            if label in kind:
                ax.axvspan(at[day], at[day] + 1, color=kind[label][0], alpha=kind[label][1], lw=0, zorder=1)
        mark = g["is_mark"].astype(bool)
        ax.axvspan(place[mark].min(), place[mark].max() + 0.02, fc="white", ec=GREY, hatch="////", lw=0, zorder=1.5)
        scored = g[~mark & g["label"].isin(list(kind))]
        px, t = place[scored.index].to_numpy(), scored["time"].to_numpy()
        for part in np.split(np.arange(len(scored)), np.flatnonzero(np.diff(t) > np.timedelta64(18, "h")) + 1):
            ax.plot(px[part], scored["day_score"].to_numpy()[part], color=INK, lw=1.7, zorder=3)
        ax.axhline(card["monitor_threshold"], color=INK, lw=1, ls=(0, (5, 3)), zorder=2)
        ax.axhline(card["monitor_watch"], color=INK, lw=1, ls=(0, (1, 2)), zorder=2)
        inside = float(summary.loc[f"S1 inside {hive}", "auroc"])
        ax.annotate(f"Tổ {hive[5:]}", (1, 0.8), xycoords="axes fraction", xytext=(10, 0), textcoords="offset points", fontweight=600, va="center")
        ax.annotate(f"AUROC trong tổ {vn(inside)}\n{'xếp đúng chiều' if inside > 0.5 else 'xếp ngược chiều'}", (1, 0.52), xycoords="axes fraction", xytext=(10, 0), textcoords="offset points",
                    fontsize=SMALL, color=MUTED, va="center", linespacing=1.4)
        ax.grid(axis="x", visible=False)
        ax.grid(axis="y", visible=True)
        ax.yaxis.set_major_formatter(lambda v, _: vn(v, 1))
        ax.tick_params(axis="y", labelsize=SMALL, colors=MUTED)
        ax.margins(y=0.08)
    ax.set_xlim(0, x)
    shown = days[::2]
    ax.set_xticks([at[d] + 0.5 for d in shown], [f"{pd.Timestamp(d):%d/%m}" for d in shown])
    fig.text(0.16 / WIDTH, 0.44, "Điểm so với mốc của tổ", rotation=90, va="center", ha="left", color=MUTED)
    save(fig, "new_farm")


# ------------------------------------------------------------------ beside the papers, scored their way
def published(final: dict) -> None:
    """AUROC only: papers that report accuracy alone are named in words, not drawn on this axis."""
    papers = pd.read_csv(TABLES_DIR / "published_auroc.csv")
    ours = pd.read_csv(TABLES_DIR / "ml_final.csv").set_index("protocol")["alarm_auroc"]
    everything = pd.read_csv(TABLES_DIR / "ml_ladder.csv").query("features == 'acoustic' and model == 'lightgbm' and protocol == 'random'")["alarm_auroc"].iloc[0]
    nuhive = pd.read_csv(TABLES_DIR / "round13c_full_files.csv").groupby("arm")["auroc"].mean()  # both directions, same number of seeds
    farm = farm_summary().loc["S2 per recording, no mark, pooled", "auroc"]
    of = lambda split, hives: papers.query("split == @split and hives == @hives")["auroc"].tolist()
    rows: tuple = (
        ("Chia ngẫu nhiên", "phút kế bên đã nằm trong phần học", [], "các bài chỉ báo độ đúng: 95 đến 99%", [(ours["random"], False), (everything, False)]),
        ("Tổ lạ: 2 tổ NU-Hive", "mỗi trạng thái đúng một ngày ghi", of("unseen hive", 2), "", [(nuhive["motion_units"], False), (nuhive["svm_file"], True)]),
        ("Tổ lạ: 4 tổ ở California", "bộ dữ liệu của Nghe Tổ", [], "bài cùng bốn tổ chỉ báo độ đúng: 34 đến 80%", [(final["protocols"]["hive"]["raw"]["auroc"], False)]),
        ("Tổ lạ: 3.285 tổ", "kho riêng của nhóm Abdollahi", of("unseen hive", 3285), "", []),
        ("Trại lạ", "bài: 47 trại; Nghe Tổ: 3 tổ ở Montréal", of("unseen apiary", 3285), "", [(farm, False)]),
    )
    fig, ax = sheet(4.75, "Ở trại lạ, bài tốt nhất tìm được đạt 0,63; Nghe Tổ đạt 0,50",
                    "AUROC, chấm từng đoạn hoặc từng bản ghi, không có mốc riêng của tổ. Mỗi dòng là một bộ dữ liệu khác nhau,\nnên chỉ so trong cùng một dòng.",
                    [key(ORANGE, "Bài đã công bố"), key(BLUE, "Nghe Tổ"), key(BLUE, "Công thức của bài, nhóm làm lại", hollow=True)], left=2.95, head=0.12)
    for i, (name, how, theirs, words, mine) in enumerate(rows):
        for v in theirs:
            dot(ax, v, i - 0.17, ORANGE)
        if theirs:
            ax.annotate(vn(max(theirs)), (max(theirs), i - 0.17), xytext=(8, 0), textcoords="offset points", va="center", fontsize=BASE, fontweight=600)
        if words:
            ax.annotate(words, (1.0, i - 0.17), xytext=(4, 0), textcoords="offset points", ha="right", va="center", fontsize=SMALL, color=MUTED, zorder=6, **CLEAR)
        for v, hollow in mine:
            dot(ax, v, i + 0.17, BLUE, hollow=hollow)
            ax.annotate(vn(v), (v, i + 0.17), xytext=(8, 0), textcoords="offset points", va="center", fontsize=BASE, zorder=6, **CLEAR)
        ax.annotate(name, (0, i), xycoords=("axes fraction", "data"), xytext=(-202, 6), textcoords="offset points", va="center", fontweight=600)
        ax.annotate(how, (0, i), xycoords=("axes fraction", "data"), xytext=(-202, -8), textcoords="offset points", va="center", fontsize=SMALL, color=MUTED)
        if i:
            ax.axhline(i - 0.5, color=GRID, lw=0.8, zorder=0)
    ax.set_yticks([])
    ax.set_ylim(len(rows) - 0.5, -0.5)
    auroc_axis(ax, 0.4, 1.0, (0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0))
    save(fig, "published")


# ------------------------------------------------------------------ how the test is set decides the figure
def ladder(final: dict) -> None:
    d = pd.read_csv(TABLES_DIR / "ml_ladder.csv")
    fig, ax = sheet(3.9, "Chia càng dễ, điểm càng đẹp: gần 1,00 khi chia ngẫu nhiên, quanh 0,50 trên tổ lạ",
                    "Cùng một mô hình trên toàn bộ đặc trưng âm thanh, chấm từng bản ghi một giờ, chưa có mốc.\nTừ trên xuống, phần kiểm tra càng xa phần đã học.",
                    [key(BLUE, "Hồi quy logistic"), key(ORANGE, "LightGBM")], head=0.12)
    for model, colour in (("logreg", BLUE), ("lightgbm", ORANGE)):
        v = d[d["model"] == model].set_index("protocol")["alarm_auroc"]
        for i, s in enumerate(SPLITS):
            dot(ax, v[s], i, colour)
    rows_of(ax, [SPLIT_VI[s] for s in SPLITS])
    auroc_axis(ax)
    save(fig, "ladder")


def environment(final: dict) -> None:
    d = pd.read_csv(TABLES_DIR / "env_ablation.csv")
    series = (("acoustic", "Âm thanh", BLUE), ("env", "Cảm biến và thời tiết", ORANGE), ("acoustic+env", "Ghép cả hai", AQUA))
    fig, ax = sheet(4.1, "Cảm biến học thuộc lịch: 1,00 khi chia ngẫu nhiên, 0,46 trên tổ lạ",
                    "LightGBM, chấm từng bản ghi một giờ. Nhiệt độ đổi theo ngày, mà ngày bắt chúa do thí nghiệm định sẵn.\nChia theo máy ghi vẫn để tổ cùng đợt ở phần học, nên lịch còn lộ ra (0,65).",
                    [key(c, n) for _, n, c in series], head=0.12)
    for spec, _, colour in series:
        v = d[d["features"] == spec].set_index("protocol")["alarm_auroc"]
        for i, s in enumerate(SPLITS):
            dot(ax, v[s], i, colour)
    rows_of(ax, [SPLIT_VI[s] for s in SPLITS])
    auroc_axis(ax)
    save(fig, "environment")


def own_mark(final: dict) -> None:
    steps = (("raw", "Điểm từng giờ"), ("own_mark", "Trừ mốc của tổ"), ("own_mark_day", "Trừ mốc và gộp 24 giờ"))
    groups = (("hive", "Tổ chưa nghe"), ("device", "Máy ghi chưa nghe"), ("cohort", "Đợt chưa nghe"))
    fig, axes = sheet(2.95, "So tổ với chính nó rồi gộp 24 giờ: từ 0,60 lên 0,81 trên tổ lạ",
                      "AUROC gộp cả bốn tổ với một ngưỡng chung. Thanh nhạt là khoảng ước lượng 95%, lấy mẫu lại theo ngày.",
                      cols=3, left=1.75, right=0.2, bottom=0.55, head=0.35, sharey=True)
    for ax, (split, name) in zip(axes, groups):
        for i, (step, _) in enumerate(steps):
            b = final["protocols"][split][step]
            ax.plot([b["ci_low"], b["ci_high"]], [i, i], color=BLUE, lw=5, alpha=0.3, solid_capstyle="round", zorder=2)
            dot(ax, b["auroc"], i, BLUE, hollow=b["ci_low"] <= 0.5)
            ax.annotate(vn(b["auroc"]), (b["auroc"], i), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=SMALL, zorder=6, **CLEAR)
        rows_of(ax, [n for _, n in steps], bold=(2,))
        ax.set_ylim(2.5, -0.65)
        auroc_axis(ax, 0.35, 0.95, (0.5, 0.7, 0.9), "AUROC", guess=False)
        ax.set_title(name, loc="left", fontsize=BASE, pad=8)
    save(fig, "own_mark")


# ------------------------------------------------------------------ which model, taught by what
FAMILY_VI = {"acoustic": "cả màu âm", "motion": "độ dao động", "cnn14": "CNN14"}
SHELF = "ml_cnn14_random_forest"  # the best of the zoo on the four hives, tried once on the new farm (round 17)


def zoo() -> pd.DataFrame:
    """Every model read with the product's score, one row per model and split (season_check.py)."""
    d = pd.read_csv(TABLES_DIR / "season_check.csv")
    return d[d["model"].isin(d.loc[d["split"] == "cohort", "model"])]


def model_vi(name: str) -> str:
    if name == "ml_final":
        return "Mô hình phát hành"
    _, family, model = name.split("_", 2)
    return f"{MODEL_VI[model]}, {FAMILY_VI[family]}"


def models(final: dict) -> None:
    d = zoo().pivot(index="model", columns="split", values="all")[["hive", "device", "cohort"]]
    farm = pd.read_csv(TABLES_DIR / "round17_shelf_candidate.csv").set_index("measure").loc["primary: daily score, pooled"]
    fig, ax = sheet(4.6, f"Mô hình đẹp nhất qua ba phép thử trên bốn tổ rơi về {vn(farm['candidate'])} ở trại mới",
                    f"AUROC của điểm ngày, mỗi đường là một mô hình. {len(d) - 2} đường xám là các mô hình còn lại, chỉ chấm trên bốn tổ.\nBa phép thử đầu ở California, phép thử cuối ở Montréal.",
                    [key(ORANGE, model_vi(SHELF), line=True), key(BLUE, "Mô hình phát hành", line=True)], left=0.75, right=0.35, bottom=0.55, head=0.05)
    ax.grid(axis="x", visible=False)
    ax.grid(axis="y")
    for name, r in d.iterrows():
        if name not in ("ml_final", SHELF):
            ax.plot(range(3), r, color="#c9d0d9", lw=1.4, marker="o", ms=3.5, zorder=2)
    free = ((-11, 0, "right"), (0, 1, "center"), (11, 0, "left"), (0, 1, "center"))  # the side of each test where no grey line runs
    for name, colour, last, side in ((SHELF, ORANGE, farm["candidate"], (1, 1, 1, -1)), ("ml_final", BLUE, farm["shipped"], (-1, -1, -1, 1))):
        ys = [*d.loc[name], last]
        ax.plot(range(4), ys, color=colour, lw=2.4, zorder=4)
        for x, y, up, (dx, dy, ha) in zip(range(4), ys, side, free):
            dot(ax, x, y, colour, z=5)
            ax.annotate(vn(y), (x, y), xytext=(dx, up * (11 if dy else 3 if up > 0 else 8)), textcoords="offset points", ha=ha, va="bottom" if up > 0 else "top", fontweight=600, zorder=6, **CLEAR)
    ax.axhline(0.5, color=MUTED, lw=1, ls=(0, (4, 3)), zorder=1)
    ax.annotate("đoán mò", (0.012, 0.5), xycoords=("axes fraction", "data"), xytext=(0, 3), textcoords="offset points", fontsize=SMALL, color=MUTED, **CLEAR)
    ax.axvspan(2.5, 3.35, color="#f5f7f9", zorder=0, lw=0)
    ax.set_xlim(-0.36, 3.35)
    ax.set_xticks(range(4), ["Tổ lạ", "Máy ghi lạ", "Đợt thay chúa lạ", "Trại mới"], fontsize=BASE)
    ax.tick_params(axis="x", colors=INK)
    ax.set_ylim(0.18, 0.95)
    ax.set_yticks([0.25, 0.5, 0.75], [vn(v) for v in (0.25, 0.5, 0.75)], color=MUTED, fontsize=SMALL)
    save(fig, "models")


def season(final: dict) -> None:
    d = zoo().query("split == 'hive'").set_index("model")
    d["weakest"] = d[["loss", "recovery"]].min(axis=1)
    d = d.sort_values("weakest", ascending=False)
    colour_heard = d.loc[d.index.str.startswith("ml_acoustic"), "loss"]
    fig, ax = sheet(6.3, f"Mô hình học từ màu âm nghe ra mùa: câu mất chúa chỉ còn {vn(colour_heard.min())} đến {vn(colour_heard.max())}",
                    "AUROC của điểm ngày trên tổ chưa nghe, xếp theo câu trả lời yếu hơn. Cột bên phải so đầu mùa với cuối mùa,\nlúc tổ đều yên ổn: 0,50 là không nghe ra mùa, 1,00 là chỉ nghe ra mùa.",
                    [key(ORANGE, "Mất chúa, so với lúc còn chúa cũ"), key(BLUE, "Mất chúa, so với lúc đã nhận chúa mới")], left=2.55, right=0.95, head=0.14)
    for i, r in enumerate(d.itertuples()):
        ax.plot([r.loss, r.recovery], [i, i], color="#c9d0d9", lw=2, zorder=2)
        dot(ax, r.recovery, i, BLUE, z=3)
        dot(ax, r.loss, i, ORANGE)
        ax.annotate(vn(r.early_vs_late), (1, i), xycoords=("axes fraction", "data"), xytext=(40, 0), textcoords="offset points", ha="right", va="center", fontweight=600 if r.early_vs_late >= 0.75 else 400)
    ax.annotate("kiểm mùa", (1, 1), xycoords="axes fraction", xytext=(40, 3), textcoords="offset points", ha="right", va="bottom", fontsize=SMALL, color=MUTED)
    rows_of(ax, [model_vi(n) for n in d.index], bold=tuple(i for i, n in enumerate(d.index) if n == "ml_final"))
    auroc_axis(ax)
    save(fig, "season")


def recorder(final: dict) -> None:
    other = pd.read_csv(TABLES_DIR / "ml_zoo_acoustic.csv").query("protocol == 'device'").set_index("model")["alarm_auroc_within_hive"]
    motion = pd.read_csv(TABLES_DIR / "ml_zoo_motion.csv").query("protocol == 'device'").set_index("model")["alarm_auroc_within_hive"]
    same = pd.read_csv(TABLES_DIR / "ml_recorder.csv").set_index("model")["alarm_auroc_within_hive"]
    names = ["logreg", "svm_rbf", "random_forest", "xgboost", "lightgbm"]
    fig, ax = sheet(3.7, "Đổi máy ghi: màu âm xếp ngược chiều, độ dao động thì không",
                    "AUROC trong từng tổ chưa nghe, trung bình bốn tổ, chấm từng bản ghi. Màu âm học được chính chiếc micro.",
                    [key(ORANGE, "Màu âm, máy khác"), key(AQUA, "Độ dao động, máy khác"), key(BLUE, "Màu âm, cùng máy")], left=1.75, head=0.12)
    for i, m in enumerate(names):
        for value, colour in ((other[m], ORANGE), (motion[m], AQUA), (same[m], BLUE)):
            dot(ax, value, i, colour)
    rows_of(ax, [MODEL_VI[m] for m in names])
    auroc_axis(ax)
    save(fig, "recorder")


def hives_needed(final: dict) -> None:
    d = pd.read_csv(TABLES_DIR / "ml_hives.csv")
    device, cohort = {"S1": 2, "S3": 2, "S4": 1, "S5": 1}, {"S1": "B", "S3": "A", "S4": "B", "S5": "A"}
    score = {(frozenset(r.train.split("+")), r.held_out): r.all_auroc for r in d.itertuples()}
    kinds = (("cùng máy ghi", lambda a, h: device[a] == device[h], BLUE), ("cùng đợt thay chúa", lambda a, h: cohort[a] == cohort[h], ORANGE),
             ("không liên quan", lambda a, h: device[a] != device[h] and cohort[a] != cohort[h], GREY))
    gains = [[after - score[(train - {a}, h)] for (train, h), after in score.items() if len(train) > 1 for a in train if test(a, h)] for _, test, _ in kinds]
    fig, (left, right) = sheet(3.9, "Học thêm một tổ chỉ giúp rõ khi tổ đó giống tổ đem chấm",
                               "Mỗi tổ được chấm bằng mô hình học từ một, hai hoặc ba tổ khác, thử mọi cách chọn.\nChấm nhỏ là từng lần chấm, chấm lớn là trung bình.",
                               cols=2, left=0.75, right=0.3, bottom=0.6, head=0.3)
    fig.subplots_adjust(wspace=0.62)
    for n, g in d.groupby("n_train"):
        spread = np.linspace(-0.16, 0.16, len(g))
        left.plot(n + spread, np.sort(g["all_auroc"]), "o", ms=4, color=GREY, alpha=0.7, mew=0, zorder=2)
        left.plot(n, g["all_auroc"].mean(), "o", ms=9, color=BLUE, mec="white", mew=1.5, zorder=4)
        left.annotate(vn(g["all_auroc"].mean()), (n, g["all_auroc"].mean()), xytext=(11, 5), textcoords="offset points", fontweight=600)
    left.axhline(0.5, color=MUTED, lw=1, ls=(0, (4, 3)), zorder=1)
    left.set_xticks([1, 2, 3], ["1 tổ", "2 tổ", "3 tổ"])
    left.set_xlim(0.6, 3.6)
    left.set_ylim(-0.04, 1.0)
    left.set_yticks([0, 0.25, 0.5, 0.75, 1], ["0", "0,25", "0,50", "0,75", "1,00"])
    left.grid(axis="x", visible=False)
    left.grid(axis="y", visible=True)
    left.tick_params(axis="y", labelsize=SMALL, colors=MUTED)
    left.set_title("AUROC theo số tổ đã học", loc="left", fontsize=BASE, pad=10)
    for i, (values, (_, _, colour)) in enumerate(zip(gains, kinds)):
        right.plot(np.sort(values), i + 0.24 + np.zeros(len(values)), "o", ms=4, color=GREY, alpha=0.7, mew=0, zorder=2)
        right.plot(np.mean(values), i, "o", ms=9, color=colour, mec="white", mew=1.5, zorder=4)
        right.annotate(signed(np.mean(values)), (np.mean(values), i), xytext=(0, 8), textcoords="offset points", ha="center", fontweight=600, zorder=6, **CLEAR)
    right.set_yticks(range(3), [n for n, _, _ in kinds])
    right.set_ylim(2.6, -0.6)
    right.set_xlim(min(min(g) for g in gains) - 0.06, max(max(g) for g in gains) + 0.06)
    right.set_xticks([-0.4, 0, 0.4], ["−0,4", "0", "+0,4"])
    right.axvline(0, color=MUTED, lw=1, zorder=1)
    right.set_title("AUROC đổi bao nhiêu khi thêm một tổ", loc="left", fontsize=BASE, pad=10)
    save(fig, "hives_needed")


# ------------------------------------------------------------------ what a keeper has to do
def per_day(final: dict) -> None:
    d = pd.read_csv(TABLES_DIR / "final_sampling.csv").set_index("per_day")
    fig, ax = sheet(3.7, f"Ghi thưa thì điểm yếu: 24 bản ghi một ngày đạt {vn(d.loc[24, 'auroc'])}, 4 bản còn {vn(d.loc[4, 'auroc'])}",
                    "AUROC của điểm ngày trên tổ chưa nghe khi chỉ giữ một số bản ghi cách đều. Thanh nhạt nối cách chọn giờ\ntệ nhất với tốt nhất: ghi ít thì còn tùy giờ ghi, nên 8 bản hơn 12 bản không có nghĩa là ghi ít tốt hơn.", left=1.2, right=0.8, head=0.1)
    for i, (n, r) in enumerate(d.iterrows()):
        ax.plot([r["auroc_min"], r["auroc_max"]], [i, i], color=BLUE, lw=5, alpha=0.28, solid_capstyle="round", zorder=2)
        dot(ax, r["auroc"], i, BLUE)
        ax.annotate(vn(r["auroc"]), (1, i), xycoords=("axes fraction", "data"), xytext=(12, 0), textcoords="offset points", va="center", fontweight=600 if n in (8, 24) else 400)
    rows_of(ax, [f"{int(n)} bản ghi" for n in d.index], bold=(list(d.index).index(8),))
    auroc_axis(ax, 0.45, 0.9, (0.5, 0.6, 0.7, 0.8, 0.9), "AUROC (8 bản ghi là mức tối thiểu sổ yêu cầu)")
    save(fig, "per_day")


def mark_sweep(final: dict) -> None:
    d = pd.read_csv(TABLES_DIR / "final_sweep.csv")
    hours = sorted(d["smooth_hours"].unique())
    picks = ((0, "Không có mốc", GREY, "o"), (3, "Mốc 3 giờ", AQUA, "s"), (12, "Mốc 12 giờ (đang dùng)", BLUE, "o"), (48, "Mốc 48 giờ", ORANGE, "D"))
    fig, ax = sheet(3.8, "Có mốc hơn hẳn không có mốc; mốc dài hơn không tốt hơn",
                    "AUROC trên tổ chưa nghe, chấm trên cùng những giờ sau 24 giờ đầu. Mốc 12 giờ và gộp 24 giờ được định trước,\nkhông đổi theo hình này: chọn lại theo điểm cao nhất trên bốn tổ là chọn theo may rủi.", left=0.75, right=1.85, bottom=0.62)
    for b, name, colour, marker in picks:
        m = d[d["baseline_hours"] == b].set_index("smooth_hours").reindex(hours)["auroc"]
        ax.plot(range(len(hours)), m, color=colour, lw=2.6 if b == 12 else 1.6, marker=marker, ms=7, mec="white", mew=1.2, zorder=4 if b == 12 else 3)
        ax.annotate(name, (len(hours) - 1, m.iloc[-1]), xytext=(11, 0), textcoords="offset points", va="center", fontsize=SMALL, fontweight=600 if b == 12 else 400)
    chosen = d[(d["baseline_hours"] == 12) & (d["smooth_hours"] == 24)]["auroc"].iloc[0]
    ax.plot(hours.index(24), chosen, "o", ms=15, mfc="none", mec=BLUE, mew=1.4, zorder=5)
    ax.set_xticks(range(len(hours)), [f"{int(h)} giờ" for h in hours])
    ax.set_ylim(0.55, 0.92)
    ax.set_yticks([0.6, 0.7, 0.8, 0.9], ["0,6", "0,7", "0,8", "0,9"])
    ax.tick_params(axis="y", labelsize=SMALL, colors=MUTED)
    ax.grid(axis="x", visible=False)
    ax.grid(axis="y", visible=True)
    ax.set_xlabel("Lấy trung bình điểm trong")
    ax.set_ylabel("AUROC")
    save(fig, "mark_sweep")


def weather(final: dict) -> None:
    d = pd.read_csv(TABLES_DIR / "final_weather.csv")
    names = (("hour", "Giờ trong ngày"), ("weather_temp", "Ngoài trời"), ("weather_humidity", "Độ ẩm ngoài"), ("wind_speed", "Gió"), ("hive_temp", "Trong tổ"))
    fig, ax = sheet(5.6, "Nhắc nhầm nhiều hơn vào buổi tối và khi trong tổ 25–32 °C",
                    "Tỉ lệ giờ vượt vạch theo dõi ở tổ chưa nghe, theo điều kiện lúc ghi. Bỏ những điều kiện có dưới 30 giờ.",
                    [key(ORANGE, "Nhắc nhầm, trong số giờ yên ổn"), key(BLUE, "Bắt được, trong số giờ có vấn đề")], left=2.45, bottom=0.6)
    y, ticks = 0.0, []
    for factor, title in names:
        g = d[d["factor"] == factor]
        ax.annotate(title, (0, y + (len(g) - 1) / 2), xycoords=("axes fraction", "data"), xytext=(-165, 0), textcoords="offset points", va="center", fontweight=600)
        for r in g.itertuples():
            if r.calm_hours >= 30:
                dot(ax, r.false_alarm_share, y, ORANGE)
            if r.trouble_hours >= 30:
                dot(ax, r.caught_share, y, BLUE)
            ticks.append((y, r.level.replace("-", "–").replace(" %", "%")))
            y += 1
        ax.axhline(y - 0.25, color=GRID, lw=1)
        y += 0.5
    ax.set_yticks([t for t, _ in ticks], [n for _, n in ticks], fontsize=SMALL)
    ax.set_ylim(y - 0.7, -0.6)
    ax.set_xlim(-0.02, 1.0)
    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0], [f"{v:.0%}" for v in (0, 0.2, 0.4, 0.6, 0.8, 1.0)])
    ax.set_xlabel("Tỉ lệ số giờ")
    save(fig, "weather")


def misleads(final: dict) -> None:
    trials = ranked()
    good = sum(s <= LIMIT for _, s in trials)
    fig, ax = sheet(7.1, f"{NUMBER[good].capitalize()} thứ không hại, {NUMBER[len(trials) - good]} thứ làm đèn sai; thứ nào cũng có việc để làm",
                    "Trong 100 giờ, bao nhiêu giờ đèn ra màu khác hoặc tắt, khi đổi đúng một thứ trong bản ghi của bốn tổ thật.\nMưa, gió, keo ong, tiếng ồn, micro khác và ong nội do máy tính dựng. Mức cho phép viết ra trước khi chạy: 10.", left=3.62, right=2.5, bottom=0.36, head=0.16)
    ax.barh(range(len(trials)), [100 * s for _, s in trials], height=0.56, color=[BLUE if s <= LIMIT else ORANGE for _, s in trials], alpha=0.9, zorder=3)
    for i, (trial, s) in enumerate(trials):
        ax.annotate(f"{100 * s:.0f}", (100 * max(s, LIMIT), i), xytext=(5, 0), textcoords="offset points", va="center", fontweight=600, zorder=6, **CLEAR)
        ax.annotate(trial.do, (1, i), xycoords=("axes fraction", "data"), xytext=(12, 0), textcoords="offset points", va="center", fontsize=SMALL, color=MUTED if s <= LIMIT else INK)
    rows_of(ax, [t.what for t, _ in trials])
    ax.tick_params(axis="y", labelsize=SMALL)
    ax.axvline(100 * LIMIT, color=INK, lw=1, ls=(0, (4, 3)), zorder=5)
    ax.annotate("cho phép 10", (100 * LIMIT, 1), xycoords=("data", "axes fraction"), xytext=(0, 4), textcoords="offset points", ha="center", va="bottom", fontsize=SMALL, color=MUTED)
    ax.annotate("Việc phải làm", (1, 1), xycoords="axes fraction", xytext=(12, 4), textcoords="offset points", va="bottom", fontsize=SMALL, color=MUTED)
    ax.set_xlim(0, 88)
    ax.set_xticks([0, 20, 40, 60, 80])
    save(fig, "misleads")


def confusion(final: dict) -> None:
    cm = np.array(final["protocols"]["hive"]["confusion"]["matrix"], float)
    share = cm / cm.sum(axis=1, keepdims=True)
    labels = ["Có chúa", "Mất chúa", "Chúa mới chưa được nhận"]
    colours, x0 = (BLUE, ORANGE, AQUA), np.zeros(3)
    fig, ax = sheet(3.6, f"Chưa gọi đúng tên từng trạng thái: chỉ {share[1, 1]:.0%} bản ghi mất chúa được đoán đúng",
                    "Mỗi hàng là một trạng thái trong sổ nuôi, chia theo điều máy đoán. Bản ghi một giờ, tổ chưa nghe, chưa trừ mốc.",
                    [Patch(fc=c, alpha=0.88, label=f"Máy đoán: {n.lower()}") for c, n in zip(colours, labels)], left=1.75, right=0.3)
    for j in range(3):
        ax.barh(range(3), share[:, j] - 0.004, left=x0, height=0.62, color=colours[j], alpha=0.85 if j else 0.9, zorder=3)
        for i in range(3):
            ax.text(x0[i] + share[i, j] / 2, i, f"{share[i, j]:.0%}", ha="center", va="center", zorder=4, color="white" if j == 0 else INK, fontweight=600 if i == j else 400)
        x0 += share[:, j]
    ax.set_yticks(range(3), [f"{n}\n{int(t)} bản ghi" for n, t in zip(("Có chúa", "Mất chúa", "Chúa mới chưa nhận"), cm.sum(axis=1))])
    ax.set_ylim(2.6, -0.6)
    ax.set_xlim(0, 1)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("Phần của hàng")
    save(fig, "confusion")


ALL = (three_steps, results, per_hundred, timeline, new_farm, published, ladder, environment, own_mark, models, season, recorder, hives_needed, per_day, mark_sweep, weather, misleads, confusion)


def main(names: list[str]) -> None:
    ensure_dirs()
    unknown = set(names) - {f.__name__ for f in ALL}
    if unknown:
        raise SystemExit(f"no such figure: {', '.join(sorted(unknown))}; choose from {', '.join(f.__name__ for f in ALL)}")
    final = json.loads((REPORTS_DIR / "final.json").read_text(encoding="utf-8"))
    print(f"figures for {final['model']} -> {FIGURES_DIR}")
    for draw in ALL:
        if not names or draw.__name__ in names:
            draw(final)


if __name__ == "__main__":
    main(sys.argv[1:])
