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
    gres = int(o.get("gres", 0))                   # template warming level = fit + running mean (gres years) of the run's own residual
    if gres:
        k0 = 0
        for key in (["hist"] if use_hist else []) + train:
            kk = train[0] if key == "hist" else key
            r = running(series(kk)[1] - drv.predict(kk), gres)
            r = r[:165] if key == "hist" else r[165:]
            for j, nd in enumerate(lite.META[key]["ndays"]):
                if nd == 365 and lite.META[key]["years"][j] >= histfrom:
                    g[k0] += r[j]; k0 += 1
    tl = int(o.get("tlevel", 0))                   # template level = Driver.template_level (fit + early + smoothed residual)
    if tl:
        k0 = 0
        for key in (["hist"] if use_hist else []) + train:
            gg = drv.template_level(train[0] if key == "hist" else key, int(o.get("gearly", 0)), tl, float(o.get("tlw", 1)))
            gg = gg[:165] if key == "hist" else gg[165:]
            for j, nd in enumerate(lite.META[key]["ndays"]):
                if nd == 365 and lite.META[key]["years"][j] >= histfrom:
                    g[k0] = gg[j]; k0 += 1
    cheat = int(o.get("cheat", 0))                 # diagnostic: templates = the held-out run's own neighbouring years
    if cheat:
        gs = running(series(hold)[1], 21)[165:]
        own = []
        for j, nd in enumerate(lite.META[hold]["ndays"]):
            if nd == 365:
                own.append(len(pool)); pool.append((hold, j)); g.append(gs[j])
    g = np.array(g)
    get = lambda i: {v: lite.arrays(pool[i][0])[v][pool[i][1]] for v in VARS}
    mean, logsd = monthly_stats(get, len(pool))
    feat = (lambda x: np.stack([x, (x - 288.0) ** 2], 1)) if quad else (lambda x: x[:, None])
    P_pool = feat(g)
    sm = dict(season=True, what=o["ssmooth"].split(",")) if "ssmooth" in o else None      # seasonal 1-2-1 smoothing of slopes
    resp = Response().fit(mean, logsd, P_pool, smooth=sm)
    g_t = drv.predict(hold)[165:] if (drvmode == "fit" and not cheat) else running(series(hold)[1], 21)[165:]
    ne = int(o.get("gearly", 0))                   # first ne years: add the anomaly shared by the training SSPs (same 2014 state)
    if ne:
        common = np.mean([(series(k)[1] - drv.predict(k))[165:165 + ne] for k in train], 0)
        g_t = g_t.copy(); g_t[:ne] += common
        if int(o.get("gpool", 0)):                 # the training SSPs' own early years carry the same anomaly
            for i, (key, jj) in enumerate(pool):
                if key != "hist" and jj < ne:
                    g[i] += common[jj]
            P_pool = feat(g); resp = Response().fit(mean, logsd, P_pool)
        print("   early common anomaly:", np.round(common, 2))
    g_t = g_t[0] + (g_t - g_t[0]) * float(o.get("gscale", 1)) + float(o.get("goff", 0))      # sensitivity to driver errors
    tr = lite.truth(hold, thr)
    late = slice(56, 86)
    for K in Ks:
        k = len(pool) if K == "all" else int(K)
        sy = [[i for i, (key, jj) in enumerate(pool) if key != "hist" and jj == j] for j in range(len(same))]
        kp = int(o.get("Kp", k))
        pred = None
        for kind, kk in ([("both", k)] if kp == k else [("T", k), ("P", kp)]):
            picks = nearest_picks(g, g_t, kk, sy, same)
            if cheat:                                # the kk nearest years in time of the held-out run itself, never the same year
                oj = np.array([pool[i][1] for i in own])
                picks = np.stack([np.array(own)[np.argsort(np.abs(oj - y) + 1000 * (oj == y), kind="stable")[:kk]] for y in range(86)])
            r = emulate(get, P_pool, feat(g_t), picks, resp, thr, batch=16, spread=spread, amp=amp, kind=kind,
                        pr_clip=float(o.get("pr_clip", 0.7)), asym=bool(int(o.get("asym", 0))))
            pred = r if pred is None else pred + r
        np.save(f"cache/pred_lite_{hold}_{o.get('tag', 'x')}.npy", pred.astype(np.float32))
        tot, per = sc.score(tr, pred)
        lt, _ = sc.score(tr[late], pred[late])
        print(f"{o.get('tag', '')} hold={hold} K={k:3d}: nNSE={tot:.5f} late={lt:.5f}  "
              + " ".join(f"{c}={p:.3f}" for c, p in zip(COLS, per)) + f"  ({time.time() - t0:.0f}s)", flush=True)
