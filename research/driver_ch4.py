"""Diagnostic: does a fitted efficacy for the non-CO2 gases (CH4 alone, or CH4+N2O+CFCs) change the
hold-out error or the SSP2-4.5 path? Same driver otherwise (form 'ghg', native series)."""
import sys; sys.path.insert(0, "src")
import numpy as np
import driver as D
from scipy.optimize import least_squares

class Dw(D.Driver):
    def __init__(self, which): super().__init__(); self.which = which
    def design(self, F, z):
        C = D.components(F).copy()
        C[:, self.which] *= np.exp(z[3])
        ghg = C[:, :5].sum(1); g = ghg * (1 + z[2] * ghg); s0 = np.exp(z[1])
        f = g + z[0] * (np.log1p(C[:, 5] / s0) - np.log1p(1.0 / s0))
        return np.stack([np.ones(len(f))] + [D.box(f, t) for t in self.taus], 1)
    def fit(self, keys):
        data = [D.series(k) for k in keys]; best = None
        for s in (-0.5, -1.5):
            o = least_squares(lambda z: self._inner(z, data)[1], [s, 1.0, 0.03, 0.0], bounds=([-6, -4, -0.5, -1.5], [3, 4, 1.0, 1.5]), diff_step=1e-3)
            if best is None or o.cost < best.cost: best = o
        self.z = best.x; self.coef, _ = self._inner(self.z, data); self.keys = list(keys); return self

print("SSP gas levels 2100 relative to 2015 (CO2 ln-ratio, CH4, N2O ratio):")
for k in D.SSPS + ["ssp245"]:
    F = D.series(k)[0]; print("  ", k, round(F[250, 0] - F[165, 0], 3), round(F[250, 1] / F[165, 1], 2), round(F[250, 2] / F[165, 2], 2))
for name, which in [("base", None), ("CH4 free", [1]), ("CH4+N2O+CFC free", [1, 2, 3, 4])]:
    errs = []
    for hold in D.SSPS:
        d = (D.Driver() if which is None else Dw(which)).fit([k for k in D.SSPS if k != hold])
        e = (d.predict(hold) - D.running(D.series(hold)[1], 21))[165:]; errs.append(np.sqrt((e ** 2).mean()))
    d = (D.Driver() if which is None else Dw(which)).fit(D.SSPS); p = d.predict("ssp245")
    print(f"{name:18s} hold-out rmse {np.round(errs, 3)} | ssp245 warming since 2015: 2030 {p[180]-p[165]:.2f} 2050 {p[200]-p[165]:.2f} 2075 {p[225]-p[165]:.2f} 2100 {p[250]-p[165]:.2f}" + ("" if which is None else f"  weight {np.exp(d.z[3]):.2f}"))
