"""Lite leave-one-scenario-out with the array core and the fast index engine.
usage: python -P research/lite_cv.py [K=64,all] [spread=1] [hist=1] [holds=ssp370,ssp126] [amp=1]
       [drv=fit|oracle] [same=1,0.5] [quad=0] [histfrom=1850] [tag=...]
 drv=oracle : target warming level = 21-yr smoothed GMST of the held-out run (cost of the driver)
 same=f0,f1 : fraction of members that use the same calendar year of the training SSPs in 2015, 2016, ...
 quad=1     : response quadratic in the warming level
 samelvl=fit: same-year templates mapped from their forced level (fit + early anomaly), not their template level
 wscale=1.5 [wcand=1] : distance-weighted repeated templates, counts ~ exp(-|dg|/wscale) over the wcand*K nearest
 center=0.5 : pool centring of the mapped temperatures (fraction of the members' mean monthly residual)
 so2=0.5 [so2tau=2] : fast sulphur predictor (orthogonal to the warming level), weight on its mean shift
 slow=1 [slowsplit=10] : build v8, slow part of the warming (orthogonal to the level), weight on the temperature mean shift only
 qdm=0.8    : precipitation by quantile-delta mapping (seasonal quantiles linear in the predictors), this strength
 sdw=0 sdc=1 : build v9, strength of the spread change in each cell's warm / cold half-year (absent = off)
 so2sel=0.4 [so2tau=2] : build v9, template choice by distance in level and scale x log sulphur
 placebo=<seed> : build v9 (B1), the sulphur series of the active route (so2 and/or so2sel) replaced by a smooth random
              series (shared 1850-2014, own continuation per scenario), scaled to the real series' sd over the pool
"""
import sys; sys.path.insert(0, "src")
import time
import numpy as np, torch
import lite
from core import VARS, Response, emulate, monthly_stats, nearest_picks, pr_quantiles
from driver import SSPS, Driver, running, series
import pipeline
from pipeline import members, pick_table, print_pick_table
from fastidx import COLS

o = dict(a.split("=") for a in sys.argv[1:])
Ks = o.get("K", "64").split(",")
spread, use_hist, amp = bool(int(o.get("spread", 1))), bool(int(o.get("hist", 1))), float(o.get("amp", 1))
holds = o.get("holds", "ssp370,ssp126").split(",")
same = [float(x) for x in o["same"].split(",")] if "same" in o else []
quad, histfrom, drvmode = int(o.get("quad", 0)), int(o.get("histfrom", 1850)), o.get("drv", "fit")
torch.set_num_threads(4)


def placebo_curves(seed, L=30):
    """Smooth random series 1850-2100 per scenario: cumulated random walk whose increments are a trailing L-year
    mean of white noise; 1850-2014 shared by all scenarios, each continuation from 2015 its own."""
    rng = np.random.default_rng(seed)
    zh = rng.standard_normal(165 + L)
    out = {}
    for k in ("ssp126", "ssp370", "ssp585", "ssp245"):
        z = np.concatenate([zh, rng.standard_normal(86)])
        inc = np.convolve(z, np.ones(L) / L, mode="valid")[-251:]
        out[k] = np.cumsum(inc)
    assert all(np.array_equal(out[k][:165], out["ssp126"][:165]) for k in out)
    return out


