"""Analog-resampling emulator (baseline B1).

1. Forcings -> annual global-mean tas (GMST) by ridge regression on training scenarios
   (features: ln CO2, CH4, N2O, CFC11eq, CF2CL2, global-mean SO2/BC/OM; optional lag smoothing).
2. For each target year, the K training years whose smoothed GMST is closest are analogs.
   Realization r uses the r-th closest analog's daily fields for that year.
3. Indices are computed per realization with the official code and averaged (unweighted mean
   across realizations of the same emulator: the one aggregation the rules allow).

Usage:
  python -P src/analog.py cv  [K=8] [smooth=11]        # train hist+126+585, score on ssp370
  python -P src/analog.py test [K=8] [smooth=11]       # train all, write subs/analog_K8_s11.parquet
"""
from __future__ import annotations

import sys
import time

import numpy as np
import xarray as xr
from sklearn.linear_model import RidgeCV

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from common import (AER, GHG, INDEX_VARS, compute_indices, daily, open_lite, score_indices,
                    truth_indices, write_submission)


def gmean(da: xr.DataArray) -> xr.DataArray:
    w = np.cos(np.deg2rad(da.lat))
    return da.weighted(w).mean(("lat", "lon"))


def annual_forcing(key: str) -> np.ndarray:
    """(years, features) forcing matrix; 'ssp245' uses the test forcings file."""
    ds = open_lite(key, GHG + AER)
    g = np.stack([np.log(ds["CO2_LBC"].values)] + [ds[v].values for v in GHG[1:]], axis=1)
    a = []
    for v in AER:
        m = gmean(ds[v]).values                      # monthly global mean
        a.append(m.reshape(-1, 12).mean(1))
    return np.concatenate([g, np.stack(a, 1)], axis=1).astype(np.float64)


def annual_gmst(dsd: xr.Dataset) -> np.ndarray:
    t = gmean(dsd["tas"])
    return t.groupby("time.year").mean().values


def running(x: np.ndarray, w: int) -> np.ndarray:
    if w <= 1:
        return x
    k = np.ones(w) / w
    xp = np.pad(x, (w // 2, w - 1 - w // 2), mode="edge")
    return np.convolve(xp, k, mode="valid")


def build(train_keys, target_key, K=8, smooth=11, lagw=1):
    # pool of training years: (key, year) -> daily block, with GMST (smoothed per scenario)
    pool_gmst, pool_ref, X, y = [], [], [], []
    data = {}
    for k in train_keys:
        d = daily(k, INDEX_VARS)
        data[k] = d
        gm = annual_gmst(d)
        F = annual_forcing("hist1" if k == "hist" else k)[: len(gm)]  # hist files carry all 165 years
        F = np.stack([running(F[:, j], lagw) for j in range(F.shape[1])], 1)
        X.append(F); y.append(running(gm, smooth))
        years = np.unique(d.time.dt.year.values)
        pool_gmst.append(running(gm, smooth)); pool_ref += [(k, yr) for yr in years]
    X, y = np.concatenate(X), np.concatenate(y)
    mu, sd = X.mean(0), X.std(0) + 1e-12
    reg = RidgeCV(alphas=np.logspace(-3, 3, 13)).fit((X - mu) / sd, y)
    Ft = annual_forcing(target_key)
    Ft = np.stack([running(Ft[:, j], lagw) for j in range(Ft.shape[1])], 1)
    g_pred = reg.predict((Ft - mu) / sd)
    pool_gmst = np.concatenate(pool_gmst)

    target_years = np.arange(2015, 2101)
    order = np.argsort(np.abs(pool_gmst[None, :] - g_pred[:, None]), axis=1)[:, :K]

    hist = open_lite("hist2", ["tasmax", "tasmin", "pr"])
    idx_sum = None
    for r in range(K):
        blocks = []
        for i, ty in enumerate(target_years):
            k, yr = pool_ref[order[i, r]]
            b = data[k].sel(time=data[k].time.dt.year == yr)
            b = b.isel(time=slice(0, 365))
            if b.sizes["time"] < 365:                   # 2100 ends on Dec 30 in the files
                b = xr.concat([b, b.isel(time=[-1] * (365 - b.sizes["time"]))], dim="time")
            newt = xr.date_range(f"{ty}-01-01T12:00", periods=365, freq="D", calendar="noleap",
                                 use_cftime=True)
            blocks.append(b.assign_coords(time=newt))
        syn = xr.concat(blocks, dim="time")
        idx = compute_indices(syn, hist)
        idx_sum = idx if idx_sum is None else idx_sum + idx
        print(f"  realization {r + 1}/{K} done", flush=True)
    return idx_sum / K, g_pred, reg


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "cv"
    opts = dict(a.split("=") for a in sys.argv[2:])
    K, smooth, lagw = int(opts.get("K", 8)), int(opts.get("smooth", 11)), int(opts.get("lag", 1))
    t0 = time.time()
    if mode == "cv":
        hold = opts.get("hold", "ssp370")
        train = [k for k in ["hist", "ssp126", "ssp370", "ssp585"] if k != hold]
        pred, g_pred, _ = build(train, hold, K, smooth, lagw)
        g_true = running(annual_gmst(daily(hold, ["tas"])), smooth)
        truth = truth_indices(hold)
        total, per = score_indices(truth, pred, per_index=True)
        late = lambda d: d.sel(time=d.time.dt.year >= 2071)
        s_late = score_indices(late(truth), late(pred))
        print(f"  late window 2071-2100: nNSE={s_late:.5f}")
        print(f"CV hold={hold} K={K} smooth={smooth} lag={lagw}: nNSE={total:.5f}  "
              f"GMST rmse={np.sqrt(np.mean((g_pred - g_true) ** 2)):.3f} K  ({time.time() - t0:.0f}s)")
        print("  " + "  ".join(f"{c}={v:.3f}" for c, v in per.items()))
    else:
        pred, g_pred, _ = build(["hist", "ssp126", "ssp370", "ssp585"], "ssp245", K, smooth, lagw)
        p = write_submission(pred, f"analog_K{K}_s{smooth}_l{lagw}")
        print(f"wrote {p}  GMST 2015={g_pred[0]:.2f} 2100={g_pred[-1]:.2f}  ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
