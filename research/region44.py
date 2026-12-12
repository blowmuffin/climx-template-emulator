"""Diagnostic only: region 44 (East Antarctica) rain indices: per index nNSE, offset share, and where it sits."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
lat = np.repeat(np.asarray(rnNSE._LATS), NL)[cells]; cosw = np.cos(np.deg2rad(lat))
COLS = ["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
R = int(sys.argv[1]) if len(sys.argv) > 1 else 44; m = codes == R; w = cosw[m]
for key, d in (("ssp370","v22a"),("ssp126","v22b"),("ssp585","v22c")):
    T = np.load(f"cache/{d}/loso_{key}_truth.npy").astype(np.float64)[:, :, m]; P = np.load(f"cache/{d}/loso_{key}_pred.npy").astype(np.float64)[:, :, m]
    print(key, "region", R, "cells", m.sum(), "| index: nNSE (region mean), valid share, offset share mean / median / p90 / max, truth mean, truth sd (median), pred mean, mean bias")
    for i in range(15):
        t, p = T[:, i], P[:, i]; var = t.var(0); valid = var > 1e-6; v = np.maximum(var, 1e-6)
        r2 = 1 - ((t - p)**2).mean(0) / v; nn = np.where(valid, r2 / (2 - r2), 0); off = (p - t).mean(0)**2 / v
        if not valid.any(): print(f'  {COLS[i]:7s} no valid cell'); continue
        o = off[valid]
        print(f"  {COLS[i]:7s} {np.average(nn[valid], weights=w[valid]):+.4f} {valid.mean():.2f} | {o.mean():8.3f} {np.median(o):7.3f} {np.quantile(o,0.9):7.3f} {o.max():9.1f} | {t.mean():9.3f} {np.median(np.sqrt(var)):8.3f} {p.mean():9.3f} {(p-t).mean():+8.3f}")
