"""Pass 9b idea 2 count (diagnostic): how noisy are the per-cell, per-month spread slopes? For tas, tasmax, tasmin on
lite, per year and month: log sd of the daily anomalies; regress on the warming level (as d8b_seasoncount.py) over hist
1961-2014 + three SSPs; t = slope / SE. Kill (pass 9b, written before this run): under 20 % of cell-months (cos-lat
weighted, all lite cells; lite has no land mask here) with |t| < 2 -> shrinkage has nothing to fix."""
import json, numpy as np
meta = json.load(open("cache/lite_meta.json")); lat = np.asarray(meta["lat"], float)
w = np.repeat(np.cos(np.deg2rad(lat)), len(meta["lon"])); w /= w.sum()
ML = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]; e = np.cumsum([0] + ML)
def smooth(g, k=10):
    pad = np.r_[np.full(k, g[:k].mean()), g, np.full(k, g[-k:].mean())]; return np.convolve(pad, np.ones(2*k+1)/(2*k+1), "valid")
keys = ["hist", "ssp126", "ssp370", "ssp585"]
T = {k: np.load(f"cache/lite_{k}_tas.npy", mmap_mode="r") for k in keys}
G = {k: np.array([(T[k][i, :364].mean(0) * w).sum() for i in range(T[k].shape[0])]) for k in keys}
L = {"hist": smooth(G["hist"])}
for k in keys[1:]: L[k] = smooth(np.r_[G["hist"], G[k]])[len(G["hist"]):]
for v in ("tas", "tasmax", "tasmin"):
    X, Y = [], []
    for k in keys:
        A = np.load(f"cache/lite_{k}_{v}.npy", mmap_mode="r"); yrs = np.array(meta[k]["years"])
        for i in (np.flatnonzero(yrs >= 1961) if k == "hist" else range(len(yrs))):
            a = np.asarray(A[i, :364]); X.append(L[k][i])
            Y.append(np.stack([np.log(a[e[m]:e[m+1]].std(0) + 1e-6) for m in range(12)]))
    X = np.array(X); Y = np.array(Y); xc = X - X.mean(); n = len(X)
    b = np.einsum("y,ymc->mc", xc, Y - Y.mean(0)) / (xc**2).sum()
    r = Y - Y.mean(0) - xc[:, None, None] * b; se = np.sqrt((r**2).sum(0) / (n - 2) / (xc**2).sum())
    t = np.abs(b / se); wm = np.broadcast_to(w, t.shape)
    share = (wm * (t < 2)).sum() / wm.sum()
    print(f"{v}: weighted share of cell-months with |t|<2: {share:.2f}; median |t| {np.median(t):.1f}; median |slope| {np.median(np.abs(b)):.3f} per K -> {'KILL' if share < 0.2 else 'pass'}")
