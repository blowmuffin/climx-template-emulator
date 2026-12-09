"""Global warming-level driver with memory (replaces B1's inertia-free ridge).

Effective forcing from the provided forcings (relative to 1850):
  f(t) = F_ghg*(1 + c2*F_ghg),  F_ghg = F_co2 + F_ch4 + F_n2o + F_cfc11eq + F_cfc12      (form 'ghg', chosen 12-05:
         best leave-one-scenario-out error of the forms in research/driver_forms.py; 'co2' puts c2 on CO2 only)
         + s_so2 * [ln(1 + E/s0) - ln(1 + 1/s0)]            E = global-mean SO2 emission / its 1850 value
  GHG terms use the standard simplified expressions (5.35 ln C; 0.036 sqrt M; 0.12 sqrt N;
  0.26 / 0.32 W m-2 ppb-1 for CFC-11eq / CFC-12); c2 lets the response per unit CO2 forcing grow
  with the forcing level (fitted; without it the hold-out error is twice as large).
Response: T(t) = T0 + sum_k q_k * box_k(f), boxes with fixed time scales 2, 8, 30, 120, 500 years,
q_k >= 0 (non-negative least squares), so only s_so2, s0, c2 are fitted non-linearly.
Fitted on annual global-mean tas of the continuous runs hist -> SSP (1850-2100), training scenarios only.
Inputs come from cache/annual.npz (research/build_annual.py).

Usage: python -P src/driver.py            # leave-one-scenario-out table + SSP2-4.5 path
"""
from __future__ import annotations

import sys

import numpy as np

import os
from pathlib import Path

from scipy.optimize import least_squares, nnls

CACHE = Path(os.environ.get("CLIMX_CACHE", Path(__file__).resolve().parents[1] / "cache"))

SSPS = ["ssp126", "ssp370", "ssp585"]
TAUS = (2.0, 8.0, 30.0, 120.0, 500.0)
TARGET = os.environ.get("CLIMX_LEVEL", "G")      # "G": global-mean tas; "L": mean tas over the scored land regions
_cache: dict = {}


