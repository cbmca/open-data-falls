"""Group comparisons for results/segments.csv, plus the secondary analyses in PLAN.md."""
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
import wfdb
from scipy.signal import butter, find_peaks, sosfiltfilt
from scipy.stats import rankdata

import run
from stability import FS, ami_delay, divergence_curve, normalise, slope, stride_lag, to_velocity, walking_window

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
CHOICES = ["direction", "signal", "dim", "delay", "strides"]
FITS = {"short": ["short_0_05", "short_0_1"], "long": ["long_2_6", "long_4_10"]}
MIN_SEGMENTS = 5
rng = np.random.default_rng(1)


def auc(values, faller):
    """Probability a faller has a larger value than a non-faller."""
    n1 = faller.sum()
    return (rankdata(values)[faller].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(faller) - n1))


def residual(y, covariates):
    x = np.column_stack([np.ones(len(y)), covariates])
    return y - x @ np.linalg.lstsq(x, y, rcond=None)[0]


def age_of(name):
    for line in (run.DATA / f"{name}.hea").read_text().splitlines():
        if line.lower().startswith("#age"):
            return float(line.split(":")[1].strip() or "nan")
    return np.nan


def per_person():
    seg = pd.read_csv(RESULTS / "segments.csv")
    long = seg.melt(["record", "segment", "stride_s"] + CHOICES, FITS["short"] + FITS["long"], "fit", "lde")
    g = long.groupby(["record", "fit"] + CHOICES)
    p = g.agg(lde=("lde", "median"), stride_s=("stride_s", "median"), n=("lde", "size")).reset_index()
    p = p[p.n >= MIN_SEGMENTS].copy()
    p["faller"] = p.record.str.startswith("FL")
    p["age"] = p.record.map({r: age_of(r) for r in p.record.unique()})
    return p


def specification_curve(p):
    rows, matrices = [], []
    people = sorted(p.record.unique())
    for key, d in p.groupby(["fit"] + CHOICES):
        d = d.set_index("record")
        f = d.faller.to_numpy()
        cov = d[["age", "stride_s"]].fillna(d[["age", "stride_s"]].median()).to_numpy()
        rows.append(dict(zip(["fit"] + CHOICES, key), n=len(d), n_fallers=int(f.sum()),
                         auc=auc(d.lde.to_numpy(), f),
                         auc_adjusted=auc(residual(d.lde.to_numpy(), cov), f)))
        matrices.append(d.lde.reindex(people))
    return pd.DataFrame(rows), pd.DataFrame(matrices).to_numpy(), people


def permutation(values, people, n=2000):
    """Largest |AUC - 0.5| over all settings, observed and under shuffled labels."""
    faller = np.array([r.startswith("FL") for r in people])
    present = ~np.isnan(values)
    ranks = np.array([np.where(m, rankdata(np.where(m, row, np.inf)), 0) for row, m in zip(values, present)])

    def extreme(f):
        n1 = present @ f
        n0 = present.sum(1) - n1
        return np.abs((ranks @ f - n1 * (n1 + 1) / 2) / (n1 * n0) - 0.5).max()

    observed = extreme(faller.astype(float))
    null = np.array([extreme(rng.permutation(faller).astype(float)) for _ in range(n)])
    return observed, np.quantile(null, 0.95), (1 + (null >= observed).sum()) / (n + 1)


def influence(spec):
    """Mean absolute change in AUC when one choice changes and all others are held fixed."""
    spec = spec.assign(window=spec.fit.str.split("_").str[0], fit_level=spec.fit)
    keys = ["window"] + CHOICES
    out = {}
    for choice in CHOICES + ["fit_level"]:
        others = [k for k in keys if k != choice]
        spread = spec.groupby(others).auc.agg(lambda a: a.max() - a.min())
        out["fit window" if choice == "fit_level" else choice] = spread.mean()
    return pd.Series(out).sort_values(ascending=False)


