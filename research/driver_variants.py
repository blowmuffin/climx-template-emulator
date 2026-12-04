"""Diagnostic: structural variants of the GMST driver, judged by leave-one-scenario-out error
against the held-out scenario's 21-yr smoothed GMST (lite). Not used by any submission directly."""
import sys; sys.path.insert(0, "src")
import numpy as np
from scipy.optimize import least_squares, nnls
from analog import running
from driver import SSPS, box, components, series  # variants kept for the record; the chosen one lives in src/driver.py

TAUS = [2.0, 8.0, 30.0, 120.0, 500.0]


def design(F, s_so2, s0, c2, taus):
    C = components(F)
    lc = C[:, 0] / 5.35
    g = C[:, 0] * (1 + c2 * lc) + C[:, 1:5].sum(1)
    a = np.log1p(C[:, 5] / s0) - np.log1p(1.0 / s0)
    f = g + s_so2 * a
    return np.stack([np.ones(len(f))] + [box(f, t) for t in taus], 1), f


def fit(keys, taus=TAUS, quad=False, w_hist=1.0, loss="linear"):
    data = [series(k) for k in keys]

    def stack(z):
        s_so2, ls0 = z[0], z[1]
        c2 = z[2] if quad else 0.0
        A, y, w = [], [], []
        for i, (F, g) in enumerate(data):
            D, _ = design(F, s_so2, np.exp(ls0), c2, taus)
            sl = slice(0, None) if i == 0 else slice(165, None)
            A.append(D[sl]); y.append(g[sl])
            ww = np.ones(len(g)); ww[:165] = w_hist; w.append(ww[sl])
        return np.concatenate(A), np.concatenate(y), np.concatenate(w)

    def inner(z):
        A, y, w = stack(z)
        # T0 free (shift y), q >= 0 via nnls on centred columns
        sw = np.sqrt(w)
        Aw, yw = A * sw[:, None], (y - 287.0) * sw
        Apos = np.concatenate([Aw, -Aw[:, :1]], 1)          # intercept of either sign
        q, _ = nnls(Apos, yw)
        coef = np.concatenate([[q[0] - q[-1] + 287.0], q[1:-1]])
        return coef, (A @ coef - y) * sw

    def res(z):
        return inner(z)[1]

    best = None
    for s in [-0.5, -1.5]:
        for l in [-1.0, 1.0]:
            z0 = [s, l] + ([0.0] if quad else [])
            lo = [-6, -4] + ([-0.5] if quad else []); hi = [3, 4] + ([1.0] if quad else [])
            o = least_squares(res, z0, bounds=(lo, hi), loss=loss, f_scale=0.15, diff_step=1e-3)
            if best is None or o.cost < best.cost:
                best = o
    coef, r = inner(best.x)
    return best.x, coef


def predict(z, coef, key, taus=TAUS, quad=False):
    D, f = design(series(key)[0], z[0], np.exp(z[1]), z[2] if quad else 0.0, taus)
    return D @ coef, f


def report(name, **kw):
    pk = {k: v for k, v in kw.items() if k in ("taus", "quad")}
    print(name)
    for hold in SSPS:
        z, coef = fit([k for k in SSPS if k != hold], **kw)
        p, _ = predict(z, coef, hold, **pk)
        e = (p - running(series(hold)[1], 21))[165:]
        print(f"   hold {hold}: rmse {np.sqrt((e**2).mean()):.3f} 2015-24 {e[:10].mean():+.3f} "
              f"2041-60 {e[26:46].mean():+.3f} 2091-00 {e[-10:].mean():+.3f}   q={np.round(coef[1:],2)} z={np.round(z,2)}")
    z, coef = fit(SSPS, **kw)
    out = []
    for k in SSPS:
        p, _ = predict(z, coef, k, **pk)
        e = (p - running(series(k)[1], 21))[165:]
        out.append(f"{k} {np.sqrt((e**2).mean()):.3f}/{e[-10:].mean():+.2f}")
    p, f = predict(z, coef, "ssp245", **pk)
    print("   all-fit resid (rmse/late): " + "  ".join(out) + f" | ssp245 2015 {p[165]:.2f} 2050 {p[200]:.2f} 2100 {p[250]:.2f}  q={np.round(coef[1:],2)} z={np.round(z,2)}")


if __name__ == "__main__":
    report("5-box nnls")
    report("5-box nnls + quad CO2", quad=True)
    report("5-box nnls, hist weight 0.3", w_hist=0.3)
    report("5-box nnls, soft_l1", loss="soft_l1")
    report("3-box (4,40,400)", taus=[4.0, 40.0, 400.0])
    report("5-box + quad, hist 0.3", quad=True, w_hist=0.3)
