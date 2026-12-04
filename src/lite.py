"""Lite-grid access for the array core: cached year blocks (research/build_lite_cache.py), the scorer
weights of the NN-upscaled lite grid, thresholds, truth indices."""
from __future__ import annotations

import json

import numpy as np
import torch

import fastidx as F
from common import CACHE, CLIMX
from core import VARS, Scorer, truth_indices

META = json.load(open(CACHE / "lite_meta.json"))
_arr: dict = {}


def arrays(key):
    if key not in _arr:
        _arr[key] = {v: torch.from_numpy(np.load(CACHE / f"lite_{key}_{v}.npy")) for v in VARS}
    return _arr[key]


def scorer() -> Scorer:
    import sys
    import xarray as xr
    from common import upscale_nearest
    sys.path.insert(0, str(CLIMX))
    import rnNSE
    lat, lon = np.array(META["lat"]), np.array(META["lon"])
    ids = xr.Dataset({"id": (("lat", "lon"), np.arange(len(lat) * len(lon), dtype=float).reshape(len(lat), len(lon)))},
                     coords=dict(lat=lat, lon=lon))
    idf = upscale_nearest(ids)["id"].transpose("lat", "lon").values.astype(int).reshape(-1)
    codes = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE])
    cosw = np.repeat(np.cos(np.deg2rad(np.asarray(rnNSE._LATS))), rnNSE._NLON)
    regs = np.unique(codes[codes >= 0])
    W = np.zeros((len(regs), len(lat) * len(lon)))
    for k, r in enumerate(regs):
        m = codes == r
        np.add.at(W[k], idf[m], cosw[m])
    return Scorer(W)


def thresholds() -> dict:
    f = CACHE / "lite_thr.npz"
    if not f.exists():
        h = arrays("hist")
        y0 = META["hist"]["years"].index(1961)
        base = {v: h[v][y0:y0 + 30].numpy() for v in ["tasmax", "tasmin", "pr"]}
        np.savez(f, tx90=F.percentile_doy(base["tasmax"], 90), tn10=F.percentile_doy(base["tasmin"], 10),
                 pr95=F.percentile_doy(base["pr"], 95))
    return {k: torch.from_numpy(v) for k, v in np.load(f).items()}


def truth(key, thr) -> np.ndarray:
    a = arrays(key)
    return truth_indices(lambda j: {v: a[v][j] for v in VARS}, len(META[key]["years"]), META[key]["ndays"], thr)
