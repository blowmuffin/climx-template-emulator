"""Kill test of A34 (diagnostic): score of the half-and-half mean of the saved hist_from=1850 and reference hold-out
predictions, nine temperature indices, in total-score units (sum over the 9 indices / 15)."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.cos(np.deg2rad(np.repeat(np.asarray(rnNSE._LATS), NL)[cells]))
W = np.stack([(codes == r) * cosw for r in np.unique(codes)])
def sc(T, P):
    var = T.var(0); valid = var > 1e-6; r2 = 1 - ((T - P)**2).mean(0) / np.maximum(var, 1e-6); x = np.where(valid, r2 / (2 - r2), 0)
    den = W @ valid.astype(float); ok = den > 0; return float(((W @ x)[ok] / den[ok]).mean())
for key, new, ref in (("ssp370","v24a","v23a"),("ssp126","v24b","v23b"),("ssp585","v25c","v19c")):
    T = np.load(f"cache/{ref}/loso_{key}_truth.npy").astype(np.float64)
    A = np.load(f"cache/{new}/loso_{key}_pred.npy").astype(np.float64); B = np.load(f"cache/{ref}/loso_{key}_pred.npy").astype(np.float64)
    r = [sum(sc(T[:, i], P[:, i]) for i in range(9)) / 15 for P in (B, A, 0.5 * (A + B), 0.25 * A + 0.75 * B)]
    print(f"{key}: ref {r[0]:.5f} | 1850 {r[1]-r[0]:+.5f} | half mix {r[2]-r[0]:+.5f} | quarter mix (reported only) {r[3]-r[0]:+.5f}")
