"""Hold-out runs and test builds on the packed stores (full resolution on Kaggle; a lite-built store locally)."""
from __future__ import annotations

import time

import numpy as np
import torch

from core import (SAT_SIDES, VARS, Response, donor_diag_log, donor_log, donor_table, emulate_tm, monthly_stats,
                  nearest_picks, sat_mask, sat_rates, truth_indices)
from driver import SSPS, Driver
from fastidx import COLS

T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:7.0f}s]", *a, flush=True)


def mem():
    """Host and GPU memory in GB, for the logs (GPU kernels stalled once when a second hold-out ran in one session)."""
    try:
        import psutil
        vm = psutil.virtual_memory()
        s = f"ram used {vm.used / 2**30:.1f} of {vm.total / 2**30:.1f} GB, rss {psutil.Process().memory_info().rss / 2**30:.1f}"
    except Exception:
        s = "ram ?"
    if torch.cuda.is_available():
        s += f", gpu {torch.cuda.memory_allocated() / 2**30:.1f} alloc / {torch.cuda.memory_reserved() / 2**30:.1f} reserved"
    return s


HIST_KEYS = ("hist", "hist0", "hist1")                  # store keys of the historical run (build v16: hist0 = 1850-1931,
                                                        # hist1 = 1932-1960, store part C; hist = 1961-2014)


def is_hist(key) -> bool:
    return key in HIST_KEYS


def hist_keys(store, hist_from=None):
    """Store keys of the historical run in the pool, in time order. hist_from (build v16, cfg; None or 1961 = present
    pool, hist from 1961): below 1961 also the years >= hist_from of hist0 and hist1 (store part C)."""
    if hist_from is None or int(hist_from) == 1961:
        return ["hist"]
    if int(hist_from) > 1961:
        raise ValueError(f"hist_from={hist_from}: only values <= 1961 are implemented")
    miss = [k for k in ("hist0", "hist1") if k not in store.keys]
    if miss:
        raise ValueError(f"hist_from={hist_from} needs the store keys {miss} (store part C)")
    return ["hist0", "hist1", "hist"]


def make_pool(store, keys, part, drv, train_ssps, early=5, window=5, hist_from=None):
    """Template years (365-day years only) with their warming level (Driver.template_level). hist_from (build v16):
    years of hist0 / hist1 before it are left out (None = all years of the keys given)."""
    pool, g = [], []
    for key in keys:
        gg = drv.template_level(train_ssps[0] if is_hist(key) else key, early, window)   # 1850..2100
        for j, y, nd in store.years(key, part):
            if nd == 365 and (hist_from is None or key not in ("hist0", "hist1") or y >= int(hist_from)):
                pool.append((key, j, y)); g.append(gg[y - 1850])
    return pool, np.array(g)


def prepare(store, drv, train_ssps, part, cells, early=5, window=5, qdm=False, qmonth=None, hist_from=None):
    """Template pool, warming levels and monthly statistics. Statistics are taken on ALL cells of the
    part (one pass over the store), so that fitted parameters can be smoothed in space before a subset
    of cells (cells) is emulated. qmonth (build v13): None = season quantiles only (old path); 'month' =
    month quantiles only; 'both' = season and month quantiles (variants that differ in qmonth).
    hist_from (build v16, cfg hist_from; None = 1961 = present pool): first historical year of the pool."""
    hk = hist_keys(store, hist_from)
    pool, g = make_pool(store, hk + list(train_ssps), part, drv, train_ssps, early, window, hist_from)
    if hk != ["hist"]:
        hy = [y for k, j, y in pool if is_hist(k)]
        log(f"   {part} pool from hist_from={hist_from}: {len(pool)} years, hist {len(hy)} ({min(hy)}-{max(hy)}; "
            + ", ".join(f"{k} {sum(1 for kk, _, _ in pool if kk == k)}" for k in hk)
            + f"), left out (364-day) " + ", ".join(f"{k} {[y for _, y, nd in store.years(k, part) if nd != 365]}" for k in hk))
    full = lambda i: store.get(pool[i][0], pool[i][1], part, None)
    quant = None
    if qdm:
        quant = {} if qmonth is None else dict(season=(qmonth == "both"), month=True)
    mean, logsd, tails = monthly_stats(full, len(pool), with_tails=True, progress=lambda a, b: log(f"   stats {a}/{b}"),
                                       quant=quant)
    if cells is not None:
        tails = tails[:, :, torch.as_tensor(cells, device=tails.device)]
    get = lambda i: store.get(pool[i][0], pool[i][1], part, cells)
    index = store.land_index if part == "land" else store.ocean_index
    return dict(pool=pool, g=g, get=get, mean=mean, logsd=logsd, tails=tails, part=part, early=early, cells=cells,
                grid=(index, len(store.lat), len(store.lon)), quant=(quant or {}).get("q"), quant12=(quant or {}).get("q12"))


def qmonth_mode(cfgs):
    """prepare()'s qmonth argument for a list of cfgs (base and variants) that use qdm."""
    qs = {bool(c.get("qmonth")) for c in cfgs if c.get("qdm")}
    return None if True not in qs else ("both" if False in qs else "month")


