"""Check core.Scorer (lite weights) against the official metric through common.score_indices."""
import sys; sys.path.insert(0, "src")
import numpy as np, xarray as xr
import lite
from common import COLS, score_indices, truth_indices
sc, thr = lite.scorer(), lite.thresholds()
a, b = lite.truth("ssp370", thr), lite.truth("ssp585", thr)
ta, tb = truth_indices("ssp370"), truth_indices("ssp585")
tot, per = sc.score(a, b)
tot2, per2 = score_indices(ta, tb, per_index=True)
print("mine", round(tot, 6), "official", round(tot2, 6))
for i, c in enumerate(COLS):
    print(f"  {c:7s} mine {per[i]:+.5f} official {per2[c]:+.5f}")
