"""Diagnostic (lite, annual-mean tas): residuals from the full-fit linear response in the northern high-latitude land cells,
as 30-year block means along hist and each SSP. Internal multi-decadal variability or scenario-dependent forced response?"""
import sys; sys.path.insert(0, "src")
import numpy as np, lite
from driver import SSPS, Driver
W = lite.scorer().W.sum(0)
lat, lon = np.array(lite.META["lat"]), np.array(lite.META["lon"])
LA, LO = [x.ravel() for x in np.meshgrid(lat, lon, indexing="ij")]
ann = {k: lite.arrays(k)["tas"].numpy().mean(1) for k in ["hist"] + SSPS}
drv = Driver().fit(SSPS)
X = np.concatenate([drv.predict(SSPS[0])[:165]] + [drv.predict(k)[165:] for k in SSPS]); Y = np.concatenate([ann["hist"]] + [ann[k] for k in SSPS])
A = np.stack([np.ones(len(X)), X], 1); cf = np.linalg.lstsq(A, Y, rcond=None)[0]; R = Y - A @ cf
for name, m in (("N of 60, land", (LA > 60) & (W > 0)), ("30-60N land", (LA > 30) & (LA < 60) & (W > 0)), ("tropics land", (np.abs(LA) < 30) & (W > 0))):
    w = W * m; r = (R * w).sum(1) / w.sum()
    print(name, "| interannual sd of the residual %.2f K" % r.std())
    print("  hist 30-yr blocks 1850-1999 + 2000-14:", " ".join("%+.2f" % r[a:a + 30].mean() for a in range(0, 150, 30)), "%+.2f" % r[150:165].mean())
    for j, k in enumerate(SSPS):
        s = r[165 + 86 * j:165 + 86 * (j + 1)]
        print("  %s 2015-44, 2043-72, 2071-2100:" % k, " ".join("%+.2f" % s[a:b].mean() for a, b in ((0, 30), (28, 58), (56, 86))), "  slope of residual on g: %+.2f" % np.polyfit(X[165 + 86 * j:165 + 86 * (j + 1)], s, 1)[0])
