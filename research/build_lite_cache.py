"""Cache lite daily fields as year-blocked float32 arrays (cache/lite_<key>_<var>.npy, (n_years, 365, N),
pr in mm/day, short years padded with the last day) plus annual-mean aerosol emission maps.
One netCDF open per process step keeps HDF5 quiet on this machine."""
import sys; sys.path.insert(0, "src")
import gc, json
import numpy as np
from common import AER, CACHE, INDEX_VARS, daily, open_lite

meta = {}
for key in ["hist", "ssp126", "ssp370", "ssp585"]:
    ds = daily(key, INDEX_VARS)
    yrs = ds.time.dt.year.values
    uy = np.unique(yrs)
    nd = []
    for v in INDEX_VARS:
        a = ds[v].values.astype(np.float32).reshape(len(yrs), -1)
        if v == "pr":
            a = a * np.float32(86400.0)
        out = np.empty((len(uy), 365, a.shape[1]), np.float32)
        for i, y in enumerate(uy):
            b = a[yrs == y][:365]
            if v == "tas":
                nd.append(int(len(b)))
            if len(b) < 365:
                b = np.concatenate([b, np.repeat(b[-1:], 365 - len(b), 0)])
            out[i] = b
        np.save(CACHE / f"lite_{key}_{v}.npy", out)
    meta[key] = dict(years=[int(y) for y in uy], ndays=nd)
    meta["lat"], meta["lon"] = [float(x) for x in ds.lat.values], [float(x) for x in ds.lon.values]
    del ds; gc.collect()
    print(key, len(uy), "years; short years:", [(y, n) for y, n in zip(uy, nd) if n != 365], flush=True)
aer = {}
for key in ["hist1", "ssp126", "ssp245", "ssp370", "ssp585"]:
    ds = open_lite(key, AER).load(); ds.close()
    for v in AER:
        m = ds[v].values.reshape(ds[v].shape[0], -1)             # monthly (months, N)
        aer[f"{key}_{v}"] = m.reshape(-1, 12, m.shape[1]).mean(1)[: (165 if key == "hist1" else 86)].astype(np.float64)
    gc.collect()
np.savez(CACHE / "lite_aer.npz", **aer)
json.dump(meta, open(CACHE / "lite_meta.json", "w"))
print("aerosol maps:", {k: v.shape for k, v in list(aer.items())[:3]})
