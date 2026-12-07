"""Hold-out runs and test builds on the packed stores (full resolution on Kaggle; a lite-built store locally)."""
from __future__ import annotations

import time

import numpy as np
import torch

from core import VARS, Response, emulate_tm, monthly_stats, nearest_picks, truth_indices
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


def make_pool(store, keys, part, drv, train_ssps, early=5, window=5):
    """Template years (365-day years only) with their warming level (Driver.template_level)."""
    pool, g = [], []
    for key in keys:
        gg = drv.template_level(train_ssps[0] if key == "hist" else key, early, window)   # 1850..2100
        for j, y, nd in store.years(key, part):
            if nd == 365:
                pool.append((key, j, y)); g.append(gg[y - 1850])
    return pool, np.array(g)


def prepare(store, drv, train_ssps, part, cells, early=5, window=5):
    """Template pool, warming levels and monthly statistics. Statistics are taken on ALL cells of the
    part (one pass over the store), so that fitted parameters can be smoothed in space before a subset
    of cells (cells) is emulated."""
    pool, g = make_pool(store, ["hist"] + list(train_ssps), part, drv, train_ssps, early, window)
    full = lambda i: store.get(pool[i][0], pool[i][1], part, None)
    mean, logsd, tails = monthly_stats(full, len(pool), with_tails=True, progress=lambda a, b: log(f"   stats {a}/{b}"))
    if cells is not None:
        tails = tails[:, :, torch.as_tensor(cells, device=tails.device)]
    get = lambda i: store.get(pool[i][0], pool[i][1], part, cells)
    index = store.land_index if part == "land" else store.ocean_index
    return dict(pool=pool, g=g, get=get, mean=mean, logsd=logsd, tails=tails, part=part, early=early, cells=cells,
                grid=(index, len(store.lat), len(store.lon)))


def run(ctx, store, drv, target_key, thr, cfg):
    """Mean indices (86, 15, N) of the emulator for target_key from a prepared pool.
    cfg: K (temperature members), K_pr (precipitation members, default K), spread, asym, amp, pr_clip,
    smooth (dict box, season, what), same_frac, batch; K_ocean for the unscored part."""
    pool, g, part = ctx["pool"], ctx["g"], ctx["part"]
    P = g[:, None]
    sm = dict(cfg["smooth"], grid=ctx["grid"]) if cfg.get("smooth") and part == "land" else None
    resp = Response().fit(ctx["mean"], ctx["logsd"], P, smooth=sm, cells=ctx["cells"]).to(store.device)
    g_t = drv.level(target_key, ctx["early"])[165:]
    if cfg.get("g_scale") or cfg.get("g_off"):          # diagnostic only: sensitivity to errors of the driver
        f0 = drv.predict(target_key)[165]
        g_t = f0 + (g_t - f0) * cfg.get("g_scale", 1.0) + cfg.get("g_off", 0.0)
    same = [[i for i, (k, j, y) in enumerate(pool) if k != "hist" and y == 2015 + n] for n in range(len(cfg.get("same_frac", ())))]
    kw = dict(batch=cfg.get("batch", 4), spread=cfg.get("spread", True), amp=cfg.get("amp", 1.0),
              asym=cfg.get("asym", False), pr_clip=cfg.get("pr_clip", 0.7))
    n = len(pool)
    Kt = min(cfg["K"] if part == "land" else cfg.get("K_ocean", 8), n)
    Kp = min(cfg.get("K_pr", cfg["K"]) if part == "land" else cfg.get("K_ocean", 8), n)
    out = None
    for kind, K in ([("both", Kt)] if Kt == Kp else [("T", Kt), ("P", Kp)]):
        picks = nearest_picks(g, g_t, K, same, cfg.get("same_frac", ()))
        dg = np.abs(g[picks] - g_t[:, None])
        used = len(np.unique(picks))
        log(f"   {part} {kind}: pool {n} years, K={K}, |dg| mean {dg.mean():.3f} max {dg.max():.3f}, templates used {used}")
        step = max(1, used // 4)
        prog = lambda a, b: (a % step == 0 or a == b) and log(f"   templates {a}/{b}")
        r = emulate_tm(ctx["get"], ctx["tails"], P, g_t[:, None], picks, resp, thr, progress=prog, kind=kind, **kw)
        out = r if out is None else out + r
    return out


def loso(store, hold, cfg):
    """Hold-out score(s). cfg['variants']: list of dicts that override cfg, all scored on one prepared pool."""
    train = [k for k in SSPS if k != hold]
    drv = Driver(**cfg.get("driver", {})).fit(train)
    cells = np.arange(store.n_land)[:: cfg.get("cv_stride", 1)]
    thr = store.thresholds("land", cells)
    log(f"hold={hold}: thresholds ready, {len(cells)} cells; " + mem())
    ctx = prepare(store, drv, train, "land", cells, cfg.get("early", 5), cfg.get("tlevel", 5))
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


def build_test(store, cfg):
    """Full-grid mean indices (86, 15, nlat*nlon) for SSP2-4.5: all members on the scored land cells,
    K_ocean members of the same emulator (thinned template pool) on the unscored cells."""
    drv = Driver(**cfg.get("driver", {})).fit(SSPS)
    early = cfg.get("early", 5)
    out = np.empty((86, 15, len(store.lat) * len(store.lon)), np.float32)
    thr = store.thresholds("land")
    log("test: land thresholds ready")
    land = run(prepare(store, drv, SSPS, "land", None, early, cfg.get("tlevel", 5)), store, drv, "ssp245", thr, cfg)
    out[:, :, store.land_index] = land
    if store.n_ocean:
        thr_o = store.thresholds("ocean")
        out[:, :, store.ocean_index] = run(prepare(store, drv, SSPS, "ocean", None, early, cfg.get("tlevel", 5)), store, drv, "ssp245", thr_o, cfg)
    assert np.isfinite(out).all()
    return out, land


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
