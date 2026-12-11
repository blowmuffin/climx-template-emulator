"""Diagnostic (index level): maritime-like scored cells (small interannual sd of TXx, small annual range)
against the rest: share of cells and unweighted per-cell nNSE per temperature index, three native hold-outs."""
import numpy as np
P = {"370": "cache/v17a/loso_ssp370", "126": "cache/v17b/loso_ssp126", "585": "cache/v19c/loso_ssp585"}
IDX = ["TXx", "TNn", "SU", "TR", "FD", "ID", "WSDI", "CSDI", "GSL"]
def nnse(p, t):
    var = t.var(0); ok = var > 1e-6
    r2 = 1 - ((p - t) ** 2).mean(0) / np.where(ok, var, 1)
    return np.where(ok, r2 / (2 - r2), np.nan)
for k, v in P.items():
    p, t = np.load(v + "_pred.npy").astype(np.float64), np.load(v + "_truth.npy").astype(np.float64)
    tx = t[:, 0] - np.polyval(np.polyfit(np.arange(86), t[:, 0].mean(1), 2), np.arange(86))[:, None]
    sea = (tx.std(0) < 0.6) & ((t[:, 0] - t[:, 1]).mean(0) < 20)
    out = [f"{k}: sea-like {sea.mean():.3f}"]
    for i, n in enumerate(IDX):
        s = nnse(p[:, i], t[:, i]); r2off = ((p[:, i] - t[:, i]).mean(0) ** 2) / np.maximum(t[:, i].var(0), 1e-6)
        ok = np.isfinite(s)
        out.append(f"{n} {np.nanmean(s[sea]):+.3f}/{np.nanmean(s[~sea]):+.3f} off {np.median(r2off[sea & ok]):.3f}/{np.median(r2off[~sea & ok]):.3f} n {int((sea & ok).sum())}/{int((~sea & ok).sum())}")
    print(" | ".join(out))
