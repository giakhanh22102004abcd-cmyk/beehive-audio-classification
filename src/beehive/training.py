"""Pipeline A: end-to-end fine-tuning of ImageNet models on Log-Mel images.

The best epoch (highest validation macro F1) is kept; the test set is scored once, with
that checkpoint, at the end.
"""

from __future__ import annotations

import json
import math
import time
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pandas as pd

from .augment import AugmentConfig, augment_wave, mask_spec, mixup
from .config import CLASS_KEYS, SEED
from .evaluation import scores
from .features import LogMel, int16_to_float, to_image
from .models import TrainSettings, create_cnn1d, create_image_model
from .store import ClipStore


def _forward_inputs(name: str, wave, logmel: LogMel, train: bool, aug: AugmentConfig | None, gen=None):
    if train and aug is not None:
        wave = augment_wave(wave, aug, gen)
    db = logmel(wave)
    if train and aug is not None:
        db = mask_spec(db, aug, gen)
    if name == "cnn1d":
        return (db + 80.0) / 80.0
    return to_image(db)


def predict_proba(model, name: str, store: ClipStore, idx: np.ndarray, device: str, batch_size: int = 64) -> np.ndarray:
    import torch

    logmel = LogMel(device)
    model.eval()
    out = []
    with torch.no_grad(), torch.autocast(device_type="cuda", enabled=device.startswith("cuda")):
        for s in range(0, len(idx), batch_size):
            wave = torch.from_numpy(int16_to_float(store.batch(idx[s : s + batch_size]))).to(device)
            x = _forward_inputs(name, wave, logmel, train=False, aug=None)
            out.append(torch.softmax(model(x).float(), dim=1).cpu().numpy())
    return np.concatenate(out)


def train_model(
    name: str,
    store: ClipStore,
    out_dir: Path,
    settings: TrainSettings = TrainSettings(),
    aug: AugmentConfig | None = AugmentConfig(),
    mixup_alpha: float = 0.0,
    split: str = "split_random",
    device: str | None = None,
    pretrained: bool = True,
    max_batches: int | None = None,
    log=print,
) -> dict:
    """Fine-tune one model. Writes ``<name>.pt``, ``<name>_history.csv``, ``<name>_test.csv``."""
    import torch
    import torch.nn.functional as F

    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    out_dir.mkdir(parents=True, exist_ok=True)
    n_cls = len(CLASS_KEYS)
    model = create_cnn1d(n_cls) if name == "cnn1d" else create_image_model(name, n_cls, pretrained=pretrained)
    if name in settings.grad_checkpointing and hasattr(model, "set_grad_checkpointing"):
        model.set_grad_checkpointing(True)
    model.to(device)

    tr, va, te = (store.ids(p, split) for p in ("train", "val", "test"))
    y_all = store.y
    lr = settings.lr_vit if name.startswith("vit") else settings.lr
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=settings.weight_decay)
    steps_per_epoch = math.ceil(len(tr) / settings.batch_size)
    if max_batches:
        steps_per_epoch = min(steps_per_epoch, max_batches)
    total = settings.epochs * steps_per_epoch
    warm = settings.warmup_epochs * steps_per_epoch

    def lr_at(step):
        if step < warm:
            return (step + 1) / warm
        return 0.5 * (1 + math.cos(math.pi * (step - warm) / max(1, total - warm)))

    sched = torch.optim.lr_scheduler.LambdaLR(opt, lr_at)
    scaler = torch.amp.GradScaler("cuda", enabled=device.startswith("cuda"))
    logmel = LogMel(device)
    rng = np.random.default_rng(SEED)
    history = []
    best_f1, best_epoch = -1.0, -1
    ckpt = out_dir / f"{name}.pt"
    t_start = time.time()
    for epoch in range(1, settings.epochs + 1):
        model.train()
        order = rng.permutation(tr)
        loss_sum, seen, correct = 0.0, 0, 0
        t0 = time.time()
        for b in range(steps_per_epoch):
            idx = order[b * settings.batch_size : (b + 1) * settings.batch_size]
            if len(idx) == 0:
                break
            wave = torch.from_numpy(int16_to_float(store.batch(idx))).to(device, non_blocking=True)
            target = torch.from_numpy(y_all[idx]).to(device)
            with torch.autocast(device_type="cuda", enabled=device.startswith("cuda")):
                x = _forward_inputs(name, wave, logmel, train=True, aug=aug)
                soft = F.one_hot(target, n_cls).float()
                if mixup_alpha > 0:
                    x, soft = mixup(x, soft, mixup_alpha)
                logits = model(x)
                loss = torch.sum(-soft * F.log_softmax(logits.float(), dim=1), dim=1).mean()
            opt.zero_grad(set_to_none=True)
            scaler.scale(loss).backward()
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(opt)
            scaler.update()
            sched.step()
            loss_sum += float(loss) * len(idx)
            seen += len(idx)
            correct += int((logits.argmax(1) == target).sum())
        val_idx = va if not max_batches else va[: max_batches * settings.batch_size]
        p_val = predict_proba(model, name, store, val_idx, device)
        val = scores(y_all[val_idx], p_val.argmax(1))
        val_loss = float(-np.mean(np.log(np.clip(p_val[np.arange(len(val_idx)), y_all[val_idx]], 1e-7, 1))))
        row = {
            "epoch": epoch,
            "train_loss": loss_sum / max(1, seen),
            "train_accuracy": correct / max(1, seen),
            "val_loss": val_loss,
            "val_accuracy": val["accuracy"],
            "val_f1": val["f1"],
            "lr": opt.param_groups[0]["lr"],
            "seconds": round(time.time() - t0, 1),
        }
        history.append(row)
        log(f"{name} epoch {epoch}/{settings.epochs}: loss {row['train_loss']:.3f} val_f1 {val['f1']:.4f} ({row['seconds']}s)")
        if val["f1"] > best_f1:
            best_f1, best_epoch = val["f1"], epoch
            torch.save(model.state_dict(), ckpt)
    pd.DataFrame(history).to_csv(out_dir / f"{name}_history.csv", index=False)

    model.load_state_dict(torch.load(ckpt, map_location=device, weights_only=True))
    test_idx = te if not max_batches else te[: max_batches * settings.batch_size]
    p_test = predict_proba(model, name, store, test_idx, device)
    pred = pd.DataFrame(p_test, columns=[f"p_{k}" for k in CLASS_KEYS])
    pred.insert(0, "clip_id", store.index["clip_id"].to_numpy()[test_idx])
    pred.insert(1, "y", y_all[test_idx])
    pred.to_csv(out_dir / f"{name}_test.csv", index=False)
    result = {
        "model": name,
        "pipeline": "A",
        "split": split,
        "best_epoch": best_epoch,
        "val_f1": best_f1,
        "train_minutes": round((time.time() - t_start) / 60, 1),
        "params_millions": round(sum(p.numel() for p in model.parameters()) / 1e6, 2),
        "settings": asdict(settings),
        "augment": asdict(aug) if aug else None,
        "mixup": mixup_alpha,
        **{f"test_{k}": v for k, v in scores(y_all[test_idx], p_test.argmax(1)).items()},
    }
    (out_dir / f"{name}_result.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    return result
