"""A37(d), diagnostic only (IDEAS.md A37, gate written 12-13 01:11): 86-year trend of the gap predicted minus true
CDD, CWD and R10mm on the saved native hold-out arrays, set against the year-to-year noise of the gap.

Arrays: cache/v22a|b|c (ssp370, ssp126, ssp585). Their saved prediction is the notebook's LAST variant,
{sat, qdm=0.8, K_pr=200, K=48}. With K != K_pr, pipeline.run makes a separate rain pass ("P") whose picks use K_pr
only, so the rain indices of that variant come from the same rain path as the reference cfg (K=128, qdm=0.8,
K_pr=200); the script checks this by recomputing the logged nNSE of the rain indices from the arrays.

Per hold-out and index: gap series g(y) = weighted mean over scored cells (cells with zero truth variance masked) of
pred - truth, two weightings: (1) cos-lat over land cells, (2) as the metric: cos-lat mean per region, then the mean
over regions. OLS slope on year, its standard error from the residuals (white, and AR(1)-inflated), t = slope / se,
the 85-year change slope*85, and the residual SD of g. Gate reading: |t| < 2 on all three hold-outs -> drop.
Last block (oracle, size only, never for a submission): nNSE change if each region's linear trend of the gap were
removed from its cells; this shows the most a wet-day frequency trend fix could be worth."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
lat = np.repeat(np.asarray(rnNSE._LATS), NL)[cells]; cosw = np.cos(np.deg2rad(lat))
regs = np.unique(codes); W = np.stack([(codes == r) * cosw for r in regs])
NAMES = ["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
SEL = {"CDD": 10, "CWD": 11, "R10mm": 13}
yrs = np.arange(2015, 2101); x = yrs - yrs.mean()

def nn(T, P):
    var = T.var(0); valid = var > 1e-6; r2 = 1 - ((T - P)**2).mean(0) / np.maximum(var, 1e-6)
    return np.where(valid, r2 / (2 - r2), 0), valid

def score(T, P):
    s, valid = nn(T, P); den = W @ valid.astype(float); ok = den > 0
    return float(((W @ s)[ok] / den[ok]).mean())

def trend(g):
    b = (x * (g - g.mean())).sum() / (x**2).sum(); r = g - g.mean() - b * x
    se = np.sqrt((r**2).sum() / (len(g) - 2) / (x**2).sum())
    rho = float(np.corrcoef(r[:-1], r[1:])[0, 1]); inf = np.sqrt((1 + rho) / (1 - rho)) if rho > 0 else 1.0
    return b, se, se * inf, rho, r.std(ddof=2)

for key, d in (("ssp370", "v22a"), ("ssp126", "v22b"), ("ssp585", "v22c")):
    T = np.load(f"cache/{d}/loso_{key}_truth.npy").astype(np.float64)
    P = np.load(f"cache/{d}/loso_{key}_pred.npy").astype(np.float64)
    print(f"\n== {key} ({d}, last variant qdm=0.8 K_pr=200 K=48; rain pass = reference rain path)")
    print("   check, nNSE from arrays (compare with the log line): " +
          " ".join(f"{n}={score(T[:, i], P[:, i]):+.4f}" for n, i in [("Rx5day", 9)] + list(SEL.items()) + [("R95p", 12), ("SDII", 14)]))
    for n, i in SEL.items():
        t, p = T[:, i], P[:, i]; valid = t.var(0) > 1e-6; e = p - t
        w1 = cosw * valid
        g1 = e @ w1 / w1.sum()
        Wv = W * valid; den = Wv.sum(1); ok = den > 0
        g2 = ((e @ Wv[ok].T) / den[ok]).mean(1)
        tsd = np.sqrt((t.var(0) * w1).sum() / w1.sum())           # cos-weighted mean per-cell truth SD (scale)
        for lab, g in (("land", g1), ("region", g2)):
            b, se, sea, rho, rsd = trend(g)
            print(f"   {n:5s} {lab:6s} cells {valid.sum():5d} | mean gap {g.mean():+8.4f} | slope {b*10:+8.4f}/dec  se {se*10:.4f} "
                  f"(AR1 {sea*10:.4f}, rho {rho:+.2f})  t {b/se:+6.2f} (AR1 {b/sea:+6.2f}) | change 2015-2100 {b*85:+8.4f} "
                  f"| resid SD {rsd:.4f} | per-cell truth SD {tsd:.3f} | 2015-44 {g[:30].mean():+.4f} 2045-70 {g[30:56].mean():+.4f} 2071-2100 {g[56:].mean():+.4f}")
        # oracle size: remove each region's linear gap trend (slope only, offset kept) from its cells
        Pc = p.copy()
        for r in range(len(regs)):
            m = (codes == regs[r]) & valid
            if not m.any(): continue
            gr = e[:, m] @ cosw[m] / cosw[m].sum(); br = (x * (gr - gr.mean())).sum() / (x**2).sum()
            Pc[:, m] -= (br * x)[:, None]
        print(f"   {n:5s} oracle: nNSE {score(t, p):+.5f} -> {score(t, Pc):+.5f} with region gap trends removed "
              f"(total-score units {(score(t, Pc) - score(t, p))/15:+.6f})")
