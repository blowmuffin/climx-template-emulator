"""Diagnostic (index level, enters no file): are the per-cell 86-year offsets of the emulator shared
between the three native hold-outs? Correlation of o = mean_t(pred - truth) / sd_t(truth) between hold-out
pairs, a control with the cell list rolled by half its length, and the unweighted per-cell nNSE of each
hold-out before and after removing the mean raw offset of the other two (upper bound of a shared-bias fix)."""
import numpy as np
P = {"370": "cache/v17a/loso_ssp370", "126": "cache/v17b/loso_ssp126", "585": "cache/v19c/loso_ssp585"}
IDX = ["TXx", "TNn", "SU", "TR", "FD", "ID", "WSDI", "CSDI", "GSL", "Rx5day", "CDD", "CWD", "R95p", "R10mm", "SDII"]
pr = {k: np.load(v + "_pred.npy").astype(np.float64) for k, v in P.items()}
tr = {k: np.load(v + "_truth.npy").astype(np.float64) for k, v in P.items()}
print({k: v.shape for k, v in pr.items()})
def nnse(p, t):
    var = t.var(0); ok = var > 1e-6
    r2 = 1 - ((p - t) ** 2).mean(0) / np.where(ok, var, 1)
    return np.where(ok, r2 / (2 - r2), np.nan)
keys = list(P)
raw = {k: (pr[k] - tr[k]).mean(0) for k in keys}                    # (15, N)
sd = {k: tr[k].std(0) for k in keys}
print("idx   rho370-126 rho370-585 rho126-585  ctl   | nNSE before -> after (370, 126, 585)")
tot = np.zeros((3, 2))
for i, n in enumerate(IDX):
    o = {k: np.where(sd[k][i] > 1e-3, raw[k][i] / np.maximum(sd[k][i], 1e-3), np.nan) for k in keys}
    rr, cc = [], []
    for a, b in (("370", "126"), ("370", "585"), ("126", "585")):
        m = np.isfinite(o[a]) & np.isfinite(o[b])
        rr.append(np.corrcoef(o[a][m], o[b][m])[0, 1])
        ob = np.roll(o[b], len(o[b]) // 2); m = np.isfinite(o[a]) & np.isfinite(ob)
        cc.append(np.corrcoef(o[a][m], ob[m])[0, 1])
    row = []
    for j, k in enumerate(keys):
        oth = [x for x in keys if x != k]
        corr = 0.5 * (raw[oth[0]][i] + raw[oth[1]][i])
        b0 = np.nanmean(nnse(pr[k][:, i], tr[k][:, i])); b1 = np.nanmean(nnse(pr[k][:, i] - corr, tr[k][:, i]))
        tot[j] += (b0, b1); row.append(f"{b0:.4f}->{b1:.4f}")
    print(f"{n:6s} {rr[0]:+.2f}      {rr[1]:+.2f}      {rr[2]:+.2f}      {np.mean(cc):+.2f} | " + "  ".join(row))
print("mean of 15 (unweighted cells):", "  ".join(f"{a/15:.5f}->{b/15:.5f}" for a, b in tot))
