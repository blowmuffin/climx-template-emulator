"""Diagnostic (hold-out outputs only): how do the 'calendar' cells (truth = 365 every year, 364 in 2100)
look in our prediction? Deficit = truth - prediction, by period; share of such cells we get exactly."""
import sys; sys.path.insert(0, "src")
import numpy as np
from fastidx import COLS
d, hold = sys.argv[1], sys.argv[2]
tr, pr = np.load(f"{d}/loso_{hold}_truth.npy").astype(np.float64), np.load(f"{d}/loso_{hold}_pred.npy").astype(np.float64)
for i, c in enumerate(COLS):
    if c not in ("SU", "TR", "FD", "ID", "GSL"):
        continue
    t, p = tr[:, i], pr[:, i]
    cal = (t[:85] == 365).all(0) & (t[85] == 364)
    if not cal.any():
        continue
    df = (t - p)[:, cal]                                  # (86, n_cal) positive = we are below saturation
    r2 = 1 - (df ** 2).mean(0) / t[:, cal].var(0)
    nn = r2 / (2 - r2)
    print(f"{hold} {c:4s} calendar cells {cal.sum():5d}: exact (max |deficit| < 1e-3) {np.mean(np.abs(df).max(0) < 1e-3):.2f}  "
          f"nNSE>0.9 {np.mean(nn > 0.9):.2f}  nNSE<0 {np.mean(nn < 0):.2f}  mean nNSE {nn.mean():.3f} | "
          f"mean deficit 2015-39 {df[:25].mean():.3f} 2040-69 {df[25:55].mean():.3f} 2070-99 {df[55:85].mean():.3f}  2100 {df[85].mean():.3f}")
    # near-calendar cells in the prediction: saturated in every member and year, but the truth is not
    ps = (np.abs(p[:85] - 365) < 1e-3).all(0)
    print(f"      predicted-saturated cells {ps.sum():5d}, of which truth is calendar {np.mean(cal[ps]) if ps.any() else 0:.2f}")
