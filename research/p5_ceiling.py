"""Pass 5, C1 (diagnostic only, RULES N1b): native expected-value ceiling by (region, index) and our loss against it.

Per cell and index, noise variance s2 of the truth series by differencing; a perfect expected-value emulator has
E[MSE] = s2 (deviation from the true forced value, so the truth's sampling noise in its own 86-year mean is included:
the denominator is the realized variance about the realized mean), R2_EV = 1 - s2 / var_t, nNSE = R2/(2-R2).
Three estimators of s2:
  A  var(first differences)/2                       (the item's definition; biased up by the trend's curvature/slope,
                                                     biased down if the noise is positively autocorrelated)
  B  var(second differences)/6                      (removes a local linear trend)
  C  residual sum of squares of a cubic trend / 82  (keeps autocorrelated noise, but counts un-fitted forced signal as noise)
Cells that are constant in every year except 2100 (the 364-day year of the saturated cells) are deterministic:
their ceiling is set to 1 under every estimator.
rho1 = median over valid cells of the lag-1 autocorrelation of the cubic residuals (white noise gives about -0.03
after a cubic fit; A understates the noise by the factor 1-rho if the noise is AR(1)).
Scoring pattern as research/a34_mix.py. Region = AR6 code of rnNSE (no names in the official file).
Temperature indices 0-8: reference emulator. Rain indices 9-14: a control variant close to the reference (approximate).
"""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
IDX = "TXx TNn SU TR FD ID WSDI CSDI GSL Rx5day CDD CWD R95p R10mm SDII".split()
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.cos(np.deg2rad(np.repeat(np.asarray(rnNSE._LATS), NL)[cells]))
REG = np.unique(codes); W = np.stack([(codes == r) * cosw for r in REG])
BOARD = 0.58  # board / SSP3-7.0 hold-out ratio of our emulator (ideas.md R2)

def pairs(x, valid):
    """nNSE per region (NaN where the region has no valid cell) from per-cell nNSE x."""
    den = W @ valid.astype(float); out = np.full(len(REG), np.nan); ok = den > 0
    out[ok] = (W @ np.where(valid, x, 0))[ok] / den[ok]; return out

def nn(r2): return r2 / (2 - r2)
def res_(Ti, H): return Ti - H @ Ti
def noise(Ti, H):
    d1 = np.diff(Ti, axis=0); d2 = np.diff(Ti, 2, axis=0)
    return d1.var(0) / 2, d2.var(0) / 6, (res_(Ti, H) ** 2).sum(0) / (Ti.shape[0] - 4)
RNG = np.random.default_rng(0)

def run(key, tdir, pdir):
    T = np.load(f"cache/{tdir}/loso_{key}_truth.npy").astype(np.float64)
    P = np.load(f"cache/{pdir}/loso_{key}_pred.npy").astype(np.float64)
    ny = T.shape[0]; t = np.linspace(-1, 1, ny); X = np.vander(t, 4); H = X @ np.linalg.pinv(X)
    ours = np.full((15, len(REG)), np.nan); ceil = np.full((3, 15, len(REG)), np.nan); nval = np.zeros((15, len(REG)), int)
    ndet = np.zeros(15, int); rho = np.zeros(15); sim = np.full((4, 15, len(REG)), np.nan)
    for i in range(15):
        Ti = T[:, i]; var = Ti.var(0); valid = var > 1e-6; v = np.maximum(var, 1e-6)
        r2o = 1 - ((Ti - P[:, i]) ** 2).mean(0) / v
        ours[i] = pairs(nn(r2o), valid); nval[i] = (W > 0).astype(int) @ valid.astype(int)
        rr = Ti - H @ Ti; ok = valid & ~(Ti[:-1].var(0) == 0)
        rho[i] = np.median(((rr[1:] * rr[:-1]).sum(0) / np.maximum((rr ** 2).sum(0), 1e-12))[ok])
        det = valid & (Ti[:-1].var(0) == 0); ndet[i] = det.sum()
        for e, s2 in enumerate(noise(Ti, H)):
            r2 = np.where(det, 1.0, 1 - s2 / v); ceil[e, i] = pairs(nn(r2), valid)
        # calibration under the null "cubic forced signal + white Gaussian noise of variance C": the true expected-value
        # score is known there (prediction = the cubic), so each estimator's bias can be read off
        S = H @ Ti; sig = np.sqrt((res_(Ti, H) ** 2).sum(0) / (ny - 4)); Y = np.where(det, Ti, S + sig * RNG.standard_normal(Ti.shape))
        vy = np.maximum(Y.var(0), 1e-6); vv = Y.var(0) > 1e-6
        sim[0, i] = pairs(nn(np.where(det, 1.0, 1 - ((Y - S) ** 2).mean(0) / vy)), vv)
        for e, s2 in enumerate(noise(Y, H)):
            sim[e + 1, i] = pairs(nn(np.where(det, 1.0, 1 - s2 / vy)), vv)
    nreg = (~np.isnan(ours)).sum(1); wt = 1.0 / (15 * nreg[:, None])
    st = [np.nansum(sim[k] * wt) for k in range(4)]
    print(f"\n[{key}] calibration, synthetic truth = cubic + white noise: true EV total {st[0]:.5f}; estimator minus true: "
          f"A {st[1]-st[0]:+.5f}  B {st[2]-st[0]:+.5f}  C {st[3]-st[0]:+.5f}")
    return ours, ceil, nval, ndet, rho

