"""Diagnostic (index level, enters no file): do the three training SSPs share
year-specific anomalies after 2015 (common 2014 start), and for how long?
Residual = annual index minus the run's own cubic in time, per cell, scaled by
its sd. Pattern correlation between scenario pairs by year and by 5-year block."""
import sys, numpy as np, xarray as xr
sys.path.insert(0, "src")
keys = ["ssp126", "ssp370", "ssp585"]
ds = {k: xr.open_dataset(f"cache/idx_{k}.nc") for k in keys}
names = [v for v in ds[keys[0]].data_vars]
t = np.arange(86); T = np.vander((t - 42.5) / 43, 4)
def resid(a):
    a = a.reshape(86, -1).astype(float)
    r = a - T @ np.linalg.lstsq(T, a, rcond=None)[0]
    s = r.std(0); ok = s > 1e-6
    return np.where(ok, r / np.where(ok, s, 1), np.nan)
R = {k: {n: resid(ds[k][n].values[:86]) for n in names} for k in keys}
pairs = [(0, 1), (0, 2), (1, 2)]
def corr(sel, block):
    out = []
    for n in sel:
        for i, j in pairs:
            a = np.nanmean(R[keys[i]][n][block], 0); b = np.nanmean(R[keys[j]][n][block], 0)
            m = np.isfinite(a) & np.isfinite(b)
            if m.sum() > 20: out.append(np.corrcoef(a[m], b[m])[0, 1])
    return np.mean(out)
temp = [n for n in names if not any(s in n.lower() for s in ("r", "cdd", "cwd", "sdii", "prcp"))]
rain = [n for n in names if n not in temp]
print("temp:", temp); print("rain:", rain)
print("year  temp   rain")
for y in range(0, 12): print(2015 + y, f"{corr(temp, [y]):+.3f} {corr(rain, [y]):+.3f}")
print("5-yr blocks")
for y in range(0, 86, 5):
    b = list(range(y, min(y + 5, 86))); print(2015 + y, f"{corr(temp, b):+.3f} {corr(rain, b):+.3f}")
