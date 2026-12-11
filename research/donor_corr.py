"""Diagnostic only (A29 kill test): correlation of detrended annual Rx5day / R95p / R10mm / SDII / CDD anomalies of the truth
between scored cells, by grid distance. Uses the native truth index maps saved by the hold-out notebooks (every 3rd scored cell)."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc > 0) if (allc > 0).sum() == 27871 else np.flatnonzero(allc >= 0)
print("scored cells", len(land)); cells = land[::3]; r, c = cells // NL, cells % NL
COLS = ["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
t = np.arange(86.); X = np.stack([np.ones(86), t, t*t], 1); P = np.eye(86) - X @ np.linalg.pinv(X)
rng = np.random.default_rng(0); pick = rng.choice(len(cells), 1500, replace=False)
bins = [(1,1.5),(1.5,2.5),(2.5,3.5),(3.5,5),(5,7),(7,10),(10,16),(16,30)]
print("grid distance bins (cells):", bins, "(mean r over pairs; |lat|<60 only in second row)")
for key, d in (("ssp370","v22a"),("ssp126","v22b"),("ssp585","v22c")):
    T = np.load(f"cache/{d}/loso_{key}_truth.npy"); assert T.shape[2] == len(cells)
    for name in ("Rx5day","R95p","R10mm","SDII","CDD","TXx"):
        a = P @ T[:, COLS.index(name)]; sd = a.std(0); ok = sd > 1e-6; a = a / np.where(ok, sd, 1) / np.sqrt(86)
        out = []
        for lo, hi in bins:
            s = n = 0.0
            for i in pick:
                if not ok[i]: continue
                dc = np.abs(c - c[i]); dc = np.minimum(dc, NL - dc); dist = np.hypot(r - r[i], dc)
                j = np.flatnonzero((dist >= lo) & (dist < hi) & ok)
                if len(j): s += (a[:, j].T @ a[:, i]).sum(); n += len(j)
            out.append(s / max(n, 1))
        print(f"{key} {name:7s} " + " ".join(f"{x:5.2f}" for x in out))
