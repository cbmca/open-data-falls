"""Check the LTMM lead (trunk mediolateral long-term exponent) in Bizovska 2018 S1 data."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

from stats import auc

rng = np.random.default_rng(3)
d = pd.read_excel(Path(__file__).resolve().parent.parent / "data" / "plos0197091" / "s1.xlsx")
falls = d["number of falls - 1 year"]
print("n", len(d), "| 0 falls", (falls == 0).sum(), "| 1", (falls == 1).sum(), "| 2+", (falls >= 2).sum())


def test(x, f):
    a, b = x[f], x[~f]
    mask = np.r_[np.ones(len(a), bool), np.zeros(len(b), bool)]
    boot = [auc(np.r_[rng.choice(a, len(a)), rng.choice(b, len(b))], mask) for _ in range(4000)]
    return auc(x, f), np.quantile(boot, .025), np.quantile(boot, .975), mannwhitneyu(a, b).pvalue


measures = [c for c in d.columns if "LE_" in c] + ["speed", "Tinetti total"]
for label, keep in [("1+ falls vs none", falls >= 0), ("2+ falls vs none", falls != 1)]:
    print("\n" + label)
    for c in sorted(measures, key=lambda c: c != "trunk ltLE_ML"):
        ok = keep & d[c].notna()
        r = test(d.loc[ok, c].to_numpy(float), (falls[ok] >= 1).to_numpy())
        print(f"{c:16s} AUC={r[0]:.3f} CI={r[1]:.2f}-{r[2]:.2f} p={r[3]:.3f}")