def sulphur_series(route, drv, key, tau):
    """(251,) sulphur series of run hist -> key for a route: 'reg' = the driver's fast sulphur term (Driver.so2_fast,
    regression predictor so2), 'sel' = log sulphur (driver.log_so2, second template-choice coordinate so2_sel).
    Module-level so research scripts can substitute a placebo; submissions use it as is."""
    if route == "reg":
        return drv.so2_fast(key, tau)
    from driver import log_so2
    return log_so2(key, tau)


def members(pool, g, g_t, drv, target_key, early, cfg):
    """Predictor rows of the (possibly extended) template pool and of the target years, shared by the
    lite CV and the native runs. pool: [(key, j, year)], g: template levels, g_t: target levels (Y,).
    Returns dict(P (n_ext, p), P_t (Y, p), src (n_ext,) pool row of each entry, same, exclude, opts)."""
    n = len(pool)
    gx, src = list(g), list(range(n))
    sf = cfg.get("same_frac", ())
    same = [[i for i, (k, j, y) in enumerate(pool) if not is_hist(k) and y == 2015 + m] for m in range(len(sf))]
    exclude = []
    if sf and cfg.get("same_lvl", "level") == "fit":     # same-year templates keep their weather: level = forced fit + early anomaly
        for m, ids in enumerate(same):
            new = []
            for i in ids:
                k, j, y = pool[i]
                new.append(len(gx)); exclude.append(len(gx))
                gx.append(drv.level(k, early)[y - 1850]); src.append(i)
            same[m] = new
    gx, src = np.array(gx), np.array(src)
    P, P_t = gx[:, None], g_t[:, None]
    opts = {}
    w = cfg.get("so2", 0.0)
    if w:                                                # fast sulphur predictor, orthogonal to the warming level over the pool
        tau = cfg.get("so2_tau", 2.0)
        ser = {k: sulphur_series("reg", drv, k, tau) for k in {("ssp126" if is_hist(k) else k) for k, _, _ in pool}}
        e = np.array([ser["ssp126" if is_hist(k) else k][y - 1850] for k, j, y in (pool[i] for i in src)])
        A = np.stack([np.ones(len(gx)), gx], 1)
        bb = np.linalg.lstsq(A[:n], e[:n], rcond=None)[0]
        e_t = sulphur_series("reg", drv, target_key, tau)[165:]
        P = np.stack([gx, e - A @ bb], 1)
        P_t = np.stack([g_t, e_t - np.stack([np.ones(len(g_t)), g_t], 1) @ bb], 1)
        opts = dict(pw=(1.0, w), pw_sd=(1.0, 0.0))
    slow = None
    ws = cfg.get("slow", 0.0)
    if ws:                                               # build v8: slow part of the warming (Driver.fast_slow), orthogonal to the
        split = cfg.get("slow_split", 10.0)              # warming level over the pool; an extra trailing column of P / P_t that
        ser = {k: drv.fast_slow(k, split)[:, 1] for k in {("ssp126" if is_hist(k) else k) for k, _, _ in pool}}
        s = np.array([ser["ssp126" if is_hist(k) else k][y - 1850] for k, j, y in (pool[i] for i in src)])
        A = np.stack([np.ones(len(gx)), gx], 1)          # acts only on the temperature mean shift (Response.fit_extra)
        bb = np.linalg.lstsq(A[:n], s[:n], rcond=None)[0]
        s_t = drv.fast_slow(target_key, split)[165:, 1] - np.stack([np.ones(len(g_t)), g_t], 1) @ bb
        slow = dict(w=float(ws), e=s - A @ bb, n_resp=P.shape[1])
        P = np.concatenate([P, slow["e"][:, None]], 1)
        P_t = np.concatenate([P_t, s_t[:, None]], 1)
    sel = None
    sc = cfg.get("so2_sel", 0.0)
    if sc:                                               # build v9: template choice by level and log sulphur (no regression)
        tau = cfg.get("so2_tau", 2.0)
        ser = {k: sulphur_series("sel", drv, k, tau) for k in {("ssp126" if is_hist(k) else k) for k, _, _ in pool}}
        x2 = np.array([ser["ssp126" if is_hist(k) else k][y - 1850] for k, j, y in (pool[i] for i in src)])
        x2_t = sulphur_series("sel", drv, target_key, tau)[165:]
        sel = dict(x2_pool=x2, x2_tgt=x2_t, x2_scale=float(sc))
    return dict(P=P, P_t=P_t, src=src, same=same, exclude=exclude, opts=opts, slow=slow, sel=sel)


