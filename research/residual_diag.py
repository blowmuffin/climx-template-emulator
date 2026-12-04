"""Diagnostic (training scenarios only, nothing here enters a submission): where does a lite hold-out
prediction lose score? Per index: score as is; with each cell's time-mean error removed (cost of bias);
with the cell's linear trend error removed as well (cost of a wrong forced trend); the rest is the
truth's own weather noise plus the noise of our mean.
usage: python -P research/residual_diag.py ssp370 tag"""
import sys; sys.path.insert(0, "src")
import numpy as np
import lite
from fastidx import COLS

hold, tag = sys.argv[1], sys.argv[2]
sc, thr = lite.scorer(), lite.thresholds()
tr = lite.truth(hold, thr).astype(np.float64)
pr = np.load(f"cache/pred_lite_{hold}_{tag}.npy").astype(np.float64)
res = pr - tr
t = np.arange(86) - 42.5
nb = pr - res.mean(0)
slope = (res * t[:, None, None]).sum(0) / (t ** 2).sum()
nt = nb - slope[None] * t[:, None, None]
a, pa = sc.score(tr, pr); b, pb = sc.score(tr, nb); c, pc = sc.score(tr, nt)
print(f"{hold} {tag}: score {a:.4f} | no bias {b:.4f} (+{b - a:.4f}) | no bias, no trend error {c:.4f} (+{c - b:.4f})")
for i, n in enumerate(COLS):
    print(f"  {n:7s} {pa[i]:+.3f}  bias cost {pb[i] - pa[i]:.3f}  trend cost {pc[i] - pb[i]:.3f}")
