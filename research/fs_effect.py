"""Diagnostic on daily-field statistics (lite): does local temperature depend on more than the
warming level g? Fit per cell annual-mean tas on (a) g, (b) fast and slow warming components,
on hist + all three SSPs. Print, per scenario and 30-year window, the land-weighted rms of the
window-mean residual (noise of a 30-yr mean is ~0.1 K), and the predicted SSP2-4.5 difference (b)-(a)."""
import sys; sys.path.insert(0, "src")
import numpy as np
import lite
from driver import SSPS, Driver

W = lite.scorer().W.sum(0); W = W / W.sum()
drv = Driver().fit(SSPS)
ann = {k: lite.arrays(k)["tas"].numpy().mean(1) for k in ["hist"] + SSPS}          # (years, N)
G, FS, Y, tag = [], [], [], []
for k in ["hist"] + SSPS:
    sl = slice(0, 165) if k == "hist" else slice(165, 251)
    s = SSPS[0] if k == "hist" else k
    G.append(drv.predict(s)[sl]); FS.append(drv.fast_slow(s)[sl]); Y.append(ann[k]); tag += [k] * len(ann[k])
G, FS, Y, tag = np.concatenate(G), np.concatenate(FS), np.concatenate(Y), np.array(tag)
yr = np.concatenate([np.arange(1850, 2015)] + [np.arange(2015, 2101)] * 3)
print("fast/slow share at 2100:", {k: np.round(drv.fast_slow(k)[250], 2) for k in SSPS + ["ssp245"]})
for name, X in [("g", np.stack([np.ones_like(G), G - 288], 1)), ("fast+slow", np.concatenate([np.ones((len(G), 1)), FS], 1))]:
    coef, *_ = np.linalg.lstsq(X, Y, rcond=None)
    res = Y - X @ coef
    out = []
    for k in SSPS:
        for a, b in [(2015, 2044), (2041, 2070), (2071, 2100)]:
            m = (tag == k) & (yr >= a) & (yr <= b)
            r = res[m].mean(0)
            out.append(f"{k[-3:]} {a}-{str(b)[2:]}: rms {np.sqrt((r ** 2 * W).sum()):.3f} mean {(r * W).sum():+.3f}")
    m = (tag == "hist") & (yr >= 1961)
    print(f"{name:10s} | " + " | ".join(out) + f" | hist61-14 rms {np.sqrt((res[m].mean(0) ** 2 * W).sum()):.3f}")
    if name == "g":
        cg = coef
    else:
        g245, fs245 = drv.predict("ssp245")[165:], drv.fast_slow("ssp245")[165:]
        pa = np.stack([np.ones(86), g245 - 288], 1) @ cg
        pb = np.concatenate([np.ones((86, 1)), fs245], 1) @ coef
        d = pb - pa
        for a, b in [(0, 30), (26, 56), (56, 86)]:
            dd = d[a:b].mean(0)
            print(f"   ssp245 {2015 + a}-{2014 + b}: fast+slow minus g: land rms {np.sqrt((dd ** 2 * W).sum()):.3f} land mean {(dd * W).sum():+.3f} max |d| {np.abs(dd[W > 0]).max():.2f}")
        print("   land-weighted ratio of slow to fast local response (median over land cells):",
              round(float(np.median((coef[2] / coef[1])[W > 0])), 2))
