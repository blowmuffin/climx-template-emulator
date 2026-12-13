"""Divergence pass 8a (audit): exactness ledger of the saved native hold-out arrays (cache/v22a|b|c: truth and the
last variant's prediction, 86 x 15 x 9291). Per index: score share of calendar-saturated truth cells (365 in
2015-2099, 364 in 2100) and how many we predict exactly; false-saturated predictions; bound violations; and the
TNn / TXx bias in cells where the saturated-cell edit fired on TR / FD (side effect of the daily edit)."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
COLS = ["TXx", "TNn", "SU", "TR", "FD", "ID", "WSDI", "CSDI", "GSL", "Rx5day", "CDD", "CWD", "R95p", "R10mm", "SDII"]
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.cos(np.deg2rad(np.repeat(np.asarray(rnNSE._LATS), NL)[cells]))
regs = np.unique(codes); W = np.stack([(codes == r) * cosw for r in regs])


def cellscore(T, P):
    var = T.var(0); valid = var > 1e-6
    r2 = 1 - ((T - P) ** 2).mean(0) / np.maximum(var, 1e-6)
    return np.where(valid, r2 / (2 - r2), 0.0), valid


def total(x, valid):
    den = W @ valid.astype(float); ok = den > 0
    return float(((W @ x)[ok] / den[ok]).mean())


cal = np.r_[np.full(85, 365.0), 364.0]
for key, d in (("ssp370", "v22a"), ("ssp126", "v22b"), ("ssp585", "v22c")):
    T = np.load(f"cache/{d}/loso_{key}_truth.npy").astype(np.float64)
    P = np.load(f"cache/{d}/loso_{key}_pred.npy").astype(np.float64)
    print(f"== {key} ({d}, last variant)  shape {T.shape}")
    for i, c in enumerate(COLS):
        x, valid = cellscore(T[:, i], P[:, i])
        tot = total(x, valid)
        line = f"{c:6s} score {tot:+.4f}"
        if c in ("SU", "TR", "FD", "ID", "GSL", "CDD", "CWD", "WSDI", "CSDI", "R10mm"):
            ts = (T[:, i] == cal[:, None]).all(0); ps = (P[:, i] == cal[:, None]).all(0)
            # contribution if every calendar truth cell were exact and the rest unchanged
            xo = np.where(ts, 1.0, x)
            line += (f" | truth-cal {ts.sum():5d} pred-exact {(ts & ps).sum():5d} false-sat {(ps & ~ts).sum():4d}"
                     f" | oracle-cal gain {total(xo, valid) - tot:+.5f}")
            fs = ps & ~ts & valid
            if fs.any():
                xf = x.copy(); xf[fs] = np.maximum(x[fs], 0)    # crude: what the false-sat cells lose below 0
                line += f" false-sat cell nNSE mean {x[fs].mean():+.3f}"
            bad = (P[:85, i] > 365 + 1e-4).sum() + (P[85, i] > 364 + 1e-4).sum() + (T[85, i] > 364).sum()
            line += f" | bound viol {bad}"
        print(line)
    # side effect: TNn / TXx bias where the TR / FD / SU / ID edit made the prediction calendar-exact
    for side, j, k in (("TR", 3, 1), ("FD", 4, 1), ("SU", 2, 0), ("ID", 5, 0)):
        ps = (P[:, j] == cal[:, None]).all(0)
        ts = (T[:, j] == cal[:, None]).all(0)
        for nm, m in (("pred-sat&truth-sat", ps & ts), ("pred-sat&truth-not", ps & ~ts), ("other", ~ps)):
            if m.sum() == 0:
                continue
            b = (P[:, k, m] - T[:, k, m]).mean()
            xk, vk = cellscore(T[:, k], P[:, k])
            print(f"   {side}-edit cells [{nm:19s}] n={m.sum():5d}: {COLS[k]} bias {b:+.3f} K, cell nNSE mean {xk[m & vk].mean() if (m & vk).any() else np.nan:+.3f}")
