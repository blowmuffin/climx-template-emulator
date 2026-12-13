"""Pass 9b idea 1 (diagnostic): fixed-share mix of saved K=48 (v22) and K=128 reference (v23a/v23b/v19c) hold-out predictions,
nine temperature indices (rain variants of v23 and v19c leave these equal to the reference), total-score units. Kill: A34 line."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.cos(np.deg2rad(np.repeat(np.asarray(rnNSE._LATS), NL)[cells]))
W = np.stack([(codes == r) * cosw for r in np.unique(codes)])
def sc(T, P):
    var = T.var(0); valid = var > 1e-6; r2 = 1 - ((T - P)**2).mean(0) / np.maximum(var, 1e-6); x = np.where(valid, r2 / (2 - r2), 0)
    den = W @ valid.astype(float); ok = den > 0; return float(((W @ x)[ok] / den[ok]).mean())
for key, new, ref in (("ssp370","v22a","v23a"),("ssp126","v22b","v23b"),("ssp585","v22c","v19c")):
    T = np.load(f"cache/{ref}/loso_{key}_truth.npy").astype(np.float64)
    A = np.load(f"cache/{new}/loso_{key}_pred.npy").astype(np.float64); B = np.load(f"cache/{ref}/loso_{key}_pred.npy").astype(np.float64)
    r = [sum(sc(T[:, i], P[:, i]) for i in range(9)) / 15 for P in (B, A, 0.5 * (A + B), 0.25 * A + 0.75 * B)]
    print(f"{key}: ref {r[0]:.5f} | K48 {r[1]-r[0]:+.5f} | half mix {r[2]-r[0]:+.5f} | quarter mix (reported only) {r[3]-r[0]:+.5f}")
print("by window (half mix - ref): 2015-40 | 2041-70 | 2071-2100")
for key, new, ref in (("ssp370","v22a","v23a"),("ssp126","v22b","v23b"),("ssp585","v22c","v19c")):
    T = np.load(f"cache/{ref}/loso_{key}_truth.npy").astype(np.float64)
    A = np.load(f"cache/{new}/loso_{key}_pred.npy").astype(np.float64); B = np.load(f"cache/{ref}/loso_{key}_pred.npy").astype(np.float64)
    out = []
    for a, b in ((0, 26), (26, 56), (56, 86)):
        s = lambda P: sum(sc(T[a:b, i], P[a:b, i]) for i in range(9)) / 15
        out.append(s(0.5 * (A + B)) - s(B))
    print(f"{key}: " + " | ".join(f"{x:+.5f}" for x in out))
