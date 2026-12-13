"""Divergence pass 10a, diagnostic only: research/driver_boot.py (10-yr block bootstrap of the driver residuals,
40 refits) for the build driver and for the two-box driver (taus 4, 250): sd of the SSP2-4.5 path 2030/2050/2075/2100.
Usage: .venv/Scripts/python.exe -P research/d10a_boot.py"""
import sys; sys.path.insert(0, "src")
import numpy as np
import driver as D

D.series("ssp126"); orig = {k: v.copy() for k, v in D._cache.items()}
for name, kw in [("base", {}), ("taus4_250", dict(taus=(4.0, 250.0)))]:
    rng = np.random.default_rng(0)
    D._cache.update({k: v.copy() for k, v in orig.items()})
    base = D.Driver(**kw).fit(D.SSPS)
    fit = {k: base.predict(k) for k in D.SSPS}
    res = {k: D.series(k)[1] - fit[k] for k in D.SSPS}
    paths = []
    for b in range(40):
        hr = res["ssp126"][:165]; bl = [hr[i:i + 10] for i in range(0, 160, 10)]
        D._cache["G_hist"] = fit["ssp126"][:165] + np.concatenate([bl[j] for j in rng.integers(0, len(bl), 17)])[:165]
        for k in D.SSPS:
            r = res[k][165:]; bl = [r[i:i + 10] for i in range(0, 80, 10)]
            D._cache["G_" + k] = fit[k][165:] + np.concatenate([bl[j] for j in rng.integers(0, len(bl), 9)])[:86]
        paths.append(D.Driver(**kw).fit(D.SSPS).predict("ssp245")[[180, 200, 225, 250]])
    paths = np.array(paths)
    print(f"{name}: path {np.round(base.predict('ssp245')[[180, 200, 225, 250]], 3)}  bootstrap sd {np.round(paths.std(0), 3)}"
          f"  mean-fit {np.round(paths.mean(0) - base.predict('ssp245')[[180, 200, 225, 250]], 3)}")
D._cache.update(orig)
