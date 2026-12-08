"""Figures for the README and the write-up, drawn from the tables of the earlier steps.

    python scripts/08_figures.py

Every figure reads ``reports/tables``, ``reports/predictions`` and ``reports/final.json``;
nothing is measured here. Colours: queenright and the first series blue, queenless and the
second series orange, a new queen not yet accepted and the third series aqua.
"""

from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import _bootstrap  # noqa: F401
from beehive.config import FIGURES_DIR, PREDICTIONS_DIR, REPORTS_DIR, TABLES_DIR, ensure_dirs
from beehive.ml import MODEL_VI

BLUE, ORANGE, AQUA, GREY = "#257de0", "#f47230", "#00b894", "#8a94a3"
INK, MUTED, GRID = "#1c2430", "#5d6878", "#e3e7ec"
BLUES = ("#a9cdf5", "#5fa3ea", "#1b5fb3")
STATE_COLOUR = {0: BLUE, 1: ORANGE, 2: AQUA, 3: BLUE}
SPLIT_VI = {"random": "Phút\nngẫu nhiên", "recording": "Giờ\nchưa nghe", "day": "Ngày\nchưa nghe", "hive": "Tổ\nchưa nghe",
            "cohort": "Tổ và đợt\nchưa nghe", "device": "Máy ghi\nchưa nghe"}
SPLITS = tuple(SPLIT_VI)

plt.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 9.5, "text.color": INK, "axes.labelcolor": MUTED,
    "axes.edgecolor": GRID, "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
    "axes.spines.left": False, "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8,
    "xtick.major.size": 0, "ytick.major.size": 0, "figure.dpi": 100, "savefig.dpi": 200, "legend.frameon": False,
})


def new(width: float, height: float, title: str, subtitle: str, rows: int = 1, cols: int = 1, legend_row: bool = True,
        left: float = 0.7, right: float = 0.75, bottom: float = 0.7, panel_titles: bool = False, **kw):
    """A figure whose title block and margins are set in inches, so every figure lines up:
    title, the subtitle (one or two lines), an optional legend row, then the plot."""
    fig, ax = plt.subplots(rows, cols, figsize=(width, height), **kw)
    lines = len(subtitle.splitlines())
    fig.text(0.14 / width, 1 - 0.12 / height, title, ha="left", va="top", fontsize=13, fontweight="bold")
    fig.text(0.14 / width, 1 - 0.47 / height, subtitle, ha="left", va="top", fontsize=9.5, color=MUTED, linespacing=1.35)
    block = 0.47 + 0.2 * lines + 0.12
    fig._legend_top = 1 - block / height  # where a legend row starts
    fig._plot_right = 1 - right / width
    top = block + (0.42 if legend_row else 0.14) + (0.3 if panel_titles else 0)
    fig.subplots_adjust(left=left / width, right=1 - right / width, bottom=bottom / height, top=1 - top / height, hspace=0.32, wspace=0.12)
    return fig, ax


def save(fig, name: str) -> None:
    fig.savefig(FIGURES_DIR / f"{name}.png", facecolor="white")
    plt.close(fig)
    print(f"  {name}.png")


def legend(fig, handles, labels, **kw) -> None:
    fig.legend(handles, labels, **{"loc": "upper right", "bbox_to_anchor": (fig._plot_right, fig._legend_top), "ncol": len(labels), "fontsize": 9,
                                   "handlelength": 1.2, "columnspacing": 1.4, "borderaxespad": 0, **kw})


def swatches(fig, entries, **kw) -> None:
    legend(fig, [plt.Line2D([], [], color=c, lw=6, solid_capstyle="round") for _, c in entries], [n for n, _ in entries], **{"handlelength": 0.9, **kw})


