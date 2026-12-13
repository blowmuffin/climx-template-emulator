"""Pass 12a diagnostics (read-only, saved native hold-out arrays; nothing a submission reads).
D1  validity-transition cells: (cell, index) pairs valid in some hold-out truths and not in others; their share of
    metric weight and our nNSE there.
D2  sub-grid terrain proxy: does a cell's local cold anomaly (truth 86-yr mean TNn minus the mean of its region's cells
    within +-3 deg latitude; elevated cells are cold) predict the SIGN of the per-cell offset z, consistently across
    the three hold-outs? Whole run and early window 2015-2040.
D3  cross-index coherence of per-cell offsets within one variable (tasmax: TXx SU WSDI ID; tasmin: TNn TR FD CSDI):
    correlation of z between indices in the same hold-out, and the same index across hold-outs.
Zero-variance truth cells are masked everywhere.
Run: .venv/Scripts/python.exe -P research_notes/divergence_pass_12a/d12a_diag.py
"""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
COLS = ["TXx", "TNn", "SU", "TR", "FD", "ID", "WSDI", "CSDI", "GSL", "Rx5day", "CDD", "CWD", "R95p", "R10mm", "SDII"]
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
lat = np.repeat(np.asarray(rnNSE._LATS), NL)[cells]
cosw = np.cos(np.deg2rad(lat)); regs = np.unique(codes); NR = len(regs)
W = np.stack([(codes == r) * cosw for r in regs])
HO = (("ssp370", "v23a"), ("ssp126", "v23b"), ("ssp585", "v19c"))
T = {k: np.load(f"cache/{d}/loso_{k}_truth.npy").astype(np.float64) for k, d in HO}
P = {k: np.load(f"cache/{d}/loso_{k}_pred.npy").astype(np.float64) for k, d in HO}
keys = [k for k, _ in HO]

def nnse(t, p):
    var = t.var(0); valid = var > 1e-6
    r2 = 1 - ((t - p) ** 2).mean(0) / np.maximum(var, 1e-6)
    return np.where(valid, r2 / (2 - r2), 0.0), valid

def cellw(valid):
    """metric weight of each cell in total-score units for one index: cosw / sum(valid cosw in region) / NR / 15"""
    den = W @ valid.astype(float); w = np.zeros(valid.shape)
    for j, r in enumerate(regs):
        m = (codes == r) & valid
        if den[j] > 0: w[m] = cosw[m] / den[j] / NR / 15
    return w

print("== D1 validity transitions (cells valid in some hold-out truths, not all)")
for i, c in enumerate(COLS):
    V = {k: T[k][:, i].var(0) > 1e-6 for k in keys}
    anyv = V[keys[0]] | V[keys[1]] | V[keys[2]]; allv = V[keys[0]] & V[keys[1]] & V[keys[2]]
    trans = anyv & ~allv
    if trans.sum() == 0: continue
    parts = []
    for k in keys:
        x, valid = nnse(T[k][:, i], P[k][:, i]); w = cellw(valid)
        m = trans & valid
        parts.append(f"{k}: wt {w[m].sum():.5f} score {float((w[m] * x[m]).sum()):+.5f} meanN {float(x[m].mean()) if m.any() else 0:+.3f}")
    print(f"{c:7s} trans cells {trans.sum():5d} | " + " | ".join(parts))

def zoff(t, p, sl=slice(None)):
    t = t[sl]; p = p[sl]; yr = np.arange(t.shape[0])
    # residual sd about a cubic in time (truth noise), offset = mean(P-T)
    A = np.vander(yr, 4); coef, *_ = np.linalg.lstsq(A, t, rcond=None); res = t - A @ coef
    sd = res.std(0); ok = sd > 1e-3
    return np.where(ok, (p - t).mean(0) / np.maximum(sd, 1e-3), np.nan), ok

print("\n== D2 terrain proxy vs offset sign (corr of z with local cold anomaly of TNn; + = cold/elevated cells predicted too warm)")
tnn = np.mean([T[k][:, 1].mean(0) for k in keys], axis=0)
prox = np.full(len(cells), np.nan)
for r in regs:
    idx = np.flatnonzero(codes == r)
    for j in idx:
        near = idx[np.abs(lat[idx] - lat[j]) <= 3.0]
        if len(near) >= 5: prox[j] = -(tnn[j] - np.average(tnn[near], weights=cosw[near]))  # >0: colder than surroundings
for win, sl in (("whole", slice(None)), ("2015-40", slice(0, 26))):
    for i, c in enumerate(COLS[:9]):
        rs = []
        for k in keys:
            z, ok = zoff(T[k][:, i], P[k][:, i], sl); m = ok & np.isfinite(prox) & np.isfinite(z) & (T[k][:, i].var(0) > 1e-6)
            rs.append(np.corrcoef(prox[m], z[m])[0, 1] if m.sum() > 50 else np.nan)
        print(f"{win:8s} {c:5s} r(370,126,585) = " + " ".join(f"{v:+.3f}" for v in rs))
# placebo for D2: proxy permuted within region (keeps region means), 200 draws, 370 whole TXx..GSL mean |r|
rng = np.random.default_rng(12)
pl = []
for _ in range(200):
    pp = prox.copy()
    for r in regs:
        idx = np.flatnonzero((codes == r) & np.isfinite(prox)); pp[idx] = rng.permutation(prox[idx])
    rr = []
    for i in range(9):
        z, ok = zoff(T["ssp370"][:, i], P["ssp370"][:, i]); m = ok & np.isfinite(pp) & np.isfinite(z)
        rr.append(abs(np.corrcoef(pp[m], z[m])[0, 1]))
    pl.append(np.mean(rr))
print(f"placebo (within-region permuted proxy, 370 whole): mean |r| over 9 indices: median {np.median(pl):.3f}, p95 {np.percentile(pl, 95):.3f}")

print("\n== D3 cross-index coherence of z within a variable (whole run), and same index across hold-outs")
groups = {"tasmax": [0, 2, 6, 5], "tasmin": [1, 3, 4, 7]}
for g, ids in groups.items():
    for k in keys:
        Z = []; M = np.ones(len(cells), bool)
        for i in ids:
            z, ok = zoff(T[k][:, i], P[k][:, i]); Z.append(z); M &= ok & np.isfinite(z) & (T[k][:, i].var(0) > 1e-6)
        Z = np.array(Z)[:, M]; C = np.corrcoef(Z)
        off = C[np.triu_indices(len(ids), 1)]
        print(f"{g} {k}: n {M.sum():5d} pairwise r {' '.join(f'{v:+.2f}' for v in off)} (order {'-'.join(COLS[i] for i in ids)})")
