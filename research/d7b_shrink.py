"""Pass 7b diagnostic (N1b, research only): bound of a soft shrink toward zero of rare-event count indices,
the shape the out-of-sample metric-optimal target takes (d7b_target2). p' = s*p in cells whose own
86-yr predicted mean is below r0 (rule from the prediction only, no truth). Gains in total-score units."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
COLS = ["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.cos(np.deg2rad(np.repeat(np.asarray(rnNSE._LATS), NL)[cells]))
W = np.stack([(codes == r) * cosw for r in np.unique(codes)])
def sc(T, P):
    var = T.var(0); valid = var > 1e-6; r2 = 1 - ((T - P)**2).mean(0) / np.maximum(var, 1e-6)
    x = np.where(valid, r2 / (2 - r2), 0); den = W @ valid.astype(float); ok = den > 0
    return float(((W @ x)[ok] / den[ok]).mean()) / 15
grid_r = [0.3, 1, 3, 10, 1e9]; grid_s = [0.5, 0.7, 0.85]
for key, ref in (("ssp370", "v23a"), ("ssp126", "v23b"), ("ssp585", "v19c")):
    T0 = np.load(f"cache/{ref}/loso_{key}_truth.npy").astype(np.float64)
    P0 = np.load(f"cache/{ref}/loso_{key}_pred.npy").astype(np.float64)
    print(f"== {key}  rows r0, cols s={grid_s}")
    for c in ("CSDI", "FD", "ID", "SU", "TR", "R10mm"):
        i = COLS.index(c); T = T0[:, i]; P = P0[:, i]; s0 = sc(T, P); pm = P.mean(0)
        out = []
        for r0 in grid_r:
            m = pm < r0
            out.append(" ".join(f"{sc(T, np.where(m[None], s*P, P)) - s0:+.6f}" for s in grid_s))
        print(f"{c:5s} " + " | ".join(f"r0={r}: {o}" for r, o in zip(grid_r, out)))
