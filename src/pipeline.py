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


def make_pool(store, keys, part, drv, train_ssps):
    """Template years (365-day years only) with their warming level from the driver."""
    pool, g = [], []
    for key in keys:
        gg = drv.predict(train_ssps[0] if key == "hist" else key)          # 1850..2100
        for j, y, nd in store.years(key, part):
            if nd == 365:
                pool.append((key, j, y)); g.append(gg[y - 1850])
    return pool, np.array(g)


def run(store, drv, train_ssps, target_key, part, cells, thr, cfg):
    """Mean indices (86, 15, N) of the emulator for target_key, templates from hist + train_ssps."""
    pool, g = make_pool(store, ["hist"] + list(train_ssps), part, drv, train_ssps)
    get = lambda i: store.get(pool[i][0], pool[i][1], part, cells)
    prog = lambda a, b: log(f"   {a}/{b}")
    mean, logsd, tails = monthly_stats(get, len(pool), with_tails=True, progress=prog)
    P = g[:, None]
    resp = Response().fit(mean, logsd, P).to(store.device)
    g_t = drv.predict(target_key)[165:]
    K = min(cfg["K"] if part == "land" else cfg.get("K_ocean", 8), len(pool))
    picks = nearest_picks(g, g_t, K)
    dg = np.abs(g[picks] - g_t[:, None])
    log(f"   pool {len(pool)} years, K={K}, |dg| mean {dg.mean():.3f} max {dg.max():.3f}, templates used {len(np.unique(picks))}")
    step = max(1, len(np.unique(picks)) // 10)
    prog2 = lambda a, b: (a % step == 0 or a == b) and log(f"   templates {a}/{b}")
    return emulate_tm(get, tails, P, g_t[:, None], picks, resp, thr, batch=cfg.get("batch", 4), progress=prog2,
                      spread=cfg.get("spread", True), amp=cfg.get("amp", 1.0))


def loso(store, hold, cfg):
    train = [k for k in SSPS if k != hold]
    drv = Driver().fit(train)
    cells = np.arange(store.n_land)[:: cfg.get("cv_stride", 1)]
    thr = store.thresholds("land", cells)
    log(f"hold={hold}: thresholds ready, {len(cells)} cells")
    pred = run(store, drv, train, hold, "land", cells, thr, cfg)
    yrs = store.years(hold, "land")
    truth = truth_indices(lambda j: store.get(hold, j, "land", cells), len(yrs), [nd for _, _, nd in yrs], thr)
    sc = store.scorer(cells)
    tot, per = sc.score(truth, pred)
    lt, _ = sc.score(truth[56:], pred[56:])
    log(f"LOSO hold={hold} K={cfg['K']} stride={cfg.get('cv_stride', 1)}: nNSE={tot:.5f} late={lt:.5f}  "
        + " ".join(f"{c}={p:.3f}" for c, p in zip(COLS, per)))
    return tot, per, truth, pred


def build_test(store, cfg):
    """Full-grid mean indices (86, 15, nlat*nlon) for SSP2-4.5: all members on the scored land cells,
    K_ocean members of the same emulator (thinned template pool) on the unscored cells."""
    drv = Driver().fit(SSPS)
    out = np.empty((86, 15, len(store.lat) * len(store.lon)), np.float32)
    thr = store.thresholds("land")
    log("test: land thresholds ready")
    land = run(store, drv, SSPS, "ssp245", "land", None, thr, cfg)
    out[:, :, store.land_index] = land
    if store.n_ocean:
        thr_o = store.thresholds("ocean")
        out[:, :, store.ocean_index] = run(store, drv, SSPS, "ssp245", "ocean", None, thr_o, cfg)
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
