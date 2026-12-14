"""A48 (IDEAS, gate written 12-14 before any run): half-share mixture of the 1961-pool (cache/v27X0) and the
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
for key, h in (("ssp370", "a"), ("ssp585", "b"), ("ssp126", "c")):
    fa, fb = f"cache/v27{h}0/loso_{key}_pred.npy", f"cache/v28{h}/loso_{key}_pred.npy"
    if not (os.path.exists(fa) and os.path.exists(fb)): print(key, "arrays missing"); continue
    T = np.load(f"cache/v27{h}0/loso_{key}_truth.npy").astype(np.float64); T2 = np.load(f"cache/v28{h}/loso_{key}_truth.npy")
    A, B = np.load(fa).astype(np.float64), np.load(fb).astype(np.float64)
    a, b, m = sc(T, A), sc(T, B), sc(T, (A + B) / 2)
    res[key] = (a, b, m)
    print(f"{key}: truth equal {bool(np.allclose(T, T2, atol=1e-4))} | 1961-pool {a:.5f} | 1850-pool {b:.5f} ({b-a:+.5f}) | mix {m:.5f} ({m-a:+.5f}) | late 2071-2100 mix {sc(T[56:], ((A+B)/2)[56:]) - sc(T[56:], A[56:]):+.5f}")
if len(res) == 3:
    d = {k: v[2] - v[0] for k, v in res.items()}
    g = (d["ssp370"] >= -0.0002 and d["ssp126"] >= -0.0002 and d["ssp370"] + d["ssp126"] >= 0.0005 and d["ssp585"] >= -0.0005)
    print(f"gate A48: 370 {d['ssp370']:+.5f} 126 {d['ssp126']:+.5f} sum {d['ssp370']+d['ssp126']:+.5f} (>= +0.0005) 585 {d['ssp585']:+.5f} | PASS {g} | sum of three {sum(d.values()):+.5f}")