def stride_variability():
    """Median within-bout coefficient of variation of stride time, per person."""
    sos = butter(4, 3, "lowpass", fs=FS, output="sos")
    rows = []
    for name in run.records():
        v = np.nan_to_num(wfdb.rdrecord(str(run.DATA / name), channels=[0]).p_signal[:, 0])
        cvs = []
        for start, need, stride in run.segments(v, 30):
            x = v[start:start + need]
            x = sosfiltfilt(sos, x * np.sign(x.mean()))
            peaks = find_peaks(x, distance=int(0.35 * stride), prominence=0.05)[0]
            t = np.diff(peaks[::2])
            t = t[(t > 0.7 * stride) & (t < 1.3 * stride)]
            if len(t) >= 15:
                cvs.append(t.std() / t.mean())
        if len(cvs) >= MIN_SEGMENTS:
            rows.append((name, np.median(cvs)))
    d = pd.DataFrame(rows, columns=["record", "cv"])
    return auc(d.cv.to_numpy(), d.record.str.startswith("FL").to_numpy()), len(d)


def lab_walks():
    """Short-term exponent on the 1-minute supervised walks."""
    rows = []
    for hea in sorted((run.DATA / "LabWalks").glob("*.hea")):
        acc = np.nan_to_num(wfdb.rdrecord(str(hea.with_suffix("")), channels=[0, 1, 2]).p_signal)[200:-200]
        step = walking_window(acc[:1000, 0]) if len(acc) >= 2000 else None
        if step is None:
            continue
        stride = stride_lag(acc[:1000, 0], step)
        strides = min(len(acc) // stride, 50)
        if strides < 20:
            continue
        for direction, col in run.DIRS.items():
            raw = acc[:strides * stride, col]
            for signal in ("velocity", "acceleration"):
                x = normalise(to_velocity(raw) if signal == "velocity" else raw, strides)
                delays = {"ami": ami_delay(x), "fixed": 10}
                for dim, delay in product((5, 7), delays):
                    c = divergence_curve(x, dim, delays[delay], exclude=100, horizon=100)
                    for fit, hi in (("short_0_05", 50), ("short_0_1", 100)):
                        rows.append(dict(record=hea.stem, direction=direction, signal=signal, dim=dim,
                                         delay=delay, fit=fit, lde=slope(c, 0, hi, 0.01)))
    d = pd.DataFrame(rows)
    keys = ["fit", "direction", "signal", "dim", "delay"]
    res = [dict(zip(keys, k), n=len(g), auc=auc(g.lde.to_numpy(), g.record.str.lower().str.startswith("fl").to_numpy()))
           for k, g in d.groupby(keys)]
    return pd.DataFrame(res)


def describe(a):
    return f"median {a.median():.3f}, range {a.min():.3f} to {a.max():.3f}"


if __name__ == "__main__":
    p = per_person()
    spec, values, people = specification_curve(p)
    spec.to_csv(RESULTS / "specifications.csv", index=False)
    print("people analysed:", len(people), "fallers:", sum(r.startswith("FL") for r in people))
    print("settings:", len(spec), "| n per setting", spec.n.min(), "to", spec.n.max())
    print("AUC           ", describe(spec.auc))
    print("AUC adjusted  ", describe(spec.auc_adjusted))
    print("share of settings with fallers higher:", round((spec.auc > 0.5).mean(), 3))
    print("share with |AUC-0.5| >= 0.1:", round(((spec.auc - 0.5).abs() >= 0.1).mean(), 3))
    print("permutation (observed extreme, 95th pct of chance, p): %.3f %.3f %.4f" % permutation(values, people))
    print("\ninfluence of each choice\n", influence(spec).round(3).to_string())
    print("\nmedian AUC by level")
    for c in ["fit"] + CHOICES:
        print(spec.groupby(c).auc.median().round(3).to_string())
    ref = spec[(spec.signal == "velocity") & (spec["dim"] == 5) & (spec.delay == "ami") & (spec.strides == 50)
               & spec.fit.isin(["short_0_1", "long_4_10"])]
    print("\nreference setting\n", ref[["fit", "direction", "n", "auc", "auc_adjusted"]].round(3).to_string(index=False))
    print("\nstride time CV: AUC %.3f n=%d" % stride_variability())
    lab = lab_walks()
    lab.to_csv(RESULTS / "lab_walks.csv", index=False)
    print("lab walks: n", lab.n.max(), "|", describe(lab.auc))
