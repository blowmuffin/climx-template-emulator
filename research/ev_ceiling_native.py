"""Diagnostic only (divergence pass 3, idea 1): native expected-value ceiling per index from the truth's own year-to-year
noise, against our hold-out score. Saved stride-3 arrays of the hold-out notebooks. Noise variance per cell:
(a) var(first difference)/2 (white-noise exact; red noise -> too small, ceiling too high);
(b) residual of a cubic in time, with the 86/(86-4) correction. Ceiling: R2 = 1 - noise/var, nNSE = R2/(2-R2), region mean."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); sys.path.insert(0, "src"); import rnNSE
from core import Scorer
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); assert len(land) == 27871; cells = land[::3]; codes = allc[cells]
cosw = np.repeat(np.cos(np.deg2rad(np.asarray(rnNSE._LATS))), NL)[cells]
regs = np.unique(codes); W = np.stack([(codes == r) * cosw for r in regs]); sc = Scorer(W)
COLS = ["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
t = np.linspace(-1, 1, 86); X = np.stack([t**k for k in range(4)], 1); P = np.eye(86) - X @ np.linalg.pinv(X)
def ceil(T, noise):
    var = T.var(0); valid = var > 1e-6; r2 = 1 - np.minimum(noise, var) / np.maximum(var, 1e-6); n = np.where(valid, r2 / (2 - r2), 0)
    den = W @ valid.astype(float); ok = den > 0; return float(((W @ (n * valid))[ok] / den[ok]).mean())
tot = {}
for key, d in (("ssp370","v22a"),("ssp126","v22b"),("ssp585","v22c")):
    T = np.load(f"cache/{d}/loso_{key}_truth.npy").astype(np.float64); Pr = np.load(f"cache/{d}/loso_{key}_pred.npy").astype(np.float64)
    ours = np.array([sc.one(T[:, i], Pr[:, i]) for i in range(15)])
    ca = np.array([ceil(T[:, i], np.diff(T[:, i], axis=0).var(0) / 2) for i in range(15)])
    cb = np.array([ceil(T[:, i], ((P @ T[:, i]) ** 2).mean(0) * 86 / 82) for i in range(15)])
    tot[key] = (ours, ca, cb)
    print(f"{key}: ours {ours.mean():.5f}  ceiling(diff) {ca.mean():.5f}  ceiling(cubic) {cb.mean():.5f}")
print("index    " + "  ".join(f"{k:>20s}" for k in tot)); print("         " + "  ".join("  ours  diff cubic  " for _ in tot))
for i, c in enumerate(COLS):
    print(f"{c:7s}  " + "  ".join(f"{o[i]:6.3f}{a[i]:6.3f}{b[i]:6.3f}  " for o, a, b in tot.values()))
g = np.mean([(tot[k][1] - tot[k][0]).mean() for k in ("ssp370","ssp126")]) * 0.7
g2 = np.mean([(tot[k][2] - tot[k][0]).mean() for k in ("ssp370","ssp126")]) * 0.7
print(f"G (diff) = {g:.4f}   G (cubic) = {g2:.4f}   (mean gap of 370 and 126, x 0.7)")
