"""A37(c) (IDEAS.md A37, plan plans/NEXT_SESSION.md section 5 step 2 item 1): share of land cell-months whose
log-spread slope (core.Response: per cell and month, log daily spread linear in the warming level, P = level in K)
is above 0.2 per K in absolute value. Lite grid, cfg of the best file: hist from 1961, tlevel=5, gearly=2 (the
spread response is fitted on the pool before the early anomaly, as in research/lite_cv.py without gpool).
Fits: the build (hist + all three training SSPs) and the three leave-one-scenario-out fits.
Land = lite cells with a positive region weight in the scorer (lite.scorer().W). Reports unweighted and
area-weighted (scorer weight) shares for each temperature key (tas, tasmax, tasmin; also the _lo/_hi keys,
used only by the closed asym option). No emulation.
usage: python -P research/a37c_spread_slope.py [thr=0.2]
"""
import sys; sys.path.insert(0, "src")
import numpy as np
import lite
from core import VARS, TEMPS, Response, monthly_stats
from driver import SSPS, Driver

o = dict(a.split("=") for a in sys.argv[1:])
THR = float(o.get("thr", 0.2))
HISTFROM, TL, GEARLY = 1961, 5, 2

W = np.asarray(lite.scorer().W).sum(0)            # (216,) region weight of each lite cell
land = W > 0
print(f"lite cells {land.size}, land (scored) {land.sum()}, threshold |slope| > {THR} per K")

fits = [("build", list(SSPS))] + [(f"hold {h}", [k for k in SSPS if k != h]) for h in SSPS]
for name, train in fits:
    drv = Driver(quad=True, w_hist=1.0).fit(train)
    pool, g = [], []
    for key in ["hist"] + train:
        gg = drv.template_level(train[0] if key == "hist" else key, GEARLY, TL, 1.0)
        gg = gg[:165] if key == "hist" else gg[165:]
        for j, nd in enumerate(lite.META[key]["ndays"]):
            if nd == 365 and lite.META[key]["years"][j] >= HISTFROM:
                pool.append((key, j)); g.append(gg[j])
    g = np.array(g)
    get = lambda i: {v: lite.arrays(pool[i][0])[v][pool[i][1]] for v in VARS}
    mean, logsd = monthly_stats(get, len(pool))
    resp = Response().fit(mean, logsd, g[:, None])
    print(f"\n{name}: train {train}, pool {len(pool)} years, level range {g.min():.3f}-{g.max():.3f} K")
    tot_n, tot_c, tot_w, tot_cw = 0, 0, 0.0, 0.0
    for v in logsd:
        s = resp.logsd_m[v][1]                     # (12, N) slope per K
        a = np.abs(s[:, land])
        big = a > THR
        w = np.broadcast_to(W[land], a.shape)
        frac, fracw = big.mean(), (w * big).sum() / w.sum()
        q = np.quantile(a, [0.5, 0.9, 0.99])
        print(f"  {v:11s} share {100*frac:6.3f} % ({big.sum()}/{big.size})  area-weighted {100*fracw:6.3f} %  "
              f"|slope| median {q[0]:.4f} p90 {q[1]:.4f} p99 {q[2]:.4f} max {a.max():.4f}")
        if v in TEMPS:
            tot_n += big.size; tot_c += big.sum(); tot_w += w.sum(); tot_cw += (w * big).sum()
    print(f"  ALL (tas, tasmax, tasmin) share {100*tot_c/tot_n:.3f} % ({tot_c}/{tot_n})  area-weighted {100*tot_cw/tot_w:.3f} %")
