"""Diagnostic (training runs only, lite): do the three SSP runs share per-cell index anomalies beyond
their forced trends, because they branch from one 2014 state? For each index: per cell, residual from
that run's own 21-yr running mean; correlation between scenario pairs over cells, per calendar period,
for annual values and for period means. Land-weighted. ~0 means nothing shared."""
import sys; sys.path.insert(0, "src")
import itertools
import numpy as np
import lite
from driver import running
from fastidx import COLS
W = lite.scorer().W.sum(0); W = W / W.sum(); land = W > 0
thr = lite.thresholds()
T = {k: lite.truth(k, thr).astype(np.float64) for k in ["ssp126", "ssp370", "ssp585"]}       # (86, 15, N)
def resid(x):
    sm = np.apply_along_axis(lambda v: running(v, 21), 0, x)
    return x - sm
R = {k: resid(v) for k, v in T.items()}
periods = [(0, 1), (1, 3), (3, 6), (6, 11), (11, 21), (21, 41), (41, 86)]
print("mean pairwise correlation of residuals across land cells (annual values pooled over the period)")
print("index   " + " ".join(f"{2015 + a}-{2014 + b:<5d}" for a, b in periods))
for i, c in enumerate(COLS):
    row = []
    for a, b in periods:
        cs = []
        for k1, k2 in itertools.combinations(R, 2):
            x, y = R[k1][a:b, i][:, land].ravel(), R[k2][a:b, i][:, land].ravel()
            s = x.std() * y.std()
            cs.append(((x - x.mean()) * (y - y.mean())).mean() / s if s > 0 else 0.0)
        row.append(np.mean(cs))
    print(f"{c:7s} " + " ".join(f"{v:+9.3f}" for v in row))
