"""Pass 12a D4 (read-only, saved native hold-out arrays): is the part of each temperature index's per-cell offset that is
NOT shared with the other indices of the same variable (the 'shape' residual) consistent across hold-outs?
z = mean_t(P - T) / sd(truth residual about a cubic in time), per cell and index, zero-variance cells masked.
Common factor per variable group (tasmax: TXx SU WSDI ID; tasmin: TNn TR FD CSDI) = first principal component of the
group's z over cells (within one hold-out); shape residual = z - its regression on that factor.
Kill: no index has a cross-hold-out correlation of the shape residual above +0.15 on all three pairs (whole or 2015-40).
Also reported: same for the raw z (for comparison with pass 7a).
"""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
COLS = ["TXx", "TNn", "SU", "TR", "FD", "ID", "WSDI", "CSDI", "GSL"]
HO = (("ssp370", "v23a"), ("ssp126", "v23b"), ("ssp585", "v19c"))
T = {k: np.load(f"cache/{d}/loso_{k}_truth.npy")[:, :9].astype(np.float64) for k, d in HO}
P = {k: np.load(f"cache/{d}/loso_{k}_pred.npy")[:, :9].astype(np.float64) for k, d in HO}
keys = [k for k, _ in HO]

def zoff(t, p):
    yr = np.arange(t.shape[0]); A = np.vander(yr, 4); coef, *_ = np.linalg.lstsq(A, t, rcond=None)
    sd = (t - A @ coef).std(0); ok = (sd > 1e-3) & (t.var(0) > 1e-6)
    return np.where(ok, (p - t).mean(0) / np.maximum(sd, 1e-3), np.nan)

groups = {"tasmax": [0, 2, 6, 5], "tasmin": [1, 3, 4, 7]}
for win, sl in (("whole", slice(None)), ("2015-40", slice(0, 26))):
    Z = {k: np.stack([zoff(T[k][sl, i], P[k][sl, i]) for i in range(9)]) for k in keys}
    R = {k: np.full_like(Z[k], np.nan) for k in keys}
    for k in keys:
        for g, ids in groups.items():
            X = Z[k][ids]; m = np.all(np.isfinite(X), 0)
            Xs = X[:, m]; Xs = (Xs - Xs.mean(1, keepdims=True)) / Xs.std(1, keepdims=True)
            u, s, vt = np.linalg.svd(Xs, full_matrices=False); f = vt[0] * s[0]
            share = s[0] ** 2 / (s ** 2).sum()
            for a, i in enumerate(ids):
                b = (Xs[a] @ f) / (f @ f); R[k][i, m] = Xs[a] - b * f
            print(f"{win:8s} {k} {g}: first factor share of z variance {share:.2f}")
    for i in list(groups["tasmax"]) + list(groups["tasmin"]):
        out = []
        for a, b in (("ssp370", "ssp126"), ("ssp370", "ssp585"), ("ssp126", "ssp585")):
            for lab, D in (("raw", Z), ("shape", R)):
                m = np.isfinite(D[a][i]) & np.isfinite(D[b][i])
                out.append(f"{lab} {np.corrcoef(D[a][i][m], D[b][i][m])[0, 1]:+.2f}")
        print(f"{win:8s} {COLS[i]:5s} 370-126: {out[0]} {out[1]} | 370-585: {out[2]} {out[3]} | 126-585: {out[4]} {out[5]}")
