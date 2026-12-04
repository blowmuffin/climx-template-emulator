"""Diagnostic on native hold-out outputs: cost of per-cell mean error (bias) and of linear trend error.
A perfect noise-free predictor still 'pays' about 0.006 per index for each (the truth's own sample
mean / trend noise over 86 years). usage: python -P research/native_resid.py <dir> <hold> [stride]"""
import sys; sys.path.insert(0, "src"); sys.path.insert(0, "external/ClimX")
import numpy as np
import rnNSE
from core import Scorer
from fastidx import COLS
d, hold = sys.argv[1], sys.argv[2]
stride = int(sys.argv[3]) if len(sys.argv) > 3 else 3
codes = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); land = np.flatnonzero(codes >= 0)
cosw = np.repeat(np.cos(np.deg2rad(np.asarray(rnNSE._LATS))), rnNSE._NLON); cells = land[::stride]
regs = np.unique(codes[cells]); W = np.zeros((len(regs), len(cells)))
for k, r in enumerate(regs):
    m = codes[cells] == r; W[k, m] = cosw[cells][m]
sc = Scorer(W)
tr, pr = np.load(f"{d}/loso_{hold}_truth.npy").astype(np.float64), np.load(f"{d}/loso_{hold}_pred.npy").astype(np.float64)
res = pr - tr; t = np.arange(86) - 42.5
nb = pr - res.mean(0); slope = (res * t[:, None, None]).sum(0) / (t ** 2).sum(); nt = nb - slope[None] * t[:, None, None]
a, pa = sc.score(tr, pr); b, pb = sc.score(tr, nb); c, pc = sc.score(tr, nt)
print(f"{hold}: score {a:.4f} | bias removed {b:.4f} (+{b - a:.4f}) | trend error removed too {c:.4f} (+{c - b:.4f})")
print("   " + "  ".join(f"{n} {pb[i] - pa[i]:.3f}/{pc[i] - pb[i]:.3f}" for i, n in enumerate(COLS)))
# regional view of the score
per_reg = []
for i in range(15):
    n, valid = sc.cells(tr[:, i], pr[:, i]); den = W @ valid; num = W @ (n * valid)
    per_reg.append(np.where(den > 0, num / np.maximum(den, 1e-12), np.nan))
per_reg = np.array(per_reg)                                  # (15, regions)
temp = np.nanmean(per_reg[[0, 1, 2, 3, 4, 5, 6, 8]], 0)
order = np.argsort(temp)
print("   regions (AR6 code: mean nNSE of the 8 temperature indices), worst 8:", " ".join(f"{regs[k]}:{temp[k]:.2f}" for k in order[:8]),
      "| best 5:", " ".join(f"{regs[k]}:{temp[k]:.2f}" for k in order[-5:]))
