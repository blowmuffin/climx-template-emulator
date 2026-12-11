"""Full-resolution access: the packed land/ocean stores written by kernels/store_body.py."""
from __future__ import annotations

import glob
import json
import os

import numpy as np
import torch

import fastidx as F
from core import VARS, Scorer


class Store:
    def __init__(self, roots=None, device="cpu"):
        if roots is None:
            roots = sorted({os.path.dirname(p) for p in glob.glob("/kaggle/input/**/meta.json", recursive=True)})
        self.device, self.keys, self._mm = device, {}, {}
        for root in roots:
            meta = json.load(open(os.path.join(root, "meta.json")))
            for key, info in meta["keys"].items():
                self.keys[key] = dict(info, dir=root)
            self.n_land, self.n_ocean = meta["n_land"], meta["n_ocean"]
            self.lat, self.lon = np.array(meta["lat"]), np.array(meta["lon"])
            li = np.load(os.path.join(root, "land_flat_index.npy"))
            if hasattr(self, "land_index"):          # build v16: a third root (part C) must share the land / ocean split
                assert np.array_equal(li, self.land_index), f"land cells of {root} differ from the other stores"
            self.land_index = li
            self.root = root
        full = np.ones(len(self.lat) * len(self.lon), bool)
        full[self.land_index] = False
        self.ocean_index = np.flatnonzero(full)

    def _info(self, key, v, part):
        """(path, data offset, shape, dtype) of a store array. Years are read with plain file reads:
        memory-mapped stores made the resident memory of a GPU session grow to its limit (stalls on 12-05)."""
        k = (key, v, part)
        if k not in self._mm:
            path = os.path.join(self.keys[key]["dir"], f"{key}_{v}_{part}.npy")
            m = np.load(path, mmap_mode="r")
            self._mm[k] = (path, int(m.offset), tuple(m.shape), m.dtype)
            del m
        return self._mm[k]

    def raw(self, key, v, part, j0, j1=None):
        """Years j0..j1-1 of a store array as an in-memory array (j1 - j0, 365, N); one year (365, N) if j1 is None."""
        path, off, shape, dt = self._info(key, v, part)
        n = 1 if j1 is None else j1 - j0
        per = shape[1] * shape[2]
        a = np.fromfile(path, dtype=dt, count=n * per, offset=off + j0 * per * dt.itemsize).reshape(n, shape[1], shape[2])
        return a[0] if j1 is None else a

    def decode(self, a: np.ndarray, v: str) -> torch.Tensor:
        if v == "pr":
            return torch.from_numpy(np.ascontiguousarray(a)).to(self.device).to(torch.float32)
        t = torch.from_numpy(np.ascontiguousarray(a).view(np.int16)).to(self.device)
        return (t.to(torch.int32) & 0xFFFF).to(torch.float32) / 200.0 + 170.0

    def get(self, key, j, part="land", cells=None) -> dict:
        """Daily fields of year index j of a key: var -> (365, N) float32 on the device (K, mm/day)."""
        out = {}
        for v in VARS:
            a = self.raw(key, v, part, j)
            out[v] = self.decode(a if cells is None else a[:, cells], v)
        return out

    def years(self, key, part="land"):
        """[(year index in the store, year, true day count)] of a key for the land or the (thinned) ocean part."""
        info = self.keys[key]
        nd = dict(zip(info["years"], info["ndays"]))
        ys = info["years"] if part == "land" else info["ocean_years"]
        return [(j, y, nd[y]) for j, y in enumerate(ys)]

    def thresholds(self, part="land", cells=None) -> dict:
        """Day-of-year percentile thresholds of the historical run 1961-1990 (tx90, tn10, pr95), float64."""
        ys = [j for j, y, _ in self.years("hist", part) if 1961 <= y <= 1990]
        out = {}
        for name, v, q in [("tx90", "tasmax", 90.0), ("tn10", "tasmin", 10.0), ("pr95", "pr", 95.0)]:
            a = self.raw("hist", v, part, ys[0], ys[-1] + 1)
            a = a if cells is None else a[:, :, cells]
            if v == "pr":                      # as the official code: percentile of the kg m-2 s-1 field, then to mm/day
                t = F.percentile_doy(a.astype(np.float32) / np.float32(86400.0), q) * 86400.0
            else:
                t = F.percentile_doy(a.astype(np.float32) / np.float32(200.0) + np.float32(170.0), q)
            out[name] = torch.from_numpy(t).to(self.device)
        return out

    def scorer(self, cells=None, climx="/tmp/ClimX") -> Scorer:
        f = os.path.join(self.root, "land_region.npy")
        if os.path.exists(f):
            codes, cosw = np.load(f), np.load(os.path.join(self.root, "land_coslat.npy"))
        else:
            import sys
            sys.path.insert(0, climx)
            import rnNSE
            allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE])
            codes = allc[self.land_index]
            cosw = np.repeat(np.cos(np.deg2rad(np.asarray(rnNSE._LATS))), rnNSE._NLON)[self.land_index]
        if cells is not None:
            codes, cosw = codes[cells], cosw[cells]
        regs = np.unique(codes)
        W = np.zeros((len(regs), len(codes)))
        for k, r in enumerate(regs):
            W[k, codes == r] = cosw[codes == r]
        return Scorer(W)
