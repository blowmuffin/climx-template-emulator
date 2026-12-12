"""Skeptic variant of p5_rate.py (diagnostic only): permutation null for the 4-window region shares, slope-sign
agreement between hold-outs, and the in-sample / transferred score change (total-score units, 9 temp indices / 15)
of removing the gap-explained part year by year."""
import sys, itertools, numpy as np
sys.path.insert(0, "research")
import p5_rate as R
codes, cosw, REG = R.codes, R.cosw, R.REG
W = np.stack([(codes == r) * cosw for r in REG])
def sc(T, P):
    var = T.var(0); valid = var > 1e-6; r2 = 1 - ((T - P)**2).mean(0) / np.maximum(var, 1e-6); x = np.where(valid, r2 / (2 - r2), 0)
    den = W @ valid.astype(float); ok = den > 0; return float(((W @ x)[ok] / den[ok]).mean())
G = {h: R.gap_series(h) for h in R.SSPS}
wins = R.windows(20)
def stats(res):
    a = np.array([res[r][0] for r in REG]); b = np.array([res[r][1] for r in REG])
    return int((a >= .05).sum()), int((b >= .05).sum()), float(np.median(a)), float(np.median(b)), res[-1][0], res[-1][1]
for h in R.SSPS:
    Y, v = R.offsets(h, wins); x = np.array([G[h][0][a:b].mean() for a, b in wins])
    real = stats(R.table([Y], [x], [v], h))
    perm = np.array([stats(R.table([Y], [x[list(p)]], [v], h)) for p in itertools.permutations(range(4))])
    # ceiling: free window means per region and index (3 dof), B form
    nB = []; 
    for r in REG:
        e = t = 0.0
        for i in range(9):
            w = cosw * (codes == r) * v[i]
            if w.sum() <= 0: continue
            Yc = Y[:, i] - Y[:, i].mean(0); m = (Yc * w).sum(1) / w.sum()
            t += (w * Yc**2).sum(); e += (w * (Yc - m[:, None])**2).sum()
        nB.append(1 - e / t if t > 0 else np.nan)
    print(f"{h}: real nA {real[0]} nB {real[1]} medA {real[2]:.4f} medB {real[3]:.4f} allA {real[4]:.4f} | 24 perms of the 4 window gaps: nA min/median/max {perm[:,0].min():.0f}/{np.median(perm[:,0]):.0f}/{perm[:,0].max():.0f}, perms with nA >= real {int((perm[:,0] >= real[0]).sum())}/24, medA median {np.median(perm[:,2]):.4f} max {perm[:,2].max():.4f}, perms with medA >= real {int((perm[:,2] >= real[2]).sum())}/24, allA >= real {int((perm[:,4] >= real[4]-1e-12).sum())}/24 | ceiling (free window means) median region B {np.nanmedian(nB):.4f}")
    print(f"   corr(gap, reversed gap) over 4 windows {np.corrcoef(x, x[::-1])[0,1]:+.3f}; over years {np.corrcoef(G[h][0], G[h][0][::-1])[0,1]:+.3f}; corr(gap, level) years {np.corrcoef(G[h][0], G[h][1])[0,1]:+.3f}; corr(gap, year) {np.corrcoef(G[h][0], np.arange(86))[0,1]:+.3f}")
# annual slopes per region and index, score units
def load(h):
    td, pd = R.FILES[h]
    T = np.load(f"cache/{td}/loso_{h}_truth.npy")[:, :9].astype(np.float64); P = np.load(f"cache/{pd}/loso_{h}_pred.npy")[:, :9].astype(np.float64)
    return T, P
def fit(T, P, x):
    var = T.var(0); valid = var > 1e-6; sd = np.sqrt(np.maximum(var, 1e-6)); D = (P - T) / sd; xc = x - x.mean()
    B = np.zeros((len(REG), 9)); S = np.zeros((len(REG), 9))
    for k, r in enumerate(REG):
        for i in range(9):
            w = cosw * (codes == r) * valid[i]
            if w.sum() <= 0: continue
            B[k, i] = (xc @ (D[:, i] * w).sum(1)) / ((xc**2).sum() * w.sum()); S[k, i] = (w * (D[:, i] - D[:, i].mean(0))**2).sum()
    return B, S
def apply(T, P, x, B):
    sd = np.sqrt(np.maximum(T.var(0), 1e-6)); xc = x - x.mean(); ridx = np.searchsorted(REG, codes)
    Q = P - sd[None] * B[ridx].T[None] * xc[:, None, None]
    return sum(sc(T[:, i], Q[:, i]) for i in range(9)) / 15 - sum(sc(T[:, i], P[:, i]) for i in range(9)) / 15
D = {h: load(h) for h in R.SSPS}; yr = np.arange(86, dtype=float)
FB = {}
for h in R.SSPS:
    T, P = D[h]; out = []
    for nm, x in (("gap", G[h][0]), ("reversed gap", G[h][0][::-1].copy()), ("level", G[h][1]), ("year", yr)):
        B, S = fit(T, P, x); FB[h, nm] = (B, S); out.append(f"{nm} {apply(T, P, x, B):+.5f}")
    print(f"{h}: ref temp-9 score {sum(sc(T[:, i], P[:, i]) for i in range(9)) / 15:.5f} | in-sample score change after removing the fitted part (annual, slope per region x index): " + " | ".join(out))
for a, b in itertools.permutations(R.SSPS, 2):
    T, P = D[b]
    Ba, Sa = FB[a, "gap"]; Bb, Sb = FB[b, "gap"]; ok = (Sa > 0) & (Sb > 0)
    agree = (np.sign(Ba) == np.sign(Bb))[ok].mean(); wag = (Sb * (np.sign(Ba) == np.sign(Bb)))[ok].sum() / Sb[ok].sum()
    print(f"transfer {a} -> {b}: score change gap {apply(T, P, G[b][0], Ba):+.5f} | level {apply(T, P, G[b][1], FB[a, 'level'][0]):+.5f} | year {apply(T, P, yr, FB[a, 'year'][0]):+.5f} | slope sign agreement (region x index) {agree:.2f}, variance-weighted {wag:.2f}, corr of slopes {np.corrcoef(Ba[ok], Bb[ok])[0,1]:+.2f}")
