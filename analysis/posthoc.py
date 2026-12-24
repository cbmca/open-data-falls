"""Post hoc (not in PLAN.md): uncertainty for the six reference-setting results, and sanity values."""
import numpy as np
from scipy.stats import mannwhitneyu

import run
from stats import auc, per_person

rng = np.random.default_rng(2)
p = per_person()
ref = p[(p.signal == "velocity") & (p["dim"] == 5) & (p.delay == "ami") & (p.strides == 50)
        & p.fit.isin(["short_0_1", "long_4_10"])]
for (fit, direction), d in ref.groupby(["fit", "direction"]):
    f, x = d.faller.to_numpy(), d.lde.to_numpy()
    a, b = x[f], x[~f]
    boot = [auc(np.r_[rng.choice(a, len(a)), rng.choice(b, len(b))], np.r_[np.ones(len(a), bool), np.zeros(len(b), bool)])
            for _ in range(4000)]
    pv = mannwhitneyu(a, b).pvalue
    print(f"{fit:10s} {direction:3s} n={len(x)} fallers={f.sum()} AUC={auc(x, f):.3f} "
          f"CI={np.quantile(boot, .025):.2f}-{np.quantile(boot, .975):.2f} p={pv:.3f} p_x6={min(1, pv * 6):.3f} "
          f"median faller={np.median(a):.3f} non={np.median(b):.3f}")
print("excluded entirely:", sorted(set(run.records()) - set(p.record)))
