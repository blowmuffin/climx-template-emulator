"""Divergence pass 7a, diagnostic only. Score change of saved variants against the reference (v11kp cfg, K=128),
temperature indices only (9 of 15, total-score units), with the variant's values put in only one window at a time:
early 2015-2040 (build-like template distance), mid 2041-2070, late 2071-2100. Variants: K=48 (v22), hist 1850 (v24/v25c),
wscale 1.5 (v26)."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.repeat(np.cos(np.deg2rad(np.asarray(rnNSE._LATS))), NL)[cells]
W = np.stack([(codes == r) * cosw for r in np.unique(codes)])
def sc(T, P):
    var = T.var(0); valid = var > 1e-6; r2 = 1 - ((T - P)**2).mean(0) / np.maximum(var, 1e-6); x = np.where(valid, r2 / (2 - r2), 0)
    den = W @ valid.astype(float); ok = den > 0; return float(((W @ x)[ok] / den[ok]).mean())
REF = {"ssp370": "v23a", "ssp126": "v23b", "ssp585": "v19c"}
VAR = {"K48": {"ssp370": "v22a", "ssp126": "v22b", "ssp585": "v22c"}, "h1850": {"ssp370": "v24a", "ssp126": "v24b", "ssp585": "v25c"},
       "wscale": {"ssp370": "v26a", "ssp126": "v26b", "ssp585": "v26c"}}
WIN = (("early", slice(0, 26)), ("mid", slice(26, 56)), ("late", slice(56, 86)))
for key, dref in REF.items():
    T = np.load(f"cache/{dref}/loso_{key}_truth.npy").astype(np.float64); P = np.load(f"cache/{dref}/loso_{key}_pred.npy").astype(np.float64)
    b = sum(sc(T[:, i], P[:, i]) for i in range(9)) / 15
    for nm, dd in VAR.items():
        Q = np.load(f"cache/{dd[key]}/loso_{key}_pred.npy").astype(np.float64); out = []
        for wn, w in WIN:
            R = P.copy(); R[w, :9] = Q[w, :9]; out.append(sum(sc(T[:, i], R[:, i]) for i in range(9)) / 15 - b)
        tot = sum(sc(T[:, i], Q[:, i]) for i in range(9)) / 15 - b
        print(f"{key} {nm:6s} whole {tot:+.5f} | " + " ".join(f"{wn} {x:+.5f}" for (wn, _), x in zip(WIN, out)))
