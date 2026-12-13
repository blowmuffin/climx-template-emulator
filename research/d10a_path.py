"""Divergence pass 10a, diagnostic only (nothing a submission reads). How wrong can the SSP2-4.5 warming path be?
1. Structural driver variants: LOSO path error (vs 21-yr smoothed held-out GMST) by period, and the SSP2-4.5 path
   (2015-44 / 45-72 / 73-00 means) relative to the build driver (Driver() on all three SSPs).
2. AR(1)-prewhitened (GLS) fit.
3. All-fit residuals per SSP run: cross-run correlation and the common (3-run mean) residual by period, with SE.
4. LOSO test of a residual correction: held-out run's smoothed residual predicted from the training runs' residuals.
Usage: .venv/Scripts/python.exe -P research/d10a_path.py"""
import sys; sys.path.insert(0, "src")
import numpy as np
from scipy.optimize import nnls
import driver as D

P = [(165, 195), (195, 223), (223, 251)]          # 2015-44, 2045-72, 2073-2100


def pm(x):
    return [float(np.nanmean(x[a:b])) for a, b in P]


class GLS(D.Driver):
    rho = 0.5

    def _inner(self, z, data):
        A, y = [], []
        for i, (F, g) in enumerate(data):
            sl = slice(0, None) if i == 0 else slice(165, None)
            a, yy = self.design(F, z)[sl], g[sl]
            ww = np.sqrt(self.w_hist) if i == 0 else 1.0
            A.append((a[1:] - self.rho * a[:-1]) * ww); y.append((yy[1:] - self.rho * yy[:-1]) * ww)
        A, y = np.concatenate(A), np.concatenate(y)
        y0 = float(np.round(y.mean() / (1 - self.rho)))
        q, _ = nnls(np.concatenate([A, -A[:, :1]], 1), y - y0 * (1 - self.rho))
        coef = np.concatenate([[q[0] - q[-1] + y0], q[1:-1]])
        return coef, A @ coef - y


def variants():
    V = {"base": lambda: D.Driver()}
    V["noquad"] = lambda: D.Driver(quad=False)
    V["co2form"] = lambda: D.Driver(form="co2")
    for w in (0.3, 3.0):
        V[f"w_hist{w}"] = (lambda w=w: lambda: D.Driver(w_hist=w))()
    for name, t in [("taus3_4_30_300", (4, 30, 300)), ("taus2_250", (4.0, 250.0)), ("taus1_10_100_1000", (1, 10, 100, 1000)),
                    ("taus_dense", (1, 2, 4, 8, 16, 32, 64, 128, 256, 512)), ("taus_no500", (2, 8, 30, 120))]:
        V[name] = (lambda t=t: lambda: D.Driver(taus=t))()
    for rho in (0.3, 0.6):
        def mk(rho=rho):
            g = GLS(); g.rho = rho; return g
        V[f"gls{rho}"] = mk
    return V


def run():
    s = lambda k: D.running(D.series(k)[1], 21)
    base = D.Driver().fit(D.SSPS)
    p0 = base.predict("ssp245")
    print("build path 2015-44/45-72/73-00 means:", np.round(pm(p0), 3))
    print(f"{'variant':20s} {'LOSO 126 by period':>24s} {'LOSO 370':>22s} {'LOSO 585':>22s} rmse(126/370/585)    245 - build")
    rows = {}
    for name, mk in variants().items():
        errs, rm = [], []
        for hold in D.SSPS:
            d = mk().fit([k for k in D.SSPS if k != hold])
            e = (d.predict(hold) - s(hold))[165:]
            errs.append(pm(np.r_[np.zeros(165), e])); rm.append(np.sqrt((e ** 2).mean()))
        d = mk().fit(D.SSPS)
        dp = pm(d.predict("ssp245") - p0)
        rows[name] = (rm, dp, d.predict("ssp245"))
        f = lambda v: "/".join(f"{x:+.3f}" for x in v)
        print(f"{name:20s} {f(errs[0]):>24s} {f(errs[1]):>22s} {f(errs[2]):>22s} {'/'.join(f'{x:.3f}' for x in rm)}  {f(dp)}")
    ok = [n for n, (rm, _, _) in rows.items() if all(r <= b * 1.15 for r, b in zip(rm, rows["base"][0]))]
    paths = np.array([rows[n][2] for n in ok])
    print("variants with LOSO rmse within 15 % of base on all three:", ok)
    print("  spread of their 245 path (max-min) by period:", np.round(pm(paths.max(0) - paths.min(0)), 3),
          " mean - build:", np.round(pm(paths.mean(0) - p0), 3))

    # 3. residuals of the build fit
    print("\nAll-fit residuals (annual GMST - fit), SSP years 2017-2100:")
    R = {k: (D.series(k)[1] - base.predict(k))[167:] for k in D.SSPS}
    for k in D.SSPS:
        r = R[k]; ac = np.corrcoef(r[1:], r[:-1])[0, 1]
        print(f"  {k}: sd {r.std():.3f}  lag1 {ac:.2f}  by period {np.round(pm(np.r_[np.full(167, np.nan), r]), 3)}")
    for a, b in [("ssp126", "ssp370"), ("ssp126", "ssp585"), ("ssp370", "ssp585")]:
        print(f"  corr {a}-{b}: annual {np.corrcoef(R[a], R[b])[0, 1]:+.2f}  11-yr {np.corrcoef(D.running(R[a], 11), D.running(R[b], 11))[0, 1]:+.2f}")
    m = np.mean([R[k] for k in D.SSPS], 0)
    se = np.std([R[k] for k in D.SSPS], 0, ddof=1) / np.sqrt(3)
    print("  common residual (3-run mean) 2017-26/27-36/37-46/47-56/57-66/67-76/77-86/87-2100:",
          np.round([m[i:i + 10].mean() for i in range(0, 84, 10)], 3))
    print("  its SE per decade (from run scatter):", np.round([se[i:i + 10].mean() / np.sqrt(10 / 3) for i in range(0, 84, 10)], 3))
    hr = (D.series("ssp126")[1] - base.predict("ssp126"))[:165]
    print("  hist residual 1961-90 / 1991-2014 mean:", round(hr[111:141].mean(), 3), round(hr[141:165].mean(), 3))

    # 4. LOSO residual-correction test
    print("\nLOSO residual correction: held-out smoothed error with the training runs' mean 21-yr residual added")
    for hold in D.SSPS:
        tr = [k for k in D.SSPS if k != hold]
        d = D.Driver().fit(tr)
        corr = np.mean([D.running(D.series(k)[1] - d.predict(k), 21) for k in tr], 0)
        corr[:167] = 0
        e0 = (d.predict(hold) - s(hold))[167:]; e1 = e0 + corr[167:]
        print(f"  {hold}: rmse {np.sqrt((e0**2).mean()):.3f} -> {np.sqrt((e1**2).mean()):.3f}; by period "
              f"{np.round(pm(np.r_[np.full(167, np.nan), e0]), 3)} -> {np.round(pm(np.r_[np.full(167, np.nan), e1]), 3)}")
    cb = np.mean([D.running(D.series(k)[1] - base.predict(k), 21) for k in D.SSPS], 0)
    print("  build: correction on the 245 path by period:", np.round(pm(np.r_[np.full(167, np.nan), cb[167:]]), 3))


if __name__ == "__main__":
    run()