def bars(ax, x, heights, colour, width_pt: float = 9.0, labels: bool = True, fmt: str = "{:.2f}", horizontal: bool = False, size: float = 8) -> None:
    """Thin bars with a rounded data end and a flat foot on the baseline (the foot's round cap
    falls outside the axes and is clipped). Call after the axis limits are set."""
    fig = ax.figure
    box = ax.get_window_extent()
    lo, hi = ax.get_xlim() if horizontal else ax.get_ylim()
    cap = (width_pt / 2) / 72 * fig.dpi / (box.width if horizontal else box.height) * (hi - lo)
    for xi, h in zip(np.asarray(x, float), np.asarray(heights, float)):
        if not np.isfinite(h):
            continue
        end = max(h - cap, lo + 1e-6)
        if horizontal:
            ax.plot([lo - cap * 3, end], [xi, xi], color=colour, lw=width_pt, solid_capstyle="round", zorder=3)
            if labels:
                ax.text(h + (hi - lo) * 0.012, xi, fmt.format(h).replace(".", ","), ha="left", va="center", fontsize=8.5, color=INK)
        else:
            ax.plot([xi, xi], [lo - cap * 3, end], color=colour, lw=width_pt, solid_capstyle="round", zorder=3)
            if labels:
                ax.text(xi, h + (hi - lo) * 0.015, fmt.format(h).replace(".", ","), ha="center", va="bottom", fontsize=size, color=INK)


def end_labels(ax, x: float, values, gap: float = 0.045) -> None:
    """Value labels at the right end of lines, pushed apart where two lines end together."""
    lo, hi = ax.get_ylim()
    order = np.argsort(values)
    y = np.array(values, float)[order]
    for i in range(1, len(y)):
        y[i] = max(y[i], y[i - 1] + gap * (hi - lo))
    for yi, v in zip(y, np.array(values, float)[order]):
        ax.text(x, yi, f"{v:.2f}".replace(".", ","), va="center", fontsize=8.5, color=INK)


def chance(ax, horizontal: bool = False, label: bool = True) -> None:
    if horizontal:
        ax.axvline(0.5, color=MUTED, lw=1, ls=(0, (4, 3)), zorder=2)
        if label:
            ax.text(0.5, ax.get_ylim()[1], "đoán mò", ha="center", va="bottom", fontsize=8, color=MUTED)
    else:
        ax.axhline(0.5, color=MUTED, lw=1, ls=(0, (4, 3)), zorder=2)
        if label:
            ax.text(ax.get_xlim()[1], 0.5, " đoán mò", ha="left", va="center", fontsize=8, color=MUTED)


def fig_ladder() -> None:
    d = pd.read_csv(TABLES_DIR / "ml_ladder.csv")
    fig, ax = new(9.2, 4.3, "Cùng một mô hình, sáu cách chia dữ liệu",
                  "AUROC phát hiện tổ có vấn đề về chúa, chấm theo bản ghi một giờ. Càng sang phải, phần kiểm tra càng xa phần đã học.")
    ax.set_ylim(0, 1.08)
    ax.set_xlim(-0.6, len(SPLITS) - 0.4)
    for k, (model, colour) in enumerate((("logreg", BLUE), ("lightgbm", ORANGE))):
        m = d[d["model"] == model].set_index("protocol").reindex(SPLITS)
        bars(ax, np.arange(len(SPLITS)) + (k - 0.5) * 0.3, m["alarm_auroc"], colour)
    chance(ax)
    ax.set_xticks(range(len(SPLITS)), [SPLIT_VI[s] for s in SPLITS])
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0], ["0", "0,25", "0,5", "0,75", "1"])
    ax.set_ylabel("AUROC")
    swatches(fig, (("Logistic Regression", BLUE), ("LightGBM", ORANGE)))
    save(fig, "ladder")


