"""Divergence pass 7a, diagnostic only. Build-like window 2015-2040 (dense pool, template distance like the build):
z2 with the noise variance taken inside the window (cubic over 86 yrs removed, variance over the 26 window years),
pool estimate 0.6*(mean_w(P48-P128))^2, and the oracle value (total-score units, whole-period score) of removing
only the window's excess offset factor, applied to the window years only."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.repeat(np.cos(np.deg2rad(np.asarray(rnNSE._LATS))), NL)[cells]
W = np.stack([(codes == r) * cosw for r in np.unique(codes)])
COLS = ["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
def sc(T, P):
    var = T.var(0); valid = var > 1e-6; r2 = 1 - ((T - P)**2).mean(0) / np.maximum(var, 1e-6); x = np.where(valid, r2 / (2 - r2), 0)
    den = W @ valid.astype(float); ok = den > 0; return float(((W @ x)[ok] / den[ok]).mean())
def rmean(x, valid):
    den = W @ valid.astype(float); ok = den > 0; return float(((W @ (x * valid))[ok] / den[ok]).mean())
t = np.linspace(-1, 1, 86); X = np.stack([t**k for k in range(4)], 1); H = X @ np.linalg.pinv(X)
HO = (("ssp370", "v23a", "v22a"), ("ssp126", "v23b", "v22b"), ("ssp585", "v19c", "v22c"))
w = slice(0, 26); n = 26
for key, dref, d48 in HO:
    T = np.load(f"cache/{dref}/loso_{key}_truth.npy").astype(np.float64)
    P = np.load(f"cache/{dref}/loso_{key}_pred.npy").astype(np.float64); P48 = np.load(f"cache/{d48}/loso_{key}_pred.npy").astype(np.float64)
    P[:, 9:] = P48[:, 9:]
    line = f"{key}:"; gain = 0.0; GI = []
    for i, c in enumerate(COLS):
        tr = T[:, i]; res = tr - H @ tr; s2 = (res[w]**2).mean(0) * n / (n - 2); valid = tr.var(0) > 1e-6
        e = (P[w, i] - tr[w]).mean(0); fl = np.maximum(s2 / n, 1e-12); z2 = e**2 / fl
        p = 0.6 * (P48[w, i] - P[w, i]).mean(0)**2 / fl if i < 9 else 0.3
        vw = valid & (s2 > 1e-6)
        f = np.clip(1 - (1 + p) / np.maximum(z2, 1e-9), 0, 1); Q = P[:, i].copy(); Q[w] -= f * e
        g = (sc(tr, Q) - sc(tr, P[:, i])) / 15; gain += g; GI.append(f"{c} {g*1e4:+.1f}")
        line += f" {c} {rmean(np.minimum(z2, 400), vw):.1f}/{rmean(np.minimum(p, 400), vw):.1f}"
    print(line + f" | oracle excess removal in window, total units {gain:+.5f}"); print("   per index (1e-4 total units): " + " ".join(GI))
