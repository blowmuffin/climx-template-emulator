"""Diagnostic on DAILY-FIELD statistics (seasonal means), lite grid: is the held-out error of the forced response
above sampling noise? z2 = n * (window-mean error)^2 / s2, s2 = truth variance about its linear trend in the window;
pure noise gives about 1 (+ fit noise). Windows 2015-44, 2043-72, 2071-2100. Predictor sets as in response_cv.py."""
import sys; sys.path.insert(0, "src")
import numpy as np
import lite
from core import MONTH
from driver import SSPS, Driver, running, series
aer = np.load("cache/lite_aer.npz")
W = lite.scorer().W.sum(0); W = W / W.sum()
V3 = ["tas", "tasmax", "tasmin"]
SEAS = {"DJF": [11, 0, 1], "JJA": [5, 6, 7], "ann": list(range(12))}
def seas(key, v):
    a = lite.arrays(key)[v].numpy()
    m = np.stack([a[:, MONTH == k].mean(1) for k in range(12)], 1)
    return np.stack([m[:, s].mean(1) for s in SEAS.values()], 1)               # (years, 3, N)
MM = {(k, v): seas(k, v) for k in ["hist"] + SSPS for v in V3}
def local(key, name):
    ref = aer["hist1_" + name].mean(0) + 1e-30
    return np.log1p(aer[("hist1_" if key == "hist" else key + "_") + name] / ref)
def predictors(drv, key, ssp, kind):
    sl = slice(0, 165) if key == "hist" else slice(165, 251)
    g = drv.predict(ssp)[sl]; fs = drv.fast_slow(ssp)[sl]; N = len(W)
    rate = np.gradient(np.convolve(np.pad(drv.predict(ssp), 10, mode="edge"), np.ones(21) / 21, "valid"))[sl] * 10
    cols = {"g": [g], "g+g2": [g, (g - 288) ** 2], "fs": [fs[:, 0], fs[:, 1]], "g+r": [g, rate]}
    out = [c[:, None].repeat(N, 1) for c in cols[kind.split("+a")[0]]]
    if "+a" in kind: out.append(local(key, "SO2"))
    return np.stack(out, -1)
def run(kind, hold, hist0):
    train = [k for k in SSPS if k != hold]; drv = Driver().fit(train); h0 = hist0 - 1850
    X = np.concatenate([predictors(drv, "hist", train[0], kind)[h0:]] + [predictors(drv, k, k, kind) for k in train])
    Xt = predictors(drv, hold, hold, kind); out = []
    if ORACLE: Xt[:, :, 0] = running(series(hold)[1], 21)[165:][:, None]
    for v in V3:
        Y = np.concatenate([MM[("hist", v)][h0:]] + [MM[(k, v)] for k in train]); T = MM[(hold, v)]
        P = np.empty_like(T)
        for c in range(len(W)):
            A = np.concatenate([np.ones((len(X), 1)), X[:, c]], 1)
            P[:, :, c] = np.concatenate([np.ones((86, 1)), Xt[:, c]], 1) @ np.linalg.lstsq(A, Y[:, :, c], rcond=None)[0]
        for a, b in ((0, 30), (28, 58), (56, 86)):
            t = T[a:b]; n = b - a; x = np.arange(n) - (n - 1) / 2
            r = t - t.mean(0) - x[:, None, None] * ((x[:, None, None] * (t - t.mean(0))).sum(0) / (x * x).sum())
            z2 = n * (P[a:b].mean(0) - t.mean(0)) ** 2 / ((r * r).sum(0) / (n - 2))  # (3, N)
            out.append((z2 * W).sum(-1))
    return np.array(out).reshape(3, 3, 3)                                       # var, window, season
kinds = sys.argv[1].split(",") if len(sys.argv) > 1 else ["g", "g+g2", "fs", "g+r", "g+a", "fs+a"]
hist0 = int(sys.argv[2]) if len(sys.argv) > 2 else 1850
ORACLE = len(sys.argv) > 3
print(f"land-weighted mean z2, hist from {hist0}; rows = predictor set; columns = window 1,2,3 for DJF | JJA | annual (mean of tas, tasmax, tasmin)")
for hold in SSPS:
    for kind in kinds:
        z = run(kind, hold, hist0).mean(0)                                      # window, season
        print(f"hold={hold} P={kind:6s} " + " | ".join(" ".join("%5.2f" % z[w, s] for w in range(3)) for s in range(3)) + "  mean %.2f" % z.mean(), flush=True)
