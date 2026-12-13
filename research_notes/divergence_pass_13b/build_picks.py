"""Idea session check of pass 13b: do SSP2-4.5 build picks change with wscale=0.5 wcand=1.74 (temperature path, K=128 and K=160)?
Lite pool geometry as in research/a47_score.py late_like (hist from 1961 + three SSPs, template levels)."""
import sys, numpy as np
sys.path.insert(0, "src")
import lite
from core import nearest_picks
from driver import SSPS, Driver
drv = Driver().fit(SSPS); g = []
for key in ["hist"] + list(SSPS):
    gg = drv.template_level(SSPS[0] if key == "hist" else key, 2, 5); off = 0 if key == "hist" else 165
    g += [gg[off + j] for j, nd in enumerate(lite.META[key]["ndays"]) if nd == 365 and lite.META[key]["years"][j] >= 1961]
g = np.array(g); gt = drv.level("ssp245", 2)[165:]
for K in (128, 160):
    p0 = nearest_picks(g, gt, K); p1 = nearest_picks(g, gt, K, wscale=0.5, wcand=1.74)
    same = np.mean([np.array_equal(np.sort(a), np.sort(b)) for a, b in zip(p0, p1)])
    d0 = (g[p0] - gt[:, None]); d1 = (g[p1] - gt[:, None])
    uniq = np.mean([len(np.unique(b)) for b in p1])
    print(f"K={K}: years with identical pick multiset {same:.2f}; mean |dg| plain {np.abs(d0).mean():.3f} ws {np.abs(d1).mean():.3f}; "
          f"signed gap plain {d0.mean():.3f} ws {d1.mean():.3f}; distinct templates per year ws {uniq:.0f}")
    for a, b in ((0, 30), (30, 56), (56, 86)):
        print(f"   {2015+a}-{2014+b}: signed gap plain {d0[a:b].mean():+.3f} ws {d1[a:b].mean():+.3f}, |dg| plain {np.abs(d0[a:b]).mean():.3f} ws {np.abs(d1[a:b]).mean():.3f}")
