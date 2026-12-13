"""Divergence pass 10a, diagnostic only. Jackknife sensitivity of the SSP2-4.5 path per credible driver variant
(two-SSP fit minus three-SSP fit, by period), fitted box weights q, and the forcing bracket of SSP2-4.5 (GHG forcing
and SO2 ratio of 245 against 126 / 370 by period). Usage: .venv/Scripts/python.exe -P research/d10a_jack.py"""
import sys; sys.path.insert(0, "src")
import numpy as np
import driver as D

P = [(165, 195), (195, 223), (223, 251)]
pm = lambda x: np.round([x[a:b].mean() for a, b in P], 3)
for name, kw in [("base", {}), ("taus4_30_300", dict(taus=(4, 30, 300))), ("taus4_250", dict(taus=(4.0, 250.0))),
                 ("w_hist3", dict(w_hist=3.0))]:
    full = D.Driver(**kw).fit(D.SSPS)
    p = full.predict("ssp245")
    print(f"{name}: q all-fit {np.round(full.coef[1:], 2)}")
    for hold in D.SSPS:
        d = D.Driver(**kw).fit([k for k in D.SSPS if k != hold])
        print(f"   without {hold}: 245 move {pm(d.predict('ssp245') - p)}  q {np.round(d.coef[1:], 2)}")
C = {k: D.components(D.series(k)[0]) for k in D.SSPS + ["ssp245"]}
for k in ["ssp126", "ssp245", "ssp370", "ssp585"]:
    print(f"{k}: GHG forcing {pm(C[k][:, :5].sum(1))}  SO2 ratio {pm(C[k][:, 5])}  base path {pm(D.Driver().fit(D.SSPS).predict(k))}")
