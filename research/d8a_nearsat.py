"""Divergence pass 8a: hold-out cells predicted >= 364.5 every year but not calendar-exact: truth status and score."""
import numpy as np
COLS = ["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL"]
cal = np.r_[np.full(85, 365.0), 364.0]
for key, d in (("ssp370","v22a"),("ssp126","v22b"),("ssp585","v22c")):
    T = np.load(f"cache/{d}/loso_{key}_truth.npy").astype(np.float64); P = np.load(f"cache/{d}/loso_{key}_pred.npy").astype(np.float64)
    out = []
    for i in (2,3,4,5,8):
        t, p = T[:, i], P[:, i]
        ns = (p[:85] >= 364.5).all(0) & ~(p == cal[:, None]).all(0)
        tc = (t == cal[:, None]).all(0)
        var = t.var(0); v = var > 1e-6
        r2 = 1 - ((t - p)**2).mean(0) / np.maximum(var, 1e-6); x = r2 / (2 - r2)
        out.append(f"{COLS[i]} near {ns.sum()} truth-cal {(ns&tc).sum()} nNSE(valid) {x[ns&v].mean() if (ns&v).any() else float('nan'):+.3f}")
    print(key, " | ".join(out))
