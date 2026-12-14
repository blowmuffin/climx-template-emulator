"""Idea session 12-14 (A48 check): offline score of the half-share mixture of the 1961-pool K=160 procedure (cache/v27X0)
and the 1850-pool K=160 procedure (cache/v28X). Exact: the saved pred is the member mean of the indices, so with equal member
counts the mixture's pred is the plain average of the two arrays. Scoring as research/a47_score.py (all 15 indices,
region-weighted nNSE, zero-variance truth cells masked). Gate printed as written in IDEAS A48."""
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
yr = np.arange(86); d = {}
for key, h in (("ssp370", "a"), ("ssp126", "c"), ("ssp585", "b")):
    fa = f"cache/v27{h}0/loso_{key}_pred.npy"
    fb = next((f for f in (f"cache/v28{h}/loso_{key}_pred.npy", f"cache/v28{h}cpu/loso_{key}_pred.npy") if os.path.exists(f)), "missing")
    if not (os.path.exists(fa) and os.path.exists(fb)): print(f"{key}: arrays missing"); continue
    T = np.load(f"cache/v27{h}0/loso_{key}_truth.npy").astype(np.float64)
    if os.path.exists(f"cache/v28{h}/loso_{key}_truth.npy"):
        T2 = np.load(f"cache/v28{h}/loso_{key}_truth.npy"); assert np.allclose(T, T2, equal_nan=True), "truth differs"
    A, B = np.load(fa).astype(np.float64), np.load(fb).astype(np.float64); M = 0.5 * (A + B)
    a = sc(T, A); d[key] = sc(T, M) - a
    late = yr >= 56
    print(f"{key}: K160-1961 {a:.5f} | 1850 {sc(T, B) - a:+.5f} | mix {d[key]:+.5f} | mix late {sc(T[late], M[late]) - sc(T[late], A[late]):+.5f} | r(A-T, B-T) {np.corrcoef((A-T).ravel()[::97], (B-T).ravel()[::97])[0,1]:.3f}")
if len(d) == 3:
    s = d["ssp370"] + d["ssp126"]
    print(f"A48 gate: 370 {d['ssp370']:+.5f} >= -0.0002 {d['ssp370'] >= -0.0002} | 126 {d['ssp126']:+.5f} >= -0.0002 {d['ssp126'] >= -0.0002} | "
          f"sum {s:+.5f} >= +0.0005 {s >= 0.0005} | 585 {d['ssp585']:+.5f} >= -0.0005 {d['ssp585'] >= -0.0005} | "
          f"PASS {d['ssp370'] >= -0.0002 and d['ssp126'] >= -0.0002 and s >= 0.0005 and d['ssp585'] >= -0.0005} | three-sum (slot rule) {sum(d.values()):+.5f} | 370+126 (info) {s:+.5f}")
