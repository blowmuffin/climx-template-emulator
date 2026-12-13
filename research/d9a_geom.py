"""Divergence pass 9a, diagnostic only (no emulation, seconds). Geometry of the hold-outs against the SSP2-4.5 build:
driver path error (left-out vs in-sample vs 21-yr smoothed truth), SSP2-4.5 path spread over the three two-SSP fits,
and per period the pick geometry (signed gap, |dg|, share of picks above the target, pool density within 0.25 K)
at K = 128 / 160 / 200 for each hold-out (pool hist 1961-2014 + two SSPs) and for the build (hist + three SSPs).
Template level = Driver.template_level(early=2, window=5), target = Driver.level(early=2) as in pipeline.run."""
import sys; sys.path.insert(0, "src")
import numpy as np
import lite
from driver import SSPS, Driver, running, series
from core import nearest_picks

E, W = 2, 5
PER = (("15-44", slice(0, 30)), ("45-72", slice(30, 58)), ("73-00", slice(58, 86)))


def pool_of(drv, keys, train):
    g, src = [], []
    for key in keys:
        gg = drv.template_level(train[0] if key == "hist" else key, E, W)
        off = 0 if key == "hist" else 165
        for j, nd in enumerate(lite.META[key]["ndays"]):
            y = lite.META[key]["years"][j]
            if nd == 365 and y >= 1961:
                g.append(gg[off + j]); src.append(key)
    return np.array(g), np.array(src)


drv_all = Driver().fit(SSPS)
print("== driver path error (path - 21yr smoothed truth), mean by period; LOSO / in-sample(all three)")
for h in SSPS:
    d = Driver().fit([k for k in SSPS if k != h])
    tr = running(series(h)[1], 21)[165:]
    e1, e2 = d.predict(h)[165:] - tr, drv_all.predict(h)[165:] - tr
    print(f"  {h}: LOSO " + " ".join(f"{n} {e1[s].mean():+.3f}" for n, s in PER) + f" rmse {np.sqrt((e1**2).mean()):.3f}"
          + " | in-sample " + " ".join(f"{n} {e2[s].mean():+.3f}" for n, s in PER) + f" rmse {np.sqrt((e2**2).mean()):.3f}")
p_all = drv_all.predict("ssp245")[165:]
print("== SSP2-4.5 path from two-SSP fits minus the three-SSP fit (driver jackknife), mean by period")
for h in SSPS:
    d = Driver().fit([k for k in SSPS if k != h])
    e = d.predict("ssp245")[165:] - p_all
    print(f"  without {h}: " + " ".join(f"{n} {e[s].mean():+.3f}" for n, s in PER))

cases = [(h, [k for k in SSPS if k != h]) for h in SSPS] + [("ssp245", SSPS)]
for tgt, train in cases:
    drv = Driver().fit(train)
    g, src = pool_of(drv, ["hist"] + train, train)
    gt = drv.level(tgt, E)[165:]
    print(f"== {tgt}: pool {len(g)} ({', '.join(f'{k} {int((src == k).sum())}' for k in ['hist'] + train)}); "
          f"target {gt[0]:.2f}..{gt[-1]:.2f}, pool {g.min():.2f}..{g.max():.2f}")
    dens = np.array([(np.abs(g - x) < 0.25).sum() for x in gt])
    print("   pool years within 0.25 K of target: " + " ".join(f"{n} {dens[s].mean():.1f}" for n, s in PER))
    for K in (128, 160, 200):
        pk = nearest_picks(g, gt, min(K, len(g)))
        dg = g[pk] - gt[:, None]
        up = (dg > 0).mean(1)
        hs = np.array([(src[pk[y]] == "hist").mean() for y in range(86)])
        two = (up > 0.3) & (up < 0.7)
        print(f"   K={K}: " + " | ".join(f"{n} gap {dg[s].mean():+.3f} |dg| {np.abs(dg[s]).mean():.3f} up {up[s].mean():.2f} "
                                         f"hist {hs[s].mean():.2f}" for n, s in PER) + f" | two-sided years {two.sum()}")
