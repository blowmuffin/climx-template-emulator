"""Recompute a sample of land cells with the OFFICIAL index code (external/ClimX via common.compute_indices)
and compare with the fast engine: (a) the truth of a training run, (b) emulated members of SSP2-4.5.
The organizers recompute finalists from the daily fields with the official code (forum 748292)."""
from __future__ import annotations

import numpy as np
import torch
import xarray as xr

import pipeline as P
from core import VARS, Response, emulate, monthly_stats, nearest_picks, truth_indices
from driver import SSPS, Driver
from fastidx import COLS


def noleap_times(y0, n_days):
    import cftime
    return np.array([cftime.DatetimeNoLeap(y0 + d // 365, 1, 1, 12) + __import__("datetime").timedelta(days=int(d % 365))
                     for d in range(n_days)])


def as_dataset(fields: dict, y0: int, pr_is_kg: bool = False) -> xr.Dataset:
    """fields: var -> (n_days, n_cells) float32 (K, mm/day) -> Dataset like the organizers' files
    (pr in kg m-2 s-1, dims time, lat, lon) with the cells along 'lat'."""
    n_days, n = fields["tas"].shape
    dv = {}
    for v in VARS:
        a = fields[v].astype(np.float32)
        if v == "pr" and not pr_is_kg:
            a = (a / np.float32(86400.0)).astype(np.float32)
        dv[v] = (("time", "lat", "lon"), a[:, :, None])
    return xr.Dataset(dv, coords=dict(time=noleap_times(y0, n_days), lat=np.arange(n, dtype=float), lon=[0.0]))


def official(ds: xr.Dataset, hist: xr.Dataset) -> np.ndarray:
    from common import compute_indices
    idx = compute_indices(ds, hist)
    return np.stack([idx[c].values[:, :, 0] for c in COLS], 1)             # (years, 15, n)


def run(store, n_cells=150, members=(0, 100), K=128, truth_key="ssp370", early=2, tlevel=5, amp=0.9, pr_clip=0.0):
    cells = np.linspace(0, store.n_land - 1, n_cells).astype(int)
    thr = store.thresholds("land", cells)
    hy = [j for j, y, _ in store.years("hist") if 1961 <= y <= 1990]
    hist = as_dataset({v: np.concatenate([store.get("hist", j, "land", cells)[v].cpu().numpy() for j in hy]) for v in VARS}, 1961)
    # (a) truth of a training run
    yrs = store.years(truth_key)
    nd = [n for _, _, n in yrs]
    fast = truth_indices(lambda j: store.get(truth_key, j, "land", cells), len(yrs), nd, thr)
    f = {v: np.concatenate([store.get(truth_key, j, "land", cells)[v][:nd[j]].cpu().numpy() for j in range(len(yrs))]) for v in VARS}
    report("truth " + truth_key, fast, official(as_dataset(f, 2015), hist))
    # (b) emulated members of SSP2-4.5
    drv = Driver().fit(SSPS)
    pool, g = P.make_pool(store, ["hist"] + SSPS, "land", drv, SSPS, early, tlevel)
    get = lambda i: store.get(pool[i][0], pool[i][1], "land", cells)
    mean, logsd = monthly_stats(get, len(pool))
    resp = Response().fit(mean, logsd, g[:, None]).to(store.device)
    g_t = drv.level("ssp245", early)[165:]
    picks = nearest_picks(g, g_t, min(K, len(pool)))
    for r in members:
        r = min(r, picks.shape[1] - 1)
        pk = picks[:, [r]]
        fast = emulate(get, g[:, None], g_t[:, None], pk, resp, thr, batch=1, amp=amp, pr_clip=pr_clip)
        parts = [resp.apply(get(int(pk[y, 0])), g[int(pk[y, 0])][None], g_t[y][None], 364 if y == 85 else 365,
                            pr_units="kg", amp=amp, pr_clip=pr_clip) for y in range(86)]
        f = {v: torch.cat([p[v] for p in parts], 0).cpu().numpy() for v in VARS}
        report(f"ssp245 member {r}", fast, official(as_dataset(f, 2015, pr_is_kg=True), hist))


def report(name, fast, off):
    P.log(f"{name}: {fast.shape[0]} years x {fast.shape[2]} cells")
    for i, c in enumerate(COLS):
        d = np.abs(fast[:, i] - off[:, i])
        P.log(f"   {c:7s} max abs diff {d.max():.4f}  differing (>1e-3) {(d > 1e-3).sum()} of {d.size}  mean value {off[:, i].mean():.2f}")
