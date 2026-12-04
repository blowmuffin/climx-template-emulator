"""B2: analog years + per-cell daily shift, driven by the warming-level model with memory.

For target year y with forced warming level g(y) (src/driver.py), realization r borrows the
daily fields of the r-th nearest training year in warming level, and moves them to the target
level per cell and calendar month:
    temperature:  X' = X + [f_c,m(g_target) - f_c,m(g_template)]
    precipitation: X' = X * exp[h_c,m(g_target) - h_c,m(g_template)]
f and h are per-cell, per-month polynomials (degree `deg`) of the warming level, fitted to the
monthly means of the training daily fields (pattern scaling of the daily fields; no index is fitted).
Indices come from the official code per realization; the unweighted mean over realizations is the
only aggregation.

Usage:
  python -P src/emu.py cv [hold=ssp370] [K=32] [deg=1] [shift=1] [pool=fit|smooth] [first=0]
"""
from __future__ import annotations

import sys
import time

import numpy as np
import xarray as xr

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from common import COLS, INDEX_VARS, compute_indices, daily, open_lite, score_indices, truth_indices
from driver import SSPS, Driver, running, series

MONTH = np.repeat(np.arange(12), [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])   # noleap day -> month
TEMPS = ["tas", "tasmax", "tasmin"]


def year_blocks(ds: xr.Dataset):
    """Daily Dataset -> (years, dict var -> float32 array (n_years, 365, lat, lon)); short years padded."""
    yrs = ds.time.dt.year.values
    uy = np.unique(yrs)
    out = {}
    for v in INDEX_VARS:
        a = ds[v].values.astype(np.float32)
        blocks = np.empty((len(uy), 365) + a.shape[1:], np.float32)
        for i, y in enumerate(uy):
            b = a[yrs == y][:365]
            if len(b) < 365:                                  # 2100 ends on Dec 30 in the files
                b = np.concatenate([b, np.repeat(b[-1:], 365 - len(b), 0)])
            blocks[i] = b
        out[v] = blocks
    return uy, out


class Pool:
    """Training years with daily fields and a warming level each."""

    def __init__(self, train_keys, drv: Driver, mode="fit"):
        self.ref, gw, data = [], [], {v: [] for v in INDEX_VARS}
        for k in train_keys:
            ds = daily(k, INDEX_VARS)
            self.lat, self.lon = ds.lat.values, ds.lon.values
            uy, blk = year_blocks(ds)
            ssp = k if k != "hist" else [s for s in train_keys if s != "hist"][0]
            if mode == "fit":
                g = drv.predict(ssp)
            else:
                g = running(series(ssp)[1], 21)
            g = g[:165] if k == "hist" else g[165:]
            assert len(g) == len(uy), (k, len(g), len(uy))
            gw.append(g); self.ref += [(k, int(y)) for y in uy]
            for v in INDEX_VARS:
                data[v].append(blk[v])
        self.g = np.concatenate(gw)
        self.data = {v: np.concatenate(data[v]) for v in INDEX_VARS}        # (n_pool, 365, lat, lon)

    def fit_response(self, deg=1, gmin=None):
        """Per cell and month: polynomial of monthly mean vs warming level (pr: of log monthly mean)."""
        sel = np.ones(len(self.g), bool) if gmin is None else self.g >= gmin
        g0 = self.g[sel].mean()
        A = np.vander(self.g[sel] - g0, deg + 1)                             # highest power first
        self.g0, self.deg, self.coef = g0, deg, {}
        for v in INDEX_VARS:
            mm = np.stack([self.data[v][sel][:, MONTH == m].mean(1) for m in range(12)], 1)  # (n, 12, lat, lon)
            if v == "pr":
                mm = np.log(np.maximum(mm, 1e-9))
            c, *_ = np.linalg.lstsq(A, mm.reshape(len(mm), -1), rcond=None)
            self.coef[v] = c.reshape((deg + 1, 12) + mm.shape[2:])
        return self

    def level(self, v, g):
        """Fitted monthly field (12, lat, lon) at warming level g."""
        p = np.vander(np.atleast_1d(g - self.g0), self.deg + 1)[0]
        return np.tensordot(p, self.coef[v], axes=(0, 0))

    def shifted(self, i, g_target, shift=True, maxdlog=0.5):
        """Daily fields of pool year i moved to warming level g_target: dict var -> (365, lat, lon)."""
        out = {}
        for v in INDEX_VARS:
            x = self.data[v][i]
            if shift:
                d = (self.level(v, g_target) - self.level(v, self.g[i]))[MONTH]
                x = x * np.exp(np.clip(d, -maxdlog, maxdlog)) if v == "pr" else x + d
            out[v] = x.astype(np.float32)
        return out


