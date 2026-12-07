"""Collect every result into reports/results.json and reports/results.md, and draw the figures.

    python scripts/05_report.py            # tables and figures
    python scripts/05_report.py --speed    # also time one 10-minute analysis on GPU and CPU

Every number written here is read from the files the other scripts produced; nothing is typed in
except the original report's figures (beehive.config.REPORT_RESULTS), which are labelled as such.
"""

import _bootstrap  # noqa: F401

import argparse
import json
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from beehive.config import (  # noqa: E402
    CLASS_KEYS,
    CLASSES,
    FIGURES_DIR,
    REPORT_CLASS_SHARE,
    REPORT_N_CLIPS,
    REPORT_RESULTS,
    REPORTS_DIR,
    SAMPLE_RATE,
    TABLES_DIR,
)
from beehive.evaluation import confusion  # noqa: E402
from beehive.models import DISPLAY_NAMES  # noqa: E402

# chart roles (dataviz reference palette; the three class hues pass the all-pairs check)
INK, INK_2, GRID, REF = "#191919", "#666666", "#e6e6e6", "#a9a9a9"
CLASS_COLOURS = {"bee": "#257de0", "noqueen": "#f47230", "nobee": "#00b894"}
LABEL_VI = {c.key: c.label_vi for c in CLASSES}
B_NAMES = {
    "logreg": "Logistic Regression",
    "knn": "KNN",
    "svm_rbf": "SVM (RBF)",
    "random_forest": "Random Forest",
    "xgboost": "XGBoost",
    "lightgbm": "LightGBM",
}

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.edgecolor": GRID,
        "axes.labelcolor": INK_2,
        "axes.titlecolor": INK,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "xtick.color": INK_2,
        "ytick.color": INK_2,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "savefig.dpi": 160,
        "savefig.bbox": "tight",
        "figure.facecolor": "white",
    }
)


def name_of(key: str) -> str:
    return DISPLAY_NAMES.get(key) or B_NAMES.get(key) or key


def read(name: str) -> pd.DataFrame | None:
    path = TABLES_DIR / name
    return pd.read_csv(path) if path.is_file() else None


def fmt(v, d=4):
    return "–" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{v:.{d}f}"


# ----------------------------------------------------------------------------- figures


def fig_class_share(summary: pd.Series):
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    ys = np.arange(len(CLASS_KEYS))
    ours = [summary[f"share_{k}"] for k in CLASS_KEYS]
    report = [REPORT_CLASS_SHARE[k] for k in CLASS_KEYS]
    h = 0.34
    ax.barh(ys - h / 2 - 0.01, report, height=h, color=REF, label=f"Báo cáo gốc ({REPORT_N_CLIPS:,} đoạn)")
    ax.barh(ys + h / 2 + 0.01, ours, height=h, color=INK, label=f"Bản dựng lại ({int(summary['clips']):,} đoạn)")
    for y, a, b in zip(ys, report, ours):
        ax.text(a + 0.006, y - h / 2 - 0.01, f"{a:.1%}", va="center", fontsize=9, color=INK_2)
        ax.text(b + 0.006, y + h / 2 + 0.01, f"{b:.1%}", va="center", fontsize=9, color=INK)
    ax.set_yticks(ys, [LABEL_VI[k] for k in CLASS_KEYS])
    ax.invert_yaxis()
    ax.set_xlim(0, max(ours + report) * 1.18)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_title("Tỉ lệ ba lớp trong các đoạn 2 giây")
    ax.legend(frameon=False, loc="lower right", fontsize=9)
    fig.savefig(FIGURES_DIR / "class_share.png")
    plt.close(fig)


def fig_spectrograms():
    from beehive.features import logmel_librosa
    from beehive.store import ClipStore

    store = ClipStore()
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.0), sharey=True)
    rng = np.random.default_rng(7)
    for ax, (i, key) in zip(axes, enumerate(CLASS_KEYS)):
        idx = rng.choice(np.flatnonzero(store.y == i))
        wave = store.batch(np.array([idx]))[0].astype(np.float32) / 32768.0
        db = logmel_librosa(wave)
        ax.imshow(db, origin="lower", aspect="auto", cmap="magma", extent=(0, 2.0, 0, db.shape[0]))
        ax.set_title(LABEL_VI[key], fontsize=10)
        ax.set_xlabel("giây")
    axes[0].set_ylabel("dải Mel (0–127)")
    fig.suptitle("Log-Mel của một đoạn 2 giây mỗi lớp", x=0.01, ha="left", fontsize=11, fontweight="bold", color=INK)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "spectrogram_examples.png")
    plt.close(fig)


