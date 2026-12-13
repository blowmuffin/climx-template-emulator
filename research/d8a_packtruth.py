"""Divergence pass 8a (audit): hold-out truth computed from the packed store (temperatures on a 0.005 K grid that
contains the float32 thresholds exactly; rain float16) vs the same truth from the float32 fields (as the board's
truth), lite SSP3-7.0, same thresholds. A validation-only artefact (the build's mapped fields are off the grid)."""
import sys; sys.path.insert(0, "src")
import numpy as np, torch
from common import daily, COLS
import fastidx as F
ds = daily("ssp370"); h = daily("hist2", ["tasmax", "tasmin", "pr"]).sel(time=slice("1961-01-01", "1990-12-31"))
N = ds.sizes["lat"] * ds.sizes["lon"]; KG = np.float32(86400.0)
base = {v: h[v].values.reshape(30, 365, N) for v in ("tasmax", "tasmin", "pr")}
th = {"tx90": F.percentile_doy(base["tasmax"], 90), "tn10": F.percentile_doy(base["tasmin"], 10), "pr95": F.percentile_doy(base["pr"], 95) * 86400.0}
th = {k: torch.from_numpy(v) for k, v in th.items()}
pk_t = lambda a: torch.from_numpy(np.clip(np.rint((a.astype(np.float64) - 170.0) * 200.0), 0, 65535).astype(np.int32)).to(torch.float32) / 200.0 + 170.0
pk_p = lambda a: torch.from_numpy(np.clip(a.astype(np.float64) * 86400.0, 0, 6e4).astype(np.float16).astype(np.float32))
yrs = ds.time.dt.year.values; res = {}
for name in ("f32", "packed"):
    out, tail = [], None
    for y in np.unique(yrs):
        m = yrs == y
        a = {v: ds[v].values[m].reshape(m.sum(), N) for v in ("tas", "tasmax", "tasmin", "pr")}
        if name == "f32":
            x = {v: torch.from_numpy(a[v]) for v in ("tas", "tasmax", "tasmin")}; pr = torch.from_numpy(a["pr"]) * KG
        else:
            x = {v: pk_t(a[v]) for v in ("tas", "tasmax", "tasmin")}; pr = (pk_p(a["pr"]) / KG) * KG
        out.append(F.indices_year(x["tasmax"], x["tasmin"], x["tas"], pr, th, tail).numpy()); tail = pr[-4:]
    res[name] = np.stack(out).astype(np.float64)
for i, c in enumerate(COLS):
    e, p = res["f32"][:, i], res["packed"][:, i]; d = p - e; sd = e.std(0); ok = sd > 1e-3
    z = d.mean(0)[ok] / sd[ok] if ok.any() else np.zeros(1)
    print(f"{c:7s} cell-years differing {(np.abs(d) > 1e-6).mean():.4f}  mean d {d.mean():+.4f}  per-cell bias/sd mean {z.mean():+.1e} max {np.abs(z).max():.1e}  cost<= {np.mean(z**2):.1e}")
