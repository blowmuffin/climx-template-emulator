"""Diagnostic on native hold-out outputs (loso_<hold>_pred/truth.npy from a climx-emu-cv kernel):
where is score lost per index? Splits cells into 'calendar' cells (truth varies only through the
364-day last year: variance <= 0.02) and the rest; prints weighted share, mean nNSE, and the share of
badly negative cells. usage: python -P research/native_cells.py <dir> <hold> [stride]"""
import sys; sys.path.insert(0, "src"); sys.path.insert(0, "external/ClimX")
import numpy as np
import rnNSE
from core import Scorer
from fastidx import COLS

d, hold = sys.argv[1], sys.argv[2]
stride = int(sys.argv[3]) if len(sys.argv) > 3 else 3
codes = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE])
land = np.flatnonzero(codes >= 0)
cosw = np.repeat(np.cos(np.deg2rad(np.asarray(rnNSE._LATS))), rnNSE._NLON)
cells = land[::stride]
tr, pr = np.load(f"{d}/loso_{hold}_truth.npy").astype(np.float64), np.load(f"{d}/loso_{hold}_pred.npy").astype(np.float64)
assert tr.shape[2] == len(cells), (tr.shape, len(cells))
regs = np.unique(codes[cells])
W = np.zeros((len(regs), len(cells)))
for k, r in enumerate(regs):
    m = codes[cells] == r
    W[k, m] = cosw[cells][m]
sc = Scorer(W)
tot, per = sc.score(tr, pr)
print(f"{hold}: total {tot:.4f}")
wn = W / W.sum(1, keepdims=True)                      # each region sums to 1
cw = wn.sum(0) / len(regs)                            # weight of each cell in the index score (if all valid)
print("index    score | calendar cells: weight, mean nNSE | other valid cells: weight, mean nNSE, weight with nNSE<-0.5 | invalid weight")
for i, c in enumerate(COLS):
    n, valid = sc.cells(tr[:, i], pr[:, i])
    var = tr[:, i].var(0)
    cal = valid & (var <= 0.02)
    oth = valid & ~cal
    f = lambda m: (cw[m].sum(), (cw[m] * n[m]).sum() / max(cw[m].sum(), 1e-12))
    a, b = f(cal), f(oth)
    print(f"{c:7s} {per[i]:+.3f} | {a[0]:.3f} {a[1]:+.3f} | {b[0]:.3f} {b[1]:+.3f} {cw[oth & (n < -0.5)].sum():.3f} | {cw[~valid].sum():.3f}")
