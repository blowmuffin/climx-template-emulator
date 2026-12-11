"""ClimX full-resolution repack (private kernel).

Reads the organizers' full-resolution NetCDF files (public Kaggle mirror of the Hugging Face release
isp-uv-es/ClimX, verified here by SHA-256 against the Hugging Face LFS ids) and writes compact arrays:
  <key>_<var>_land.npy   (n_years, 365, n_land)   cells of the 46 AR6 land regions scored by rnNSE.py
  <key>_<var>_ocean.npy  (n_years_thin, 365, n_ocean)  every OCEAN_STRIDE-th year, the unscored cells
Encoding: temperatures uint16 = round((K - 170) * 200)  (0.005 K steps); pr float16 in mm/day.
Short years (the last year of each file has 364 days) are padded by repeating the last day; the true
day counts are in meta.json.
"""
import glob
import hashlib
import json
import os
import subprocess
import sys
import time
from multiprocessing import Pool

import h5py
import numpy as np

T0 = time.time()
OUT = os.environ.get("CLIMX_OUT", "/kaggle/working")
PREFIX = "NorESM2-MM_r1i1p1f1_with_forcing_"
SHA = {
    "hist_train_1932_2014": "__SHA_hist2__", "train_ssp126": "__SHA_ssp126__",
    "train_ssp370": "__SHA_ssp370__", "train_ssp585": "__SHA_ssp585__",
}
JOBS = {  # key -> (file stem, first year kept[, last year kept])
    "A": {"hist": ("hist_train_1932_2014", 1961), "ssp126": ("train_ssp126", 2015)},
    "B": {"ssp370": ("train_ssp370", 2015), "ssp585": ("train_ssp585", 2015)},
    # build v16 (A31): the historical years before 1961; hist0 = the whole 1850-1931 file (its SHA-256 is logged,
    # not checked: no reference id in this notebook), hist1 = 1932-1960 of the 1932-2014 file. No thresholds.
    "C": {"hist0": ("hist_train_1850_1931", 1850), "hist1": ("hist_train_1932_2014", 1932, 1960)},
}[PART]
VARS = ["tas", "tasmax", "tasmin", "pr"]
OCEAN_STRIDE = 4
BATCH = 73


def log(*a):
    print(f"[{time.time() - T0:7.0f}s]", *a, flush=True)


def find(stem):
    hits = glob.glob(f"/kaggle/input/**/{PREFIX}{stem}.nc", recursive=True) + glob.glob(
        os.path.join(os.environ.get("CLIMX_IN", "."), f"*{stem}.nc"))
    assert hits, f"missing {stem}"
    return hits[0]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(1 << 24)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def land_mask(nlat, nlon):
    """Flat boolean mask of scored cells (AR6 land regions) from the official metric file."""
    if (nlat, nlon) != (192, 288):
        return (np.arange(nlat * nlon) % 3) != 0, None               # local test on the lite grid: fake mask
    if not os.path.exists("/tmp/ClimX"):
        subprocess.run(["git", "clone", "-q", "https://github.com/IPL-UV/ClimX", "/tmp/ClimX"], check=True)
        subprocess.run(["git", "-C", "/tmp/ClimX", "checkout", "-q", "142de0941414cf4b113dd44d2187b46aa53b5ae2"], check=True)
    sys.path.insert(0, "/tmp/ClimX")
    import rnNSE
    m = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE])
    return m >= 0, (np.asarray(rnNSE._LATS), m)


def time_axis(path):
    """Years per time step (noleap calendar decoded by hand: no cftime needed), lat, lon, dim names per variable."""
    import re
    with h5py.File(path, "r") as f:
        t = f["time"][:].astype(np.float64)
        units = f["time"].attrs["units"]
        units = units.decode() if isinstance(units, bytes) else str(units)
        cal = f["time"].attrs.get("calendar", b"noleap")
        cal = cal.decode() if isinstance(cal, bytes) else str(cal)
        assert cal in ("noleap", "365_day"), cal
        m = re.match(r"days since (\d+)-(\d+)-(\d+)", units)
        assert m, units
        y0, mo, dd = (int(x) for x in m.groups())
        cum = np.cumsum([0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30])
        day0 = cum[mo - 1] + dd - 1                                   # day of year of the reference date
        yrs = (y0 + np.floor((t + day0) / 365.0)).astype(int)
        lat, lon = f["lat"][:].astype(float), f["lon"][:].astype(float)
        dims = {}
        for v in VARS:
            names, left = [], {"time": len(t), "lat": len(lat), "lon": len(lon)}
            for n in f[v].shape:
                hit = [k for k, s in left.items() if s == n]
                names.append(hit[0] if hit else "extra")
                if hit:
                    del left[hit[0]]
            assert not left, (v, f[v].shape)
            dims[v] = tuple(names)
    return yrs, lat, lon, dims


def pack(v, a):
    if v == "pr":
        return np.clip(a.astype(np.float64) * 86400.0, 0, 6.0e4).astype(np.float16)
    return np.clip(np.rint((a.astype(np.float64) - 170.0) * 200.0), 0, 65535).astype(np.uint16)


