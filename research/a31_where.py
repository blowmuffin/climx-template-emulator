"""Diagnostic only: what the historical years 1850-1960 changed (A31). Temperature indices of the hist_from=1850 hold-outs
(cache/v25a/b/c) against a saved prediction whose temperature path equals the reference (v23a, v23b: rain control variants;
v19c: rain centring control). Per index: change of the region-weighted share MSE/var, split into the 86-year offset and
the rest, and by period; then by latitude band."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
lat = np.repeat(np.asarray(rnNSE._LATS), NL)[cells]; cosw = np.cos(np.deg2rad(lat))
W = np.stack([(codes == r) * cosw for r in np.unique(codes)])
COLS = ["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL"]
def rmean(x, valid, Wm=W):
    den = Wm @ valid.astype(float); ok = den > 0; return float(((Wm @ (x * valid))[ok] / den[ok]).mean())
def nn(T, P):
    var = T.var(0); valid = var > 1e-6; r2 = 1 - ((T - P)**2).mean(0) / np.maximum(var, 1e-6); return np.where(valid, r2 / (2 - r2), 0), valid
for key, new, ref in (("ssp370","v24a","v23a"),("ssp126","v24b","v23b"),("ssp585","v25c","v19c")):
    T = np.load(f"cache/{new}/loso_{key}_truth.npy").astype(np.float64); Tr = np.load(f"cache/{ref}/loso_{key}_truth.npy")
    print(f"  truth values differing between the two runs: {(T.astype(np.float32) != Tr).sum()} of {T.size} (CPU against GPU: ties at the percentile thresholds)")
    A = np.load(f"cache/{new}/loso_{key}_pred.npy").astype(np.float64); B = np.load(f"cache/{ref}/loso_{key}_pred.npy").astype(np.float64)
    print(f"\n{key}: index | nNSE ref -> new | share MSE/var: offset ref -> new, rest ref -> new | MSE/var by period 2015-44, 2045-70, 2071-2100 (new - ref) | mean bias new-ref (index units) | mean |pred diff|")
    for i, c in enumerate(COLS):
        t, a, b = T[:, i], A[:, i], B[:, i]; var = t.var(0); valid = var > 1e-6; v = np.maximum(var, 1e-6)
        na, _ = nn(t, a); nb, _ = nn(t, b)
        ea, eb = a - t, b - t
        offa, offb = ea.mean(0)**2 / v, eb.mean(0)**2 / v; resa, resb = ea.var(0) / v, eb.var(0) / v
        per = [rmean(((ea[s]**2).mean(0) - (eb[s]**2).mean(0)) / v, valid) for s in (slice(0,30), slice(30,56), slice(56,86))]
        print(f"  {c:5s} {rmean(nb,valid):7.4f} -> {rmean(na,valid):7.4f} | off {rmean(offb,valid):.4f} -> {rmean(offa,valid):.4f}  rest {rmean(resb,valid):.4f} -> {rmean(resa,valid):.4f} | "
              f"{per[0]:+.4f} {per[1]:+.4f} {per[2]:+.4f} | {np.average((a-b).mean(0), weights=cosw):+.3f} | {np.abs(a-b).mean():.3f}")
    bands = [(-90,-30),(-30,0),(0,30),(30,50),(50,90)]
    print("  nNSE change (mean of the 9 temperature indices) by latitude band, cos-lat weighted over cells:")
    out = []
    for lo, hi in bands:
        m = (lat >= lo) & (lat < hi); s = 0
        for i in range(9):
            na, va = nn(T[:, i], A[:, i]); nb, _ = nn(T[:, i], B[:, i]); w = cosw * m * va; s += ((na - nb) * w).sum() / max(w.sum(), 1e-9)
        out.append(f"{lo:+d}..{hi:+d}: {s/9:+.4f} ({m.sum()} cells)")
    print("   " + "   ".join(out))
