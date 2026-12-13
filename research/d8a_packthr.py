"""Divergence pass 8a (audit): effect of the packed-store thresholds (temperatures rounded to 0.005 K, rain to
float16 mm/day, as kernels/store_body.py writes them) on WSDI / CSDI / R95p, on lite SSP3-7.0 truth fields.
Reports per index: max |threshold diff|, the cell-year index differences, and the per-cell 86-year mean shift as a
fraction of the cell's temporal sd (the bias a build would carry; score cost ~ (shift/sd)^2 per cell at most)."""
import sys; sys.path.insert(0, "src")
import numpy as np, torch
from common import daily
import fastidx as F

ds = daily("ssp370")
h = daily("hist2", ["tasmax", "tasmin", "pr"]).sel(time=slice("1961-01-01", "1990-12-31"))
N = ds.sizes["lat"] * ds.sizes["lon"]
KG = np.float32(86400.0)
base = {v: h[v].values.reshape(30, 365, N) for v in ("tasmax", "tasmin", "pr")}
pk_t = lambda a: (np.clip(np.rint((a.astype(np.float64) - 170.0) * 200.0), 0, 65535).astype(np.float32) / np.float32(200.0) + np.float32(170.0))
pk_p = lambda a: np.clip(a.astype(np.float64) * 86400.0, 0, 6e4).astype(np.float16).astype(np.float32) / KG
exact = {"tx90": F.percentile_doy(base["tasmax"], 90), "tn10": F.percentile_doy(base["tasmin"], 10),
         "pr95": F.percentile_doy(base["pr"], 95) * 86400.0}
packed = {"tx90": F.percentile_doy(pk_t(base["tasmax"]), 90), "tn10": F.percentile_doy(pk_t(base["tasmin"]), 10),
          "pr95": F.percentile_doy(pk_p(base["pr"]), 95) * 86400.0}
for k in exact:
    d = packed[k] - exact[k]
    print(f"{k}: max |diff| {np.abs(d).max():.3e}, mean diff {d.mean():+.2e}")
yrs = ds.time.dt.year.values
res = {}
for name, thr in (("exact", exact), ("packed", packed)):
    th = {k: torch.from_numpy(v) for k, v in thr.items()}
    out, tail = [], None
    for y in np.unique(yrs):
        m = yrs == y
        g = lambda v: torch.from_numpy(ds[v].values[m].reshape(m.sum(), N))
        pr = g("pr") * KG
        out.append(F.indices_year(g("tasmax"), g("tasmin"), g("tas"), pr, th, tail).numpy())
        tail = pr[-4:]
    res[name] = np.stack(out).astype(np.float64)
for i, c in ((6, "WSDI"), (7, "CSDI"), (12, "R95p")):
    e, p = res["exact"][:, i], res["packed"][:, i]
    d = p - e
    sd = e.std(0); ok = sd > 1e-3
    z = d.mean(0)[ok] / sd[ok]
    print(f"{c}: cell-years differing {(np.abs(d) > 1e-6).mean():.4f}, mean |d| {np.abs(d).mean():.4f}, "
          f"per-cell mean shift / sd: mean {z.mean():+.2e}, max |.| {np.abs(z).max():.2e}, est. nNSE cost <= {np.mean(z**2):.1e}")