def fig_curves(a_dir):
    hist = {p.stem.replace("_history", ""): pd.read_csv(p) for p in sorted(a_dir.glob("*_history.csv"))}
    if not hist:
        return
    n = len(hist)
    fig, axes = plt.subplots(1, n, figsize=(2.6 * n, 2.6), sharey=True)
    axes = np.atleast_1d(axes)
    for ax, (name, h) in zip(axes, hist.items()):
        ax.plot(h["epoch"], h["val_f1"], color=INK, lw=2)
        b = h["val_f1"].idxmax()
        ax.plot(h.loc[b, "epoch"], h.loc[b, "val_f1"], "o", ms=8, color=INK, mec="white", mew=2)
        ax.annotate(f"{h.loc[b, 'val_f1']:.3f}", (h.loc[b, "epoch"], h.loc[b, "val_f1"]), xytext=(0, -16),
                    textcoords="offset points", ha="center", fontsize=9, color=INK)
        ax.set_title(name_of(name), fontsize=10)
        ax.set_xlabel("epoch")
        ax.grid(axis="y", color=GRID, lw=0.8)
    axes[0].set_ylabel("macro F1 (validation)")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "pipeline_a_curves.png")
    plt.close(fig)


def fig_compare(rows: list[dict]):
    rows = [r for r in rows if r.get("f1") is not None]
    fig, ax = plt.subplots(figsize=(7.4, 0.42 * len(rows) + 1.0))
    ys = np.arange(len(rows))
    for y, r in zip(ys, rows):
        if r.get("report_f1") is not None:
            ax.plot([r["report_f1"], r["f1"]], [y, y], color=GRID, lw=2, zorder=1)
            ax.plot(r["report_f1"], y, "o", ms=8, color=REF, mec="white", mew=2, zorder=2)
        ax.plot(r["f1"], y, "o", ms=8, color=INK, mec="white", mew=2, zorder=3)
        ax.text(r["f1"] + 0.004, y, f"{r['f1']:.3f}", va="center", fontsize=9, color=INK)
    ax.set_yticks(ys, [f"{r['pipeline']} · {name_of(r['model'])}" for r in rows])
    ax.invert_yaxis()
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.plot([], [], "o", color=REF, label="Báo cáo gốc")
    ax.plot([], [], "o", color=INK, label="Bản viết lại")
    ax.legend(frameon=False, loc="lower left", fontsize=9, ncol=2, bbox_to_anchor=(0, 1.0))
    ax.set_xlabel("macro F1 trên tập test (chia ngẫu nhiên 70/15/15)")
    fig.savefig(FIGURES_DIR / "compare_report.png")
    plt.close(fig)


def fig_confusion(pred_csv, title: str, out: str):
    df = pd.read_csv(pred_csv)
    proba = df[[f"p_{k}" for k in CLASS_KEYS]].to_numpy()
    cm = confusion(df["y"].to_numpy(), proba.argmax(1))
    share = cm / cm.sum(1, keepdims=True)
    fig, ax = plt.subplots(figsize=(4.8, 4.0))
    ax.imshow(share, cmap="Blues", vmin=0, vmax=1)
    for i in range(3):
        for j in range(3):
            c = "white" if share[i, j] > 0.55 else INK
            ax.text(j, i, f"{share[i, j]:.0%}\n{cm[i, j]}", ha="center", va="center", fontsize=9, color=c)
    names = [LABEL_VI[k] for k in CLASS_KEYS]
    ax.set_xticks(range(3), names, rotation=15)
    ax.set_yticks(range(3), names)
    ax.set_xlabel("mô hình đoán")
    ax.set_ylabel("nhãn tay")
    ax.set_title(title)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.savefig(FIGURES_DIR / out)
    plt.close(fig)


