"""Divergence pass 7b (diagnostic only, N1b): does anything other than the expected index pay under rnNSE?
On the saved native hold-out arrays (truth v22a/b/c via the reference runs, predictions v23a/v23b/v19c):
 (1) score per index; (2) oracle best global anomaly scale per index (bound on any trend-amplitude target);
 (3) signed bias per index and 28-yr window in truth-sd units (region-weighted) and the oracle gain of removing it
     (bound on any per-index systematic mapping bias);
 (4) metric-optimal deterministic target vs expected value in a bootstrap world (EV = cubic of the truth, noise =
     resampled cubic residuals): gain of the 1/((1+m)^2 Var)-weighted target over the EV.
All numbers in total-score units (index score / 15)."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
COLS = ["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.cos(np.deg2rad(np.repeat(np.asarray(rnNSE._LATS), NL)[cells]))
W = np.stack([(codes == r) * cosw for r in np.unique(codes)])
def cellscore(T, P):
    var = T.var(0); valid = var > 1e-6
    r2 = 1 - ((T - P) ** 2).mean(0) / np.maximum(var, 1e-6)
    return np.where(valid, r2 / (2 - r2), 0.0), valid
def agg(x, valid):
    den = W @ valid.astype(float); ok = den > 0
    return float(((W @ x)[ok] / den[ok]).mean())
def sc(T, P):
    x, v = cellscore(T, P); return agg(x, v)
rng = np.random.default_rng(0)
t = np.arange(86); X = np.vander((t - 42.5) / 43, 4)
H = X @ np.linalg.pinv(X)
wins = [(0, 28), (28, 56), (56, 86)]
for key, ref in (("ssp370", "v23a"), ("ssp126", "v23b"), ("ssp585", "v19c")):
    T0 = np.load(f"cache/{ref}/loso_{key}_truth.npy").astype(np.float64)
    P0 = np.load(f"cache/{ref}/loso_{key}_pred.npy").astype(np.float64)
    print(f"== {key}")
    print("idx     score | best a  gain(a) | bias/sd w1 w2 w3  gain(debias) | EVcubic  optW-EV")
    tot = dict(s=0, a=0, b=0, w=0)
    for i, c in enumerate(COLS):
        T = T0[:, i]; P = P0[:, i]
        s0 = sc(T, P) / 15
        pm = P.mean(0)
        best = (1.0, s0)
        for a in np.arange(0.6, 1.41, 0.05):
            s = sc(T, pm + a * (P - pm)) / 15
            if s > best[1]: best = (a, s)
        sd = np.sqrt(np.maximum(T.var(0), 1e-12)); valid = T.var(0) > 1e-6
        Pb = P.copy(); bs = []
        for a0, a1 in wins:
            z = ((P[a0:a1] - T[a0:a1]).mean(0) / sd)
            b = agg(np.where(valid, z, 0), valid); bs.append(b)
            Pb[a0:a1] = P[a0:a1] - b * sd
        sb = sc(T, Pb) / 15
        # bootstrap world: EV = cubic of truth, noise = resampled residuals (years with replacement)
        ev = H @ T; res = T - ev
        sel = np.flatnonzero(valid); sel = sel[rng.choice(len(sel), size=min(1500, len(sel)), replace=False)]
        evs = ev[:, sel]; rs = res[:, sel]
        B = 200
        idx = rng.integers(0, 86, size=(B, 86))
        Y = evs[None] + rs[idx]                      # B x 86 x n
        var = Y.var(1)                               # B x n
        def ex_score(p):
            m = ((Y - p[None]) ** 2).mean(1) / np.maximum(var, 1e-6)
            f = (1 - m) / (1 + m)
            f = np.where(var > 1e-6, f, np.nan)
            return np.nanmean(f, 0), m
        fe, m = ex_score(evs)
        w = 1.0 / ((1 + m) ** 2 * np.maximum(var, 1e-6)); w = np.where(var > 1e-6, w, 0)
        popt = evs.copy()
        for _ in range(3):                           # fixed point of the first-order condition
            popt = (w[:, None, :] * Y).sum(0) / np.maximum(w.sum(0), 1e-30)
            _, m = ex_score(popt)
            w = 1.0 / ((1 + m) ** 2 * np.maximum(var, 1e-6)); w = np.where(var > 1e-6, w, 0)
        fo, _ = ex_score(popt)
        gw = np.nanmean(fo - fe) / 15                # unweighted cell mean, total-score units
        print(f"{c:6s} {s0:+.5f} | {best[0]:.2f} {best[1]-s0:+.6f} | {bs[0]:+.3f} {bs[1]:+.3f} {bs[2]:+.3f} {sb-s0:+.6f} | {np.nanmean(fe)/15:+.5f} {gw:+.7f}")
        tot["s"] += s0; tot["a"] += best[1] - s0; tot["b"] += sb - s0; tot["w"] += gw
    print(f"TOTAL score {tot['s']:.5f}  oracle-scale {tot['a']:+.5f}  oracle-debias {tot['b']:+.5f}  metric-target {tot['w']:+.6f}")