def fig_environment() -> None:
    d = pd.read_csv(TABLES_DIR / "env_ablation.csv")
    fig, ax = new(9.2, 4.3, "Cảm biến môi trường: điểm rất cao khi chia dễ, sụp khi sang tổ khác",
                  "AUROC của LightGBM theo từng nguồn dữ liệu. Nhiệt độ, độ ẩm, áp suất ghi theo giờ nên mô hình nhớ được lịch của từng tổ.")
    series = (("acoustic", "Âm thanh", BLUE), ("env", "Cảm biến", ORANGE), ("acoustic+env", "Âm thanh + cảm biến", AQUA))
    x = np.arange(len(SPLITS))
    for spec, name, colour in series:
        m = d[d["features"] == spec].set_index("protocol").reindex(SPLITS)["alarm_auroc"].to_numpy()
        ax.plot(x, m, color=colour, lw=2, marker="o", ms=8, mec="white", mew=2, zorder=3, label=name)
    ax.set_ylim(0.25, 1.06)
    ax.set_xlim(-0.4, len(SPLITS) - 0.5)
    chance(ax)
    last = {spec: float(d[(d["features"] == spec) & (d["protocol"] == "device")]["alarm_auroc"].iloc[0]) for spec, _, _ in series}
    end_labels(ax, len(SPLITS) - 1 + 0.12, list(last.values()))
    ax.set_xticks(x, [SPLIT_VI[s] for s in SPLITS])
    ax.set_yticks([0.25, 0.5, 0.75, 1.0], ["0,25", "0,5", "0,75", "1"])
    ax.set_ylabel("AUROC")
    legend(fig, *ax.get_legend_handles_labels(), handlelength=1.6)
    save(fig, "environment")


def fig_own_mark(final: dict) -> None:
    groups = [(p, name) for p, name in (("hive", "Tổ chưa nghe"), ("cohort", "Tổ và đợt chưa nghe"), ("device", "Máy ghi chưa nghe")) if p in final["protocols"]]
    steps = (("raw", "Điểm thô của mô hình"), ("own_mark", "Trừ mốc 12 giờ đầu của chính tổ đó"), ("own_mark_day", "Thêm trung bình 24 giờ"))
    fig, ax = new(9.2, 4.3, "Mốc riêng của từng tổ đưa mô hình về đúng thang",
                  "AUROC gộp cả bốn tổ, một ngưỡng chung, mỗi tổ được chấm bởi mô hình chưa từng nghe tổ đó. Vạch đen: khoảng tin cậy 95 %.")
    ax.set_ylim(0, 1.0)
    ax.set_xlim(-0.6, len(groups) - 0.4)
    for k, (key, _) in enumerate(steps):
        xs = np.arange(len(groups)) + (k - 1) * 0.24
        vals = [final["protocols"][p][key]["auroc"] for p, _ in groups]
        bars(ax, xs, vals, BLUES[k], width_pt=11, labels=False)
        for x, p, v in zip(xs, [p for p, _ in groups], vals):
            b = final["protocols"][p][key]
            ax.plot([x, x], [b["ci_low"], b["ci_high"]], color=INK, lw=1, zorder=4)
            ax.text(x, b["ci_high"] + 0.015, f"{v:.2f}".replace(".", ","), ha="center", va="bottom", fontsize=8.5)
    chance(ax)
    ax.set_xticks(range(len(groups)), [name for _, name in groups])
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0], ["0", "0,25", "0,5", "0,75", "1"])
    ax.set_ylabel("AUROC")
    swatches(fig, [(name, BLUES[k]) for k, (_, name) in enumerate(steps)])
    save(fig, "own_mark")


