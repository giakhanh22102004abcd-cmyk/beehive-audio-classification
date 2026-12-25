"""Figures for the README and the write-up, drawn from the tables of the earlier steps.

    python scripts/08_figures.py            # all of them
    python scripts/08_figures.py results    # one or more by name

Every figure reads ``reports/tables``, ``reports/predictions/final_hive.csv`` and
``reports/final.json``, all kept in this repository; nothing is measured here. One figure answers one
question: its title is the answer, the line under it says how to read it.

Colours: queenright and the first series blue, queenless and the second series orange, a new queen
not yet accepted and the third series aqua. A series is also told apart by its marker, so a print in
grey still reads. The dashed line at 0.5 is always a guess.
"""

from __future__ import annotations

import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.font_manager import fontManager
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.patheffects import withStroke
from matplotlib.ticker import MaxNLocator

import _bootstrap  # noqa: F401
from beehive.config import FIGURES_DIR, PREDICTIONS_DIR, REPORTS_DIR, TABLES_DIR, ensure_dirs

BLUE, ORANGE, AQUA, GREY = "#257de0", "#f47230", "#00b894", "#8a94a3"
INK, MUTED, GRID = "#1c2430", "#5d6878", "#e3e7ec"
MARKER = {BLUE: "o", ORANGE: "D", AQUA: "s", GREY: "o"}
WIDTH, TITLE, BASE, SMALL = 8.0, 13, 10, 9  # inches, points: about 1.8 px a point on a GitHub page
SPLIT_VI = {"random": "Phút ngẫu nhiên", "recording": "Giờ chưa nghe", "day": "Ngày chưa nghe", "hive": "Tổ chưa nghe",
            "cohort": "Tổ và đợt chưa nghe", "device": "Loại máy ghi chưa nghe"}
SPLITS = tuple(SPLIT_VI)
MODEL_VI = {"logreg": "Hồi quy logistic", "svm_rbf": "SVM (RBF)", "random_forest": "Rừng ngẫu nhiên", "xgboost": "XGBoost", "lightgbm": "LightGBM"}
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


def key(colour: str, label: str, line: bool = False, hollow: bool = False):
    return Line2D([], [], color=colour, marker=MARKER[colour], ms=7, mfc="white" if hollow else colour, mew=1.6, lw=1.6 if line else 0, label=label)


def save(fig, name: str) -> None:
    fig.savefig(FIGURES_DIR / f"{name}.png", facecolor="white")
    FIGURES[name] = fig
    print(f"  {name}.png")


FIGURES: dict[str, plt.Figure] = {}
CLEAR = {"path_effects": [withStroke(linewidth=3, foreground="white")]}  # a number that may stand on a line keeps clear of it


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


def results(final: dict) -> None:
    farm = farm_summary().loc["primary: daily score, pooled"]
    trials = [(name, how, b["auroc"], b["ci_low"], b["ci_high"]) for name, how, b in (
        ("Tổ chưa từng nghe", "học ba tổ, chấm tổ còn lại", final["protocols"]["hive"]["own_mark_day"]),
        ("Loại máy ghi chưa từng nghe", "học loại máy này, chấm loại kia", final["protocols"]["device"]["own_mark_day"]),
        ("Đợt thay chúa chưa từng nghe", "giấu cả hai tổ bị bắt chúa cùng ngày", final["protocols"]["cohort"]["own_mark_day"]),
        ("Trại mới ở Montréal, Canada", "trại khác, máy khác, mô hình giữ nguyên", farm))]
    fig, ax = sheet(3.7, "Nhận ra được trên tổ lạ, chưa chắc ở đợt lạ và trại mới",
                    "AUROC của điểm ngày với khoảng ước lượng 95%. Khoảng nào chạm vạch 0,50 thì chưa phân biệt được với đoán mò.", left=2.95, right=1.0, bottom=0.6, head=0.12)
    for i, (name, how, v, lo, hi) in enumerate(trials):
        clear = lo > 0.5
        colour = BLUE if clear else GREY
        ax.plot([lo, hi], [i, i], color=colour, lw=5, alpha=0.35, solid_capstyle="round", zorder=2)
        dot(ax, v, i, colour, hollow=not clear)
        ax.annotate(name, (0, i), xycoords=("axes fraction", "data"), xytext=(-198, 5), textcoords="offset points", va="center", fontweight=600)
        ax.annotate(how, (0, i), xycoords=("axes fraction", "data"), xytext=(-198, -9), textcoords="offset points", va="center", fontsize=SMALL, color=MUTED)
        ax.annotate(vn(v), (1, i), xycoords=("axes fraction", "data"), xytext=(10, 0), textcoords="offset points", va="center", fontsize=TITLE, fontweight=600, color=INK if clear else MUTED)
    ax.set_yticks([])
    ax.set_ylim(3.5, -0.5)
    auroc_axis(ax, 0.4, 1.0, (0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0), "AUROC (trong 100 lần so một giờ có vấn đề với một giờ yên ổn, máy xếp đúng bao nhiêu)")
    save(fig, "results")


# ------------------------------------------------------------------ the four hives, hour by hour
BAND = {0: (BLUE, 0.14), 1: (ORANGE, 0.22), 2: (AQUA, 0.2), 3: (BLUE, 0.14)}


def timeline(final: dict) -> None:
    rec = pd.read_csv(PREDICTIONS_DIR / "final_hive.csv", parse_dates=["time"]).sort_values(["hive", "time"])
    block = final["protocols"]["hive"]
    hives = sorted(rec["hive"].unique())
    names = [Patch(fc=c, alpha=a + 0.12, lw=0, label=n) for (c, a), n in ((BAND[0], "Có chúa"), (BAND[1], "Mất chúa"), (BAND[2], "Chúa mới chưa được nhận"))]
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
    groups = (("hive", "Tổ chưa nghe"), ("device", "Loại máy ghi chưa nghe"), ("cohort", "Đợt chưa nghe"))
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
    fig, ax = sheet(3.7, "Đổi loại máy ghi: màu âm xếp ngược chiều, độ dao động thì không",
                    "AUROC trong từng tổ chưa nghe, trung bình bốn tổ, chấm từng bản ghi. Màu âm học được chính chiếc micro.",
                    [key(ORANGE, "Màu âm, máy khác loại"), key(AQUA, "Độ dao động, máy khác loại"), key(BLUE, "Màu âm, máy cùng loại")], left=1.75, head=0.12)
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
    kinds = (("cùng loại máy ghi", lambda a, h: device[a] == device[h], BLUE), ("cùng đợt thay chúa", lambda a, h: cohort[a] == cohort[h], ORANGE),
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
                    "AUROC của điểm ngày trên tổ chưa nghe khi chỉ giữ một số bản ghi cách đều. Thanh nhạt nối cách chọn giờ\ntệ nhất với tốt nhất: ghi ít thì còn tuỳ giờ ghi, nên 8 bản hơn 12 bản không có nghĩa là ghi ít tốt hơn.", left=1.2, right=0.8, head=0.1)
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


ALL = (results, timeline, new_farm, ladder, environment, own_mark, models, season, recorder, hives_needed, per_day, mark_sweep, weather, confusion)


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
