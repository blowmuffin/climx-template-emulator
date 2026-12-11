"""Diagnostic only (nothing a submission reads): CDD cells that are dry all year (idea from the divergence pass, 12-11).
A cell whose truth CDD is 365 every year and 364 in 2100 counts only through 2100 and is worth +1 if predicted exactly.
Counts such cells in the native hold-out truths and scores a flat 365/364 series against the prediction there.
Arrays: cache/<dir>/loso_<s>_{pred,truth}.npy, shape (86, 15, cells), every 3rd land cell. Plain cell means (not region-weighted)."""
import sys
import numpy as np

I = 10  # CDD
dirs = [("cache/v16a", "ssp370"), ("cache/v16b", "ssp126")] if len(sys.argv) < 2 else [tuple(a.split(":")) for a in sys.argv[1:]]
ref = np.full((86, 1), 365.); ref[85] = 364


def nnse(p, t):
    v = ((t - t.mean(0)) ** 2).sum(0); ok = v / 86 > 1e-6
    r = 1 - ((p - t) ** 2).sum(0) / np.maximum(v, 1e-30)
    return np.where(ok, r / (2 - r), np.nan), ok


for d, s in dirs:
    P = np.load(f"{d}/loso_{s}_pred.npy").astype(np.float64)[:, I]
    T = np.load(f"{d}/loso_{s}_truth.npy").astype(np.float64)[:, I]
    g, ok = nnse(P, T); gf, _ = nnse(np.broadcast_to(ref, P.shape), T)
    nv = ok.sum()
    flat_t = (T == ref).all(0)                      # truth exactly saturated
    near_t = ((ref - T).mean(0) < 1) & ~flat_t      # truth dips less than 1 day per year on average
    print(f"{s}: cells {T.shape[1]}, valid {nv}, CDD score (plain mean) {np.nanmean(g):+.4f}")
    print(f"  truth exactly 365/364: {flat_t.sum()} ({flat_t.sum()/nv:.2%} of valid); truth mean dip <1 d not exact: {near_t.sum()}")
    if flat_t.any():
        pm = (ref - P[:, flat_t]).mean(0)
        print(f"  on exact cells: pred score mean {np.nanmean(g[flat_t]):+.3f}, flat score {np.nanmean(gf[flat_t]):+.3f}; "
              f"pred mean dip median {np.median(pm):.3f} d, share pred exact {(pm == 0).mean():.2f}")
    # what an honest rule could do: use flat where the PREDICTION is nearly saturated (no truth used)
    dip = (ref - P).mean(0)
    for lim in (1e-6, 0.05, 0.2, 0.5, 1, 2):
        m = (dip < lim) & ok
        gain = (np.nansum(gf[m]) - np.nansum(g[m])) / nv
        print(f"  rule pred dip < {lim:g} d: cells {m.sum()} (truth exact {(m & flat_t).sum()}), "
              f"CDD gain {gain:+.4f} -> about {gain/15:+.5f} on the 15-index mean")
