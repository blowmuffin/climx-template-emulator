"""A37(a) (IDEAS.md A37, plans/NEXT_SESSION.md step 2 item 1): mean signed gap of the picks.

For the SSP2-4.5 build of the best-file cfg (v11kp: K=128 temperature members, K_pr=200 rain members,
early=2, tlevel=5, no same_frac / wscale / so2_sel) and for the three leave-one-scenario-out hold-outs,
reconstruct the native land pool and its template levels exactly as pipeline.make_pool / prepare do
(hist 1961-2014 + training SSPs, 365-day years only, Driver.template_level(key, early, tlevel)), the target
levels as pipeline.run does (Driver.level(target, early)[165:]), and the picks with core.nearest_picks.
Prints, per period (2015-2040, 2041-2070, 2071-2100, all), the mean signed gap template level minus target
level over all members, and |dg| mean / max (to check against the Kaggle logs: build b11 printed
land T |dg| mean 0.343 max 0.854, land P 0.497 / 1.199, pool 308 years).
No daily data: the day counts per year come from cache/lite_meta.json (same calendar as the native stores;
the pool size is checked against the native logs).
Gate (written before the run): |gap| < 0.1 K in every period -> drop.
Run: .venv/Scripts/python.exe -P research/a37a_pick_gap.py > cache/log_a37_a.txt
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import lite                                     # noqa: E402
from core import nearest_picks                  # noqa: E402
from driver import SSPS, Driver                 # noqa: E402

EARLY, TLEVEL, KT, KP = 2, 5, 128, 200
PERIODS = [("2015-2040", 0, 26), ("2041-2070", 26, 56), ("2071-2100", 56, 86), ("all", 0, 86)]


def native_pool(drv, train):
    """[(key, year)] and template levels, as pipeline.make_pool with hist_from=None (hist = 1961-2014)."""
    pool, g = [], []
    for key in ["hist"] + list(train):
        gg = drv.template_level(train[0] if key == "hist" else key, EARLY, TLEVEL)
        m = lite.META[key]
        for y, nd in zip(m["years"], m["ndays"]):
            if key == "hist" and y < 1961:
                continue
            if nd == 365:
                pool.append((key, y)); g.append(gg[y - 1850])
    return pool, np.array(g)


def report(name, drv, train, target):
    pool, g = native_pool(drv, train)
    g_t = drv.level(target, EARLY)[165:]
    print(f"\n== {name}: target {target}, train {train}, pool {len(pool)} years "
          f"(hist {sum(k == 'hist' for k, _ in pool)}), target level {g_t[0]:.3f} -> {g_t[-1]:.3f} K")
    for kind, K in (("T", KT), ("P", KP)):
        K = min(K, len(pool))
        picks = nearest_picks(g, g_t, K)
        d = g[picks] - g_t[:, None]                       # (86, K) signed gap
        print(f"  {kind} K={K}: |dg| mean {np.abs(d).mean():.3f} max {np.abs(d).max():.3f}, "
              f"templates used {len(np.unique(picks))}")
        for pn, a, b in PERIODS:
            print(f"    {pn}: signed gap mean {d[a:b].mean():+.4f} K (per-year range {d[a:b].mean(1).min():+.3f} .. "
                  f"{d[a:b].mean(1).max():+.3f}), |dg| mean {np.abs(d[a:b]).mean():.3f}")
        yrs = [2015, 2030, 2050, 2070, 2085, 2095, 2100]
        print("    per-year gap " + ", ".join(f"{y}: {d[y - 2015].mean():+.3f}" for y in yrs))


def main():
    drv = Driver().fit(SSPS)
    report("SSP2-4.5 build", drv, SSPS, "ssp245")
    for hold in SSPS:
        train = [k for k in SSPS if k != hold]
        report(f"hold-out {hold}", Driver().fit(train), train, hold)


if __name__ == "__main__":
    main()
