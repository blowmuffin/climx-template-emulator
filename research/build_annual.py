"""Cache annual forcing matrices and annual global-mean tas (lite) in cache/annual.npz.
Forcings are opened first, then the daily files (reopening files after daily loads crashed HDF5 here)."""
import sys; sys.path.insert(0, "src")
import gc
import numpy as np
from analog import annual_forcing, annual_gmst
from common import CACHE, daily
out = {}
for k in ["hist1", "ssp126", "ssp245", "ssp370", "ssp585"]:
    out["F_" + k] = annual_forcing(k)[:165] if k == "hist1" else annual_forcing(k)
    gc.collect()
for k in ["hist", "ssp126", "ssp370", "ssp585"]:
    out["G_" + k] = annual_gmst(daily(k, ["tas"])); gc.collect()
np.savez(CACHE / "annual.npz", **out)
print({k: v.shape for k, v in out.items()})
