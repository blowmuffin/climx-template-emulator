"""Divergence pass 9a, diagnostic only (saved lite predictions, no emulation). Score change of saved lite variants
against the reference (tag ref18post = best-file cfg, K=128), with the variant's values put in only for the target years
whose pick geometry is build-like, as in research/d7a_windows.py (score over all 86 years, so the metric is unchanged).
Build-like years: at K=128 the share of picks above the target is within [0.15, 0.45] and the mean signed gap within
[-0.45, -0.10] K ("late-build-like": one-sided by pool density, interior level, as SSP2-4.5 2045-2100), or the share is within
[0.40, 0.65] and |gap| < 0.12 K ("two-sided", as SSP2-4.5 2015-2044). Also the whole run and fixed windows.
usage: python -P research/d9a_windows.py tag1 [tag2 ...]"""
import sys; sys.path.insert(0, "src")
import numpy as np
import lite
from core import nearest_picks
from driver import SSPS, Driver

E, W = 2, 5
sc, thr = lite.scorer(), lite.thresholds()


def geom(hold):
    train = [k for k in SSPS if k != hold]
    drv = Driver().fit(train)
    g = []
    for key in ["hist"] + train:
        gg = drv.template_level(train[0] if key == "hist" else key, E, W)
        off = 0 if key == "hist" else 165
        g += [gg[off + j] for j, nd in enumerate(lite.META[key]["ndays"]) if nd == 365 and lite.META[key]["years"][j] >= 1961]
    g = np.array(g); gt = drv.level(hold, E)[165:]
    dg = g[nearest_picks(g, gt, 128)] - gt[:, None]
    up, gap = (dg > 0).mean(1), dg.mean(1)
    late_like = (up >= 0.15) & (up <= 0.45) & (gap >= -0.45) & (gap <= -0.10)
    two = (up >= 0.40) & (up <= 0.65) & (np.abs(gap) < 0.12)
    return late_like, two


tags = sys.argv[1:]
for hold in SSPS:
    tr = lite.truth(hold, thr)
    P = np.load(f"cache/pred_lite_{hold}_ref18post.npy").astype(np.float64)
    base = sc.score(tr, P)[0]
    ll, two = geom(hold)
    sets = [("late-like", ll), ("two-sided", two), ("2045-72", (np.arange(86) >= 30) & (np.arange(86) < 58))]
    print(f"== {hold}: base {base:.5f}; late-like years {ll.sum()} ({', '.join(str(2015 + i) for i in np.flatnonzero(ll)[[0, -1]]) if ll.any() else '-'}), "
          f"two-sided years {two.sum()}")
    for t in tags:
        try:
            Q = np.load(f"cache/pred_lite_{hold}_{t}.npy").astype(np.float64)
        except FileNotFoundError:
            continue
        out = []
        for nm, m in sets:
            R = P.copy(); R[m] = Q[m]
            out.append(f"{nm} {sc.score(tr, R)[0] - base:+.5f}")
        print(f"   {t:16s} whole {sc.score(tr, Q)[0] - base:+.5f} | " + " ".join(out))
