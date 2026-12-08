"""Diagnostic on daily-field statistics (lite, annual-mean tas per cell): does a slow / lagged predictor explain the
scenario-dependent regional response (North Atlantic sector)? LOSO, window-mean errors (K) in 2071-2100 and z2 by cell."""
import sys; sys.path.insert(0, "src")
import numpy as np
import lite
from driver import SSPS, Driver, box
W = lite.scorer().W.sum(0); land = W > 0; W = W / W.sum()
lat, lon = np.array(lite.META["lat"]), np.array(lite.META["lon"])
LA, LO = [x.ravel() for x in np.meshgrid(lat, lon, indexing="ij")]
ann = {k: lite.arrays(k)["tas"].numpy().mean(1) for k in ["hist"] + SSPS}
def preds(drv, ssp, kind):
    g = drv.predict(ssp); g0 = g - g[:30].mean()
    if kind == "g": return np.stack([g], 1)
    if kind == "g+cum": return np.stack([g, np.cumsum(g0) / 100], 1)
    if kind.startswith("g+lag"): return np.stack([g, box(g0, float(kind[5:]))], 1)
    if kind == "fs": return drv.fast_slow(ssp)
res = {}
for hold in SSPS:
    train = [k for k in SSPS if k != hold]; drv = Driver().fit(train)
    for kind in ["g", "g+cum", "g+lag30", "g+lag80", "fs"]:
        X = np.concatenate([preds(drv, train[0], kind)[:165]] + [preds(drv, k, kind)[165:] for k in train])
        Y = np.concatenate([ann["hist"]] + [ann[k] for k in train])
        A = np.concatenate([np.ones((len(X), 1)), X], 1); cf = np.linalg.lstsq(A, Y, rcond=None)[0]
        Xt = preds(drv, hold, kind)[165:]; P = np.concatenate([np.ones((86, 1)), Xt], 1) @ cf; T = ann[hold]
        out = []
        for a, b in ((0, 30), (28, 58), (56, 86)):
            t = T[a:b]; n = b - a; x = np.arange(n) - (n - 1) / 2
            r = t - t.mean(0) - x[:, None] * ((x[:, None] * (t - t.mean(0))).sum(0) / (x * x).sum())
            d = P[a:b].mean(0) - t.mean(0); out.append((d, n * d * d / ((r * r).sum(0) / (n - 2))))
        res[hold, kind] = out
        print(f"hold={hold} {kind:8s} land z2 by window: " + " ".join("%5.2f" % (o[1] * W).sum() for o in out) + "   land rms err K: " + " ".join("%.3f" % np.sqrt((o[0] ** 2 * W).sum()) for o in out), flush=True)
print("cells with the largest late error under g (hold 126 and 370): lat lon landw | err126 g, g+lag80 | err370 g, g+lag80")
e = np.abs(res["ssp126", "g"][2][0]) + np.abs(res["ssp370", "g"][2][0])
for c in np.argsort(-e * land)[:12]:
    print("%6.1f %6.1f %5.3f | %+5.2f %+5.2f | %+5.2f %+5.2f" % (LA[c], LO[c], W[c], res["ssp126", "g"][2][0][c], res["ssp126", "g+lag80"][2][0][c], res["ssp370", "g"][2][0][c], res["ssp370", "g+lag80"][2][0][c]))