def fig_timeline(final: dict) -> None:
    rec = pd.read_csv(PREDICTIONS_DIR / "final_hive.csv", parse_dates=["time"]).sort_values(["hive", "time"])
    thr = final["protocols"]["hive"]["thresholds"]
    watch = final["protocols"]["hive"]["watch"]["thresholds"]
    hives = sorted(rec["hive"].unique())
    fig, axes = new(9.2, 1.75 * len(hives) + 1.5, "Bốn tổ, từng giờ một: điểm theo ngày và hai vạch",
                    "Mỗi tổ do mô hình chưa từng nghe tổ đó chấm, vạch đặt từ ba tổ còn lại. Nền màu là ghi chép của người nuôi;\n"
                    "đường đen là điểm của tổ (trừ mốc 12 giờ đầu, trung bình 24 giờ).",
                    rows=len(hives), right=0.25, bottom=0.45)
    for ax, hive in zip(np.atleast_1d(axes), hives):
        g = rec[rec["hive"] == hive].reset_index(drop=True)
        t, status = g["time"].to_numpy(), g["status"].to_numpy()
        change = np.flatnonzero(np.diff(status) != 0) + 1
        for a, b in zip([0, *change], [*change, len(g)]):
            ax.axvspan(t[a], t[b - 1], color=STATE_COLOUR[int(status[a])], alpha=0.16, lw=0, zorder=1)
        base = g["baseline"].to_numpy().astype(bool)
        if base.any():
            ax.axvspan(t[base][0], t[base][-1], color="white", alpha=0.7, lw=0, zorder=1.5, hatch="////", ec=GREY)
        score = g["score_smooth"].to_numpy().astype(float).copy()
        gap = np.r_[False, np.diff(t) > np.timedelta64(3, "h")]
        y = np.where(base, np.nan, score)
        y[gap] = np.nan
        ax.plot(t, y, color=INK, lw=1.6, zorder=3)
        ax.axhline(thr[hive], color=INK, lw=1, ls=(0, (4, 3)), zorder=2)
        ax.axhline(watch[hive], color=INK, lw=1, ls=(0, (1, 3)), zorder=2)
        ax.fill_between(t, watch[hive], y, where=np.nan_to_num(y, nan=-99) >= watch[hive], color=INK, alpha=0.18, lw=0, zorder=2)
        ax.yaxis.set_major_formatter(lambda v, _: f"{v:.1f}".replace(".", ","))
        ax.set_ylabel(f"Tổ {hive}", color=INK, fontweight="bold")
        ax.xaxis.set_major_locator(mdates.DayLocator(interval=3 if len(g) > 300 else 1))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
        ax.margins(x=0.01)
    entries = (("Có chúa", BLUE), ("Mất chúa", ORANGE), ("Chúa mới chưa được nhận", AQUA))
    handles = [plt.Rectangle((0, 0), 1, 1, color=c, alpha=0.3, lw=0) for _, c in entries]
    handles += [plt.Rectangle((0, 0), 1, 1, fc="white", ec=GREY, hatch="////", lw=0), plt.Line2D([], [], color=INK, lw=1, ls=(0, (1, 3))),
                plt.Line2D([], [], color=INK, lw=1, ls=(0, (4, 3)))]
    legend(fig, handles, [n for n, _ in entries] + ["Giờ lấy mốc", "Vạch theo dõi", "Vạch báo động"], fontsize=8.5, handlelength=1.4, columnspacing=1.0)
    save(fig, "timeline")


def fig_recorder() -> None:
    other = pd.read_csv(TABLES_DIR / "ml_zoo_acoustic.csv").query("protocol == 'device'").set_index("model")
    same = pd.read_csv(TABLES_DIR / "ml_recorder.csv").set_index("model")
    motion = pd.read_csv(TABLES_DIR / "ml_zoo_motion.csv").query("protocol == 'device'").set_index("model")
    models = ["logreg", "svm_rbf", "random_forest", "xgboost", "lightgbm"]
    fig, ax = new(9.2, 4.3, "Loại máy ghi quyết định mô hình có dùng lại được hay không",
                  "AUROC xếp hạng các giờ trong cùng một tổ chưa nghe (trung bình bốn tổ), theo cách tổ đó được dạy.")
    ax.set_ylim(0, 1.0)
    ax.set_xlim(-0.6, len(models) - 0.4)
    series = ((other, "Chỉ học tổ dùng loại máy ghi khác", ORANGE), (motion, "Loại máy khác, chỉ dùng đặc trưng dao động", AQUA), (same, "Học một tổ cùng loại máy ghi", BLUE))
    for k, (table, _, colour) in enumerate(series):
        bars(ax, np.arange(len(models)) + (k - 1) * 0.24, table.reindex(models)["alarm_auroc_within_hive"], colour, width_pt=10)
    chance(ax)
    ax.set_xticks(range(len(models)), [MODEL_VI[m] for m in models])
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0], ["0", "0,25", "0,5", "0,75", "1"])
    ax.set_ylabel("AUROC trong từng tổ")
    swatches(fig, [(name, colour) for _, name, colour in series], fontsize=8.5)
    save(fig, "recorder")


