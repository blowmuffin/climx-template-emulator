"""Build v8 stage A check (lite, full driver fit, target SSP2-4.5): size of the change of the monthly mean
shift of tas/tasmax/tasmin caused by the slow-warming option, per member mean of a target year:
amp x w x slope_slow[month, cell] x (e_target(y) - mean over the year's K members of e_template).
Pool as lite_cv with histfrom=1961 tlevel=5 gearly=2, K=128, amp=0.9. Prints, for w=1, the land-weighted
rms and max over land cells of the 2071-2100 mean (annual and worst month), and the max |change| of any
single year, month and land cell. Scales linearly with w.
usage: python -P research/fs_shift.py [K=128] [w=1]"""
import sys; sys.path.insert(0, "src")
import numpy as np
import lite
from core import TEMPS, VARS, Response, monthly_stats, nearest_picks
from driver import SSPS, Driver, series
from pipeline import members

o = dict(a.split("=") for a in sys.argv[1:])
K, w, amp, ne, histfrom = int(o.get("K", 128)), float(o.get("w", 1)), 0.9, 2, 1961
drv = Driver().fit(SSPS)
pool, g = [], []
for key in ["hist"] + SSPS:
    gg = drv.template_level(SSPS[0] if key == "hist" else key, ne, 5)
    gg = gg[:165] if key == "hist" else gg[165:]
    for j, nd in enumerate(lite.META[key]["ndays"]):
        y = lite.META[key]["years"][j]
        if nd == 365 and y >= histfrom:
            pool.append((key, j, y)); g.append(gg[j])
g = np.array(g)
g_t = drv.level("ssp245", ne)[165:]
mb = members(pool, g, g_t, drv, "ssp245", ne, dict(slow=w))
P, P_t, n = mb["P"], mb["P_t"], len(pool)
get = lambda i: {v: lite.arrays(pool[i][0])[v][pool[i][1]] for v in VARS}
mean, logsd = monthly_stats(get, n)
r = Response().fit(mean, logsd, P[:n, :mb["slow"]["n_resp"]]).fit_extra(mean, mb["slow"]["e"][:n], w)
picks = nearest_picks(P[:, 0], P_t[:, 0], K)
de = P_t[:, -1] - P[picks, -1].mean(1)                       # (86,) target minus member-mean slow predictor
print(f"pool {n} years, slow predictor sd over pool {mb['slow']['e'][:n].std():.4f} K; e_target - e_members: "
      f"2015-44 {de[:30].mean():+.4f}, 2043-72 {de[28:58].mean():+.4f}, 2071-2100 {de[56:].mean():+.4f} (max |.| {np.abs(de).max():.4f})")
W = lite.scorer().W.sum(0); W = W / W.sum(); land = W > 0
for v in TEMPS:
    s = r.extra_m[v].astype(np.float64)                      # (12, N) K per K of slow predictor
    ch = amp * w * de[:, None, None] * s[None]               # (86, 12, N)
    late = ch[56:].mean(0)                                   # (12, N)
    ann = late.mean(0)
    print(f"{v:7s} slope |s| land median {np.median(np.abs(s[:, land])):.2f} max {np.abs(s[:, land]).max():.2f} K/K | "
          f"2071-2100 change: annual land rms {np.sqrt((ann ** 2 * W).sum()):.3f} K, land mean {(ann * W).sum():+.3f}, "
          f"max |annual| {np.abs(ann[land]).max():.3f}; worst month rms {max(np.sqrt((late[m] ** 2 * W).sum()) for m in range(12)):.3f}, "
          f"max |monthly| {np.abs(late[:, land]).max():.3f}; any year/month/cell max {np.abs(ch[:, :, land]).max():.3f} K")
