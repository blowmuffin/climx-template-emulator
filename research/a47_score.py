"""A47 (IDEAS, gate written 12-13 09:36 IST): native hold-outs of K=160 (v27X0) and K=160+tilt (v27X1), stride 3.
Score change of the tilt variant over the whole run, and with its values put only into the build-like ('late-like')
years of the K=160 array (geometry rule of research/d9a_windows.py, K=128 lite pool), plus the 2015-40 and 2041-70
windows (information only). Condition (4): random-year placebo, 200 sets, seed 47. All 15 indices, region-weighted nNSE, zero-variance truth cells masked."""
import sys, os, numpy as np
sys.path.insert(0, "external/ClimX"); sys.path.insert(0, "src")
import rnNSE, lite
from core import nearest_picks
from driver import SSPS, Driver
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.cos(np.deg2rad(np.repeat(np.asarray(rnNSE._LATS), NL)[cells]))
W = np.stack([(codes == r) * cosw for r in np.unique(codes)])
def sc1(T, P):
    var = T.var(0); valid = var > 1e-6; r2 = 1 - ((T - P)**2).mean(0) / np.maximum(var, 1e-6); x = np.where(valid, r2 / (2 - r2), 0)
    den = W @ valid.astype(float); ok = den > 0; return float(((W @ x)[ok] / den[ok]).mean())
def sc(T, P): return sum(sc1(T[:, i], P[:, i]) for i in range(T.shape[1])) / T.shape[1]
def late_like(hold, E=2, Wt=5):
    train = [k for k in SSPS if k != hold]; drv = Driver().fit(train); g = []
    for key in ["hist"] + train:
        gg = drv.template_level(train[0] if key == "hist" else key, E, Wt); off = 0 if key == "hist" else 165
        g += [gg[off + j] for j, nd in enumerate(lite.META[key]["ndays"]) if nd == 365 and lite.META[key]["years"][j] >= 1961]
    g = np.array(g); gt = drv.level(hold, E)[165:]
    dg = g[nearest_picks(g, gt, 128)] - gt[:, None]; up, gap = (dg > 0).mean(1), dg.mean(1)
    return (up >= 0.15) & (up <= 0.45) & (gap >= -0.45) & (gap <= -0.10)
yr = np.arange(86)
res = {}
for key, h in (("ssp370", "a"), ("ssp585", "b"), ("ssp126", "c")):
    f0, f1 = f"cache/v27{h}0/loso_{key}_pred.npy", f"cache/v27{h}1/loso_{key}_pred.npy"
    if not (os.path.exists(f0) and os.path.exists(f1)): print(f"{key}: arrays missing"); continue
    T = np.load(f"cache/v27{h}0/loso_{key}_truth.npy").astype(np.float64)
    A, B = np.load(f0).astype(np.float64), np.load(f1).astype(np.float64)
    base = sc(T, A); ll = late_like(key)
    out = {"whole": sc(T, B) - base}
    for nm, m in (("late-like", ll), ("2015-40", yr < 26), ("2041-70", (yr >= 26) & (yr < 56))):
        R = A.copy(); R[m] = B[m]; out[nm] = sc(T, R) - base
    rng = np.random.default_rng(47); pl = []
    for _ in range(200):
        m = np.zeros(86, bool); m[rng.choice(86, int(ll.sum()), replace=False)] = True
        R = A.copy(); R[m] = B[m]; pl.append(sc(T, R) - base)
    out["pl80"] = float(np.percentile(pl, 80)); out["pl_rank"] = float((np.array(pl) < out["late-like"]).mean())
    res[key] = out
    print(f"{key}: K160 {base:.5f} | late-like years {int(ll.sum())} ({2015 + np.flatnonzero(ll).min() if ll.any() else '-'}-{2015 + np.flatnonzero(ll).max() if ll.any() else '-'}) | " + " ".join(f"{k} {v:+.5f}" for k, v in out.items()))
if all(k in res for k in ("ssp370", "ssp585", "ssp126")):
    c1 = res["ssp370"]["late-like"] + res["ssp585"]["late-like"]; c2 = res["ssp126"]["whole"]; c3 = res["ssp370"]["whole"] + res["ssp585"]["whole"]
    print(f"gate A47: (1) late-like 370+585 {c1:+.5f} >= +0.0002 {c1 >= 0.0002} | (2) 126 whole {c2:+.5f} >= -0.0004 {c2 >= -0.0004} | "
          f"(3) 370+585 whole {c3:+.5f} >= -0.0005 {c3 >= -0.0005}")
    c4 = all(res[k]["late-like"] > 0 and res[k]["late-like"] >= res[k]["pl80"] for k in ("ssp370", "ssp585"))
    print(f"(4) late-like > 0 and >= placebo p80 on 370 and 585: {c4} | PASS {c1 >= 0.0002 and c2 >= -0.0004 and c3 >= -0.0005 and c4}")
