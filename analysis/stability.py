"""Rosenstein local divergence exponent and walking-bout detection."""
import numpy as np
from scipy.signal import butter, sosfiltfilt, resample
from scipy.spatial.distance import cdist

FS = 100


def ami_delay(x, max_lag=60, bins=32):
    """First minimum of average mutual information."""
    edges = np.histogram_bin_edges(x, bins)
    prev = np.inf
    for lag in range(1, max_lag):
        h = np.histogram2d(x[:-lag], x[lag:], bins=(edges, edges))[0]
        p = h / h.sum()
        outer = np.outer(p.sum(1), p.sum(0))
        nz = p > 0
        mi = np.sum(p[nz] * np.log(p[nz] / outer[nz]))
        if mi > prev:
            return lag - 1
        prev = mi
    return max_lag


def divergence_curve(x, dim, tau, exclude, horizon):
    """Mean log distance between initially nearest neighbours, for 0..horizon samples."""
    m = len(x) - (dim - 1) * tau
    s = np.column_stack([x[i * tau:i * tau + m] for i in range(dim)])
    d = cdist(s, s)
    n = m - horizon  # only points that can be followed for the whole horizon
    near = d[:n, :n].copy()
    i = np.arange(n)
    near[np.abs(i[:, None] - i[None, :]) <= exclude] = np.inf
    j = near.argmin(1)
    out = np.empty(horizon + 1)
    for k in range(horizon + 1):
        dist = d[i + k, j + k]
        out[k] = np.log(dist[dist > 0]).mean()
    return out


def slope(curve, lo, hi, dt):
    """Least-squares slope of curve[lo..hi] per unit of dt (dt = strides per sample)."""
    t = np.arange(lo, hi + 1) * dt
    return np.polyfit(t, curve[lo:hi + 1], 1)[0]


def to_velocity(acc_g):
    """Integrate acceleration (g) to velocity with a 0.2 Hz high-pass to remove drift."""
    sos = butter(2, 0.2, "highpass", fs=FS, output="sos")
    a = sosfiltfilt(sos, acc_g * 9.81)
    return sosfiltfilt(sos, np.cumsum(a) / FS)


def walking_window(v):
    """Return step lag in samples if a window of vertical acceleration looks like walking."""
    if v.std() <= 0.1:
        return None
    x = v - v.mean()
    ac = np.correlate(x, x, "full")[len(x) - 1:]
    ac = ac / ac[0]
    lag = 35 + int(ac[35:81].argmax())
    is_peak = ac[lag] > ac[lag - 1] and ac[lag] > ac[lag + 1]
    return lag if is_peak and ac[lag] > 0.4 else None


def stride_lag(v, step_lag):
    """Stride time in samples: autocorrelation peak near twice the step lag."""
    x = v - v.mean()
    ac = np.correlate(x, x, "full")[len(x) - 1:]
    lo, hi = int(1.8 * step_lag), int(2.2 * step_lag) + 1
    return lo + int(ac[lo:hi].argmax())


def find_bouts(v, win=10 * FS):
    """Yield (start, end, step_lag) for runs of consecutive walking windows."""
    start, lags = None, []
    for s in range(0, len(v) - win + 1, win):
        lag = walking_window(v[s:s + win])
        if lag is not None:
            start = s if start is None else start
            lags.append(lag)
        elif start is not None:
            yield start, s, int(np.median(lags))
            start, lags = None, []
    if start is not None:
        yield start, start + win * len(lags), int(np.median(lags))


def normalise(x, strides):
    """Resample a segment spanning `strides` strides to 100 points per stride."""
    return resample(x, strides * 100)