def pick_table(pool, src, picks, x2_pool, x2_tgt, g_pool, g_tgt, picks0=None, years0=2015):
    """Build v9 diagnostic rows per period (2015-44, 2045-72, 2073-2100): share of members by source run, mean
    |level difference|, mean |log-sulphur difference|, distinct templates, share of members that differ from
    picks0 (the level-only picks; compared as multisets per target year)."""
    keys = np.array([("hist" if is_hist(pool[int(s)][0]) else pool[int(s)][0]) for s in src])   # v16: hist0/hist1 count as hist
    rows = []
    for name, a, b in (("2015-44", 0, 30), ("2045-72", 30, 58), ("2073-2100", 58, 86)):
        pk = picks[a:b]
        kk = keys[pk]
        share = {k: float((kk == k).mean()) for k in ("hist", "ssp126", "ssp370", "ssp585")}
        dg = float(np.abs(g_pool[pk] - g_tgt[a:b, None]).mean())
        dx = float(np.abs(x2_pool[pk] - x2_tgt[a:b, None]).mean())
        distinct = len(np.unique(src[pk]))
        ch = np.nan
        if picks0 is not None:
            diff = 0
            for y in range(a, b):
                u0, c0 = np.unique(picks0[y], return_counts=True)
                u1, c1 = np.unique(picks[y], return_counts=True)
                d0 = dict(zip(u0, c0))
                diff += sum(max(c - d0.get(u, 0), 0) for u, c in zip(u1, c1))
            ch = diff / pk.size
        rows.append(dict(period=name, share=share, dg=dg, dx=dx, distinct=distinct, changed=ch))
    return rows


def gap_by_period(g_pool, g_tgt, picks0, picks1) -> str:
    """Build v17 (A39) diagnostic: mean signed level gap (template - target) per period (2015-44, 2045-72, 2073-2100)
    of two pick tables, 'plain / tilt' in K."""
    g_pool, g_tgt = np.asarray(g_pool, np.float64), np.asarray(g_tgt, np.float64)
    out = []
    for name, a, b in (("2015-44", 0, 30), ("2045-72", 30, 58), ("2073-2100", 58, 86)):
        d = [float((g_pool[p[a:b]] - g_tgt[a:b, None]).mean()) for p in (picks0, picks1)]
        out.append(f"{name} {d[0]:+.3f} / {d[1]:+.3f}")
    return ", ".join(out)


def print_pick_table(rows, head=""):
    for r in rows:
        s = r["share"]
        log(f"   {head}{r['period']}: hist {s['hist']:.2f} 126 {s['ssp126']:.2f} 370 {s['ssp370']:.2f} 585 {s['ssp585']:.2f}"
            f" | |dg| {r['dg']:.3f} K | |dlnSO2| {r['dx']:.3f} | distinct {r['distinct']} | changed {r['changed']:.2f}")


LAST_SAT: dict = {}                                     # rates, masks and edit counters of the last run per part (checks)


def sat_setup(get, P, P_t, picks, resp, center, sc, part, kw, center_sd=None, srcfx=None):
    """Build v12 (plans/BUILD_v12_saturated.md): first pass over every sc['stride']-th member column of picks
    (default 4) for the rates of the five daily statistics, then the masks of qualifying cells. sc: limits per side
    (gsl, su, tr, fd, id; mean days per member-year) and optionally stride."""
    stride = int(sc.get("stride", 4))
    t0 = time.time()
    sub = picks[:, ::stride]
    opt = {k: kw[k] for k in ("spread", "amp", "asym", "pw", "pw_sd") if k in kw}
    rates = sat_rates(get, P, P_t, sub, resp, batch=kw.get("batch", 4), center=center, center_sd=center_sd, srcfx=srcfx, **opt)
    mask = sat_mask(rates, sc)
    q = mask.sum(1)
    nz = (mask & (rates > 0)).sum(1)
    log(f"   {part} sat rates: {sub.shape[1]} of {picks.shape[1]} members (stride {stride}), {time.time() - t0:.0f}s; "
        "qualifying cells (with r > 0) " + " ".join(f"{s}<={sc.get(s, '-')}: {int(a)} ({int(b)})"
                                                     for s, a, b in zip(SAT_SIDES, q, nz)) + f" of {mask.shape[1]}")
    dev = next(iter(resp.mean.values())).device
    return dict(mask=torch.as_tensor(mask, device=dev), stats={}, rates=rates)


