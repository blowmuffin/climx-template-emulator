"""A38: aerosol species beyond global SO2 in the warming-path model (research only; src/driver.py untouched).

Gate (IDEAS.md A38, written 12-13 01:11 before any run): keep only if the leave-one-scenario-out rmse
is below the reference 0.108 (SSP1-2.6) / 0.033 (SSP3-7.0) / 0.054 K (SSP5-8.5) on ALL three hold-outs
AND the all-fit SSP2-4.5 path moves by at least 0.03 K; else drop.

Forcing columns in cache/annual.npz (src/common.py GHG + AER, global means of the lite emission maps):
  0 ln CO2, 1 CH4, 2 N2O, 3 CFC11eq, 4 CFC12, 5 BC_AX, 6 BC_N, 7 OM_NI (organic carbon), 8 SO2, 9 SO4_PR.
BC_AX / BC_N have identical ratios to 1850, as do SO2 / SO4_PR; no NH3 or NOx in the data.

Forms (chosen before any hold-out number was read):
  ref   : src/driver.py Driver(form="ghg") as is, re-implemented here and checked against it.
  bc    : ref + s_bc * (BC/BC_1850 - 1)  (absorbing aerosol, forcing linear in emission; sign free).
  oc    : ref + s_oc * (OM/OM_1850 - 1)  (a second scattering species; sign free).
  split : the sulphur term gets its own five response boxes (non-negative weights, s_so2 fixed at -1 so
          that the box weights carry the amplitude): the aerosol response may be faster or slower than
          the greenhouse one (a fast/slow split of the aerosol term).
Each extra parameter is fitted non-linearly with the same multistart as the driver.

Usage: python -P research/a38_aerosol_species.py   (seconds)
"""
import sys; sys.path.insert(0, "src")
import numpy as np
from scipy.optimize import least_squares, nnls
from driver import SSPS, TAUS, Driver, box, components, running, series

FORMS = ["ref", "bc", "oc", "split"]


def extra_cols(F):
    return F[:, 5] / F[0, 5] - 1.0, F[:, 7] / F[0, 7] - 1.0     # BC ratio - 1, OM ratio - 1


def design(F, z, form):
    C = components(F)
    ghg = C[:, :5].sum(1)
    if form == "split":
        s0, c2 = np.exp(z[0]), z[1]
        g = ghg * (1 + c2 * ghg)
        aer = -(np.log1p(C[:, 5] / s0) - np.log1p(1.0 / s0))
        return np.stack([np.ones(len(g))] + [box(g, t) for t in TAUS] + [box(aer, t) for t in TAUS], 1)
    s0, c2 = np.exp(z[1]), z[2]
    f = ghg * (1 + c2 * ghg) + z[0] * (np.log1p(C[:, 5] / s0) - np.log1p(1.0 / s0))
    bc, oc = extra_cols(F)
    if form == "bc":
        f = f + z[3] * bc
    elif form == "oc":
        f = f + z[3] * oc
    return np.stack([np.ones(len(f))] + [box(f, t) for t in TAUS], 1)


def inner(z, data, form):
    A, y = [], []
    for i, (F, g) in enumerate(data):
        sl = slice(0, None) if i == 0 else slice(165, None)
        A.append(design(F, z, form)[sl]); y.append(g[sl])
    A, y = np.concatenate(A), np.concatenate(y)
    y0 = float(np.round(y.mean()))
    q, _ = nnls(np.concatenate([A, -A[:, :1]], 1), y - y0)
    coef = np.concatenate([[q[0] - q[-1] + y0], q[1:-1]])
    return coef, A @ coef - y


def fit(keys, form):
    data = [series(k) for k in keys]
    if form == "split":
        starts = [[l, 0.0] for l in (-1.0, 1.0)]
        lo, hi = [-4, -0.5], [4, 1.0]
    else:
        starts = [[s, l, 0.0] + ([0.0] if form != "ref" else []) for s in (-0.5, -1.5) for l in (-1.0, 1.0)]
        lo, hi = [-6, -4, -0.5], [3, 4, 1.0]
        if form != "ref":
            lo, hi = lo + [-3.0], hi + [3.0]
    best = None
    for x0 in starts:
        o = least_squares(lambda z: inner(z, data, form)[1], x0, bounds=(lo, hi), diff_step=1e-3)
        if best is None or o.cost < best.cost:
            best = o
    coef, r = inner(best.x, data, form)
    return best.x, coef, float(np.sqrt(np.mean(r ** 2)))


def predict(z, coef, key, form):
    return design(series(key)[0], z, form) @ coef


def main():
    # check: ref re-implementation equals src/driver.py
    for keys in [[k for k in SSPS if k != h] for h in SSPS] + [SSPS]:
        z, coef, _ = fit(keys, "ref")
        d = Driver().fit(keys)
        dif = max(np.abs(predict(z, coef, k, "ref") - d.predict(k)).max() for k in SSPS + ["ssp245"])
        print(f"check ref vs src/driver.py, fit on {keys}: max |diff| {dif:.2e} K")
    yrs = np.arange(1850, 2101)
    periods = [(2015, 2040), (2041, 2070), (2071, 2100)]
    paths = {}
    for form in FORMS:
        out = []
        for hold in SSPS:
            z, coef, _ = fit([k for k in SSPS if k != hold], form)
            e = (predict(z, coef, hold, form) - running(series(hold)[1], 21))[165:]
            out.append(f"{hold} {np.sqrt((e ** 2).mean()):.4f} (2041-60 {e[26:46].mean():+.3f}, 2091-00 {e[-10:].mean():+.3f})")
        z, coef, rf = fit(SSPS, form)
        paths[form] = predict(z, coef, "ssp245", form)
        print(f"{form:5s} LOSO rmse: " + " | ".join(out))
        print(f"      all-fit rmse {rf:.4f} z={np.round(z, 3)} q={np.round(coef[1:], 3)}")
    ref = paths["ref"]
    for form in FORMS[1:]:
        dd = (paths[form] - ref)[165:]
        y = yrs[165:]
        per = "  ".join(f"{a}-{b} max|d| {np.abs(dd[(y >= a) & (y <= b)]).max():.3f} mean {dd[(y >= a) & (y <= b)].mean():+.3f}"
                        for a, b in periods)
        print(f"ssp245 path {form} - ref (K, 2015-2100): max|d| {np.abs(dd).max():.3f}  {per}")
        p = paths[form]
        print(f"      {form} path 2030 {p[180]:.2f} 2050 {p[200]:.2f} 2075 {p[225]:.2f} 2100 {p[250]:.2f}"
              f"  (ref {ref[180]:.2f} {ref[200]:.2f} {ref[225]:.2f} {ref[250]:.2f})")


if __name__ == "__main__":
    main()