def work(args):
    key, path, v, y0, land, ocean = args[:6]
    y1 = args[6] if len(args) > 6 else None               # last year kept (part C only)
    yrs, lat, lon, dims = time_axis(path)
    uy = np.unique(yrs[yrs >= y0])
    if y1 is not None:
        uy = uy[uy <= y1]
    oy = uy[::OCEAN_STRIDE]
    f = h5py.File(path, "r")
    d = f[v]
    tax = dims[v].index("time")
    extra = [i for i, n in enumerate(dims[v]) if n not in ("time", "lat", "lon")]
    L = np.lib.format.open_memmap(f"{OUT}/{key}_{v}_land.npy", "w+", pack(v, np.zeros(1, np.float32)).dtype,
                                  (len(uy), 365, int(land.sum())))
    O = np.lib.format.open_memmap(f"{OUT}/{key}_{v}_ocean.npy", "w+", L.dtype, (len(oy), 365, int(ocean.sum())))
    flip = lat[0] > lat[-1]
    t0 = time.time()
    for iy, y in enumerate(uy):
        pos = np.flatnonzero(yrs == y)
        assert (np.diff(pos) == 1).all() and len(pos) in (364, 365), (key, y, len(pos))
        parts = []
        for s in range(0, len(pos), BATCH):
            sl = [slice(None)] * d.ndim
            sl[tax] = slice(int(pos[s]), int(pos[min(s + BATCH, len(pos)) - 1]) + 1)
            for e in extra:
                sl[e] = 0
            a = d[tuple(sl)]
            rem = [n for n in dims[v] if n in ("time", "lat", "lon")]
            a = np.transpose(a, [rem.index("time"), rem.index("lat"), rem.index("lon")])
            if flip:
                a = a[:, ::-1]
            parts.append(a.reshape(a.shape[0], -1))
        a = np.concatenate(parts)
        assert np.isfinite(a).all(), (key, v, y)
        if len(a) < 365:
            a = np.concatenate([a, np.repeat(a[-1:], 365 - len(a), 0)])
        p = pack(v, a)
        L[iy] = p[:, land]
        if y in oy:
            O[int(np.searchsorted(oy, y))] = p[:, ocean]
        if iy % 10 == 0:
            print(f"   {key} {v} year {y} ({iy + 1}/{len(uy)})  {time.time() - t0:.0f}s  "
                  f"min {a.min():.4g} max {a.max():.4g}", flush=True)
    L.flush(); O.flush()
    return key, v, [int(y) for y in uy], [int((yrs == y).sum()) for y in uy], [int(y) for y in oy]


def main():
    log("cpu", os.cpu_count(), "| disk free GB:",
        {p: round(__import__("shutil").disk_usage(p).free / 2**30, 1) for p in ("/kaggle/working", "/tmp", "/kaggle/input") if os.path.exists(p)})
    try:
        import psutil
        log("ram GB", round(psutil.virtual_memory().total / 2**30, 1))
    except Exception:
        pass
    meta = {"part": PART, "vars": VARS, "encoding": {"temp": "uint16 = rint((K-170)*200)", "pr": "float16 mm/day"},
            "ocean_stride": OCEAN_STRIDE, "keys": {}}
    tasks = []
    for key, (stem, y0, *y1) in JOBS.items():
        path = find(stem)
        log(key, path, round(os.path.getsize(path) / 2**30, 2), "GB")
        yrs, lat, lon, dims = time_axis(path)
        with h5py.File(path, "r") as f:
            for v in VARS:
                d = f[v]
                log("  ", v, d.shape, d.dtype, "chunks", d.chunks, d.compression, "dims", dims[v])
        land, ref = land_mask(len(lat), len(lon))
        if ref is not None:
            la = np.sort(lat)
            assert np.allclose(la, ref[0], atol=1e-3), "latitudes differ from the metric grid"
            assert np.allclose(lon, np.arange(288) * 1.25, atol=1e-3), ("unexpected longitudes", lon[:4])
        ocean = ~land
        meta["n_land"], meta["n_ocean"] = int(land.sum()), int(ocean.sum())
        meta["lat"], meta["lon"] = [float(x) for x in np.sort(lat)], [float(x) for x in lon]
        np.save(f"{OUT}/land_flat_index.npy", np.flatnonzero(land).astype(np.int32))
        tasks += [(key, path, v, y0, land, ocean, *y1) for v in VARS]
        meta["keys"][key] = {"file": os.path.basename(path), "bytes": os.path.getsize(path)}
    with Pool(4) as pool:
        for key, v, uy, nd, oy in pool.imap_unordered(work, tasks):
            meta["keys"][key].update(years=uy, ndays=nd, ocean_years=oy)
            log("done", key, v)
    if os.environ.get("CLIMX_SKIP_SHA") != "1":
        for key, (stem, *_) in JOBS.items():
            h = sha256(find(stem))
            meta["keys"][key]["sha256"] = h
            if stem not in SHA:                           # part C, 1850-1931 file: logged for a check by hand
                meta["keys"][key]["sha256_matches_hf"] = None
                log("sha256", key, stem, h, "(no reference id in this notebook: compare with the Hugging Face LFS id)")
                continue
            meta["keys"][key]["sha256_matches_hf"] = bool(h == SHA.get(stem))
            log("sha256", key, h, "matches the Hugging Face release:", h == SHA.get(stem))
    json.dump(meta, open(f"{OUT}/meta.json", "w"))
    log("files:", {f: round(os.path.getsize(f"{OUT}/{f}") / 2**30, 2) for f in sorted(os.listdir(OUT))})


if __name__ == "__main__":
    main()
