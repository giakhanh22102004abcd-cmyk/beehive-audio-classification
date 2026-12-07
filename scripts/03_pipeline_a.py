"""Pipeline A (end-to-end): fine-tune ImageNet models on Log-Mel images.

    python scripts/03_pipeline_a.py                       # the five models of the report
    python scripts/03_pipeline_a.py --models regnety_040 --epochs 5

Checkpoints go to models/pipeline_a/ (not in git, large); histories, test predictions and
results to reports/pipeline_a/.
"""

import _bootstrap  # noqa: F401

import argparse
import json
import shutil

from beehive.augment import AugmentConfig
from beehive.config import MODELS_DIR, REPORTS_DIR
from beehive.models import TrainSettings
from beehive.store import ClipStore
from beehive.training import train_model

DEFAULT = ["regnety_040", "efficientnet_b3", "vit_base_patch16_224", "densenet121", "cnn1d"]

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=DEFAULT)
    ap.add_argument("--epochs", type=int, default=TrainSettings.epochs)
    ap.add_argument("--batch-size", type=int, default=TrainSettings.batch_size)
    ap.add_argument("--mixup", type=float, default=0.0)
    ap.add_argument("--skip-done", action="store_true", help="skip models that already have a result")
    args = ap.parse_args()

    store = ClipStore()
    ckpt_dir = MODELS_DIR / "pipeline_a"
    out_dir = REPORTS_DIR / "pipeline_a"
    out_dir.mkdir(parents=True, exist_ok=True)
    settings = TrainSettings(epochs=args.epochs, batch_size=args.batch_size)
    for name in args.models:
        if args.skip_done and (out_dir / f"{name}_result.json").is_file():
            print(f"skip {name}")
            continue
        res = train_model(name, store, ckpt_dir, settings=settings, aug=AugmentConfig(), mixup_alpha=args.mixup)
        for suffix in ("_history.csv", "_test.csv", "_result.json"):
            shutil.copy2(ckpt_dir / f"{name}{suffix}", out_dir / f"{name}{suffix}")
        print(json.dumps({k: v for k, v in res.items() if k not in ("settings", "augment")}, indent=1))
