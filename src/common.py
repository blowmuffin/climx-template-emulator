"""Shared plumbing for the ClimX main track.

Loading (lite grid), official index computation (ClimX `src/indices_xclim.py`, unchanged),
local scoring with the official `rnNSE.score`, and the Kaggle submission writer.

Run everything from the repo root with `.venv/Scripts/python.exe -P ...`.
"""
from __future__ import annotations

import inspect
import os
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
CLIMX = ROOT / "external" / "ClimX"          # official repo (MIT), pinned clone
DATA = Path(os.environ.get("CLIMX_DATA", ROOT / "data" / "lite" / "archive"))
CACHE = Path(os.environ.get("CLIMX_CACHE", ROOT / "cache"))
SUBS = Path(os.environ.get("CLIMX_SUBS", ROOT / "subs"))
SAMPLE = Path(os.environ.get("CLIMX_SAMPLE", ROOT / "data" / "lite" / "sample_submission.parquet"))

if str(CLIMX) not in sys.path:
    sys.path.insert(0, str(CLIMX))

warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

PREFIX = "NorESM2-MM_r1i1p1f1_with_forcing_subsampled_16_"
FILES = {
    "hist1": "hist_train_1850_1931",
    "hist2": "hist_train_1932_2014",
    "ssp126": "train_ssp126",
    "ssp370": "train_ssp370",
    "ssp585": "train_ssp585",
    "forcings": "forcings_all",
    "ssp245": "test_forcings_ssp245",
}
TARGETS = ["tas", "tasmax", "tasmin", "pr", "huss", "psl", "sfcWind"]
INDEX_VARS = ["tas", "tasmax", "tasmin", "pr"]           # all 15 indices need only these
COLS = ["TXx", "TNn", "SU", "TR", "FD", "ID", "WSDI", "CSDI", "GSL",
        "Rx5day", "CDD", "CWD", "R95p", "R10mm", "SDII"]  # submission column order
GHG = ["CO2_LBC", "CH4_LBC", "N2O_LBC", "CFC11eq_LBC", "CF2CL2_LBC"]
AER = ["BC_AX", "BC_N", "OM_NI", "SO2", "SO4_PR"]


def _strip(ds: xr.Dataset) -> xr.Dataset:
    if "forcing_scenario" in ds.dims:
        ds = ds.isel(forcing_scenario=0, drop=True)
    if "forcing_scenario" in ds.coords:
        ds = ds.drop_vars("forcing_scenario")
    return ds


def open_lite(key: str, variables=None) -> xr.Dataset:
    """Open one lite file. key in FILES or 'hist' (both historical halves concatenated)."""
    if key == "hist":
        a, b = open_lite("hist1", variables), open_lite("hist2", variables)
        return xr.concat([a, b], dim="time")
    ds = xr.open_dataset(DATA / f"{PREFIX}{FILES[key]}.nc")
    if variables is not None:
        ds = ds[[v for v in variables if v in ds]]
    return _strip(ds)


def daily(key: str, variables=INDEX_VARS) -> xr.Dataset:
    """Daily target fields of a training scenario (or 'hist'), loaded in memory."""
    ds = open_lite(key, variables).load()
    ds.close()
    return ds


# --------------------------------------------------------------------------- indices
def _hist_for_thresholds() -> xr.Dataset:
    """Truth historical fields used by the official code for percentile thresholds (1961-1990)."""
    return open_lite("hist2", ["tasmax", "tasmin", "pr"])


def compute_indices(ds: xr.Dataset, hist: xr.Dataset | None = None) -> xr.Dataset:
    """The 15 leaderboard indices from daily fields, via the official ClimX code.

    Mirrors `Emulator.evaluate` + `format_indices` (monthly TXx/Rx5day -> annual max, TNn -> min),
    without writing files. Returns a Dataset with dims (time=year, lat, lon) and one var per index.
    """
    from src import indices_xclim as I  # official module (external/ClimX/src)
    from src.utils.indices_utils import unify_calendar

    ds = _strip(ds)
    hist = _hist_for_thresholds() if hist is None else hist
    out = {}
    for name, func in I.SELECTED_INDICES.items():
        try:
            params = inspect.signature(func).parameters
        except (ValueError, TypeError):
            params = {}
        kw = {"historical_data_path": hist} if "historical_data_path" in params else {}
        da = func(ds, **kw)
        da = unify_calendar(da)
        if name in ("TXx", "Rx5day"):
            da = da.resample(time="YS").max()
        if name == "TNn":
            da = da.resample(time="YS").min()
        out[name] = da.load()
    res = xr.Dataset(out)
    return res[COLS]


