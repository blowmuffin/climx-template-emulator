"""Diagnostic of the forced-response model on DAILY-FIELD statistics (monthly means), lite grid.
Leave one scenario out: fit per cell and month  mean = a + B.P  on hist + two SSPs, predict the
held-out SSP, compare decadal means (the forced part; weather noise mostly averaged out).
Predictor sets P:
  g        warming level from the driver
  g+g2     plus quadratic
  fs       fast and slow warming components of the driver
  g+a      warming level + local SO2 emission (log), g+a+bc adds local BC
  fs+a     fast/slow + local SO2
No index is fitted here; this ranks response models before they go into the emulator.
"""
import sys; sys.path.insert(0, "src")
import numpy as np
import lite
from core import MONTH
from driver import SSPS, Driver

aer = np.load("cache/lite_aer.npz")
W = lite.scorer().W.sum(0); W = W / W.sum()                    # land weight of each lite cell
VARS3 = ["tas", "tasmax", "tasmin"]


def monthly(key, v):
    a = lite.arrays(key)[v].numpy()
    return np.stack([a[:, MONTH == m].mean(1) for m in range(12)], 1)          # (years, 12, N)


MM = {(k, v): monthly(k, v) for k in ["hist"] + SSPS for v in VARS3}


def local(key, name):
    """log(1 + emission / its hist-mean) per cell and year for a run key ('hist' or an SSP)."""
    ref = aer["hist1_" + name].mean(0) + 1e-30
    e = aer[("hist1_" if key == "hist" else key + "_") + name]
    return np.log1p(e / ref)


def predictors(drv, key, ssp, kind):
    sl = slice(0, 165) if key == "hist" else slice(165, 251)
    g = drv.predict(ssp)[sl]
    fs = drv.fast_slow(ssp)[sl]
    n, N = len(g), len(W)
    cols = {"g": [g[:, None].repeat(N, 1)], "g+g2": [g[:, None].repeat(N, 1), ((g - 288) ** 2)[:, None].repeat(N, 1)],
            "fs": [fs[:, 0:1].repeat(N, 1), fs[:, 1:2].repeat(N, 1)]}
    base, *extra = kind.split("+a") if "+a" in kind else (kind,)
    out = list(cols[base])
    if "+a" in kind:
        out.append(local(key, "SO2"))
        if kind.endswith("+bc"):
            out.append(local(key, "BC_AX") )
    return np.stack(out, -1)                                                     # (years, N, p)


def run(kind, hold):
    train = [k for k in SSPS if k != hold]
    drv = Driver().fit(train)
    X = np.concatenate([predictors(drv, "hist", train[0], kind)] + [predictors(drv, k, k, kind) for k in train])
    Xt = predictors(drv, hold, hold, kind)
    res = {}
    for v in VARS3:
        Y = np.concatenate([MM[("hist", v)]] + [MM[(k, v)] for k in train])       # (n, 12, N)
        pred = np.empty((86, 12, len(W)))
        for c in range(len(W)):
            A = np.concatenate([np.ones((len(X), 1)), X[:, c]], 1)
            coef, *_ = np.linalg.lstsq(A, Y[:, :, c], rcond=None)
            pred[:, :, c] = np.concatenate([np.ones((86, 1)), Xt[:, c]], 1) @ coef
        err = pred - MM[(hold, v)]
        dec = err[:80].reshape(8, 10, 12, -1).mean(1)                              # decadal mean error (8, 12, N)
        ann = dec.mean(1)                                                          # annual-mean decadal error
        res[v] = (np.sqrt((dec ** 2 * W).sum(-1).mean()), np.sqrt((ann ** 2 * W).sum(-1).mean()),
                  np.sqrt((ann[-3:] ** 2 * W).sum(-1).mean()))
    return res


kinds = sys.argv[1].split(",") if len(sys.argv) > 1 else ["g", "g+g2", "fs", "g+a", "g+g2+a", "fs+a", "fs+a+bc"]
print("land-weighted rmse of decadal-mean errors (K): monthly / annual-mean / annual 2065-2094")
for hold in ["ssp370", "ssp126"]:
    for kind in kinds:
        r = run(kind, hold)
        print(f"hold={hold} P={kind:9s} " + "  ".join(f"{v}: {a:.3f}/{b:.3f}/{c:.3f}" for v, (a, b, c) in r.items()), flush=True)
