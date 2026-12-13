"""Divergence pass 6, idea B4 kill test: driver with one extra coefficient e, the efficacy of the non-CO2
greenhouse forcing relative to CO2 (g = F_co2 + e * F_nonco2, then the 'ghg' growth term as src/driver.py).
e = 1 is the reference. LOSO rmse vs the 21-yr smoothed GMST (as research/a38_aerosol_species.py) and the SSP2-4.5
path difference. Kill: rmse not below 0.108 / 0.033 / 0.054 K on all three, or the path moves < 0.03 K."""
import sys; sys.path.insert(0, "src")
import numpy as np
from scipy.optimize import least_squares
from driver import SSPS, Driver, box, components, running, series

class Eff(Driver):
    def design(self, F, z):
        C = components(F)
        e = z[3] if len(z) > 3 else 1.0
        ghg = C[:, 0] + e * C[:, 1:5].sum(1)
        g = ghg * (1 + z[2] * ghg)
        s0 = np.exp(z[1])
        f = g + z[0] * (np.log1p(C[:, 5] / s0) - np.log1p(1.0 / s0))
        return np.stack([np.ones(len(f))] + [box(f, t) for t in self.taus], 1)
    def fit(self, keys):
        data = [series(k) for k in keys]
        lo, hi = [-6, -4, -0.5, 0.2], [3, 4, 1.0, 3.0]
        best = None
        for s in (-0.5, -1.5):
            for l in (-1.0, 1.0):
                for e0 in (0.7, 1.0, 1.4):
                    o = least_squares(lambda z: self._inner(z, data)[1], [s, l, 0.0, e0], bounds=(lo, hi), diff_step=1e-3)
                    if best is None or o.cost < best.cost:
                        best = o
        self.z = best.x; self.coef, r = self._inner(self.z, data); self.keys = list(keys)
        return self

for name, cls in (("ref", Driver), ("eff", Eff)):
    out = []
    for hold in SSPS:
        d = cls().fit([k for k in SSPS if k != hold])
        e = (d.predict(hold) - running(series(hold)[1], 21))[165:]
        out.append(f"{hold} {np.sqrt((e**2).mean()):.4f} (e={d.z[3] if len(d.z) > 3 else 1:.2f})")
    d = cls().fit(SSPS); p = d.predict("ssp245")
    if name == "ref": pref = p
    print(f"{name}: LOSO rmse " + " | ".join(out) + f" | full z={np.round(d.z, 3)}")
    print(f"     ssp245 path - ref: max|d| {np.abs(p - pref)[165:].max():.3f} K; 2050 {p[200]-pref[200]:+.3f} 2100 {p[250]-pref[250]:+.3f}")
