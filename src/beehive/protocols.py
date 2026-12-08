"""Five ways to split the data, from the easiest question to the hardest.

==============  =================================================  ===========================
protocol        what the model has already heard of the test hive   what it answers
==============  =================================================  ===========================
``random``      other minutes of the same hourly recording          the figure most papers print
``recording``   other hours of the same hive, same days             a new hour of a known day
``day``         other days of the same hive                         a new day of a known hive
``hive``        nothing from this hive (leave one hive out)         a new hive, same season
``cohort``      nothing from this hive nor from hives studied in    a new hive at a new time:
                the same weeks (leave one cohort out)               the honest test for weather
``device``      nothing recorded with this recorder (leave one      a new hive with a recorder
                device out; each device served two hives)           of another make
``same_device`` only the other hive that was recorded with the     a new hive, when the model
                same kind of recorder (leave one hive out)          is built per recorder type
==============  =================================================  ===========================
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold

from .config import SEED

PROTOCOLS = ("random", "recording", "day", "hive", "cohort")
HARD_PROTOCOLS = ("hive", "cohort", "device")
PROTOCOL_VI = {
    "random": "Phút ngẫu nhiên",
    "recording": "Giờ ghi chưa nghe",
    "day": "Ngày chưa nghe",
    "hive": "Tổ chưa nghe",
    "cohort": "Tổ và đợt chưa nghe",
    "device": "Máy ghi chưa nghe",
    "same_device": "Tổ chưa nghe, cùng loại máy ghi",
}


def make_folds(meta: pd.DataFrame, protocol: str, y: np.ndarray, n_splits: int = 5, seed: int = SEED) -> list[tuple[str, np.ndarray, np.ndarray]]:
    """Return ``(fold name, train rows, test rows)``. ``meta`` needs clip_id, recording, hive,
    cohort and time, one row per window."""
    idx = np.arange(len(meta))
    y = np.asarray(y)
    if protocol == "random":
        clips, first = np.unique(meta["clip_id"].to_numpy(), return_index=True)
        skf = StratifiedKFold(n_splits, shuffle=True, random_state=seed)
        clip_of = meta["clip_id"].to_numpy()
        out = []
        for k, (_, te) in enumerate(skf.split(clips, y[first])):
            test = np.isin(clip_of, clips[te])
            out.append((f"fold{k}", idx[~test], idx[test]))
        return out
    if protocol in ("recording", "day"):
        if protocol == "recording":
            groups = meta["recording"].to_numpy()
        else:
            groups = (meta["hive"].astype(str) + "_" + pd.to_datetime(meta["time"]).dt.strftime("%Y-%m-%d")).to_numpy()
        sgk = StratifiedGroupKFold(n_splits, shuffle=True, random_state=seed)
        return [(f"fold{k}", tr, te) for k, (tr, te) in enumerate(sgk.split(idx, y, groups))]
    if protocol in ("hive", "cohort", "device"):
        col = meta[protocol].to_numpy()
        return [(str(g), idx[col != g], idx[col == g]) for g in sorted(pd.unique(col))]
    if protocol == "same_device":
        hive, device = meta["hive"].to_numpy(), meta["device"].to_numpy()
        return [(str(g), idx[(hive != g) & (device == device[hive == g][0])], idx[hive == g]) for g in sorted(pd.unique(hive))]
    raise KeyError(f"unknown protocol {protocol!r}; choose from {PROTOCOLS + ('device', 'same_device')}")
