"""Divergence pass 6 kill tests on the picks (no daily data; pool and picks reconstructed as in
research/a37a_pick_gap.py, cfg of the best file: K=128, early=2, tlevel=5, hist 1961-2014).
 A3: share of member-years drawn from hist 1961-1990 (the threshold base period), per period.
 B2: share of member-years from 'volcanic' hist years (driver residual < -0.15 K, plus next year if < -0.10 K).
 B1: effective pool size N_eff = 1/sum(w^2) of pool usage per period, and the member count K(y) if each target
     year took all pool years within 0.30 K of its level (distance cap)."""
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "research"))
from core import nearest_picks
from driver import SSPS, Driver, series
from a37a_pick_gap import native_pool, EARLY, TLEVEL, PERIODS
K = 128

def run(name, drv, train, target):
    pool, g = native_pool(drv, train)
    g_t = drv.level(target, EARLY)[165:]
    picks = nearest_picks(g, g_t, K)
    hk = train[0]
    res = series(hk)[1][:165] - drv.level(hk, EARLY)[:165]      # hist residual 1850-2014
    volc = set()
    for i in range(111, 165):
        if res[i] < -0.15:
            volc.add(1850 + i)
            if i + 1 < 165 and res[i + 1] < -0.10:
                volc.add(1851 + i)
    base = np.array([k == "hist" and 1961 <= y <= 1990 for k, y in pool])
    isv = np.array([k == "hist" and y in volc for k, y in pool])
    print(f"\n== {name}: pool {len(pool)}, volcanic years {sorted(volc)}")
    for pn, a, b in PERIODS:
        p = picks[a:b].ravel()
        w = np.bincount(p, minlength=len(pool)) / p.size
        print(f"  {pn}: base-period share {base[p].mean()*100:5.2f} %, volcanic share {isv[p].mean()*100:5.2f} %, "
              f"N_eff {1/np.sum(w**2):6.1f}, distinct {np.count_nonzero(w)}")
    for dec in range(2015, 2100, 10):
        a, b = dec - 2015, min(dec - 2005, 86)
        print(f"    {dec}s base share {base[picks[a:b].ravel()].mean()*100:5.2f} %", end="")
    print()
    kc = (np.abs(g[None, :] - g_t[:, None]) <= 0.30).sum(1)
    print(f"  K(y) cap 0.30 K: min {kc.min()} median {int(np.median(kc))} max {kc.max()}; "
          f"share of years within +-15 % of 128: {np.mean(np.abs(kc - 128) <= 0.15 * 128)*100:.0f} %")
    print("    per period median K(y): " + ", ".join(f"{pn} {int(np.median(kc[a:b]))}" for pn, a, b in PERIODS))

drv = Driver().fit(SSPS)
run("SSP2-4.5 build", drv, SSPS, "ssp245")
for hold in SSPS:
    tr = [k for k in SSPS if k != hold]
    run(f"hold-out {hold}", Driver().fit(tr), tr, hold)