def fig_trust(trust: list[dict], loso: pd.DataFrame):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 2.9), gridspec_kw={"width_ratios": [1.1, 1]})
    ys = np.arange(len(trust))
    a1.barh(ys, [t["accuracy"] for t in trust], height=0.5, color=INK)
    for y, t in zip(ys, trust):
        a1.text(t["accuracy"] + 0.01, y, f"{t['accuracy']:.1%}", va="center", fontsize=9, color=INK)
    a1.set_yticks(ys, [t["label"] for t in trust])
    a1.invert_yaxis()
    a1.set_xlim(0, 1.12)
    a1.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    a1.grid(axis="x", color=GRID, lw=0.8)
    a1.set_axisbelow(True)
    a1.set_title("Độ đúng từng đoạn 2 giây, theo cách kiểm tra")
    ys2 = np.arange(len(loso))
    a2.barh(ys2, loso["accuracy"], height=0.5, color=INK)
    for y, (_, r) in zip(ys2, loso.iterrows()):
        a2.text(r["accuracy"] + 0.01, y, f"{r['accuracy']:.1%}", va="center", fontsize=9, color=INK)
    a2.set_yticks(ys2, [f"{s.replace('_', ' · ')}" for s in loso["session"]])
    a2.invert_yaxis()
    a2.set_xlim(0, 1.12)
    a2.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    a2.grid(axis="x", color=GRID, lw=0.8)
    a2.set_axisbelow(True)
    a2.set_title("Bỏ hẳn một buổi ghi khi huấn luyện")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "trust_by_split.png")
    plt.close(fig)


# ----------------------------------------------------------------------------- speed


def speed_test() -> list[dict]:
    import torch

    from beehive.inference import HiveAnalyzer

    rng = np.random.default_rng(0)
    y = (rng.standard_normal(10 * 60 * SAMPLE_RATE) * 0.05).astype(np.float32)
    rows = []
    devices = (["cuda"] if torch.cuda.is_available() else []) + ["cpu"]
    for dev in devices:
        a = HiveAnalyzer.load(device=dev)
        a.analyze(y[: 10 * SAMPLE_RATE], SAMPLE_RATE, with_picture=False)  # warm up
        t0 = time.time()
        a.analyze(y, SAMPLE_RATE)
        rows.append({"device": dev, "recording_minutes": 10, "seconds": round(time.time() - t0, 1)})
        print(f"speed {dev}: 10 min analysed in {rows[-1]['seconds']} s")
    if torch.cuda.is_available():
        rows[0]["gpu"] = torch.cuda.get_device_name(0)
    return rows


