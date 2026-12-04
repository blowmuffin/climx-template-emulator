"""Diagnostic: annual forcing series and GMST per scenario (lite)."""
import sys; sys.path.insert(0, "src")
import numpy as np
from analog import annual_forcing, annual_gmst, running
from common import daily, GHG, AER
np.set_printoptions(precision=3, suppress=True, linewidth=200)
print("cols:", ["lnCO2"] + GHG[1:] + AER)
for k in ["hist1", "ssp126", "ssp245", "ssp370", "ssp585"]:
    F = annual_forcing(k); print(k, F.shape)
    for i in ([0, 50, 100, 150, 164] if k == "hist1" else [0, 15, 35, 60, 85]):
        print("  ", i, np.exp(F[i, 0]).round(1), F[i, 1:5].round(1), (F[i, 5:] * 1e12).round(3))
for k in ["hist", "ssp126", "ssp370", "ssp585"]:
    g = annual_gmst(daily(k, ["tas"])); print(k, len(g), g[:5].round(2), running(g, 11)[[0, len(g)//2, -1]].round(2))
