"""Diagnostic: how well do the training data pin the SSP2-4.5 warming path? Block bootstrap of the
driver's residuals (10-year blocks, each run separately), refit, spread of the SSP2-4.5 path."""
import sys; sys.path.insert(0, "src")
import numpy as np
import driver as D

rng = np.random.default_rng(0)
base = D.Driver().fit(D.SSPS)
fit = {k: base.predict(k) for k in D.SSPS}
res = {k: D.series(k)[1] - fit[k] for k in D.SSPS}
orig = dict(D._cache) if D._cache else None
D.series("ssp126")
orig = {k: v.copy() for k, v in D._cache.items()}
paths = []
for b in range(40):
    hist_res = res["ssp126"][:165]
    blocks = [hist_res[i:i + 10] for i in range(0, 160, 10)]
    hr = np.concatenate([blocks[j] for j in rng.integers(0, len(blocks), 17)])[:165]
    D._cache["G_hist"] = fit["ssp126"][:165] + hr
    for k in D.SSPS:
        r = res[k][165:]
        blocks = [r[i:i + 10] for i in range(0, 80, 10)]
        rr = np.concatenate([blocks[j] for j in rng.integers(0, len(blocks), 9)])[:86]
        D._cache["G_" + k] = fit[k][165:] + rr
    d = D.Driver().fit(D.SSPS)
    paths.append(d.predict("ssp245")[[180, 200, 225, 250]])
D._cache.update(orig)
paths = np.array(paths)
print("ssp245 path 2030/2050/2075/2100:", np.round(base.predict("ssp245")[[180, 200, 225, 250]], 3))
print("bootstrap sd:", np.round(paths.std(0), 3), " min", np.round(paths.min(0), 2), " max", np.round(paths.max(0), 2))
print("change 2015->year, sd:", np.round((paths - 0).std(0), 3))