# ----------------------------------------------------------------------------- main


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--speed", action="store_true")
    args = ap.parse_args()
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    a_dir = REPORTS_DIR / "pipeline_a"
    out: dict = {}

    summary = read("dataset_summary.csv").iloc[0]
    out["dataset"] = {k: (v.item() if hasattr(v, "item") else v) for k, v in summary.items()}
    out["split_counts"] = read("split_counts.csv").to_dict("records")

    rows = []
    for p in sorted(a_dir.glob("*_result.json")):
        r = json.loads(p.read_text(encoding="utf-8"))
        rep = REPORT_RESULTS["A"].get(r["model"], {})
        rows.append(
            {
                "pipeline": "A",
                "model": r["model"],
                "accuracy": r["test_accuracy"],
                "precision": r["test_precision"],
                "recall": r["test_recall"],
                "f1": r["test_f1"],
                "f1_ci": [r.get("test_f1_ci_low"), r.get("test_f1_ci_high")],
                "val_f1": r["val_f1"],
                "best_epoch": r["best_epoch"],
                "train_minutes": r["train_minutes"],
                "report_accuracy": rep.get("accuracy"),
                "report_f1": rep.get("f1"),
            }
        )
    order_a = ["regnety_040", "efficientnet_b3", "vit_base_patch16_224", "densenet121", "cnn1d"]
    rows.sort(key=lambda r: order_a.index(r["model"]) if r["model"] in order_a else 99)
    b = read("pipeline_b.csv")
    if b is not None:
        for _, r in b.iterrows():
            rep = REPORT_RESULTS["B"].get(r["model"], {})
            rows.append(
                {
                    "pipeline": "B",
                    "model": r["model"],
                    "accuracy": r["test_accuracy"],
                    "precision": r["test_precision"],
                    "recall": r["test_recall"],
                    "f1": r["test_f1"],
                    "f1_ci": [r["test_f1_ci_low"], r["test_f1_ci_high"]],
                    "val_f1": r["val_f1"],
                    "k": int(r["k"]),
                    "params": json.loads(r["params"]),
                    "train_minutes": r["minutes"],
                    "report_accuracy": rep.get("accuracy"),
                    "report_f1": rep.get("f1"),
                }
            )
    c = read("pipeline_c.csv")
    if c is not None:
        r = c.iloc[0]
        rep = REPORT_RESULTS["C"].get(r["model"], {})
        rows.append(
            {
                "pipeline": "C",
                "model": r["model"],
                "accuracy": r["test_accuracy"],
                "precision": r["test_precision"],
                "recall": r["test_recall"],
                "f1": r["test_f1"],
                "f1_ci": [r["test_f1_ci_low"], r["test_f1_ci_high"]],
                "best_two_by_val": r["best_two_by_val"],
                "report_accuracy": rep.get("accuracy"),
                "report_f1": rep.get("f1"),
            }
        )
    out["models"] = rows

    by_rec = read("pipeline_b_by_recording.csv")
    out["by_recording"] = by_rec.to_dict("records") if by_rec is not None else []
    loso = read("leave_session_out.csv")
    loso_rec = read("leave_session_out_recordings.csv")
    out["leave_session_out"] = loso.to_dict("records") if loso is not None else []
    out["leave_session_out_recordings"] = loso_rec.to_dict("records") if loso_rec is not None else []
    lro, lro_rec = read("leave_recording_out.csv"), read("leave_recording_out_recordings.csv")  # 09_recording_folds.py
    if lro is not None and lro_rec is not None:
        right, sure = lro_rec["true"] == lro_rec["pred"], lro_rec["confident"].astype(bool)
        out["leave_recording_out"] = {
            "folds": lro.to_dict("records"),
            "clip_accuracy": round(float((lro["accuracy"] * lro["clips"]).sum() / lro["clips"].sum()), 4),
            "recordings": int(len(lro_rec)), "right": int(right.sum()),
            "sure": int(sure.sum()), "sure_right": int((right & sure).sum()),
            "wrong_marked_unsure": int((~right & ~sure).sum()),
        }
    nested, sidf = read("cross_session_nested.csv"), read("session_id_features.csv")  # 08_cross_session.py
    out["cross_session_nested"] = nested.to_dict("records") if nested is not None else []
    out["session_id_features"] = sidf.to_dict("records") if sidf is not None else []
    conf = read("confidence_test.csv")
    out["confidence_test"] = conf.to_dict("records") if conf is not None else []
    pc = read("per_class_best_b.csv")
    out["per_class_web_model"] = pc.to_dict("records") if pc is not None else []
    fp = read("session_fingerprint.csv")  # scripts/07_session_check.py
    sid = read("session_id.csv")
    out["session_fingerprint"] = fp.to_dict("records") if fp is not None else []
    out["session_id"] = sid.iloc[0].to_dict() if sid is not None else {}

    import joblib

    from beehive.inference import BUNDLE_PATH

    card = joblib.load(BUNDLE_PATH)["card"] if BUNDLE_PATH.is_file() else {}
    out["web_model"] = card

    # the web model under three ways of testing
    trust = []
    web = card.get("model")
    if web and b is not None:
        rb = b.set_index("model").loc[web]
        trust.append({"label": "Đoạn lấy ngẫu nhiên\n(như báo cáo)", "accuracy": float(rb["test_accuracy"]), "f1": float(rb["test_f1"])})
        if by_rec is not None:
            rr = by_rec.set_index("model").loc[web]
            trust.append({"label": "Bản ghi chưa gặp", "accuracy": float(rr["test_accuracy"]), "f1": float(rr["test_f1"])})
        if loso is not None:
            acc = float((loso["accuracy"] * loso["clips"]).sum() / loso["clips"].sum())
            trust.append({"label": "Buổi ghi chưa gặp", "accuracy": acc, "f1": None})
    out["web_model_trust"] = [{**t, "label": t["label"].replace("\n", " ")} for t in trust]
    if loso_rec is not None:
        out["leave_session_out_verdicts"] = {
            "recordings": int(len(loso_rec)),
            "right": int((loso_rec["true"] == loso_rec["pred"]).sum()),
        }

    if args.speed:
        out["speed"] = speed_test()
    elif (REPORTS_DIR / "results.json").is_file():
        old = json.loads((REPORTS_DIR / "results.json").read_text(encoding="utf-8"))
        if "speed" in old:
            out["speed"] = old["speed"]

    # figures
    fig_class_share(summary)
    fig_spectrograms()
    fig_curves(a_dir)
    fig_compare(rows)
    if web:
        fig_confusion(REPORTS_DIR / "predictions" / f"B_{web}_test.csv", f"{name_of(web)} trên ResNet50", "confusion_web_model.png")
    if trust and loso is not None:
        fig_trust(trust, loso)

    (REPORTS_DIR / "results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    write_markdown(out)
    print(f"wrote {REPORTS_DIR / 'results.json'}, {REPORTS_DIR / 'results.md'} and {len(list(FIGURES_DIR.glob('*.png')))} figures")


def write_markdown(out: dict):
    d = out["dataset"]
    lines = [
        "# Kết quả (sinh tự động bởi `scripts/05_report.py`)",
        "",
        "Mọi số dưới đây đọc từ tệp do các script sinh ra. Cột \"Báo cáo gốc\" chép từ Bảng II–IV của báo cáo DPL302.",
        "",
        "## Dữ liệu",
        "",
        f"- {int(d['recordings'])} bản ghi NU-Hive, {int(d['sessions'])} buổi ghi (một tổ trong một ngày), {d['hours']} giờ âm thanh.",
        f"- {int(d['clips']):,} đoạn 2 giây có nhãn (báo cáo gốc: {int(d['clips_in_report']):,} đoạn từ bản Kaggle).",
        f"- Tỉ lệ lớp: {LABEL_VI['bee']} {d['share_bee']:.1%}, {LABEL_VI['noqueen']} {d['share_noqueen']:.1%}, "
        f"{LABEL_VI['nobee']} {d['share_nobee']:.1%} (báo cáo gốc: 39,7 % / 35,2 % / 25,1 %).",
        "",
        "## Ba pipeline, chia ngẫu nhiên 70/15/15 như báo cáo",
        "",
        "| Pipeline | Mô hình | Accuracy | Macro F1 | KTC 95 % F1 | Báo cáo gốc (Acc / F1) |",
        "|---|---|---|---|---|---|",
    ]
    for r in out["models"]:
        ci = r.get("f1_ci") or [None, None]
        rep = f"{fmt(r.get('report_accuracy'))} / {fmt(r.get('report_f1'))}" if r.get("report_f1") else "không có"
        lines.append(
            f"| {r['pipeline']} | {name_of(r['model'])} | {fmt(r['accuracy'])} | {fmt(r['f1'])} | "
            f"{fmt(ci[0], 3)}–{fmt(ci[1], 3)} | {rep} |"
        )
    if out.get("by_recording"):
        lines += ["", "## Pipeline B, chia theo bản ghi (không bản ghi nào nằm ở hai phần)", "", "| Mô hình | Accuracy | Macro F1 |", "|---|---|---|"]
        for r in out["by_recording"]:
            lines.append(f"| {name_of(r['model'])} | {fmt(r['test_accuracy'])} | {fmt(r['test_f1'])} |")
    if out.get("leave_session_out"):
        lines += ["", "## Mô hình của web, bỏ hẳn một buổi ghi khi huấn luyện", "", "| Buổi ghi | Số đoạn | Độ đúng từng đoạn |", "|---|---|---|"]
        for r in out["leave_session_out"]:
            lines.append(f"| {r['session']} | {r['clips']} | {fmt(r['accuracy'])} |")
        v = out.get("leave_session_out_verdicts")
        if v:
            lines.append(f"\nKết luận cả bản ghi (10 phút) đúng {v['right']}/{v['recordings']} bản ghi.")
    lr = out.get("leave_recording_out")
    if lr:
        lines += [
            "", "## Mô hình của web, bản ghi chưa nghe nhưng tổ và ngày đã nghe (`scripts/09_recording_folds.py`)", "",
            f"Năm phần chia theo bản ghi. Độ đúng từng đoạn {fmt(lr['clip_accuracy'])}; kết luận cả bản ghi đúng "
            f"{lr['right']}/{lr['recordings']}. Luật \"chưa chắc\" đánh dấu {lr['recordings'] - lr['sure']} bản ghi; "
            f"{lr['sure']} kết luận còn lại đúng {lr['sure_right']}. Đây là số của trang web: mỗi bản ghi mẫu được chấm "
            "bởi mô hình chưa nghe bản ghi đó. Mô hình đã nghe bản ghi khác của cùng tổ cùng ngày, nên số này không nói gì về tổ lạ.",
        ]
    if out.get("cross_session_nested"):
        lines += [
            "", "## Thử chữa cho buổi ghi mới (`scripts/08_cross_session.py`)", "",
            "Đặc trưng chỉ nhìn dải dưới 4 hoặc 8 kHz, chuẩn hoá trong từng bản ghi, hồi quy logistic; cấu hình được chọn "
            "mà không dùng buổi đem ra chấm.", "",
            "| Buổi ghi chưa gặp | Cấu hình được chọn | Độ đúng từng đoạn | Có tiếng ong hay không | Ong chúa (đoạn có tiếng ong) | Bản ghi đúng |",
            "|---|---|---|---|---|---|",
        ]
        for r in out["cross_session_nested"]:
            lines.append(f"| {r['session']} | {r['setting']} | {fmt(r['accuracy'])} | {fmt(r['sound_accuracy'])} | "
                         f"{fmt(r['queen_accuracy'])} | {int(r['recordings_right'])}/{int(r['recordings'])} |")
        if out.get("session_id_features"):
            lines += ["", "Đoán buổi ghi từ một đoạn 2 giây bằng chính các đặc trưng này:", "", "| Đặc trưng | Chuẩn hoá | Đoán đúng buổi | Đoán theo buổi lớn nhất |", "|---|---|---|---|"]
            for r in out["session_id_features"]:
                lines.append(f"| {r['features']} | {r['normalised']} | {fmt(r['session_guess_accuracy'])} | {fmt(r['chance'])} |")
    if out.get("session_fingerprint"):
        sid = out.get("session_id") or {}
        lines += [
            "",
            "## Vì sao buổi ghi mới khó (`scripts/07_session_check.py`)",
            "",
            f"- Đoán buổi ghi từ một đoạn 2 giây (hồi quy logistic trên đặc trưng ResNet50, chia ngẫu nhiên 70/30): "
            f"{fmt(sid.get('accuracy'))} (đoán theo buổi lớn nhất: {fmt(sid.get('chance'))}).",
            "",
            "| Buổi ghi | Ong chúa | Tần số lấy mẫu gốc | Giờ ghi | Năng lượng trên 16,5 kHz (trung vị) "
            "| Có tiếng ong hay không, buổi chưa gặp |",
            "|---|---|---|---|---|---|",
        ]
        for r in out["session_fingerprint"]:
            lines.append(
                f"| {r['session']} | {'có' if r['queen'] else 'mất'} | {int(r['source_sr']) / 1000:g} kHz | "
                f"{r['first_time']}–{r['last_time']} | {r['power_above_16k5_median']:.1e} | "
                f"{fmt(r['sound_vs_nobee_accuracy'])} |"
            )
    w = out.get("web_model")
    if w:
        lines += [
            "",
            "## Mô hình dùng trong web",
            "",
            f"- {name_of(w['model'])} trên đặc trưng {w['extractor']} (giữ {w['k']} chiều), chọn theo macro F1 validation.",
            f"- Tập test chia ngẫu nhiên: accuracy {fmt(w['test_accuracy'])}, macro F1 {fmt(w['test_f1'])}.",
            f"- Ngưỡng \"chắc chắn\": xác suất ≥ {w['uncertain_below']} (đoạn validation trên ngưỡng đúng ≥ 90 %).",
            f"- Bản trong web được huấn luyện lại trên cả {w.get('trained_on_clips', '?')} đoạn sau khi chọn mô hình.",
        ]
    if out.get("speed"):
        lines += ["", "## Tốc độ phân tích một bản ghi 10 phút", ""]
        for s in out["speed"]:
            lines.append(f"- {s['device'].upper()}{' (' + s['gpu'] + ')' if s.get('gpu') else ''}: {s['seconds']} giây")
    lines += [
        "",
        "## Hình",
        "",
        "- `figures/class_share.png`, `figures/spectrogram_examples.png`, `figures/pipeline_a_curves.png`",
        "- `figures/compare_report.png`, `figures/confusion_web_model.png`, `figures/trust_by_split.png`",
        "",
    ]
    (REPORTS_DIR / "results.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