def times(years):
    return xr.concat([xr.DataArray(xr.date_range(f"{y}-01-01T12:00", periods=365, freq="D", calendar="noleap",
                                                 use_cftime=True), dims="time") for y in years], "time").values


def realization(pool: Pool, picks, g_target, years, shift=True) -> xr.Dataset:
    parts = [pool.shifted(i, g, shift) for i, g in zip(picks, g_target)]
    dv = {v: (("time", "lat", "lon"), np.concatenate([p[v] for p in parts])) for v in INDEX_VARS}
    return xr.Dataset(dv, coords=dict(time=times(years), lat=pool.lat, lon=pool.lon))


def choose(pool: Pool, g_target, K, first=0, target_years=None):
    """(n_years, K) pool indices: the K nearest training years in warming level.
    first>0: for the first `first` target years, the same calendar year of the training SSPs comes
    first (all runs branch from the same 2014 state, so the first year(s) share its weather)."""
    order = np.argsort(np.abs(pool.g[None, :] - np.asarray(g_target)[:, None]), axis=1, kind="stable")
    out = order[:, :K].copy()
    for j in range(first):
        same = [i for i, (k, y) in enumerate(pool.ref) if k != "hist" and y == target_years[j]]
        rest = [i for i in order[j] if i not in same]
        out[j] = (same * K)[:K] if first >= 99 else (same + rest)[:K]
    return out


def build(train_keys, target_key, K=16, deg=1, shift=True, mode="fit", first=0, gmin=None, report=None):
    ssps = [k for k in train_keys if k != "hist"]
    drv = Driver().fit(ssps)
    pool = Pool(train_keys, drv, mode).fit_response(deg, gmin)
    years = np.arange(2015, 2101)
    g_t = drv.predict(target_key)[165:]
    picks = choose(pool, g_t, K, first, years)
    hist = open_lite("hist2", ["tasmax", "tasmin", "pr"])
    acc = None
    for r in range(K):
        idx = compute_indices(realization(pool, picks[:, r], g_t, years, shift), hist)
        acc = idx if acc is None else acc + idx
        if report and (r + 1) in report:
            report[r + 1] = acc / (r + 1)
        print(f"  realization {r + 1}/{K}", flush=True)
    return acc / K, g_t, pool, picks


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "cv"
    o = dict(a.split("=") for a in sys.argv[2:])
    K, deg, shift = int(o.get("K", 32)), int(o.get("deg", 1)), bool(int(o.get("shift", 1)))
    pm, first = o.get("pool", "fit"), int(o.get("first", 0))
    gmin = float(o["gmin"]) if "gmin" in o else None
    t0 = time.time()
    assert mode == "cv"
    hold = o.get("hold", "ssp370")
    train = ["hist"] + [k for k in SSPS if k != hold]
    report = {k: None for k in (4, 8, 16, 32, 64) if k <= K}
    pred, g_t, pool, picks = build(train, hold, K, deg, shift, pm, first, gmin, report)
    truth = truth_indices(hold)
    late = lambda d: d.sel(time=d.time.dt.year >= 2071)
    dg = np.abs(pool.g[picks] - g_t[:, None])
    print(f"hold={hold} deg={deg} shift={int(shift)} pool={pm} first={first} gmin={gmin}  "
          f"|dg| mean {dg.mean():.3f} max {dg.max():.3f}  ({time.time() - t0:.0f}s)")
    for k, p in report.items():
        tot, per = score_indices(truth, p, per_index=True)
        print(f"  K={k:3d} nNSE={tot:.5f} late={score_indices(late(truth), late(p)):.5f}  "
              + " ".join(f"{c}={per[c]:.2f}" for c in COLS))


if __name__ == "__main__":
    main()
