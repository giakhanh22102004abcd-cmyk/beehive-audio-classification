"""Access to the processed clips: waveforms, index table and the two splits."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from .config import PROCESSED_DIR

SPLITS = ("split_random", "split_recording")


@dataclass
class ClipStore:
    root: Path = PROCESSED_DIR

    def __post_init__(self):
        self.index = pd.read_csv(self.root / "clips.csv")
        self.waves = np.load(self.root / "clips_int16.npy", mmap_mode="r")
        if len(self.index) != len(self.waves):
            raise ValueError("clips.csv and clips_int16.npy differ in length")

    @property
    def y(self) -> np.ndarray:
        return self.index["y"].to_numpy()

    def ids(self, part: str, split: str = "split_random") -> np.ndarray:
        if split not in self.index:
            raise KeyError(f"{split} missing: run scripts/01_build_dataset.py")
        return np.flatnonzero(self.index[split].to_numpy() == part)

    def batch(self, idx: np.ndarray) -> np.ndarray:
        """int16 waveforms for ``idx`` (sorted reads are faster on a memmap)."""
        order = np.argsort(idx)
        out = np.empty((len(idx), self.waves.shape[1]), dtype=np.int16)
        out[order] = self.waves[np.asarray(idx)[order]]
        return out
