"""Skeptic's variant of research/p5_ceiling.py (diagnostic only, RULES N1b). Same scoring, same arrays. Controls:
 1 ceiling without the 'deterministic cell = 1' override (how much of the gap is that rule)
 2 polynomial-degree sweep of the residual estimator (deg 1..8, SSR/(n-deg-1)), and estimator A
 3 calibration with NON-Gaussian white noise: the cubic residuals of each cell shuffled in time (one permutation for
   all cells, so spatial structure and the marginal distribution stay), rescaled by sqrt(n/(n-4))
 4 pooled autocorrelation of cubic residuals at lags 1..8 against the same shuffled null
 5 is the non-cubic part of the truth forced? add b * (P - cubic(P)) (one pooled b per index) to the truth's cubic and
   see how much residual SS it removes; b near 1 and a real cut = forced signal that estimator C books as noise
 6 block test: variance of 5-year block means of cubic residuals x5 / s2 (white = about 1 minus fit loss; null by shuffle)
"""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
IDX = "TXx TNn SU TR FD ID WSDI CSDI GSL Rx5day CDD CWD R95p R10mm SDII".split()
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.cos(np.deg2rad(np.repeat(np.asarray(rnNSE._LATS), NL)[cells]))
REG = np.unique(codes); W = np.stack([(codes == r) * cosw for r in REG])
RNG = np.random.default_rng(1)
def nn(r2): return r2 / (2 - r2)
def sc(x, valid):
    den = W @ valid.astype(float); ok = den > 0
    return float(((W @ np.where(valid, x, 0))[ok] / den[ok]).mean())
def hat(ny, deg):
    X = np.vander(np.linspace(-1, 1, ny), deg + 1); return X @ np.linalg.pinv(X)
def acf(rr, lags):
    den = np.maximum((rr ** 2).sum(0), 1e-12); return [((rr[k:] * rr[:-k]).sum(0) / den) for k in lags]