def run(ctx, store, drv, target_key, thr, cfg):
    """Mean indices (86, 15, N) of the emulator for target_key from a prepared pool.
    cfg: K (temperature members), K_pr (precipitation members, default K), spread, asym, amp, pr_clip,
    smooth (dict box, season, what), same_frac, same_lvl ('level' | 'fit'), wscale / wcand (distance-
    weighted repeats), center (pool-centring fraction), so2 / so2_tau (fast sulphur predictor weight),
    slow / slow_split (build v8: weight of the slow-warming predictor on the temperature mean shift; 0 = off),
    sd_warm / sd_cold (build v9: strength of the spread change in each cell's warm / cold half-year; absent = off),
    so2_sel (build v9: scale in K per unit log sulphur of the two-dimensional template choice; 0 = off),
    sat (build v12: dict of limits gsl, su, tr, fd, id [, stride]; saturated-cell edit of the daily temperatures,
    absent = off; see core.sat_edit and sat_setup), batch; K_ocean for the unscored part.
    Build v13 (plans/BUILD_v13_rain_centre.md; all absent = off): center_pr (fraction, rain centring in the log
    domain, clamp 0.5) with center_pr_ctl (control: corrections of the target years reversed), center_sd
    (fraction, spread centring of the temperatures, clamp 0.3, needs spread), qsmooth (box radius of the relative
    smoothing of the rain quantile slopes, within the part's cell set), qmonth (twelve month blocks of rain quantiles).
    Build v14 (plans/BUILD_v14_rain_const.md): center_pr_const (rain correction replaced by its mean over the target
    years) and center_pr_ctl=2 (control: correction shifted by half the globe in longitude within the part's cell set).
    Build v15 (plans/BUILD_v15_donor_rain.md; absent = off): donor=dict(m, dmin, dmax, tol), rain realizations borrowed
    from nearby cells of the part's cell set (land only, needs qdm; core.donor_table / Response.donor_move), with
    donor_ctl (control: donors searched around the column shifted by half the globe).
    Build v16 (plans/BUILD_v16_hist1850.md; absent = 1961 = off): hist_from, first historical year of the template pool
    (read by prepare(); store keys hist0 / hist1 of store part C count as hist everywhere).
    Build v17 (plans/BUILD_v17_tilt_clip.md; absent = off): tilt=1 (A39, balanced pick window of nearest_picks, both the
    temperature and the rain picks; logs the signed gap by period with and without it), sclip (A40, clip of the
    log-spread slope per K of level of the temperatures, Response.clip_spread_slope; logs the share clipped).
    Build v18 (plans/BUILD_v18_small_options.md; all absent = off): qeps (A43, floor eps of the rain quantile mapping in
    fit_quantiles, default 0.1), tasder (A44, mapped tas = template tas + mean of the tasmax and tasmin changes,
    Response.set_tas_derived), srcfx (A45, shrink of the source offset of the hist templates, Response.source_offset)
    with srcfx_pl (placebo: odd minus even calendar years of the SSP years in the band, applied to odd-year SSP
    templates)."""
    pool, part = ctx["pool"], ctx["part"]
    g_t = drv.level(target_key, ctx["early"])[165:]
    if cfg.get("g_scale") or cfg.get("g_off"):          # diagnostic only: sensitivity to errors of the driver
        f0 = drv.predict(target_key)[165]
        g_t = f0 + (g_t - f0) * cfg.get("g_scale", 1.0) + cfg.get("g_off", 0.0)
    mb = members(pool, ctx["g"], g_t, drv, target_key, ctx["early"], cfg)
    P, P_t, src = mb["P"], mb["P_t"], mb["src"]
    n = len(pool)
    sm = dict(cfg["smooth"], grid=ctx["grid"]) if cfg.get("smooth") and part == "land" else None
    slow = mb["slow"]
    resp = Response().fit(ctx["mean"], ctx["logsd"], P[:n] if slow is None else P[:n, :slow["n_resp"]], smooth=sm,
                          cells=ctx["cells"])
    if slow is not None:
        resp.fit_extra(ctx["mean"], slow["e"][:n], slow["w"], ctx["cells"])
        log(f"   {part} slow predictor: weight {slow['w']}, sd over pool {slow['e'][:n].std():.4f} K, target range "
            f"[{P_t[:, -1].min():+.3f}, {P_t[:, -1].max():+.3f}], usable {resp.extra_ok}")
    if cfg.get("qdm"):                                   # build v13: qmonth (month blocks), qsmooth (relative slope smoothing)
        qarr = ctx["quant12"] if cfg.get("qmonth") else ctx["quant"]
        qb = int(cfg.get("qsmooth", 0))
        resp.fit_quantiles(qarr, ctx["cells"], box=qb, grid=ctx["grid"] if qb else None, eps=float(cfg.get("qeps", 0.1)))
        if "qeps" in cfg:
            log(f"   {part} rain quantile floor qeps={resp.q_eps}")
        if cfg.get("qmonth") or qb:
            log(f"   {part} rain quantiles: {qarr.shape[1]} blocks, slope smoothing box {qb}")
    if "sd_warm" in cfg or "sd_cold" in cfg:             # build v9: half-year strength of the spread change
        resp.set_halfyear(cfg.get("sd_warm", 1.0), cfg.get("sd_cold", 1.0))
        log(f"   {part} half-year spread strength: warm {cfg.get('sd_warm', 1.0)}, cold {cfg.get('sd_cold', 1.0)}; "
            f"warm months per cell, share of cells with Jul in warm half {resp.warm_m[6].mean():.3f}")
    if cfg.get("sclip"):                                 # build v17 (A40): clip of the log-spread slope per K (temperatures)
        sh = resp.clip_spread_slope(cfg["sclip"])
        log(f"   {part} spread slope clip {cfg['sclip']}: share of cell-months clipped "
            + " ".join(f"{v}={sh[v]:.4f}" for v in ("tas", "tasmax", "tasmin") if v in sh))
    if cfg.get("tasder"):                                # build v18 (A44): tas derived from the mapped tasmax and tasmin
        resp.set_tas_derived(True)
        log(f"   {part} tasder: mapped tas = template tas + mean of the tasmax and tasmin changes")
    sfx = None
    if cfg.get("srcfx"):                                 # build v18 (A45): source offset of the hist templates
        fh = np.array([is_hist(k) for k, _, _ in pool])
        yr = np.array([int(y) for _, _, y in pool])
        pl = bool(cfg.get("srcfx_pl"))
        fa, fb = ((~fh) & (yr % 2 == 1), (~fh) & (yr % 2 == 0)) if pl else (fh, ~fh)
        P_fit = P[:n] if slow is None else P[:n, :slow["n_resp"]]
        dg_ = resp.source_offset(ctx["mean"], P_fit, fa, fb, float(cfg["srcfx"]), ctx["cells"], sel=(fh, ~fh))
        sfx = fa[np.asarray(src)]
        log(f"   {part} srcfx {cfg['srcfx']}{' placebo (odd - even SSP years)' if pl else ''}: band "
            f"{dg_['band'][0]:.3f}..{dg_['band'][1]:.3f} K, years in band {dg_['n_a']} / {dg_['n_b']}"
            + (" WARNING: fewer than 5 on a side, offset 0" if dg_["warn"] else "")
            + "; mean |offset| " + " ".join(f"{v}={dg_['mean_abs'][v]:.4f}" for v in ("tas", "tasmax", "tasmin"))
            + f"; flagged templates {int(sfx.sum())} of {len(sfx)}")
    resp = resp.to(store.device)
    kw = dict(batch=cfg.get("batch", 4), spread=cfg.get("spread", True), amp=cfg.get("amp", 1.0),
              asym=cfg.get("asym", False), pr_clip=cfg.get("pr_clip", 0.7), qdm=cfg.get("qdm", 0.0), **mb["opts"])
    dtab = None
    if cfg.get("donor") and part == "land":              # build v15 (A29): rain donors within the part's cell set
        if not cfg.get("qdm"):
            raise ValueError("donor needs qdm")
        dd = cfg["donor"]
        gi, nla, nlo = ctx["grid"]
        flat = np.asarray(gi) if ctx["cells"] is None else np.asarray(gi)[np.asarray(ctx["cells"])]
        dtab = donor_table(resp.q[0].cpu().numpy(), flat, nla, nlo, np.asarray(store.lat), int(dd["m"]), float(dd["dmin"]),
                           float(dd["dmax"]), float(dd["tol"]), ctl=bool(cfg.get("donor_ctl")), eps=resp.q_eps,
                           device=store.device)
        log(donor_log(dtab, f"   {part} {'(control: half-globe shift) ' if cfg.get('donor_ctl') else ''}"))
    get, tails = ctx["get"], ctx["tails"]
    if len(src) > n:
        get = lambda i, _g=ctx["get"]: _g(int(src[i]))
        tails = ctx["tails"][torch.as_tensor(src, device=ctx["tails"].device)]
    Kt = min(cfg["K"] if part == "land" else cfg.get("K_ocean", 8), n)
    Kp = min(cfg.get("K_pr", cfg["K"]) if part == "land" else cfg.get("K_ocean", 8), n)
    out = None
    for kind, K in ([("both", Kt)] if Kt == Kp else [("T", Kt), ("P", Kp)]):
        tk = dict(tilt=cfg["tilt"]) if cfg.get("tilt") else {}       # build v17 (A39): balanced pick window
        picks = nearest_picks(P[:, 0], P_t[:, 0], K, mb["same"], cfg.get("same_frac", ()), cfg.get("wscale", 0.0),
                              cfg.get("wcand", 1.0), mb["exclude"], **(mb["sel"] or {}), **tk)
        if tk:
            p0 = nearest_picks(P[:, 0], P_t[:, 0], K, mb["same"], cfg.get("same_frac", ()), cfg.get("wscale", 0.0),
                               cfg.get("wcand", 1.0), mb["exclude"], **(mb["sel"] or {}))
            log(f"   {part} {kind} tilt: mean signed gap (template - target) by period, plain / tilt: "
                + gap_by_period(P[:, 0], P_t[:, 0], p0, picks))
        if mb["sel"] is not None:
            p0 = nearest_picks(P[:, 0], P_t[:, 0], K, mb["same"], cfg.get("same_frac", ()), cfg.get("wscale", 0.0),
                               cfg.get("wcand", 1.0), mb["exclude"])
            print_pick_table(pick_table(pool, src, picks, mb["sel"]["x2_pool"], mb["sel"]["x2_tgt"], P[:, 0], P_t[:, 0], p0),
                             f"{part} so2_sel {mb['sel']['x2_scale']} ")
        dg = np.abs(P[picks, 0] - P_t[:, None, 0])
        used = len(np.unique(picks))
        log(f"   {part} {kind}: pool {n} years, K={K}, |dg| mean {dg.mean():.3f} max {dg.max():.3f}, templates used {used}")
        center = None
        if cfg.get("center") and kind != "P":
            center = resp.centring(ctx["mean"], P, picks, cfg["center"], src, ctx["cells"], store.device)
        csd, cpr = None, None
        if cfg.get("center_sd") and kind != "P" and kw["spread"]:     # build v13 (A19): spread centring
            csd = resp.centring_sd(ctx["logsd"], P, picks, cfg["center_sd"], src, ctx["cells"], store.device)
            log(f"   {part} spread centring {cfg['center_sd']}: |c| mean {np.mean([c.abs().mean().item() for c in csd.values()]):.4f}, "
                f"share at the clamp {np.mean([(c.abs() >= 0.3 - 1e-6).float().mean().item() for c in csd.values()]):.4f}")
        if cfg.get("center_pr") and kind != "T":         # build v13 (A18): rain centring (the rain path's own picks)
            ctl = int(cfg.get("center_pr_ctl") or 0)     # 1 / True: years reversed (v13); 2: half-globe longitude shift (v14)
            cconst = bool(cfg.get("center_pr_const"))    # build v14 (A26): time-constant correction
            cpr = resp.centring_pr(ctx["mean"], P, picks, cfg["center_pr"], src, ctx["cells"], store.device,
                                   reverse=(ctl == 1), const=cconst, shift=(ctl == 2), grid=ctx["grid"])
            log(f"   {part} rain centring {cfg['center_pr']}{' (control: years reversed)' if ctl == 1 else ''}"
                f"{' (control: longitude shift)' if ctl == 2 else ''}{' (time-constant)' if cconst else ''}: "
                f"|c| mean {cpr.abs().mean().item():.4f}, share at the clamp {(cpr.abs() >= 0.5 - 1e-6).float().mean().item():.4f}")
        sat = None
        if cfg.get("sat") and kind != "P":               # build v12: saturated cells (rates from a member subsample)
            sat = sat_setup(get, P, P_t, picks, resp, center, cfg["sat"], part, kw, csd, srcfx=sfx)
        step = max(1, used // 4)
        prog = lambda a, b: (a % step == 0 or a == b) and log(f"   templates {a}/{b}")
        t_pass = time.time()
        dk = {} if (dtab is None or kind == "T") else dict(donor=dtab)
        r = emulate_tm(get, tails, P, P_t, picks, resp, thr, progress=prog, kind=kind, center=center, sat=sat,
                       center_sd=csd, center_pr=cpr, **dk, **({} if sfx is None else dict(srcfx=sfx)), **kw)
        log(f"   {part} {kind} pass: {time.time() - t_pass:.0f}s")
        if dk:
            log(donor_diag_log(dtab["diag"], f"   {part} "))
        if sat is not None:
            st = {k: (v.cpu().numpy() if torch.is_tensor(v) else v) for k, v in sat["stats"].items()}
            log(f"   {part} sat: edited days " + " ".join(f"{s}={int(c)}" for s, c in zip(SAT_SIDES, st.get("days", [0] * 5)))
                + "; followers moved (tr>tas, tr>tasmax, gsl>tasmax, id>tas, id>tasmin) " + " ".join(str(int(c)) for c in st.get("casc", []))
                + f"; columns edited {st.get('cols', 0)} of {st.get('cols_all', 0)} member-years x cells"
                + f"; order broken on edited days {int(st.get('bad', 0))}, already broken before the edit {int(st.get('pre', 0))}")
            LAST_SAT[part] = dict(rates=sat["rates"], mask=sat["mask"].cpu().numpy(), stats=st)
        out = r if out is None else out + r
    return out


def free_mem():
    import gc
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def mix_cfgs(cfg):
    """Build v19 (plans/BUILD_v19_mix.md, IDEAS A48): (cfg A, cfg B) of the mix option. A = cfg without 'mix',
    B = A overlaid with the dict cfg['mix']. Equal weight needs equal member counts: raises if K, K_pr or K_ocean
    differ between A and B."""
    m = cfg["mix"]
    if not isinstance(m, dict) or "mix" in m or "variants" in m:
        raise ValueError(f"mix must be a dict of cfg keys (without mix / variants), got {m!r}")
    a = {k: v for k, v in cfg.items() if k != "mix"}
    b = dict(a, **m)
    ka, kb = [(c["K"], c.get("K_pr", c["K"]), c.get("K_ocean", 8)) for c in (a, b)]
    if ka != kb:
        raise ValueError(f"mix: member counts (K, K_pr, K_ocean) differ between A {ka} and B {kb}")
    return a, b


def mix_counts(cfg, part, n):
    """Effective (temperature, rain) member counts of run() for a pool of n years."""
    kt = min(cfg["K"] if part == "land" else cfg.get("K_ocean", 8), n)
    kp = min(cfg.get("K_pr", cfg["K"]) if part == "land" else cfg.get("K_ocean", 8), n)
    return kt, kp


def mix_mean(ra, rb, ca, cb, part, head=""):
    """Equal-weight mean of the A and B index arrays (float64 sum, dtype of A); raises if the members differ."""
    if ca != cb:
        raise ValueError(f"mix {part}: effective member counts differ, A {ca} B {cb} (a pool smaller than K?)")
    log(f"   {head}mix {part}: equal-weight mean of A and B, temperature members {ca[0]} + {cb[0]}, "
        f"rain members {ca[1]} + {cb[1]}")
    ra, rb = np.asarray(ra), np.asarray(rb)
    return ((ra.astype(np.float64) + rb.astype(np.float64)) / 2).astype(ra.dtype)


def run_mix(store, drv, train, part, cells, target, thr, cfg):
    """Build v19: run() of procedures A and B (mix_cfgs), each on its own prepared context, one after the other
    (A's result kept on the CPU and its context freed before B is prepared); the equal-weight mean."""
    out = []
    for side, c in zip("AB", mix_cfgs(cfg)):
        ctx = prepare(store, drv, train, part, cells, c.get("early", 5), c.get("tlevel", 5), bool(c.get("qdm")),
                      qmonth_mode([c]), c.get("hist_from"))
        cnt = mix_counts(c, part, len(ctx["pool"]))
        log(f"   mix side {side} {part}: hist_from={c.get('hist_from')}, pool {len(ctx['pool'])} years, "
            f"temperature members {cnt[0]}, rain members {cnt[1]}")
        r = np.asarray(run(ctx, store, drv, target, thr, c))
        out.append((r, cnt))
        del ctx
        free_mem()
    return mix_mean(out[0][0], out[1][0], out[0][1], out[1][1], part)


def loso(store, hold, cfg):
    """Hold-out score(s). cfg['variants']: list of dicts that override cfg, all scored on one prepared pool.
    Build v19: a variant (or the base cfg) with 'mix' is scored on the mean of side A (the shared pool) and side B
    (a second pool prepared once per distinct mix dict, after the A context is freed)."""
    train = [k for k in SSPS if k != hold]
    drv = Driver(**cfg.get("driver", {})).fit(train)
    cells = np.arange(store.n_land)[:: cfg.get("cv_stride", 1)]
    thr = store.thresholds("land", cells)
    log(f"hold={hold}: thresholds ready, {len(cells)} cells; " + mem())
    allc = [dict(cfg, **v) for v in cfg.get("variants", [{}])]
    anyq = bool(cfg.get("qdm")) or any(v.get("qdm") for v in cfg.get("variants", [{}]))
    if len({c.get("hist_from") for c in allc}) > 1:      # build v16: the pool is prepared once, from the base cfg
        raise ValueError("hist_from must be the same in every variant")
    if any(c.get("mix") for c in allc):
        return loso_mix(store, hold, cfg, train, drv, cells, thr, allc, anyq)
    ctx = prepare(store, drv, train, "land", cells, cfg.get("early", 5), cfg.get("tlevel", 5), anyq, qmonth_mode(allc),
                  cfg.get("hist_from"))
    yrs = store.years(hold, "land")
    truth = truth_indices(lambda j: store.get(hold, j, "land", cells), len(yrs), [nd for _, _, nd in yrs], thr)
    sc = store.scorer(cells)
    res = []
    for var in cfg.get("variants", [{}]):
        c = dict(cfg, **var)
        pred = run(ctx, store, drv, hold, thr, c)
        tot, per = sc.score(truth, pred)
        lt, _ = sc.score(truth[56:], pred[56:])
        log(f"LOSO hold={hold} {var or 'base'} K={c['K']} stride={cfg.get('cv_stride', 1)}: nNSE={tot:.5f} late={lt:.5f}  "
            + " ".join(f"{n}={p:.3f}" for n, p in zip(COLS, per)))
        res.append(dict(variant=var, total=tot, per=[float(x) for x in per]))
        log("   " + mem())
    del ctx
    import gc
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return res, truth, pred


def loso_mix(store, hold, cfg, train, drv, cells, thr, allc, anyq):
    """loso() when at least one variant has 'mix' (build v19). Pass 1: every variant on the shared context A (a mix
    variant with its A cfg); results kept on the CPU, context A freed. Pass 2: per distinct mix dict, context B
    prepared once (base cfg overlaid with the dict) and every variant with that dict run on it; mean with its A result.
    Variants without mix are scored exactly as in loso()."""
    variants = cfg.get("variants", [{}])
    ctx = prepare(store, drv, train, "land", cells, cfg.get("early", 5), cfg.get("tlevel", 5), anyq, qmonth_mode(allc),
                  cfg.get("hist_from"))
    n_a = len(ctx["pool"])
    yrs = store.years(hold, "land")
    truth = truth_indices(lambda j: store.get(hold, j, "land", cells), len(yrs), [nd for _, _, nd in yrs], thr)
    sc = store.scorer(cells)
    preds = []
    for c in allc:
        if c.get("mix"):
            a, _ = mix_cfgs(c)
            log(f"   mix side A land: hist_from={a.get('hist_from')}, pool {n_a} years, temperature members "
                f"{mix_counts(a, 'land', n_a)[0]}, rain members {mix_counts(a, 'land', n_a)[1]} (variant {c['mix']})")
            preds.append(np.asarray(run(ctx, store, drv, hold, thr, a)))
        else:
            preds.append(run(ctx, store, drv, hold, thr, c))
    del ctx
    free_mem()
    done = []
    for m in [c["mix"] for c in allc if c.get("mix")]:
        if m in done:
            continue
        done.append(m)
        idx = [i for i, c in enumerate(allc) if c.get("mix") == m]
        bcs = [mix_cfgs(allc[i])[1] for i in idx]
        b0 = dict({k: v for k, v in cfg.items() if k not in ("mix", "variants")}, **m)
        if len({c.get("hist_from") for c in bcs}) > 1:
            raise ValueError("mix: hist_from of side B must be the same in every variant with the same mix")
        ctxb = prepare(store, drv, train, "land", cells, b0.get("early", 5), b0.get("tlevel", 5),
                       any(bool(c.get("qdm")) for c in bcs), qmonth_mode(bcs), bcs[0].get("hist_from"))
        n_b = len(ctxb["pool"])
        for i, b in zip(idx, bcs):
            cb = mix_counts(b, "land", n_b)
            log(f"   mix side B land: hist_from={b.get('hist_from')}, pool {n_b} years, temperature members {cb[0]}, "
                f"rain members {cb[1]} (variant {m})")
            rb = np.asarray(run(ctxb, store, drv, hold, thr, b))
            preds[i] = mix_mean(preds[i], rb, mix_counts(mix_cfgs(allc[i])[0], "land", n_a), cb, "land")
        del ctxb
        free_mem()
    res = []
    for var, c, pred in zip(variants, allc, preds):
        tot, per = sc.score(truth, pred)
        lt, _ = sc.score(truth[56:], pred[56:])
        log(f"LOSO hold={hold} {var or 'base'} K={c['K']} stride={cfg.get('cv_stride', 1)}: nNSE={tot:.5f} late={lt:.5f}  "
            + " ".join(f"{n}={p:.3f}" for n, p in zip(COLS, per)))
        res.append(dict(variant=var, total=tot, per=[float(x) for x in per]))
    log("   " + mem())
    return res, truth, preds[-1]


def build_test(store, cfg):
    """Full-grid mean indices (86, 15, nlat*nlon) for SSP2-4.5: all members on the scored land cells,
    K_ocean members of the same emulator (thinned template pool) on the unscored cells.
    Build v19: with cfg['mix'], each part is the equal-weight mean of procedures A and B (run_mix)."""
    drv = Driver(**cfg.get("driver", {})).fit(SSPS)
    early = cfg.get("early", 5)
    out = np.empty((86, 15, len(store.lat) * len(store.lon)), np.float32)
    thr = store.thresholds("land")
    log("test: land thresholds ready")
    if cfg.get("mix"):
        land = run_mix(store, drv, SSPS, "land", None, "ssp245", thr, cfg)
        out[:, :, store.land_index] = land
        if store.n_ocean:
            out[:, :, store.ocean_index] = run_mix(store, drv, SSPS, "ocean", None, "ssp245", store.thresholds("ocean"), cfg)
        assert np.isfinite(out).all()
        return out, land
    q, qm = bool(cfg.get("qdm")), qmonth_mode([cfg])
    land = run(prepare(store, drv, SSPS, "land", None, early, cfg.get("tlevel", 5), q, qm, cfg.get("hist_from")), store, drv, "ssp245", thr, cfg)
    out[:, :, store.land_index] = land
    if store.n_ocean:
        thr_o = store.thresholds("ocean")
        out[:, :, store.ocean_index] = run(prepare(store, drv, SSPS, "ocean", None, early, cfg.get("tlevel", 5), q, qm,
                                                          cfg.get("hist_from")), store, drv, "ssp245", thr_o, cfg)
    assert np.isfinite(out).all()
    return out, land


def shard_cells(n_land: int, n_shards: int, i: int) -> np.ndarray:
    """Land cells of shard i of n_shards: contiguous ranges (np.array_split of 0..n_land-1)."""
    return np.array_split(np.arange(n_land), n_shards)[i]


def build_part(store, cfg, part="land", cells=None):
    """Mean indices (86, 15, n) for SSP2-4.5 on one part of the grid, for the sharded build (CPU notebooks).
    part 'land' with cells = a subset of the land cells (a shard; None = all), or 'ocean' (cells must be
    None). Same fits as build_test: driver, template levels, picks and the response are global or per
    cell, and the monthly statistics are taken on all cells of the part before the subset is kept, so a
    shard gives the values of the same cells in an unsharded build."""
    assert part == "land" or cells is None
    drv = Driver(**cfg.get("driver", {})).fit(SSPS)
    thr = store.thresholds(part, cells)
    log(f"part {part}: thresholds ready, {thr['tx90'].shape[1]} cells; " + mem())
    if cfg.get("mix"):                                   # build v19: mean of procedures A and B
        out = run_mix(store, drv, SSPS, part, cells, "ssp245", thr, cfg)
        assert np.isfinite(out).all()
        return out
    ctx = prepare(store, drv, SSPS, part, cells, cfg.get("early", 5), cfg.get("tlevel", 5), bool(cfg.get("qdm")),
                  qmonth_mode([cfg]), cfg.get("hist_from"))
    out = run(ctx, store, drv, "ssp245", thr, cfg)
    assert np.isfinite(out).all()
    return out


def write_submission(full: np.ndarray, path: str):
    """(86, 15, n_cells) in lat-ascending, lon-ascending flat order -> parquet (row_id + 15 columns)."""
    import pandas as pd
    n = full.shape[0] * full.shape[2]
    df = pd.DataFrame({"row_id": np.arange(n, dtype=np.int64)})
    for i, c in enumerate(COLS):
        df[c] = full[:, i, :].reshape(-1).astype(np.float32)
    assert list(df.columns) == ["row_id"] + COLS and np.isfinite(df[COLS].to_numpy()).all()
    df.to_parquet(path, index=False)
    return df