def fig_models() -> None:
    d = pd.read_csv(TABLES_DIR / "final_models.csv")
    d = d[(d["protocol"] == "hive") & (d["score"] == "own_mark_day") & ~d["model"].str.contains(r"\+")]
    d = d.pivot(index="model", columns="contrast", values="auroc").reset_index()
    short = {"acoustic": "toàn bộ đặc trưng", "motion": "đặc trưng dao động", "cnn14": "CNN14"}

    def describe(name: str) -> str:
        if name.startswith("dl_"):
            return "EfficientNet-B0 hợp nhất · " + ("âm thanh" if name.endswith("sound") else "âm thanh + cảm biến")
        if name in ("ml_final", "ml_nested"):
            return "Mô hình được chọn (gộp hai mô hình)" if name == "ml_final" else "Cả quy trình chọn lồng nhau"
        _, fam, model = name.split("_", 2)
        return f"{MODEL_VI.get(model, model)} · {short[fam]}"

    d["label"] = [describe(n) for n in d["model"]]
    d["weakest"] = d[["loss", "recovery"]].min(axis=1)
    d = d.sort_values("weakest").reset_index(drop=True)
    fig, ax = new(9.2, 0.32 * len(d) + 2.3, "Hai câu hỏi khó trên tổ chưa từng nghe",
                  "AUROC gộp bốn tổ, một ngưỡng chung, điểm trừ mốc và trung bình 24 giờ. Mô hình chỉ đoán được đầu mùa hay cuối mùa\n"
                  "thì thắng một câu, thua câu kia. Xếp theo câu trả lời yếu hơn.", left=3.4, right=0.4, bottom=0.6)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    for i, r in d.iterrows():
        ax.plot([r["loss"], r["recovery"]], [i, i], color="#c9d0d9", lw=2, solid_capstyle="round", zorder=2)
        ax.plot(r["loss"], i, "o", ms=9, color=ORANGE, mec="white", mew=2, zorder=4)
        ax.plot(r["recovery"], i, "o", ms=9, color=BLUE, mec="white", mew=2, zorder=3)
        ax.text(max(r["loss"], r["recovery"]) + 0.022, i, f"{r['weakest']:.2f}".replace(".", ","), va="center", fontsize=8.5)
    ax.set_yticks(range(len(d)), d["label"])
    ax.tick_params(axis="y", colors=INK)
    for tick, name in zip(ax.get_yticklabels(), d["model"]):
        if name in ("ml_final", "ml_nested"):
            tick.set_fontweight("bold")
    ax.set_xlim(0.15, 1.04)
    ax.set_ylim(-0.7, len(d) - 0.3)
    ax.set_xticks([0.25, 0.5, 0.75, 1.0], ["0,25", "0,5", "0,75", "1"])
    ax.set_xlabel("AUROC (số ghi bên phải: câu trả lời yếu hơn)")
    chance(ax, horizontal=True)
    legend(fig, [plt.Line2D([], [], color=c, marker="o", ms=8, mec="white", lw=0) for c in (ORANGE, BLUE)],
           ["Mất chúa: chúa cũ so với không có chúa được nhận", "Hồi phục: chúa mới đã nhận so với không có chúa được nhận"], fontsize=8.5, columnspacing=1.0)
    save(fig, "models")


