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
 cpr=0.5 [cprctl=1] : build v13 (A18), rain centring (log domain, clamp 0.5); cprctl: control, corrections of the years reversed
 cprconst=1 : build v14 (A26), with cpr: rain correction replaced by its mean over the 86 target years
 cprctl=2   : build v14 (A26), with cpr: control, correction shifted by half the globe in longitude (lite: 9 cells)
 csd=0.5    : build v13 (A19), spread centring of the temperatures (clamp 0.3; spread=1 only)
 qmonth=1   : build v13 (A20), rain quantiles in twelve month blocks (with qdm)
 qbox=1     : build v13 (A20), relative box smoothing of the rain quantile slopes (code check only on lite)
 donor=m,dmin,dmax,tol [donorctl=1] : build v15 (A29), rain realizations borrowed from up to m cells at grid distance
              [dmin, dmax] with rain-climate distance below tol (needs qdm); donorctl: donors around the column shifted
              by half the globe (control). Rain path only; logs the donor table, the pass time and donor - own
 tilt=1     : build v17 (A39), balanced pick window: the K templates consecutive in level order whose mean level is
              closest to the target, instead of the K nearest (temperature, rain and band picks); prints the mean signed
              gap (template - target) by period with and without it. Not combined with wscale / so2sel
 sclip=0.2  : build v17 (A40), slope per K of level of the fitted monthly log spread of the temperatures clipped to
              [-sclip, sclip] (value at the pool's mean level unchanged); prints the share of cell-months clipped
 qeps=0.05  : build v18 (A43), floor eps of the rain quantile mapping (fit_quantiles; with qdm; default 0.1)
 tasder=1   : build v18 (A44), mapped tas = template tas + mean of the mapped tasmax and tasmin changes (only GSL reads tas)
 srcfx=0.5 [srcfx_pl=1] : build v18 (A45), per cell, month and temperature, shrink x (mean fit residual of hist pool years
              minus that of SSP pool years in the shared level band) subtracted from the mapped temperatures of hist
              templates; srcfx_pl: placebo, odd minus even calendar years of the SSP years in the band, applied to
              odd-year SSP templates. Prints the band, the year counts and the mean |offset| (all cells and land)
 placebo=<seed> : build v9 (B1), the sulphur series of the active route (so2 and/or so2sel) replaced by a smooth random
              series (shared 1850-2014, own continuation per scenario), scaled to the real series' sd over the pool
"""
import sys; sys.path.insert(0, "src")
import time
from collections import Counter
import numpy as np, torch
import lite
from core import VARS, Response, donor_diag_log, donor_log, donor_table, emulate, monthly_stats, nearest_picks, pr_quantiles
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
TK = dict(tilt=int(o["tilt"])) if int(o.get("tilt", 0)) else {}      # build v17 (A39); absent / 0 = off
SCLIP = float(o.get("sclip", 0))                                     # build v17 (A40); absent / 0 = off
TASDER = bool(int(o.get("tasder", 0)))                               # build v18 (A44); absent / 0 = off
SRCFX, SRCFX_PL = float(o.get("srcfx", 0)), bool(int(o.get("srcfx_pl", 0)))   # build v18 (A45); absent / 0 = off
torch.set_num_threads(4)

# build v10 (IDEAS A7): template choice per latitude band. bands=N [bandw=5] [bandmap=0|1] [bandperm=1]
NB, BW = int(o.get("bands", 0)), int(o.get("bandw", 5))
BANDMAP, BANDPERM = bool(int(o.get("bandmap", 0))), bool(int(o.get("bandperm", 0)))


def band_rows(w, n):
    """Split the rows (weights w, south to north) into n contiguous groups of whole rows whose areas are as
    equal as whole rows allow (least squares against total/n; exact search, the grid has 12 rows)."""
    m, tgt = len(w), w.sum() / n
    cs = np.concatenate([[0.0], np.cumsum(w)])
    best = {(0, 0): (0.0, [])}
    for k in range(1, n + 1):
        for e in range(k, m - (n - k) + 1):
            cand = [(best[(s, k - 1)][0] + (cs[e] - cs[s] - tgt) ** 2, best[(s, k - 1)][1] + [e])
                    for s in range(k - 1, e) if (s, k - 1) in best]
            best[(e, k)] = min(cand, key=lambda t: t[0])
    cuts = [0] + best[(m, n)][1]
    return [np.arange(cuts[i], cuts[i + 1]) for i in range(n)]


if NB:
    _lat, _nlon = np.array(lite.META["lat"]), len(lite.META["lon"])
    _cw_row = np.cos(np.deg2rad(_lat))
    BROWS = band_rows(_cw_row, NB)
    CW = np.repeat(_cw_row, _nlon)                                       # cell weights, cells ordered lat-major
    BCELLS = [np.concatenate([np.arange(r * _nlon, (r + 1) * _nlon) for r in rr]) for rr in BROWS]
    for b, rr in enumerate(BROWS):
        print(f"   band {b}: rows {rr.tolist()} lat {_lat[rr[0]]:.1f}..{_lat[rr[-1]]:.1f}  area share "
              f"{CW[BCELLS[b]].sum() / CW.sum():.4f}  cells {len(BCELLS[b])}")
    print(f"   bands={NB} bandw={BW} bandmap={int(BANDMAP)} bandperm={int(BANDPERM)}", flush=True)
_ann: dict = {}


def _annual(key):
    """(n_years, N) annual-mean tas of a lite run part (first ndays days of each year), float64."""
    if key not in _ann:
        a = lite.arrays(key)["tas"].numpy()
        _ann[key] = np.stack([a[j, :nd].astype(np.float64).mean(0) for j, nd in enumerate(lite.META[key]["ndays"])])
    return _ann[key]


def band_levels(pool, g, train, drv, hold):
    """Band level L_b of every pool year = its global template level g + the band's regional state r_b.
    r_b: annual band-mean tas regressed over the pool years on the global-mean tas of the same lite field
    (intercept, slope s_b); the residual along the continuous run hist -> key, running mean of BW years,
    divided by s_b. (Regressing on the global annual mean, not on the template level, makes r_b exactly 0
    for one band; sd_lvl reports the plan's literal form, regression on the template level, as a diagnostic.)"""
    runs = {}
    for kk in sorted({(train[0] if k == "hist" else k) for k, _ in pool}):
        A = np.concatenate([_annual("hist"), _annual(kk)])                       # (251, N)
        runs[kk] = dict(G=A @ CW / CW.sum(), B=[A[:, bc] @ CW[bc] / CW[bc].sum() for bc in BCELLS],
                        TL=drv.template_level(kk, int(o.get("gearly", 0)), int(o.get("tlevel", 0)), float(o.get("tlw", 1))))
    idx = [((train[0] if k == "hist" else k), j if k == "hist" else 165 + j) for k, j in pool]
    xg = np.array([runs[a]["G"][t] for a, t in idx])
    xl = np.array([runs[a]["TL"][t] for a, t in idx])
    r_pool, stats = [], []
    for b in range(NB):
        y = np.array([runs[a]["B"][b][t] for a, t in idx])
        out = []
        for x, key in ((xg, "G"), (xl, "TL")):
            c0, s = np.linalg.lstsq(np.stack([np.ones(len(x)), x], 1), y, rcond=None)[0]
            rr = {a: running(runs[a]["B"][b] - c0 - s * runs[a][key], BW) / s for a in runs}
            out.append((s, np.array([rr[a][t] for a, t in idx])))
        r_pool.append(out[0][1])
        stats.append(dict(s=out[0][0], sd=out[0][1].std(), sd_lvl=out[1][1].std(), mx=np.abs(out[0][1]).max()))
    use = [r_pool[(b + 1) % NB] for b in range(NB)] if BANDPERM else r_pool
    return [g + u for u in use], stats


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
AMODE = o.get("amode", "")
if AMODE:                                        # 12b: spread factor on the within-month part only (monthly anomaly kept as it is)
    import core as _core
    _orig_apply = _core.Response.apply
    _MM = torch.as_tensor(_core.month_matrix(), dtype=torch.float32)
    _SEG = [np.flatnonzero(_core.MONTH == k) for k in range(12)]

    def _apply(self, x, Pi, Py, D=365, spread=True, **kw):
        out = _orig_apply(self, x, Pi, Py, D, spread=spread, **kw)
        if not spread or kw.get("kind", "both") == "P":
            return out
        for v in _core.TEMPS:
            if v not in self.logsd:
                continue
            f = torch.exp(self.delta(self.logsd[v], Py, Pi, kw.get("pw_sd")))
            mu_i = self.level(self.mean[v], Pi)
            mi = _MM @ torch.stack([x[v][s_[0]:s_[-1] + 1].mean(0) for s_ in _SEG])
            out[v] = out[v] - ((mi - mu_i) * (f - 1.0))[:D]
        return out
    _core.Response.apply = _apply
    print("   amode split", flush=True)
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
    if NB:                                         # build v10: regional state of each pool year per latitude band
        bandL, band_r = band_levels(pool, g, train, drv, hold)
    get = lambda i: {v: lite.arrays(pool[i][0])[v][pool[i][1]] for v in VARS}
    mean, logsd = monthly_stats(get, len(pool))
    SDMODE = o.get("sdmode", "")
    if SDMODE:                                   # 12b: spread measured on what apply() scales: x - fitted daily level
        from core import MONTH
        _r0 = Response().fit(mean, logsd, g[:, None])
        _seg = [np.flatnonzero(MONTH == m) for m in range(12)]
        _new = {k: np.empty_like(v) for k, v in logsd.items()}
        _frac = []
        for i in range(len(pool)):
            xi = get(i)
            for v in ("tas", "tasmax", "tasmin"):
                mu = _r0.level(_r0.mean[v], g[i:i+1, None][0])
                dev = xi[v] - mu
                for m, s_ in enumerate(_seg):
                    d = dev[s_[0]:s_[-1] + 1]
                    if SDMODE == "resid":
                        val = torch.sqrt((d ** 2).mean(0))
                    elif SDMODE == "within":      # std about the month's own mean of the residual (drift removed, monthly anomaly removed)
                        val = d.std(0)
                    _new[v][i, m] = torch.log(val.clamp(min=1e-2)).numpy()
        for v in ("tas", "tasmax", "tasmin"):
            logsd[v] = _new[v]
        print("   sdmode", SDMODE, flush=True)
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
            qmo = bool(int(o.get("qmonth", 0)))        # build v13: twelve month blocks
            qarr = np.stack([pr_quantiles(get(i)["pr"], month=qmo).numpy() for i in range(len(pool))])
            if rsp is resp:
                rsp = Response().fit(mean, logsd, Pp[:len(pool)])
            if "fith" in o:                            # A33 (research key): level-weighted fit, weight by distance to the target's level range
                _g, _lo, _hi = np.asarray(Pp[:len(pool), 0], np.float64), float(np.min(Pt[:, 0])), float(np.max(Pt[:, 0]))
                _d = np.clip(_lo - _g, 0, None) + np.clip(_g - _hi, 0, None)
                _w = np.exp(-0.5 * (_d / float(o["fith"])) ** 2)
                rsp = Response().fit(mean, logsd, Pp[:len(pool)], weights=_w)
                print(f"   level-weighted fit h={o['fith']}: target range {_lo:.2f}..{_hi:.2f}, pool {_g.min():.2f}..{_g.max():.2f}, "
                      f"effective years {(_w.sum() ** 2 / (_w ** 2).sum()):.0f} of {len(_w)}, weight below 0.5: {(_w < 0.5).sum()}")
            qb = int(o.get("qbox", 0))                 # build v13: relative smoothing of the quantile slopes (code check only)
            _nla, _nlo = len(lite.META["lat"]), len(lite.META["lon"])
            _qk = dict(eps=float(o["qeps"])) if "qeps" in o else {}          # build v18 (A43): rain quantile floor
            rsp.fit_quantiles(qarr, box=qb, grid=(np.arange(_nla * _nlo), _nla, _nlo) if qb else None, **_qk)
            if _qk:
                print(f"   rain quantile floor qeps={rsp.q_eps}", flush=True)
            opts = dict(opts, qdm=qd)
        if SCLIP:                                      # build v17 (A40): clip of the log-spread slope (not with bands)
            assert not NB, "sclip is not combined with bands"
            if rsp is resp:
                rsp = Response().fit(mean, logsd, Pp[:len(pool)])
            _sh = rsp.clip_spread_slope(SCLIP)
            print(f"   spread slope clip {SCLIP}: share of cell-months clipped "
                  + " ".join(f"{v}={_sh[v]:.4f}" for v in ("tas", "tasmax", "tasmin")), flush=True)
        if TASDER:                                     # build v18 (A44): tas derived from the mapped tasmax and tasmin
            assert not NB, "tasder is not combined with bands"
            if rsp is resp:
                rsp = Response().fit(mean, logsd, Pp[:len(pool)])
            rsp.set_tas_derived(True)
            print("   tasder: mapped tas = template tas + mean of the tasmax and tasmin changes", flush=True)
        sfx = {}
        if SRCFX:                                      # build v18 (A45): source offset of the hist templates
            assert not NB, "srcfx is not combined with bands"
            if rsp is resp:
                rsp = Response().fit(mean, logsd, Pp[:len(pool)])
            _fh = np.array([kk_ == "hist" for kk_, _ in pool])
            _yr = np.array([lite.META[kk_]["years"][jj] for kk_, jj in pool])
            _fa, _fb = ((~_fh) & (_yr % 2 == 1), (~_fh) & (_yr % 2 == 0)) if SRCFX_PL else (_fh, ~_fh)
            _nr = rsp.P0.shape[0]
            _dg = rsp.source_offset(mean, Pp[:len(pool), :_nr], _fa, _fb, SRCFX, sel=(_fh, ~_fh))
            _src = np.arange(len(pool)) if mb is None else np.asarray(mb["src"])
            sfx = dict(srcfx=_fa[_src])
            _land = sc.W.sum(0) > 0
            print(f"   srcfx {SRCFX}{' placebo (odd - even SSP years)' if SRCFX_PL else ''}: band {_dg['band'][0]:.3f}.."
                  f"{_dg['band'][1]:.3f} K, years in band {_dg['n_a']} / {_dg['n_b']}"
                  + (" WARNING: fewer than 5 on a side, offset 0" if _dg["warn"] else "")
                  + "; mean |offset| all / land " + " ".join(f"{v}={_dg['mean_abs'][v]:.4f}/{np.abs(_dg['off_m'][v][:, _land]).mean():.4f}"
                                                              for v in ("tas", "tasmax", "tasmin"))
                  + f"; flagged templates {int(sfx['srcfx'].sum())} of {len(sfx['srcfx'])}", flush=True)
        cpr_f, csd_f = float(o.get("cpr", 0)), float(o.get("csd", 0))      # build v13: rain / spread centring fractions
        cprctl = int(o.get("cprctl", 0))               # 1: years reversed (v13); 2: half-globe longitude shift (v14)
        cprconst = bool(int(o.get("cprconst", 0)))     # build v14 (A26): time-constant rain correction
        _lgrid = (np.arange(len(lite.META["lat"]) * len(lite.META["lon"])), len(lite.META["lat"]), len(lite.META["lon"]))
        for kind, kk in ([("both", k)] if kp == k else [("T", k), ("P", kp)]):
            if mb is None:
                picks = nearest_picks(g, g_t, kk, sy, same, **TK)
            else:
                picks = nearest_picks(Pp[:, 0], Pt[:, 0], kk, mb["same"], same, cfgm["wscale"], cfgm["wcand"], mb["exclude"],
                                      **(mb["sel"] or {}), **TK)
                if TK:                                   # build v17: signed gap by period, plain / tilt
                    p0 = nearest_picks(Pp[:, 0], Pt[:, 0], kk, mb["same"], same, cfgm["wscale"], cfgm["wcand"], mb["exclude"],
                                       **(mb["sel"] or {}))
                    print(f"   {kind} tilt: mean signed gap (template - target) by period, plain / tilt: "
                          + pipeline.gap_by_period(Pp[:, 0], Pt[:, 0], p0, picks), flush=True)
                if mb["sel"] is not None:
                    p0 = nearest_picks(Pp[:, 0], Pt[:, 0], kk, mb["same"], same, cfgm["wscale"], cfgm["wcand"], mb["exclude"])
                    plist = [(kk_, jj, lite.META[kk_]["years"][jj]) for kk_, jj in pool]
                    print_pick_table(pick_table(plist, mb["src"], picks, mb["sel"]["x2_pool"], mb["sel"]["x2_tgt"],
                                                Pp[:, 0], Pt[:, 0], p0), f"so2sel {cfgm['so2_sel']} ")
            if cheat:                                # the kk nearest years in time of the held-out run itself, never the same year
                oj = np.array([pool[i][1] for i in own])
                picks = np.stack([np.array(own)[np.argsort(np.abs(oj - y) + 1000 * (oj == y), kind="stable")[:kk]] for y in range(86)])
            if NB:                                   # build v10: picks (and optionally the pool predictor) per latitude band
                assert mb is not None and rsp is resp and len(mb["src"]) == len(pool) and Pp.shape[1] == 1 and not cheat
                r = np.zeros((86, 15, thr["tx90"].shape[1]), np.float64)
                for b, bc in enumerate(BCELLS):
                    pk = nearest_picks(bandL[b], Pt[:, 0], kk, mb["same"], same, cfgm["wscale"], cfgm["wcand"], mb["exclude"], **TK)
                    Ppb = bandL[b][:, None] if BANDMAP else Pp
                    rb_ = Response().fit(mean, logsd, P_pool, smooth=sm, cells=bc)
                    cb = rb_.centring(mean, Ppb, pk, cfgm["center"], mb["src"], cells=bc)                         if (cfgm["center"] and kind != "P") else None
                    gb = lambda i, _bc=bc: {v: a[:, _bc] for v, a in gt_(i).items()}
                    r[:, :, bc] = emulate(gb, Ppb, Pt, pk, rb_, {kt: tv[:, bc] for kt, tv in thr.items()}, batch=16,
                                          spread=spread, amp=amp, kind=kind, pr_clip=float(o.get("pr_clip", 0.7)),
                                          asym=bool(int(o.get("asym", 0))), center=cb, **opts)
                    dif = np.mean([1.0 - sum((Counter(pk[y].tolist()) & Counter(picks[y].tolist())).values()) / kk
                                   for y in range(len(pk))])
                    print(f"   band {b}: slope s_b {band_r[b]['s']:.4f}  sd r_b over pool {band_r[b]['sd']:.4f}  "
                          f"max|r_b| {band_r[b]['mx']:.2e}  sd r_b(on level) {band_r[b]['sd_lvl']:.4f}  share of picks != global {dif:.3f}", flush=True)
            else:
                dk = {}
                if "donor" in o and kind != "T":               # build v15 (A29): rain donors (needs qdm)
                    if not qd:
                        raise ValueError("donor needs qdm")
                    dm_, dmin_, dmax_, dtol_ = o["donor"].split(",")
                    dctl = bool(int(o.get("donorctl", 0)))
                    dtab = donor_table(rsp.q[0].numpy(), _lgrid[0], _lgrid[1], _lgrid[2], lite.META["lat"], int(dm_),
                                       float(dmin_), float(dmax_), float(dtol_), ctl=dctl, eps=rsp.q_eps)
                    print(donor_log(dtab, f"   {'(control: half-globe shift) ' if dctl else ''}"), flush=True)
                    dk = dict(donor=dtab)
                t_pass = time.time()
                center = rsp.centring(mean, Pp, picks, cfgm["center"], None if mb is None else mb["src"])                 if (cfgm["center"] and kind != "P") else None
                v13 = {}
                if csd_f and kind != "P" and spread:
                    v13["center_sd"] = rsp.centring_sd(logsd, Pp, picks, csd_f, None if mb is None else mb["src"])
                    print(f"   spread centring {csd_f}: |c| mean {np.mean([c.abs().mean().item() for c in v13['center_sd'].values()]):.4f}"
                          f" at clamp {np.mean([(c.abs() >= 0.3 - 1e-6).float().mean().item() for c in v13['center_sd'].values()]):.4f}")
                if cpr_f and kind != "T":
                    v13["center_pr"] = rsp.centring_pr(mean, Pp, picks, cpr_f, None if mb is None else mb["src"],
                                                       reverse=(cprctl == 1), const=cprconst, shift=(cprctl == 2), grid=_lgrid)
                    print(f"   rain centring {cpr_f}{' control' if cprctl == 1 else ''}{' lon-shift control' if cprctl == 2 else ''}"
                          f"{' const' if cprconst else ''}: |c| mean {v13['center_pr'].abs().mean().item():.4f}"
                          f" at clamp {(v13['center_pr'].abs() >= 0.5 - 1e-6).float().mean().item():.4f}")
                r = emulate(gt_, Pp, Pt, picks, rsp, thr, batch=16, spread=spread, amp=amp, kind=kind,
                            pr_clip=float(o.get("pr_clip", 0.7)), asym=bool(int(o.get("asym", 0))), center=center, **v13, **dk,
                            **sfx, **opts)
                print(f"   pass {kind}: {time.time() - t_pass:.0f}s", flush=True)
                if dk:
                    print(donor_diag_log(dk["donor"]["diag"], "   "), flush=True)
            pred = r if pred is None else pred + r
        np.save(f"research_notes/divergence_pass_12b/pred_lite_{hold}_{o.get('tag', 'x')}.npy", pred.astype(np.float32))
        tot, per = sc.score(tr, pred)
        lt, _ = sc.score(tr[late], pred[late])
        print(f"{o.get('tag', '')} hold={hold} K={k:3d}: nNSE={tot:.5f} late={lt:.5f}  "
              + " ".join(f"{c}={p:.3f}" for c, p in zip(COLS, per)) + f"  ({time.time() - t0:.0f}s)", flush=True)
