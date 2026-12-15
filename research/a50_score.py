"""A50 (IDEAS, gate written 12-15 07:24 before any run): mixture of A48 with the A49 settings on both sides.
1850-pool (cache/v28X) procedure at K=160, native hold-outs at stride 3. The mixture of equal member counts is the
mean of the two saved prediction arrays. All 15 indices, region-weighted nNSE, zero-variance truth cells masked."""
import sys, os, numpy as np
sys.path.insert(0, "external/ClimX")
import rnNSE
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.cos(np.deg2rad(np.repeat(np.asarray(rnNSE._LATS), NL)[cells]))
W = np.stack([(codes == r) * cosw for r in np.unique(codes)])
def sc1(T, P):
    var = T.var(0); valid = var > 1e-6; r2 = 1 - ((T - P)**2).mean(0) / np.maximum(var, 1e-6); x = np.where(valid, r2 / (2 - r2), 0)
    den = W @ valid.astype(float); ok = den > 0; return float(((W @ x)[ok] / den[ok]).mean())
def sc(T, P): return sum(sc1(T[:, i], P[:, i]) for i in range(T.shape[1])) / T.shape[1]
res = {}
res = {}
for key, h in (("ssp370", "a"), ("ssp585", "b"), ("ssp126", "c")):
    fa, fb = f"cache/v29{h}/loso_{key}_pred.npy", f"cache/v30{h}/loso_{key}_pred.npy"
    if not (os.path.exists(fa) and os.path.exists(fb)): print(key, "arrays missing"); continue
    T = np.load(f"cache/v27{h}0/loso_{key}_truth.npy").astype(np.float64); T2 = np.load(f"cache/v30{h}/loso_{key}_truth.npy")
    R = np.load(f"cache/v27{h}0/loso_{key}_pred.npy").astype(np.float64)
    A, B = np.load(fa).astype(np.float64), np.load(fb).astype(np.float64)
    r, a, b, m = sc(T, R), sc(T, A), sc(T, B), sc(T, (A + B) / 2)
    res[key] = m - r
    print(f"{key}: truth equal {bool(np.allclose(T, T2, atol=1e-4))} | ref {r:.5f} | A49 {a-r:+.5f} | 1850+A49 {b-r:+.5f} | mix {m:.5f} ({m-r:+.5f}) | late mix {sc(T[56:], ((A+B)/2)[56:]) - sc(T[56:], R[56:]):+.5f}")
if len(res) == 3:
    t = sum(res.values()); g = t >= 0.00156 and res["ssp370"] >= -0.00021
    print(f"gate A50: sum of three {t:+.5f} (>= +0.00156) 370 {res['ssp370']:+.5f} (>= -0.00021) | PASS {g}")