def report(key, ours, ceil, nval, ndet, rho):
    nreg = (~np.isnan(ours)).sum(1)                       # regions scored per index
    wt = 1.0 / (15 * nreg[:, None])                       # weight of a pair in the total score
    tot_o = np.nansum(ours * wt)
    print(f"\n=== {key} ===  pairs scored {int((~np.isnan(ours)).sum())}; our total {tot_o:.5f} "
          f"(temp 0-8: {np.nansum((ours*wt)[:9]):.5f}, rain 9-14 approx: {np.nansum((ours*wt)[9:]):.5f})")
    for e, nm in enumerate("A first-diff|B second-diff|C cubic-resid".split("|")):
        g = (ceil[e] - ours) * wt; tc = np.nansum(ceil[e] * wt)
        print(f"ceiling {nm:13s}: total {tc:.5f}  gap {np.nansum(g):.5f} (temp {np.nansum(g[:9]):.5f}, rain {np.nansum(g[9:]):.5f})"
              f"  board scale x{BOARD}: {BOARD*np.nansum(g):.5f}")
    g = (ceil[0] - ours) * wt
    print("per index (estimator A; gap in total-score units; B and C gaps beside it):")
    print(f"{'index':7s} {'ours':>7s} {'ceilA':>7s} {'gapA':>8s} {'gapB':>8s} {'gapC':>8s} {'regions':>7s} {'det.cells':>9s} {'rho1':>6s}")
    for i in range(15):
        print(f"{IDX[i]:7s} {np.nanmean(ours[i]):7.3f} {np.nanmean(ceil[0,i]):7.3f} {np.nansum(g[i]):8.5f} "
              f"{np.nansum(((ceil[1]-ours)*wt)[i]):8.5f} {np.nansum(((ceil[2]-ours)*wt)[i]):8.5f} {nreg[i]:7d} {ndet[i]:9d} {rho[i]:6.3f}"
              + ("  (approx)" if i >= 9 else ""))
    flat = np.where(np.isnan(g), -np.inf, g).ravel(); order = np.argsort(-flat); tg = np.nansum(g)
    pos = np.nansum(np.maximum(g, 0)); neg = np.nansum(np.minimum(g, 0))
    print(f"gap A: sum of positive pairs {pos:.5f}, of negative pairs (ours above the ceiling estimate) {neg:.5f}; "
          f"top 10 pairs {flat[order[:10]].sum():.5f} ({100*flat[order[:10]].sum()/tg:.1f} %), top 30 {flat[order[:30]].sum():.5f} "
          f"({100*flat[order[:30]].sum()/tg:.1f} %), top 100 {flat[order[:100]].sum():.5f} ({100*flat[order[:100]].sum()/tg:.1f} %)")
    print("top 30 pairs by gap A:  region index  ours  ceilA  ceilB  ceilC  gap(total units)  valid cells")
    for k in order[:30]:
        i, r = divmod(k, len(REG))
        print(f"  reg {REG[r]:2d} {IDX[i]:7s} {ours[i,r]:7.3f} {ceil[0,i,r]:7.3f} {ceil[1,i,r]:7.3f} {ceil[2,i,r]:7.3f} {g[i,r]:9.5f} {nval[i,r]:5d}"
              + ("  (approx)" if i >= 9 else ""))
    return g

G = {}
for key, tdir, pdir in (("ssp370", "v22a", "v23a"), ("ssp126", "v22b", "v23b"), ("ssp585", "v22c", "v19c")):
    G[key] = report(key, *run(key, tdir, pdir))
m = 0.5 * (G["ssp370"] + G["ssp126"]); flat = np.where(np.isnan(m), -np.inf, m).ravel(); order = np.argsort(-flat)
print("\n=== mean of SSP3-7.0 and SSP1-2.6 gap A, pairs scored in both: top 10 ===")
for k in order[:10]:
    i, r = divmod(k, len(REG))
    print(f"  reg {REG[r]:2d} {IDX[i]:7s} gap370 {G['ssp370'][i,r]:8.5f} gap126 {G['ssp126'][i,r]:8.5f} mean {m[i,r]:8.5f}" + ("  (approx)" if i >= 9 else ""))
print(f"kill criterion: gap under 0.004 on the board scale ({BOARD} x SSP3-7.0 gap A = {BOARD*np.nansum(G['ssp370']):.5f})")
