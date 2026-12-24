"""Compute every setting in PLAN.md for every home recording. Writes results/segments.csv."""
import sys
from itertools import product
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
import wfdb

from stability import FS, ami_delay, divergence_curve, find_bouts, normalise, slope, stride_lag, to_velocity

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data" / "ltmm"
DIRS = {"v": 0, "ml": 1, "ap": 2}
MAX_SEGMENTS = 30


def records():
    """Home recordings: CO* non-fallers, FL* fallers."""
    return sorted(p.stem for p in DATA.glob("*.hea") if p.stem[:2] in ("CO", "FL"))


def segments(v_acc, strides):
    """(start, length) of one segment per long-enough walking bout, evenly spaced, capped."""
    found = []
    for start, end, step in find_bouts(v_acc):
        stride = stride_lag(v_acc[start:end], step)
        need = strides * stride
        if end - start >= need:
            found.append((start, need, stride))
    if len(found) > MAX_SEGMENTS:
        found = [found[i] for i in np.linspace(0, len(found) - 1, MAX_SEGMENTS).astype(int)]
    return found


def analyse(name):
    acc = wfdb.rdrecord(str(DATA / name), channels=[0, 1, 2]).p_signal
    acc = np.nan_to_num(acc)
    rows = []
    for strides in (30, 50):
        for k, (start, need, stride) in enumerate(segments(acc[:, 0], strides)):
            for direction, col in DIRS.items():
                raw = acc[start:start + need, col]
                for signal in ("velocity", "acceleration"):
                    x = to_velocity(raw) if signal == "velocity" else raw
                    x = normalise(x, strides)
                    delays = {"ami": ami_delay(x), "fixed": 10}
                    for dim, delay in product((5, 7), delays):
                        curve = divergence_curve(x, dim, delays[delay], exclude=100, horizon=1000)
                        dt = 1 / 100  # strides per sample
                        rows.append(dict(
                            record=name, strides=strides, segment=k, stride_s=stride / FS,
                            direction=direction, signal=signal, dim=dim, delay=delay,
                            short_0_05=slope(curve, 0, 50, dt), short_0_1=slope(curve, 0, 100, dt),
                            long_2_6=slope(curve, 200, 600, dt), long_4_10=slope(curve, 400, 1000, dt)))
    print(name, len(rows), flush=True)
    return rows


if __name__ == "__main__":
    names = records()[:int(sys.argv[1])] if len(sys.argv) > 1 else records()
    (HERE / "results").mkdir(exist_ok=True)
    with Pool(6) as pool:
        out = [r for rows in pool.imap_unordered(analyse, names) for r in rows]
    pd.DataFrame(out).to_csv(HERE / "results" / "segments.csv", index=False)
    print("records", len(names), "rows", len(out))
