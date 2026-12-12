"""Skeptic variant of p5_interior.py (diagnostic only, N1b). Checks: (a) cal_lvl with weight 0.5 where the level weight is
ill-defined (clipped years) instead of 0/1; (b) region count per (region, index) pair and per index; (c) v22a K=48 pred as ref."""
import sys, io, contextlib, numpy as np
sys.argv = ["x"]
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(open("research/p5_interior.py").read())
wl2 = np.where(wl != wl_raw, 0.5, wl); wg2 = np.where(wg != wg_raw, 0.5, wg)
M2 = {"cal_ghg": METH["cal_ghg"], "cal_lvl": METH["cal_lvl"], "cal_lvl_w.5": cal(wl2, S7), "cal_ghg_w.5": cal(wg2, S7), "lvl_K30": METH["lvl_K30"]}
fl = {k: 1 + float((M.sum(0) ** 2).sum()) / 86 for k, M in M2.items()}
R48 = np.load("cache/v22a/loso_ssp370_pred.npy")
def zreg(Pf):
    out = np.full((15, len(REG)), np.nan); s = np.zeros(15); s2 = np.zeros(15)
    for i in range(15):
        T = T370[:, i].astype(np.float64); P = Pf(i)
        var = T.var(0); valid = var > 1e-6; s2n = np.diff(T, axis=0).var(0) / 2; zok = valid & (s2n > 1e-6)
        z2 = np.minimum((P - T).mean(0) ** 2 / np.maximum(s2n, 1e-6) * 86, 100.0)
        out[i] = reg_mean(z2, zok); s[i] = sc(T, P); s2[i] = sc(T, P, T[:85].var(0) > 1e-6)
    return out, s, s2
Zr, Sr, Sr2 = zreg(lambda i: REF[:, i].astype(np.float64))
Z48, S48, _ = zreg(lambda i: R48[:, i].astype(np.float64))
print(f"ref temp9/15 {Sr[:9].sum()/15:.5f}; K=48 v22a pred temp9/15 {S48[:9].sum()/15:.5f} (confirms the script's ref is not the K=48 file)")
for k, M in M2.items():
    Z, S, S2 = zreg(lambda i: np.tensordot(M, X[:, i].astype(np.float64), axes=(1, 0)))
    dd = np.nanmean(Zr[:9], 0) - np.nanmean(Z[:9], 0); dc = dd + fl[k] - 1
    pr = Zr[:9] - Z[:9]; pc = pr + fl[k] - 1; ok = ~np.isnan(pr)
    print(f"{k:12s} floor {fl[k]:.3f} lvl bias {float((M @ tl - tgt).mean()):+.3f} | regions lower>=0.5 raw {int((dd>=.5).sum())} corr {int((dc>=.5).sum())}; higher raw {int((dd<=-.5).sum())} corr {int((dc<=-.5).sum())}"
          f" | pairs(temp) of {int(ok.sum())}: lower raw {int((pr[ok]>=.5).sum())} corr {int((pc[ok]>=.5).sum())}, higher corr {int((pc[ok]<=-.5).sum())}"
          f" | score temp9/15 {(S[:9]-Sr[:9]).sum()/15:+.5f} all {(S-Sr).sum()/15:+.5f} nosat all {(S2-Sr2).sum()/15:+.5f}")
    print("     per index, regions corrected lower>=0.5 / higher: " + " ".join(f"{NAMES[i]}:{int(np.nansum(pc[i]>=.5))}/{int(np.nansum(pc[i]<=-.5))}" for i in range(9)))