for key, tdir, pdir in (("ssp370", "v22a", "v23a"), ("ssp126", "v22b", "v23b")):
    T = np.load(f"cache/{tdir}/loso_{key}_truth.npy").astype(np.float64)
    P = np.load(f"cache/{pdir}/loso_{key}_pred.npy").astype(np.float64)
    ny = T.shape[0]; H3 = hat(ny, 3); DEG = (1, 2, 3, 4, 5, 6, 8); LAGS = (1, 2, 3, 4, 5, 8)
    tot = dict(ours=0.0, A=0.0, A_nodet=0.0, C_nodet=0.0, C_forced=0.0, ours_det=0.0, ours_T=0.0)
    for d in DEG: tot[f"C{d}"] = 0.0
    cal = {k: 0.0 for k in ("true", "A", "C3", "C5", "C8")}; NPERM = 3
    rows = []
    for i in range(15):
        Ti = T[:, i]; var = Ti.var(0); valid = var > 1e-6; v = np.maximum(var, 1e-6)
        det = valid & (Ti[:-1].var(0) == 0); live = valid & ~det
        r2o = 1 - ((Ti - P[:, i]) ** 2).mean(0) / v
        tot["ours"] += sc(nn(r2o), valid) / 15
        tot["ours_det"] += sc(nn(np.where(det, 1.0, r2o)), valid) / 15      # ours if the deterministic cells were exact
        sA = np.diff(Ti, axis=0).var(0) / 2
        tot["A"] += sc(nn(np.where(det, 1.0, 1 - sA / v)), valid) / 15
        tot["A_nodet"] += sc(nn(np.where(det, r2o, 1 - sA / v)), valid) / 15  # det cells take OUR value: no gap from them
        for d in DEG:
            R = Ti - hat(ny, d) @ Ti; s = (R ** 2).sum(0) / (ny - d - 1)
            tot[f"C{d}"] += sc(nn(np.where(det, 1.0, 1 - s / v)), valid) / 15
            if d == 3: tot["C_nodet"] += sc(nn(np.where(det, r2o, 1 - s / v)), valid) / 15
        rr = Ti - H3 @ Ti; Q = P[:, i] - H3 @ P[:, i]
        # 5: pooled slope of truth residual on the prediction's non-cubic part (live cells, each cell scaled by its noise sd)
        sd = np.sqrt(np.maximum((rr ** 2).sum(0) / (ny - 4), 1e-12)); a = (rr / sd)[:, live]; q = (Q / sd)[:, live]
        b = (a * q).sum() / max((q * q).sum(), 1e-12); cut = 1 - ((a - b * q) ** 2).sum() / (a ** 2).sum()
        qshare = (q ** 2).sum() / (a ** 2).sum()
        sF = ((rr - b * Q) ** 2).sum(0) / (ny - 4)
        tot["C_forced"] += sc(nn(np.where(det, 1.0, 1 - sF / v)), valid) / 15
        # score of the truth's own cubic (in-sample oracle smooth: an upper bound for any smooth cubic prediction)
        tot["ours_T"] += sc(nn(np.where(det, 1.0, 1 - (rr ** 2).mean(0) / v)), valid) / 15
        # 4 and 6: autocorrelation and block variance against a shuffled null
        ac = [np.mean(x[live]) for x in acf(rr, LAGS)]
        nb = ny // 5; blk = lambda z: z[:nb * 5].reshape(nb, 5, -1).mean(1).var(0) * 5 / np.maximum((z ** 2).sum(0) / (ny - 4), 1e-12)
        bv = np.mean(blk(rr)[live]); ac0 = np.zeros(len(LAGS)); bv0 = 0.0
        for _ in range(NPERM):
            pm = RNG.permutation(ny); S = H3 @ Ti
            # shuffled residuals sum to zero; give back a random mean so that the null has n, not n-1, free directions
            E = rr[pm] * np.sqrt(ny / (ny - 4)) + sd * RNG.standard_normal(sd.shape) / np.sqrt(ny)
            Y = np.where(det, Ti, S + E); vy = np.maximum(Y.var(0), 1e-6); vv = Y.var(0) > 1e-6
            cal["true"] += sc(nn(np.where(det, 1.0, 1 - ((Y - S) ** 2).mean(0) / vy)), vv) / 15 / NPERM
            cal["A"] += sc(nn(np.where(det, 1.0, 1 - np.diff(Y, axis=0).var(0) / 2 / vy)), vv) / 15 / NPERM
            for d in (3, 5, 8):
                Ry = Y - hat(ny, d) @ Y
                cal[f"C{d}"] += sc(nn(np.where(det, 1.0, 1 - (Ry ** 2).sum(0) / (ny - d - 1) / vy)), vv) / 15 / NPERM
            r0 = Y - H3 @ Y; ac0 += np.array([np.mean(x[live]) for x in acf(r0, LAGS)]) / NPERM; bv0 += np.mean(blk(r0)[live]) / NPERM
        ra = float(sA[live].sum() / ((rr ** 2).sum(0) / (ny - 4))[live].sum()); ra0 = float((np.diff(Y, axis=0).var(0) / 2)[live].sum() / ((r0 ** 2).sum(0) / (ny - 4))[live].sum())
        rows.append((IDX[i], int(valid.sum()), int(det.sum()), ac, ac0, bv, bv0, b, cut, qshare, ra, ra0))
    print(f"\n=== {key} ===  ours {tot['ours']:.5f}")
    print(f"1 det rule: ours with det cells exact {tot['ours_det']:.5f} (so det cells account for {tot['ours_det']-tot['ours']:.5f} of every gap)")
    print(f"  gap A {tot['A']-tot['ours']:.5f} -> without det cells {tot['A_nodet']-tot['ours']:.5f};  gap C3 {tot['C3']-tot['ours']:.5f} -> without det cells {tot['C_nodet']-tot['ours']:.5f}")
    print("2 degree sweep, ceiling total (gap): A %.5f (%.5f) | " % (tot["A"], tot["A"] - tot["ours"])
          + " | ".join(f"deg{d} {tot[f'C{d}']:.5f} ({tot[f'C{d}']-tot['ours']:.5f})" for d in DEG))
    print(f"3 shuffled-residual calibration (non-Gaussian white noise about the cubic): true EV {cal['true']:.5f}; estimator minus true: "
          f"A {cal['A']-cal['true']:+.5f}  C3 {cal['C3']-cal['true']:+.5f}  C5 {cal['C5']-cal['true']:+.5f}  C8 {cal['C8']-cal['true']:+.5f}")
    print(f"   bias-corrected: A {tot['A']-(cal['A']-cal['true']):.5f} (gap {tot['A']-(cal['A']-cal['true'])-tot['ours']:.5f}), "
          f"C3 {tot['C3']-(cal['C3']-cal['true']):.5f}, C5 {tot['C5']-(cal['C5']-cal['true']):.5f} (gap {tot['C5']-(cal['C5']-cal['true'])-tot['ours']:.5f}), "
          f"C8 {tot['C8']-(cal['C8']-cal['true']):.5f} (gap {tot['C8']-(cal['C8']-cal['true'])-tot['ours']:.5f})")
    print(f"5 ceiling C3 after removing b*(P - cubic P) from the truth residual: {tot['C_forced']:.5f} (C3 {tot['C3']:.5f}; change {tot['C_forced']-tot['C3']:+.5f})")
    print(f"  in-sample score of the truth's own cubic (no dof correction): {tot['ours_T']:.5f}")
    print("4/6 per index: mean autocorr of cubic residuals at lags " + str(LAGS) + " [shuffled null]; 5-yr block variance ratio [null]; slope b, SS cut, SS(Q)/SS(res)")
    for nm, nv, nd, ac, ac0, bv, bv0, b, cut, qs, ra, ra0 in rows:
        print(f"  {nm:7s} valid {nv:5d} det {nd:5d} | " + " ".join(f"{x:+.3f}[{y:+.3f}]" for x, y in zip(ac, ac0))
              + f" | blk {bv:.3f}[{bv0:.3f}] | b {b:+.2f} cut {100*cut:5.2f}% Q/res {100*qs:5.2f}% | pooled s2_A/s2_C {ra:.3f}[{ra0:.3f}]")