def running(x: np.ndarray, w: int) -> np.ndarray:
    if w <= 1:
        return x
    xp = np.pad(x, (w // 2, w - 1 - w // 2), mode="edge")
    return np.convolve(xp, np.ones(w) / w, mode="valid")


def series(key: str):
    """(forcing matrix 1850-2100 (251, 10), annual gmst (251,) or None) for the run hist -> key."""
    if not _cache:
        _cache.update(np.load(CACHE / os.environ.get("CLIMX_ANNUAL", "annual.npz")))
    F = np.concatenate([_cache["F_hist1"], _cache["F_" + key]], 0)
    g = None if key == "ssp245" else np.concatenate([_cache[TARGET + "_hist"], _cache[TARGET + "_" + key]])
    return F, g


def components(F: np.ndarray) -> np.ndarray:
    """Columns: co2, ch4, n2o, cfc11eq, cfc12 forcing (W m-2, relative to 1850), so2 and bc emission ratios."""
    co2 = 5.35 * (F[:, 0] - F[0, 0])
    ch4 = 0.036 * (np.sqrt(F[:, 1] * 1e9) - np.sqrt(F[0, 1] * 1e9))
    n2o = 0.12 * (np.sqrt(F[:, 2] * 1e9) - np.sqrt(F[0, 2] * 1e9))
    c11 = 0.26 * (F[:, 3] - F[0, 3]) * 1e9
    c12 = 0.32 * (F[:, 4] - F[0, 4]) * 1e9
    so2 = F[:, 8] / F[0, 8]
    bc = (F[:, 5] + F[:, 6]) / (F[0, 5] + F[0, 6])
    return np.stack([co2, ch4, n2o, c11, c12, so2, bc], 1)


def box(F: np.ndarray, tau: float) -> np.ndarray:
    """One-box response dT/dt = (F - T)/tau at annual steps (exact for piecewise-constant F)."""
    a = np.exp(-1.0 / tau)
    out = np.zeros_like(F)
    x = 0.0
    for i, f in enumerate(F):
        x = a * x + (1 - a) * f
        out[i] = x
    return out


class Driver:
    def __init__(self, taus=TAUS, quad=True, w_hist=1.0, form="ghg"):
        self.taus, self.quad, self.w_hist, self.form = tuple(taus), quad, w_hist, form

    def design(self, F, z):
        C = components(F)
        c2 = z[2] if self.quad else 0.0
        ghg = C[:, :5].sum(1)
        if self.form == "ghg":                    # response per unit greenhouse forcing grows with its level
            g = ghg * (1 + c2 * ghg)
        else:                                     # "co2": the growth sits on the CO2 term only
            g = C[:, 0] * (1 + c2 * C[:, 0] / 5.35) + C[:, 1:5].sum(1)
        s0 = np.exp(z[1])
        f = g + z[0] * (np.log1p(C[:, 5] / s0) - np.log1p(1.0 / s0))
        return np.stack([np.ones(len(f))] + [box(f, t) for t in self.taus], 1)

    def _inner(self, z, data):
        A, y, w = [], [], []
        for i, (F, g) in enumerate(data):
            sl = slice(0, None) if i == 0 else slice(165, None)   # the historical years count once
            ww = np.ones(len(g)); ww[:165] = self.w_hist
            A.append(self.design(F, z)[sl]); y.append(g[sl]); w.append(ww[sl])
        A, y, sw = np.concatenate(A), np.concatenate(y), np.sqrt(np.concatenate(w))
        Aw = A * sw[:, None]
        y0 = float(np.round(y.mean()))
        q, _ = nnls(np.concatenate([Aw, -Aw[:, :1]], 1), (y - y0) * sw)
        coef = np.concatenate([[q[0] - q[-1] + y0], q[1:-1]])
        return coef, (A @ coef - y) * sw

    def fit(self, keys):
        data = [series(k) for k in keys]
        n = 3 if self.quad else 2
        lo, hi = [-6, -4, -0.5][:n], [3, 4, 1.0][:n]
        best = None
        for s in (-0.5, -1.5):
            for l in (-1.0, 1.0):
                o = least_squares(lambda z: self._inner(z, data)[1], [s, l, 0.0][:n], bounds=(lo, hi),
                                  diff_step=1e-3)
                if best is None or o.cost < best.cost:
                    best = o
        self.z = best.x
        self.coef, r = self._inner(self.z, data)
        self.rmse_fit = float(np.sqrt(np.mean(r ** 2)))
        self.keys = list(keys)
        return self

    def predict(self, key):
        """Forced annual GMST 1850-2100 (251 values) for the continuous run hist -> key."""
        return self.design(series(key)[0], self.z) @ self.coef

    def early_anomaly(self, n=5):
        """Mean of (annual GMST - fit) over the training SSPs in 2015..2015+n-1. All SSP runs branch from
        the same 2014 state, so this part of the internal variability is common to them (2015: about
        +0.4 K) and belongs to the first years of any SSP run, the test scenario included."""
        return np.mean([(series(k)[1] - self.predict(k))[165:165 + n] for k in self.keys], 0)

    def level(self, key, early=5):
        """Warming level 1850-2100 used by the emulator for run hist -> key: the forced fit plus the
        shared early anomaly in the first `early` SSP years."""
        g = self.predict(key).copy()
        if early:
            g[165:165 + early] += self.early_anomaly(early)
        return g

    def template_level(self, key, early=5, window=5, weight=1.0):
        """Warming level of the years of a TRAINING run hist -> key, used when they serve as templates:
        the forced fit, the shared early anomaly, and a `window`-year running mean of what remains of
        the run's own residual (its slow internal variability and, in the historical years, the volcanic
        episodes that the forcing file does not contain). window <= 1: no residual term."""
        g = self.level(key, early)
        if window and window > 1:
            g = g + weight * running(series(key)[1] - g, window)
        return g

    def so2_fast(self, key, tau=2.0):
        """(251,): the driver's sulphur forcing term of run hist -> key (W m-2, fitted s_so2, s0), passed
        through a one-box response with time scale tau years (a fast aerosol predictor)."""
        C = components(series(key)[0])
        s0 = np.exp(self.z[1])
        return box(self.z[0] * (np.log1p(C[:, 5] / s0) - np.log1p(1.0 / s0)), tau)

    def fast_slow(self, key, split=10.0):
        """(251, 2): the warming carried by the fast boxes (tau < split years) and by the slow ones."""
        D = self.design(series(key)[0], self.z)[:, 1:] * self.coef[1:]
        f = np.array(self.taus) < split
        return np.stack([D[:, f].sum(1), D[:, ~f].sum(1)], 1)


def log_so2(key, tau=2.0):
    """(251,): ln of the global SO2 emission relative to 1850 for run hist -> key, after a one-box response
    with time scale tau years applied to the ratio (started in equilibrium at 1850: box(ratio - 1) + 1).
    No fitted parameter enters, so the series is the same in every driver fit (build v9, template choice)."""
    r = components(series(key)[0])[:, 5]
    return np.log(box(r - 1.0, tau) + 1.0)


def main():
    for hold in SSPS:
        d = Driver().fit([k for k in SSPS if k != hold])
        e = (d.predict(hold) - running(series(hold)[1], 21))[165:]
        print(f"hold {hold}: rmse {np.sqrt((e ** 2).mean()):.3f}  2015-24 {e[:10].mean():+.3f}  "
              f"2041-60 {e[26:46].mean():+.3f}  2091-00 {e[-10:].mean():+.3f}  q={np.round(d.coef[1:], 2)} z={np.round(d.z, 2)}")
    d = Driver().fit(SSPS)
    g = d.predict("ssp245")
    print(f"all-fit rmse {d.rmse_fit:.3f} (annual, incl. weather)  q={np.round(d.coef[1:], 2)} z={np.round(d.z, 2)}")
    print("ssp245 GMST 2015 %.2f 2030 %.2f 2050 %.2f 2075 %.2f 2100 %.2f" % tuple(g[[165, 180, 200, 225, 250]]))
    for k in SSPS:
        p = d.predict(k)
        print(f"   {k}: 2015 {p[165]:.2f} 2050 {p[200]:.2f} 2100 {p[250]:.2f}")


if __name__ == "__main__":
    main()
