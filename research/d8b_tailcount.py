"""Pass 8b idea 1, free count (diagnostic only): does the shape of the daily temperature distribution change with the
warming level beyond mean + spread? Per lite cell and calendar month, for every year of hist 1961-2014 and the three
training SSPs: standardise the month's daily values by that month-year's own mean and sd, take the 0.99 quantile of
tasmax and the 0.01 quantile of tasmin, and regress them on the warming level (21-year running global mean of lite tas,
cos-lat weighted). The slope, in sd per K, is what a tail-quantile response could add.
Kill (written in research_notes/divergence_pass_8b/ideas.md before this run): |slope| below 0.1 sd per K at the 0.99
quantile in more than 80 % of cell-months. A placebo with the years shuffled within each run gives the noise level."""
import json
import numpy as np

meta = json.load(open("cache/lite_meta.json"))
lat = np.asarray(meta["lat"], float)
w = np.repeat(np.cos(np.deg2rad(lat)), len(meta["lon"])); w /= w.sum()
ML = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]; edges = np.cumsum([0] + ML)
rng = np.random.default_rng(0)


def run(key, y0=None):
    yrs = np.array(meta[key]["years"]); keep = yrs >= (y0 or yrs[0])
    tas = np.load(f"cache/lite_{key}_tas.npy", mmap_mode="r")
    g = np.array([(tas[i, :364].mean(0) * w).sum() for i in range(len(yrs))])
    return keep, g


def level(series_list):
    out = []
    for g in series_list:
        k = 10; pad = np.r_[np.full(k, g[:k].mean()), g, np.full(k, g[-k:].mean())]
        out.append(np.convolve(pad, np.ones(2 * k + 1) / (2 * k + 1), "valid"))
    return out


keys = ["hist", "ssp126", "ssp370", "ssp585"]
info = {k: run(k) for k in keys}
gh = info["hist"][1]
lv = {}
lv["hist"] = level([gh])[0]
for k in keys[1:]:                                          # each SSP continues hist: smooth across the join
    s = level([np.r_[gh, info[k][1]]])[0]; lv[k] = s[len(gh):]
X, Q99, Q01 = [], [], []
for k in keys:
    yrs = np.array(meta[k]["years"]); sel = np.flatnonzero(yrs >= 1961) if k == "hist" else np.arange(len(yrs))
    tx = np.load(f"cache/lite_{k}_tasmax.npy", mmap_mode="r"); tn = np.load(f"cache/lite_{k}_tasmin.npy", mmap_mode="r")
    for i in sel:
        a, b = np.asarray(tx[i]), np.asarray(tn[i])
        q99 = np.empty((12, a.shape[1])); q01 = np.empty_like(q99)
        for m in range(12):
            xa = a[edges[m]:edges[m + 1]]; xb = b[edges[m]:edges[m + 1]]
            q99[m] = (np.quantile(xa, 0.99, axis=0) - xa.mean(0)) / np.maximum(xa.std(0), 1e-6)
            q01[m] = (np.quantile(xb, 0.01, axis=0) - xb.mean(0)) / np.maximum(xb.std(0), 1e-6)
        X.append(lv[k][i]); Q99.append(q99); Q01.append(q01)
X = np.array(X); Q99 = np.array(Q99); Q01 = np.array(Q01)          # years x 12 x cells
print(f"years {len(X)}, level range {X.min():.2f}..{X.max():.2f} K (relative to the lite global mean)")


def slopes(x, Q):
    xc = x - x.mean(); return np.einsum("y,ymc->mc", xc, Q - Q.mean(0)) / (xc ** 2).sum()


for name, Q in (("tasmax q0.99", Q99), ("tasmin q0.01", Q01)):
    s = slopes(X, Q)
    pl = np.array([np.abs(slopes(rng.permutation(X), Q)).mean() for _ in range(20)])
    a = np.abs(s)
    print(f"{name}: |slope| sd/K median {np.median(a):.3f}, mean {a.mean():.3f}; share >= 0.1: {(a >= 0.1).mean():.2f}; "
          f"share >= 0.2: {(a >= 0.2).mean():.2f}; placebo mean |slope| {pl.mean():.3f} (sd {pl.std():.3f})")
    print(f"   kill rule (share >= 0.1 below 20 %): {'KILL' if (a >= 0.1).mean() < 0.2 else 'pass'}")
