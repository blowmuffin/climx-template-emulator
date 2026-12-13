"""Divergence pass 8a (audit): adversarial exactness test of src/fastidx.py against the official index code
(external/ClimX/src/indices_xclim.py through common.compute_indices), on synthetic noleap fields built to hit the
edge cases: GSL starts/ends around 1 July, saturated and empty seasons, values exactly on the fixed thresholds
(float32 298.15 / 293.15 / 273.15 / 278.15, 1 and 10 mm/day), runs crossing year ends, rain at the year start,
the 364-day year 2100. Thresholds: official percentile_doy on a synthetic 1961-1990 hist vs F.percentile_doy.
Usage: python -P research/d8a_exact.py [N cells, default 1200] [seed]"""
import sys
sys.path.insert(0, "src")
import numpy as np, xarray as xr, torch
import fastidx as F
from common import compute_indices, COLS

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1200
rng = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 0)
KG = np.float32(86400.0)


def fields(years, ndays_last):
    t = xr.date_range(f"{years[0]}-01-01", periods=365 * len(years) - (365 - ndays_last), freq="D",
                      calendar="noleap", use_cftime=True)
    T = len(t)
    doy = np.array([x.dayofyr for x in t]) - 1
    # GSL family: seasonal cycle centred so that 5 degC crossings fall anywhere in spring / around 1 July / autumn
    off = rng.uniform(-25, 25, N); amp = rng.uniform(0, 20, N); ph = rng.uniform(-60, 60, N)
    seas = np.cos(2 * np.pi * (doy[:, None] - 200 - ph[None]) / 365.0)
    tas = 278.15 + off[None] + amp[None] * seas + rng.normal(0, rng.uniform(0.2, 4, N)[None], (T, N))
    dtr = rng.uniform(0, 12, N)[None]
    tx = tas + dtr / 2 + rng.normal(0, 1, (T, N)); tn = tas - dtr / 2 + rng.normal(0, 1, (T, N))
    tas, tx, tn = (a.astype(np.float32) for a in (tas, tx, tn))
    # ties: put exact float32 threshold values on ~3 % of days
    for a, ks in ((tx, (298.15, 273.15)), (tn, (293.15, 273.15)), (tas, (278.15,))):
        for k in ks:
            m = rng.random((T, N)) < 0.015
            a[m] = np.float32(k)
    # rain (mm/day): wet/dry with long dry spells in some cells, exact 1 and 10 mm values, storms in early January
    pwet = rng.uniform(0.0, 0.9, N)[None]
    wet = rng.random((T, N)) < pwet
    pr = np.where(wet, rng.gamma(0.7, rng.uniform(1, 15, N)[None], (T, N)), rng.uniform(0, 1.2, (T, N)) * (rng.random((T, N)) < 0.3))
    for v in (1.0, 10.0):
        m = rng.random((T, N)) < 0.02
        pr[m] = v
    jan = (doy < 4)[:, None] & (rng.random((T, N)) < 0.3)
    pr[jan] += 80.0
    pr = pr.astype(np.float32)
    prk = pr / KG                                           # the file stores kg m-2 s-1
    ds = xr.Dataset({v: (("time", "lat", "lon"), a.reshape(T, 1, N)) for v, a in
                     (("tas", tas), ("tasmax", tx), ("tasmin", tn), ("pr", prk))},
                    coords={"time": t, "lat": [0.0], "lon": np.arange(N, dtype=float)})
    for v in ("tas", "tasmax", "tasmin"):
        ds[v].attrs["units"] = "K"
    ds["pr"].attrs["units"] = "kg m-2 s-1"
    return ds


hist = fields(list(range(1961, 1991)), 365)
tgt = fields([2097, 2098, 2099, 2100], 364)
off = compute_indices(tgt, hist)
base = {v: hist[v].values.reshape(30, 365, N) for v in ("tasmax", "tasmin", "pr")}
thr = {"tx90": F.percentile_doy(base["tasmax"], 90), "tn10": F.percentile_doy(base["tasmin"], 10),
       "pr95": F.percentile_doy(base["pr"], 95) * 86400.0}
from src import indices_xclim as I
for nm, v, q in (("tx90", "tasmax", 90.0), ("tn10", "tasmin", 10.0), ("pr95", "pr", 95.0)):
    o = I._percentile_threshold(v, q, hist, I.DEFAULT_BASE_PERIOD, 5).transpose("dayofyear", "lat", "lon").values.reshape(365, N)
    o = o * 86400.0 if v == "pr" else o
    print(f"threshold {nm}: max abs diff {np.abs(o - thr[nm]).max():.3e}")
thr = {k: torch.from_numpy(v) for k, v in thr.items()}
yrs = np.array([x.year for x in tgt.time.values])
fast, tail = [], None
for y in np.unique(yrs):
    m = yrs == y
    g = lambda v: torch.from_numpy(tgt[v].values[m].reshape(m.sum(), N))
    pr = (g("pr") * KG)
    fast.append(F.indices_year(g("tasmax"), g("tasmin"), g("tas"), pr, thr, tail).numpy())
    tail = pr[-4:]
fast = np.stack(fast)
bad = 0
for i, c in enumerate(COLS):
    o = off[c].values.reshape(len(fast), N)
    d = np.abs(fast[:, i] - o)
    n = int((d > 1e-3 * np.maximum(1, np.abs(o))).sum()); bad += n
    print(f"{c:7s} max abs diff {d.max():.4g}  cell-years differing: {n} of {d.size}   per year: {[int(x) for x in (d > 1e-3 * np.maximum(1, np.abs(o))).sum(1)]}")
print("TOTAL differing cell-years:", bad)
