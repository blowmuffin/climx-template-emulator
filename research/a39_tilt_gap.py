"""A39 diagnostic (IDEAS.md A39, build v17): mean signed pick gap (template level - target level), plain nearest picks
against tilt=1 (core.tilt_window), per period 2015-2040 / 2041-2070 / 2071-2100 / all, for the three hold-outs and
the SSP2-4.5 build. Pool and levels exactly as research/a37a_pick_gap.py (native land pool: hist 1961-2014 + training
SSPs, 365-day years, Driver.template_level(key, early=2, tlevel=5); target Driver.level(target, 2)[165:]).
T = temperature picks (K=128), P = rain picks (K_pr=200). No daily data.
Run: .venv/Scripts/python.exe -P research/a39_tilt_gap.py > cache/log_a39_tilt_gap.txt
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "research"))

from a37a_pick_gap import EARLY, KP, KT, native_pool   # noqa: E402
from core import nearest_picks                          # noqa: E402
from driver import SSPS, Driver                         # noqa: E402

PERIODS = [("2015-2040", 0, 26), ("2041-2070", 26, 56), ("2071-2100", 56, 86), ("all", 0, 86)]


def report(name, drv, train, target):
    pool, g = native_pool(drv, train)
    g_t = drv.level(target, EARLY)[165:]
    print(f"\n== {name}: pool {len(pool)} years, target level {g_t[0]:.3f} -> {g_t[-1]:.3f} K")
    for kind, K in (("T", KT), ("P", KP)):
        K = min(K, len(pool))
        p0, p1 = nearest_picks(g, g_t, K), nearest_picks(g, g_t, K, tilt=1)
        d0, d1 = g[p0] - g_t[:, None], g[p1] - g_t[:, None]
        print(f"  {kind} K={K}: |dg| mean plain {np.abs(d0).mean():.3f} / tilt {np.abs(d1).mean():.3f}; "
              f"members changed {np.mean([len(set(a) - set(b)) for a, b in zip(p0, p1)]) / K:.3f}")
        print("    signed gap plain / tilt: " + ", ".join(
            f"{pn} {d0[a:b].mean():+.4f} / {d1[a:b].mean():+.4f}" for pn, a, b in PERIODS))


def main():
    for hold in SSPS:
        train = [k for k in SSPS if k != hold]
        report(f"hold-out {hold}", Driver().fit(train), train, hold)
    report("SSP2-4.5 build", Driver().fit(SSPS), SSPS, "ssp245")


if __name__ == "__main__":
    main()
