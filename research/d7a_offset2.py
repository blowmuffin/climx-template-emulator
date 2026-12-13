"""Divergence pass 7a, diagnostic only. (1) score value of the offset parts: oracle removal of the whole per-cell
offset vs removal of only its excess over the truth floor + pool estimate (James-Stein-like factor 1-(1+p)/z2, >=0);
(2) early window 2015-2040 (build-like: dense pool, small template distance): z2 and cross-hold-out corr.
Total-score units = sum over the 15 indices / 15."""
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
def corr(a, b, m):
    a, b = a[m], b[m]; a = a - a.mean(); b = b - b.mean(); return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))
t = np.linspace(-1, 1, 86); X = np.stack([t**k for k in range(4)], 1); H = X @ np.linalg.pinv(X)
HO = (("ssp370", "v23a", "v22a"), ("ssp126", "v23b", "v22b"), ("ssp585", "v19c", "v22c"))
ZE = {}
for key, dref, d48 in HO:
    T = np.load(f"cache/{dref}/loso_{key}_truth.npy").astype(np.float64)
    P = np.load(f"cache/{dref}/loso_{key}_pred.npy").astype(np.float64); P48 = np.load(f"cache/{d48}/loso_{key}_pred.npy").astype(np.float64)
    P[:, 9:] = P48[:, 9:]
    base = full = ex = 0.0; zl = []
    for i, c in enumerate(COLS):
        tr = T[:, i]; res = tr - H @ tr; sig2 = (res**2).mean(0) * 86 / 82
        e = (P[:, i] - tr).mean(0); z2 = e**2 / np.maximum(sig2 / 86, 1e-12)
        p = 0.6 * (P48[:, i] - P[:, i]).mean(0)**2 / np.maximum(sig2 / 86, 1e-12) if i < 9 else 0.38
        f = np.clip(1 - (1 + p) / np.maximum(z2, 1e-9), 0, 1)
        b = sc(tr, P[:, i]); base += b / 15; full += (sc(tr, P[:, i] - e) - b) / 15; ex += (sc(tr, P[:, i] - f * e) - b) / 15
        # early window
        w = slice(0, 26); ee = (P[w, i] - tr[w]).mean(0); fl = sig2 / 26; valid = tr.var(0) > 1e-6
        ZE[(key, c)] = (ee / np.sqrt(np.maximum(fl, 1e-12)), valid)
        el = (P[60:, i] - tr[60:]).mean(0)
        zl.append((c, rmean(np.minimum(ee**2 / np.maximum(fl, 1e-12), 400), valid), rmean(np.minimum(el**2 / np.maximum(fl, 1e-12), 400), valid)))
    print(f"{key}: score {base:.5f} | oracle remove whole offset {full:+.5f} | remove only excess over truth+pool {ex:+.5f}")
    print("   early(2015-40) / late(2075-2100) z2: " + " ".join(f"{c} {a:.1f}/{b:.1f}" for c, a, b in zl))
print("early-window cross-hold-out corr of z: 370-126, 370-585, 126-585")
for c in COLS:
    out = []
    for a, b in (("ssp370", "ssp126"), ("ssp370", "ssp585"), ("ssp126", "ssp585")):
        za, va = ZE[(a, c)]; zb, vb = ZE[(b, c)]; out.append(corr(np.clip(za, -20, 20), np.clip(zb, -20, 20), va & vb))
    print(f"  {c:7s} " + " ".join(f"{x:+.2f}" for x in out))
