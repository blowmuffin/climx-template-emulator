"""Diagnostic: where the non-linearity of the warming-level driver sits. All variants use the five
response boxes with q >= 0; they differ in the term that lets the response grow with the forcing level:
  co2   : F_co2 * (1 + c * ln(CO2/CO2_1850))            (src/driver.py)
  ghg   : F_ghg * (1 + c * F_ghg)
  all   : f * (1 + c * f)  on the total effective forcing (GHG + aerosol)
  out   : T = T0 + L + c * L^2,  L = linear response of the total forcing
  none  : linear
Leave-one-scenario-out error vs the 21-yr smoothed GMST, all-fit residuals, and the SSP2-4.5 path."""
import sys; sys.path.insert(0, "src")
import numpy as np
from scipy.optimize import least_squares, nnls
from driver import SSPS, TAUS, box, components, running, series


def design(F, z, form):
    C = components(F)
    s_so2, s0, c = z[0], np.exp(z[1]), z[2]
    aer = s_so2 * (np.log1p(C[:, 5] / s0) - np.log1p(1.0 / s0))
    ghg = C[:, :5].sum(1)
    if form == "co2":
        f = C[:, 0] * (1 + c * C[:, 0] / 5.35) + C[:, 1:5].sum(1) + aer
    elif form == "ghg":
        f = ghg * (1 + c * ghg) + aer
    elif form == "all":
        f = (ghg + aer) * (1 + c * (ghg + aer))
    else:
        f = ghg + aer
    return np.stack([np.ones(len(f))] + [box(f, t) for t in TAUS], 1)


def fit(keys, form, w_hist=1.0):
    data = [series(k) for k in keys]

    def inner(z):
        A, y, w = [], [], []
        for i, (F, g) in enumerate(data):
            sl = slice(0, None) if i == 0 else slice(165, None)
            ww = np.ones(len(g)); ww[:165] = w_hist
            A.append(design(F, z, form)[sl]); y.append(g[sl]); w.append(ww[sl])
        A, y, sw = np.concatenate(A), np.concatenate(y), np.sqrt(np.concatenate(w))
        if form == "out":                               # T = T0 + L + c L^2 : solve q by nnls for fixed c iteratively
            Aw = A * sw[:, None]
            q, _ = nnls(np.concatenate([Aw, -Aw[:, :1]], 1), (y - 287.0) * sw)
            coef = np.concatenate([[q[0] - q[-1] + 287.0], q[1:-1]])
            L = A[:, 1:] @ coef[1:]
            pred = coef[0] + L + z[2] * L ** 2
            return coef, (pred - y) * sw
        Aw = A * sw[:, None]
        q, _ = nnls(np.concatenate([Aw, -Aw[:, :1]], 1), (y - 287.0) * sw)
        coef = np.concatenate([[q[0] - q[-1] + 287.0], q[1:-1]])
        return coef, (A @ coef - y) * sw

    def res_out(z):                                      # for 'out': refit q with the quadratic term removed from y
        return inner(z)[1]

    lo, hi = [-6, -4, -0.5], [3, 4, 1.0]
    if form == "none":
        lo[2], hi[2] = -1e-9, 1e-9
    best = None
    for s in (-0.5, -1.5):
        for l in (-1.0, 1.0):
            o = least_squares(res_out, [s, l, 0.0], bounds=(lo, hi), diff_step=1e-3)
            if best is None or o.cost < best.cost:
                best = o
    return best.x, inner(best.x)[0]


def predict(z, coef, key, form):
    A = design(series(key)[0], z, form)
    if form == "out":
        L = A[:, 1:] @ coef[1:]
        return coef[0] + L + z[2] * L ** 2
    return A @ coef


for form in ["none", "co2", "ghg", "all", "out"]:
    for wh in (1.0, 0.3):
        errs = []
        for hold in SSPS:
            z, coef = fit([k for k in SSPS if k != hold], form, wh)
            e = (predict(z, coef, hold, form) - running(series(hold)[1], 21))[165:]
            errs.append(f"{np.sqrt((e ** 2).mean()):.3f}({e[26:46].mean():+.2f},{e[-10:].mean():+.2f})")
        z, coef = fit(SSPS, form, wh)
        p = predict(z, coef, "ssp245", form)
        ins = [np.sqrt((((predict(z, coef, k, form) - running(series(k)[1], 21))[165:]) ** 2).mean()) for k in SSPS]
        print(f"{form:5s} w_hist={wh}: LOSO rmse(2041-60,2091-00) 126 {errs[0]} 370 {errs[1]} 585 {errs[2]} | in-sample {np.round(ins, 3)} | "
              f"ssp245 2030 {p[180]:.2f} 2050 {p[200]:.2f} 2075 {p[225]:.2f} 2100 {p[250]:.2f} c={z[2]:.3f}", flush=True)
