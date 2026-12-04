"""Check src/fastidx.py against the official index code on lite truth (cache/idx_<key>.nc)."""
import sys; sys.path.insert(0, "src")
import numpy as np, torch
from common import COLS, daily, open_lite, truth_indices
import fastidx as F

key = sys.argv[1] if len(sys.argv) > 1 else "ssp370"
tr = truth_indices(key)
ds = daily(key)
h = daily("hist2", ["tasmax", "tasmin", "pr"])
h = h.sel(time=slice("1961-01-01", "1990-12-31"))
N = ds.sizes["lat"] * ds.sizes["lon"]
base = {v: h[v].values.reshape(30, 365, N) for v in ["tasmax", "tasmin", "pr"]}
thr = {"tx90": F.percentile_doy(base["tasmax"], 90), "tn10": F.percentile_doy(base["tasmin"], 10),
       "pr95": F.percentile_doy(base["pr"] * np.float32(86400.0), 95)}
# official thresholds for comparison
from src import indices_xclim as I
hist = open_lite("hist2", ["tasmax", "tasmin", "pr"])
for nm, v, q in [("tx90", "tasmax", 90.0), ("tn10", "tasmin", 10.0), ("pr95", "pr", 95.0)]:
    off = I._percentile_threshold(v, q, hist, I.DEFAULT_BASE_PERIOD, 5).transpose("dayofyear", "lat", "lon").values.reshape(365, N)
    if v == "pr":
        off = off * 86400.0
    print(nm, "threshold max abs diff vs official:", float(np.abs(off - thr[nm]).max()), "scale", float(np.abs(off).mean()))
thr = {k: torch.from_numpy(v) for k, v in thr.items()}
yrs = ds.time.dt.year.values
out, tail = [], None
for y in np.unique(yrs):
    m = yrs == y
    g = lambda v: torch.from_numpy(ds[v].values[m].reshape(m.sum(), N))
    pr = g("pr") * np.float32(86400.0)
    out.append(F.indices_year(g("tasmax"), g("tasmin"), g("tas"), pr, thr, tail).numpy())
    tail = pr[-4:]
out = np.stack(out)                                   # (years, 15, N)
for i, c in enumerate(COLS):
    t = tr[c].values.reshape(len(out), N)
    d = np.abs(out[:, i] - t)
    print(f"{c:7s} max abs diff {d.max():.5f}  cells-years differing >1e-3: {(d > 1e-3).sum()} of {d.size}  (mean {t.mean():.2f})")