def fig_hives() -> None:
    d = pd.read_csv(TABLES_DIR / "ml_hives.csv")
    mean = d.groupby("n_train")[["all_auroc", "loss_auroc", "recovery_auroc"]].mean()
    fig, ax = new(6.4, 4.1, "Thêm một tổ để học là thêm điểm",
                  "AUROC xếp hạng các giờ trong một tổ chưa nghe, trung bình mọi cách chọn tổ để học.", right=0.6)
    series = (("recovery_auroc", "Hồi phục", BLUE), ("loss_auroc", "Mất chúa", ORANGE), ("all_auroc", "Mọi giờ", AQUA))
    for col, name, colour in series:
        ax.plot(mean.index, mean[col], color=colour, lw=2, marker="o", ms=8, mec="white", mew=2, zorder=3, label=name)
    ax.set_ylim(0.45, 0.95)
    ax.set_xlim(0.8, 3.25)
    end_labels(ax, 3.08, [float(mean.loc[3, col]) for col, _, _ in series], gap=0.06)
    chance(ax, label=False)
    ax.set_xticks([1, 2, 3], ["1 tổ", "2 tổ", "3 tổ"])
    ax.set_xlabel("Số tổ dùng để huấn luyện")
    ax.set_ylabel("AUROC trong tổ chưa nghe")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.2f}".replace(".", ",").rstrip("0").rstrip(","))
    legend(fig, *ax.get_legend_handles_labels(), handlelength=1.6)
    save(fig, "hives_needed")


def fig_per_day() -> None:
    d = pd.read_csv(TABLES_DIR / "final_sampling.csv")
    fig, ax = new(6.4, 4.1, "Ghi âm thưa thì điểm theo ngày yếu đi",
                  "AUROC trên tổ chưa nghe khi chỉ giữ lại một số bản ghi mỗi ngày, cách đều nhau.", right=0.6)
    x = np.arange(len(d))
    series = (("auroc_within_hive", "Xếp hạng trong từng tổ", BLUE), ("auroc", "Một ngưỡng chung cho mọi tổ", ORANGE))
    for col, name, colour in series:
        ax.plot(x, d[col], color=colour, lw=2, marker="o", ms=8, mec="white", mew=2, zorder=3, label=name)
    ax.set_ylim(0.45, 0.95)
    ax.set_xlim(-0.3, len(d) - 0.35)
    end_labels(ax, len(d) - 1 + 0.18, [float(d[col].iloc[-1]) for col, _, _ in series], gap=0.06)
    chance(ax, label=False)
    ax.set_xticks(x, [str(int(v)) for v in d["per_day"]])
    ax.set_xlabel("Số bản ghi mỗi ngày")
    ax.set_ylabel("AUROC")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.2f}".replace(".", ",").rstrip("0").rstrip(","))
    legend(fig, *ax.get_legend_handles_labels(), handlelength=1.6)
    save(fig, "per_day")


def fig_sweep() -> None:
    d = pd.read_csv(TABLES_DIR / "final_sweep.csv")
    keep = [b for b in (0, 3, 12, 48) if (d["baseline_hours"] == b).any()]
    shades = ("#b9c2cf", "#a9cdf5", "#5fa3ea", "#1b5fb3")
    fig, ax = new(9.2, 4.1, "Cần nghe tổ bao lâu để lấy mốc, và lấy trung bình mấy giờ",
                  "AUROC gộp bốn tổ chưa nghe, chấm trên cùng những giờ sau 24 giờ đầu. Mỗi đường là một độ dài mốc.")
    hours = sorted(d["smooth_hours"].unique())
    ends = []
    for b, colour in zip(keep, shades):
        m = d[d["baseline_hours"] == b].set_index("smooth_hours").reindex(hours)["auroc"]
        ax.plot(range(len(hours)), m, color=colour, lw=2, marker="o", ms=8, mec="white", mew=2, zorder=3,
                label="Không có mốc" if b == 0 else f"Mốc {b} giờ")
        ends.append(float(m.iloc[-1]))
    ax.set_xticks(range(len(hours)), [f"{int(h)} giờ" for h in hours])
    ax.set_ylim(min(np.floor(d["auroc"].min() * 20) / 20, 0.45), 1.0)
    end_labels(ax, len(hours) - 1 + 0.1, ends)
    ax.set_xlim(-0.3, len(hours) - 0.55)
    ax.set_xlabel("Trung bình điểm báo động trong")
    ax.set_ylabel("AUROC")
    chance(ax, label=False)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.2f}".replace(".", ",").rstrip("0").rstrip(","))
    legend(fig, *ax.get_legend_handles_labels(), handlelength=1.6)
    save(fig, "mark_sweep")


