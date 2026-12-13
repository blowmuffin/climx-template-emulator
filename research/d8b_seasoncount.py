"""Pass 8b idea 2, free count (diagnostic only): is the warming response of daily tas resolved by monthly knots?
Per lite cell: regress daily tas (each day of year) on the warming level over hist 1961-2014 + the three SSPs; smooth
the day-of-year slope with a 15-day window; compare with the monthly slopes interpolated linearly between mid-months
(what the emulator uses). Report the RMS of the difference, overall and on days within +-10 of the climatological
0 degC and 25 degC crossings (where GSL, FD, ID, SU, TR are decided). A placebo with years shuffled gives the noise.
Kill (written in research_notes/divergence_pass_8b/ideas.md before this run): RMS at the crossings below 0.02 K per K."""
import json
import numpy as np

meta = json.load(open("cache/lite_meta.json"))
lat = np.asarray(meta["lat"], float)
w = np.repeat(np.cos(np.deg2rad(lat)), len(meta["lon"])); w /= w.sum()
ML = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]; edges = np.cumsum([0] + ML); mid = (edges[:-1] + edges[1:]) / 2 - 0.5
rng = np.random.default_rng(0)


def smooth(g, k=10):
    pad = np.r_[np.full(k, g[:k].mean()), g, np.full(k, g[-k:].mean())]
    return np.convolve(pad, np.ones(2 * k + 1) / (2 * k + 1), "valid")


keys = ["hist", "ssp126", "ssp370", "ssp585"]
T = {k: np.load(f"cache/lite_{k}_tas.npy", mmap_mode="r") for k in keys}
G = {k: np.array([(T[k][i, :364].mean(0) * w).sum() for i in range(T[k].shape[0])]) for k in keys}
L = {"hist": smooth(G["hist"])}
for k in keys[1:]:
    L[k] = smooth(np.r_[G["hist"], G[k]])[len(G["hist"]):]
X, Y = [], []
for k in keys:
    yrs = np.array(meta[k]["years"]); sel = np.flatnonzero(yrs >= 1961) if k == "hist" else np.arange(len(yrs))
    for i in sel:
        X.append(L[k][i]); Y.append(np.asarray(T[k][i, :364]))
X = np.array(X); Y = np.array(Y)                                      # years x 364 x cells
clim = Y.mean(0) - 273.15


def rms_parts(x):
    xc = x - x.mean()
    s = np.einsum("y,ydc->dc", xc, Y - Y.mean(0)) / (xc ** 2).sum()  # day-of-year slope, K per K
    ker = np.ones(15) / 15
    ss = np.stack([np.convolve(np.r_[s[-7:, c], s[:, c], s[:7, c]], ker, "valid") for c in range(s.shape[1])], 1)
    sm = np.stack([s[edges[m]:edges[m + 1]].mean(0) for m in range(12)])        # monthly slopes
    d = np.arange(364)
    si = np.stack([np.interp(d, np.r_[mid[-1] - 365, mid, mid[0] + 365], np.r_[sm[-1, c], sm[:, c], sm[0, c]]) for c in range(sm.shape[1])], 1)
    r = ss - si
    near = np.zeros_like(r, bool)
    for thr in (0.0, 25.0):
        cross = np.diff(np.sign(clim - thr), axis=0, append=np.sign(clim[:1] - thr)) != 0
        for c in range(r.shape[1]):
            for t in np.flatnonzero(cross[:, c]):
                near[max(t - 10, 0):t + 11, c] = True
    return np.sqrt((r ** 2).mean()), np.sqrt((r[near] ** 2).mean()) if near.any() else np.nan, near.mean()


a, b, share = rms_parts(X)
pl = np.array([rms_parts(rng.permutation(X))[1] for _ in range(5)])
print(f"years {len(X)}; RMS(15-day slope - interpolated monthly slope): all days {a:.4f} K/K, near 0/25 degC crossings {b:.4f} K/K "
      f"({share:.1%} of cell-days); placebo near crossings {pl.mean():.4f} (sd {pl.std():.4f})")
print("kill rule (near-crossing RMS below 0.02 K/K, or not above the placebo):", "KILL" if (b < 0.02 or b < pl.mean() + 2 * pl.std()) else "pass")
