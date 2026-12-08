"""Effect of every choice in round 3, paired: each recipe is compared with its twin that differs
in that one choice only; reported is the mean change in score over all such pairs and how many
pairs went up. Score = SBCM mean (leave one hive out, inside the held-out hive, per recording)
and NU-Hive mean.

    python factor_effects.py [path/to/round3.csv]
"""
import sys

import pandas as pd

FACTORS = {"front": ("n2", "p2"), "modspec": ("False", "True"), "per_hive": ("False", "True"),
           "nuhive": ("False", "True"), "target": ("state", "alarm")}

d = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "data/tmp/round3.csv")
for c in FACTORS:
    d[c] = d[c].astype(str)
rows = []
for factor, (base, alt) in FACTORS.items():
    others = [f for f in FACTORS if f != factor]
    a = d[d[factor] == base].set_index(others)
    b = d[d[factor] == alt].set_index(others)
    common = a.index.intersection(b.index)
    if factor == "front":  # the modulation spectrum exists only for p2
        common = [i for i in common if i[others.index("modspec")] == "False"]
    if not len(common):
        continue
    ds = b.loc[common, "sbcm_score"] - a.loc[common, "sbcm_score"]
    dn = b.loc[common, "nu_score"] - a.loc[common, "nu_score"]
    rows.append({"choice": f"{factor}: {base} -> {alt}", "pairs": len(common), "sbcm_change": round(ds.mean(), 3),
                 "sbcm_up": int((ds > 0).sum()), "nu_change": round(dn.mean(), 3), "nu_up": int((dn > 0).sum())})
print(pd.DataFrame(rows).to_string(index=False))
best = d.sort_values("sbcm_score", ascending=False).head(3)
print(best[list(FACTORS) + ["sbcm_score", "nu_score", "worst"]].to_string(index=False))