def fig_weather() -> None:
    d = pd.read_csv(TABLES_DIR / "final_weather.csv")
    names = {"hour": "Giờ trong ngày", "weather_temp": "Nhiệt độ ngoài trời", "weather_humidity": "Độ ẩm ngoài trời", "wind_speed": "Gió", "hive_temp": "Nhiệt độ trong tổ"}
    factors = [f for f in names if (d["factor"] == f).any()]
    fig, axes = new(12.0, 4.2, "Thời tiết và giờ giấc có làm báo động nhầm nhiều hơn không",
                    "Tỉ lệ giờ vượt vạch theo dõi ở tổ chưa nghe, tách theo điều kiện lúc ghi âm. Cột thưa dữ liệu (dưới 30 giờ) được bỏ.",
                    cols=len(factors), sharey=True, right=0.25, bottom=0.55, panel_titles=True)
    for ax, f in zip(np.atleast_1d(axes), factors):
        g = d[d["factor"] == f].reset_index(drop=True)
        ax.set_ylim(0, 1.0)
        ax.set_xlim(-0.6, len(g) - 0.4)
        bars(ax, np.arange(len(g)) - 0.2, np.where(g["calm_hours"] >= 30, g["false_alarm_share"], np.nan), ORANGE, width_pt=7, fmt="{:.0%}", size=7.5)
        bars(ax, np.arange(len(g)) + 0.2, np.where(g["trouble_hours"] >= 30, g["caught_share"], np.nan), BLUE, width_pt=7, fmt="{:.0%}", size=7.5)
        ax.set_xticks(range(len(g)), [s.replace(" giờ", "h").replace("dưới ", "< ").replace("trên ", "> ") for s in g["level"]], fontsize=8)
        ax.set_title(names[f], fontsize=9.5, color=INK, loc="left", pad=14)
        ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    swatches(fig, (("Báo nhầm (giờ tổ yên ổn)", ORANGE), ("Bắt được (giờ tổ có vấn đề)", BLUE)))
    save(fig, "weather")


def fig_confusion(final: dict) -> None:
    cm = np.array(final["protocols"]["hive"]["confusion"]["matrix"], float)
    labels = ["Có chúa", "Mất chúa", "Chúa mới\nchưa được nhận"]
    share = cm / cm.sum(axis=1, keepdims=True)
    fig, ax = new(5.6, 4.6, "Ba trạng thái bị nhầm với nhau thế nào",
                  "Bản ghi một giờ của tổ chưa nghe, điểm thô chưa trừ mốc.\nÔ ghi số bản ghi và tỉ lệ trong hàng.", legend_row=False, left=1.5, right=0.3, bottom=0.9)
    ax.imshow(share, cmap=matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#f3f7fd", "#1b5fb3"]), vmin=0, vmax=1)
    ax.grid(False)
    for i in range(3):
        for j in range(3):
            ax.text(j, i, f"{int(cm[i, j])}\n{share[i, j]:.0%}", ha="center", va="center", fontsize=10, color="white" if share[i, j] > 0.55 else INK)
    ax.set_xticks(range(3), labels)
    ax.set_yticks(range(3), labels)
    ax.set_xlabel("Mô hình đoán")
    ax.set_ylabel("Ghi chép của người nuôi")
    for s in ax.spines.values():
        s.set_visible(False)
    save(fig, "confusion")


def main() -> None:
    ensure_dirs()
    final = json.loads((REPORTS_DIR / "final.json").read_text(encoding="utf-8"))
    print(f"figures for {final['model']} -> {FIGURES_DIR}")
    fig_ladder()
    fig_environment()
    fig_own_mark(final)
    fig_timeline(final)
    fig_recorder()
    fig_models()
    fig_hives()
    fig_per_day()
    fig_sweep()
    fig_weather()
    fig_confusion(final)


if __name__ == "__main__":
    main()
