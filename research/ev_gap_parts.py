"""Diagnostic only: where the gap to the expected-value ceiling sits. EV proxy = cubic in time fitted to the truth per cell.
e = pred - EV proxy. Parts of mean(e^2)/var_t(truth), region-weighted like the metric: offset (mean_t e)^2, linear-trend part
of e, remainder (year-to-year: sampling noise of the member mean plus fit noise of the proxy, the latter about 4/86 of noise)."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.repeat(np.cos(np.deg2rad(np.asarray(rnNSE._LATS))), NL)[cells]
W = np.stack([(codes == r) * cosw for r in np.unique(codes)])
COLS = ["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
t = np.linspace(-1, 1, 86); X = np.stack([t**k for k in range(4)], 1); H = X @ np.linalg.pinv(X); tc = (t - t.mean()) / np.sqrt(((t - t.mean())**2).sum())
def rmean(x, valid):
    den = W @ valid.astype(float); ok = den > 0; return float(((W @ (x * valid))[ok] / den[ok]).mean())
print("share of the truth's variance, region mean: noise (cubic residual) | pred error vs EV proxy: offset, trend, rest | proxy fit noise 4/86 x noise")
for key, d in (("ssp370","v22a"),("ssp126","v22b"),("ssp585","v22c")):
    T = np.load(f"cache/{d}/loso_{key}_truth.npy").astype(np.float64); P = np.load(f"cache/{d}/loso_{key}_pred.npy").astype(np.float64)
    print(key)
    for i, c in enumerate(COLS):
        tr, pr = T[:, i], P[:, i]; var = tr.var(0); valid = var > 1e-6; v = np.maximum(var, 1e-6)
        ev = H @ tr; noise = ((tr - ev)**2).mean(0) * 86 / 82; e = pr - ev
        off = e.mean(0)**2; lin = (tc @ e)**2 / 86; rest = (e**2).mean(0) - off - lin
        print(f"  {c:7s} noise {rmean(noise/v, valid):6.3f} | offset {rmean(off/v, valid):6.4f} trend {rmean(lin/v, valid):6.4f} rest {rmean(rest/v, valid):6.4f} | proxy {rmean(noise/v, valid)*4/86:6.4f}")