_real_sulphur = pipeline.sulphur_series
sc, thr = lite.scorer(), lite.thresholds()
for hold in holds:
    t0 = time.time()
    train = [k for k in SSPS if k != hold]
    drv = Driver(quad=bool(int(o.get("dquad", 1))), w_hist=float(o.get("dwh", 1))).fit(train)   # dwh=0.3: weight of the historical years in the driver fit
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
        cfgm = dict(same_frac=same, same_lvl=o.get("samelvl", "level"), wscale=float(o.get("wscale", 0)),
                    wcand=float(o.get("wcand", 1)), center=float(o.get("center", 0)), so2=float(o.get("so2", 0)),
                    so2_tau=float(o.get("so2tau", 2)), slow=float(o.get("slow", 0)), slow_split=float(o.get("slowsplit", 10)),
                    so2_sel=float(o.get("so2sel", 0)))
        if "placebo" in o:                         # B1: replace the sulphur series by a scaled smooth random series
            pc = placebo_curves(int(o["placebo"]))
            pyr = [("ssp126" if kk_ == "hist" else kk_, lite.META[kk_]["years"][jj] - 1850) for kk_, jj in pool]
            fac = {}
            for route in ("reg", "sel"):
                rs = {kk_: _real_sulphur(route, drv, kk_, cfgm["so2_tau"]) for kk_ in {a for a, _ in pyr}}
                fac[route] = np.std([rs[a][b] for a, b in pyr]) / np.std([pc[a][b] for a, b in pyr])
            pipeline.sulphur_series = lambda route, d_, key, tau, _pc=pc, _f=fac: _f[route] * _pc[key]
            print(f"   placebo seed {o['placebo']}: scale reg {fac['reg']:.4f} sel {fac['sel']:.4f}")
        mb = None if (quad or cheat) else members([(kk_, jj, lite.META[kk_]["years"][jj]) for kk_, jj in pool], g, g_t,
                                                  drv, hold, ne, cfgm)
        Pp, Pt, gt_, rsp, opts = P_pool, feat(g_t), get, resp, {}
        if mb is not None:
            Pp, Pt, opts, src = mb["P"], mb["P_t"], mb["opts"], mb["src"]
            if len(src) > len(pool):
                gt_ = lambda i, _s=src: get(int(_s[i]))
            if mb["slow"] is not None:                 # slow predictor: response on the other columns + extra slope
                rsp = Response().fit(mean, logsd, Pp[:len(pool), :mb["slow"]["n_resp"]])
                rsp.fit_extra(mean, mb["slow"]["e"][:len(pool)], mb["slow"]["w"])
                print(f"   slow predictor: sd over pool {mb['slow']['e'][:len(pool)].std():.4f} K, usable {rsp.extra_ok}")
            elif Pp.shape[1] > 1:
                rsp = Response().fit(mean, logsd, Pp[:len(pool)])
        if "sdw" in o or "sdc" in o:               # build v9: half-year strength of the spread change
            if rsp is resp:
                rsp = Response().fit(mean, logsd, Pp[:len(pool)])
            rsp.set_halfyear(float(o.get("sdw", 1)), float(o.get("sdc", 1)))
            print(f"   half-year strength warm {o.get('sdw', 1)} cold {o.get('sdc', 1)}; share of cells with Jul warm "
                  f"{rsp.warm_m[6].mean():.3f}")
        qd = float(o.get("qdm", 0))
        if qd:
            qarr = np.stack([pr_quantiles(get(i)["pr"]).numpy() for i in range(len(pool))])
            if rsp is resp:
                rsp = Response().fit(mean, logsd, Pp[:len(pool)])
            rsp.fit_quantiles(qarr)
            opts = dict(opts, qdm=qd)
        for kind, kk in ([("both", k)] if kp == k else [("T", k), ("P", kp)]):
            if mb is None:
                picks = nearest_picks(g, g_t, kk, sy, same)
            else:
                picks = nearest_picks(Pp[:, 0], Pt[:, 0], kk, mb["same"], same, cfgm["wscale"], cfgm["wcand"], mb["exclude"],
                                      **(mb["sel"] or {}))
                if mb["sel"] is not None:
                    p0 = nearest_picks(Pp[:, 0], Pt[:, 0], kk, mb["same"], same, cfgm["wscale"], cfgm["wcand"], mb["exclude"])
                    plist = [(kk_, jj, lite.META[kk_]["years"][jj]) for kk_, jj in pool]
                    print_pick_table(pick_table(plist, mb["src"], picks, mb["sel"]["x2_pool"], mb["sel"]["x2_tgt"],
                                                Pp[:, 0], Pt[:, 0], p0), f"so2sel {cfgm['so2_sel']} ")
            if cheat:                                # the kk nearest years in time of the held-out run itself, never the same year
                oj = np.array([pool[i][1] for i in own])
                picks = np.stack([np.array(own)[np.argsort(np.abs(oj - y) + 1000 * (oj == y), kind="stable")[:kk]] for y in range(86)])
            center = rsp.centring(mean, Pp, picks, cfgm["center"], None if mb is None else mb["src"])                 if (cfgm["center"] and kind != "P") else None
            r = emulate(gt_, Pp, Pt, picks, rsp, thr, batch=16, spread=spread, amp=amp, kind=kind,
                        pr_clip=float(o.get("pr_clip", 0.7)), asym=bool(int(o.get("asym", 0))), center=center, **opts)
            pred = r if pred is None else pred + r
        np.save(f"cache/pred_lite_{hold}_{o.get('tag', 'x')}.npy", pred.astype(np.float32))
        tot, per = sc.score(tr, pred)
        lt, _ = sc.score(tr[late], pred[late])
        print(f"{o.get('tag', '')} hold={hold} K={k:3d}: nNSE={tot:.5f} late={lt:.5f}  "
              + " ".join(f"{c}={p:.3f}" for c, p in zip(COLS, per)) + f"  ({time.time() - t0:.0f}s)", flush=True)
