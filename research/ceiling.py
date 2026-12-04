"""Diagnostic only (nothing here feeds a submission; index-level fits are banned in submissions).

How much of each index's year-to-year variance is the forced signal? An oracle that knows each
cell's smoothed truth trajectory is scored with the official metric (lite truth, NN-upscaled).
  oracle_rm21 : 21-year centered running mean of the truth (edges: shrinking window)
  oracle_poly2: per-cell quadratic in year
Both see the truth, so they overstate what an emulator can reach; they bound it from above.
Also scored over 2071-2100 only (a possible time-based private split).
"""
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
import xarray as xr
from common import COLS, score_indices, truth_indices


def rm(idx, w=21):
    return idx.rolling(time=w, center=True, min_periods=1).mean()


def poly2(idx):
    t = np.arange(idx.sizes["time"], dtype=float)
    out = {}
    for c in idx.data_vars:
        y = idx[c].values.reshape(len(t), -1)
        A = np.vstack([np.ones_like(t), t, t ** 2]).T
        coef, *_ = np.linalg.lstsq(A, y, rcond=None)
        out[c] = (idx[c].dims, (A @ coef).reshape(idx[c].shape))
    return xr.Dataset(out, coords=idx.coords)


def late(d):
    return d.sel(time=d.time.dt.year >= 2071)


rows = []
for key in ["ssp126", "ssp370", "ssp585"]:
    tr = truth_indices(key)
    for name, pred in [("rm21", rm(tr)), ("poly2", poly2(tr))]:
        tot, per = score_indices(tr, pred, per_index=True)
        rows.append(dict(scen=key, oracle=name, window="2015-2100", total=tot, **per))
        # late window: oracle fitted on the full series, scored on 2071-2100
        tot, per = score_indices(late(tr), late(pred), per_index=True)
        rows.append(dict(scen=key, oracle=name, window="2071-2100", total=tot, **per))
        print(key, name, f"{rows[-2]['total']:.3f} / late {rows[-1]['total']:.3f}", flush=True)
df = pd.DataFrame(rows)
df.to_csv("cache/ceiling.csv", index=False)
pd.set_option("display.width", 250)
print(df.round(3).to_string(index=False))