# --------------------------------------------------------------------------- grid / submission
def full_grid():
    from src.utils.original_data_values import LAT, LON
    return np.asarray(LAT, dtype=float), np.asarray(LON, dtype=float)


def upscale_nearest(idx: xr.Dataset) -> xr.Dataset:
    """Lite -> 192x288 nearest-neighbour upscaling exactly as in the starter notebook."""
    lat, lon = full_grid()
    idx = idx.sortby("lat").sortby("lon")
    return idx.interp(lat=lat, lon=lon, method="nearest", kwargs={"fill_value": "extrapolate"})


def to_frame(idx_full: xr.Dataset) -> pd.DataFrame:
    """(year, lat, lon) Dataset on the full grid -> submission DataFrame (row_id + 15 cols)."""
    idx_full = idx_full.transpose("time", "lat", "lon")
    n = idx_full.sizes["time"] * idx_full.sizes["lat"] * idx_full.sizes["lon"]
    df = pd.DataFrame({"row_id": np.arange(n, dtype=np.int64)})
    for c in COLS:
        df[c] = idx_full[c].values.reshape(-1).astype(np.float64)
    return df


def check_submission(df: pd.DataFrame) -> None:
    """Shape, columns, row ids and finiteness against the sample file's rules."""
    assert list(df.columns) == ["row_id"] + COLS, list(df.columns)
    assert len(df) == 86 * 192 * 288, len(df)
    assert (df["row_id"].to_numpy() == np.arange(len(df))).all()
    vals = df[COLS].to_numpy(dtype=np.float64)
    assert np.isfinite(vals).all(), "NaN/inf in submission"


def write_submission(idx_lite: xr.Dataset, name: str) -> Path:
    """Upscale lite indices, validate, write subs/<name>.parquet."""
    df = to_frame(upscale_nearest(idx_lite))
    check_submission(df)
    SUBS.mkdir(parents=True, exist_ok=True)
    path = SUBS / f"{name}.parquet"
    df.to_parquet(path, index=False)
    return path


# --------------------------------------------------------------------------- scoring
def score_frames(truth: pd.DataFrame, pred: pd.DataFrame) -> float:
    from rnNSE import score
    return score(truth.copy(), pred.copy(), "row_id")


def score_indices(truth_lite: xr.Dataset, pred_lite: xr.Dataset, per_index: bool = False):
    """Official metric on lite-grid indices, both upscaled to 192x288 (CV proxy, not the LB).

    The truth here is lite truth, so this measures how well we emulate the lite model output;
    the leaderboard compares against full-resolution truth.
    """
    years = np.intersect1d(truth_lite.time.dt.year, pred_lite.time.dt.year)
    t = truth_lite.sel(time=truth_lite.time.dt.year.isin(years))
    p = pred_lite.sel(time=pred_lite.time.dt.year.isin(years))
    p = p.assign_coords(time=t.time)
    tf, pf = to_frame(upscale_nearest(t)), to_frame(upscale_nearest(p))
    total = score_frames(tf, pf)
    if not per_index:
        return total
    per = {c: score_frames(tf[["row_id", c]], pf[["row_id", c]]) for c in COLS}
    return total, per


def truth_indices(key: str) -> xr.Dataset:
    """Indices of a training scenario's own daily fields, cached in cache/idx_<key>.nc."""
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"idx_{key}.nc"
    if f.exists():
        return xr.open_dataset(f).load()
    idx = compute_indices(daily(key))
    idx.to_netcdf(f)
    return idx
