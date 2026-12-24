"""AUC of clinical tests for the same faller / non-faller split (same people as the recordings)."""
import pandas as pd

import run
from stats import auc

book = pd.read_excel(run.DATA / "ClinicalDemogData_COFL.xlsx", sheet_name=None)
d = pd.concat([book["Controls"], book["Fallers"]])
d["record"] = d["#"].astype(str).str.upper().str.replace("-", "").str.strip()
have = set(run.records())
print("matched", d.record.isin(have).sum(), "of", len(have), "| ids sample", d.record.head(3).tolist())
d = d[d.record.isin(have)]
for col in ["Age", "TUG", "BERG", "DGI", "FSST", "base(velocity)"]:
    v = pd.to_numeric(d[col], errors="coerce")
    ok = v.notna()
    print(f"{col:15s} n={ok.sum()} AUC={auc(v[ok].to_numpy(), d.record[ok].str.startswith('FL').to_numpy()):.3f}")
