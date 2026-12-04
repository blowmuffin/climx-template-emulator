"""Lite leave-one-scenario-out with the array core and the fast index engine.
usage: python -P research/lite_cv.py [K=64,all] [spread=1] [hist=1] [holds=ssp370,ssp126] [amp=1]
       [drv=fit|oracle] [same=1,0.5] [quad=0] [histfrom=1850] [tag=...]
 drv=oracle : target warming level = 21-yr smoothed GMST of the held-out run (cost of the driver)
 same=f0,f1 : fraction of members that use the same calendar year of the training SSPs in 2015, 2016, ...
 quad=1     : response quadratic in the warming level
"""
import sys; sys.path.insert(0, "src")
import time
import numpy as np, torch
import lite
from core import VARS, Response, emulate, monthly_stats, nearest_picks
from driver import SSPS, Driver, running, series
from fastidx import COLS

o = dict(a.split("=") for a in sys.argv[1:])
Ks = o.get("K", "64").split(",")
spread, use_hist, amp = bool(int(o.get("spread", 1))), bool(int(o.get("hist", 1))), float(o.get("amp", 1))
holds = o.get("holds", "ssp370,ssp126").split(",")
same = [float(x) for x in o["same"].split(",")] if "same" in o else []
quad, histfrom, drvmode = int(o.get("quad", 0)), int(o.get("histfrom", 1850)), o.get("drv", "fit")
torch.set_num_threads(4)
sc, thr = lite.scorer(), lite.thresholds()
for hold in holds:
    t0 = time.time()
    train = [k for k in SSPS if k != hold]
    drv = Driver().fit(train)
    pool, g = [], []
    for key in (["hist"] if use_hist else []) + train:
        gg = drv.predict(train[0] if key == "hist" else key)
        gg = gg[:165] if key == "hist" else gg[165:]
        for j, nd in enumerate(lite.META[key]["ndays"]):
            if nd == 365 and lite.META[key]["years"][j] >= histfrom:
                pool.append((key, j)); g.append(gg[j])
    g = np.array(g)
    get = lambda i: {v: lite.arrays(pool[i][0])[v][pool[i][1]] for v in VARS}
    mean, logsd = monthly_stats(get, len(pool))
    feat = (lambda x: np.stack([x, (x - 288.0) ** 2], 1)) if quad else (lambda x: x[:, None])
    P_pool = feat(g)
    resp = Response().fit(mean, logsd, P_pool)
    g_t = drv.predict(hold)[165:] if drvmode == "fit" else running(series(hold)[1], 21)[165:]
    tr = lite.truth(hold, thr)
    late = slice(56, 86)
    for K in Ks:
        k = len(pool) if K == "all" else int(K)
        picks = nearest_picks(g, g_t, k)
        for j, f in enumerate(same):                       # same calendar year of the training SSPs
            sy = [i for i, (key, jj) in enumerate(pool) if key != "hist" and jj == j]
            n = int(round(f * k))
            picks[j, :n] = (sy * k)[:n]
        pred = emulate(get, P_pool, feat(g_t), picks, resp, thr, batch=16, spread=spread, amp=amp)
        tot, per = sc.score(tr, pred)
        lt, _ = sc.score(tr[late], pred[late])
        print(f"{o.get('tag', '')} hold={hold} K={k:3d}: nNSE={tot:.5f} late={lt:.5f}  "
              + " ".join(f"{c}={p:.3f}" for c, p in zip(COLS, per)) + f"  ({time.time() - t0:.0f}s)", flush=True)
