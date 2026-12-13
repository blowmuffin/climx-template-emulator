"""Divergence pass 7a, diagnostic only. Signed offsets: region-weighted mean of z = e/sqrt(sig2/n) and share of cells with z>0,
full period and early window 2015-2040, per hold-out; for count indices split by the truth's mean count class
(<3, 3-30, >30 days per year, or for 365-side indices by days below 365). Also the score cost of the early window."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.repeat(np.cos(np.deg2rad(np.asarray(rnNSE._LATS))), NL)[cells]
W = np.stack([(codes == r) * cosw for r in np.unique(codes)])
COLS = ["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
def rmean(x, valid):
    den = W @ valid.astype(float); ok = den > 0; return float(((W @ (x * valid))[ok] / den[ok]).mean())
t = np.linspace(-1, 1, 86); X = np.stack([t**k for k in range(4)], 1); H = X @ np.linalg.pinv(X)
HO = (("ssp370", "v23a", "v22a"), ("ssp126", "v23b", "v22b"), ("ssp585", "v19c", "v22c"))
for key, dref, d48 in HO:
    T = np.load(f"cache/{dref}/loso_{key}_truth.npy").astype(np.float64)
    P = np.load(f"cache/{dref}/loso_{key}_pred.npy").astype(np.float64); P48 = np.load(f"cache/{d48}/loso_{key}_pred.npy").astype(np.float64)
    P[:, 9:] = P48[:, 9:]
    print(key)
    for i, c in enumerate(COLS):
        tr = T[:, i]; res = tr - H @ tr; sig2 = (res**2).mean(0) * 86 / 82; valid = tr.var(0) > 1e-6
        line = f"  {c:7s}"
        for nm, w in (("all", slice(0, 86)), ("early", slice(0, 26)), ("late", slice(60, 86))):
            n = w.stop - w.start; e = (P[w, i] - tr[w]).mean(0); z = np.clip(e / np.sqrt(np.maximum(sig2 / n, 1e-12)), -20, 20)
            line += f" | {nm} mz {rmean(z, valid):+.2f} pos {rmean((z > 0).astype(float), valid):.2f}"
        if c in ("SU","TR","FD","ID","CSDI","WSDI"):
            m = tr.mean(0); cnt = np.minimum(m, 365 - m) if c in ("SU","TR","FD","ID") else m
            for lo, hi in ((0, 3), (3, 30), (30, 400)):
                vv = valid & (cnt >= lo) & (cnt < hi); e = (P[:26, i] - tr[:26]).mean(0); z = np.clip(e / np.sqrt(np.maximum(sig2 / 26, 1e-12)), -20, 20)
                line += f" | cls{lo}-{hi} w {rmean(vv.astype(float), valid):.2f} early z2 {rmean(z**2, vv) if vv.any() else 0:.1f} mz {rmean(z, vv) if vv.any() else 0:+.2f}"
        print(line)
