"""Diagnostic (daily fields, lite): does the daily spread respond to warming differently at slow (7-day
running mean) and fast (remainder) time scales? Per cell and season: slope of log sd on the run's 21-year
mean global tas, for the slow and the fast part of the within-year anomaly of tasmax and tasmin."""
import sys, numpy as np, torch
sys.path.insert(0, "src")
import lite
SEAS = [(0, 90), (90, 181), (181, 273), (273, 365)]
res = {}
for v in ("tasmax", "tasmin"):
    X, G = [], []
    for k in ("hist", "ssp126", "ssp370", "ssp585"):
        a = lite.arrays(k)[v].float()                                   # (years, 365, N)
        g = lite.arrays(k)["tas"].float().mean((1, 2)).numpy()
        gs = np.convolve(np.pad(g, 10, mode="edge"), np.ones(21) / 21, "valid")
        y0 = lite.META[k]["years"].index(1961) if k == "hist" else 0
        a, gs = a[y0:], gs[y0:]
        clim = torch.nn.functional.avg_pool1d(a.permute(0, 2, 1), 31, 1, 15, count_include_pad=False).permute(0, 2, 1)
        an = a - clim
        slow = torch.nn.functional.avg_pool1d(an.permute(0, 2, 1), 7, 1, 3, count_include_pad=False).permute(0, 2, 1)
        fast = an - slow
        st = torch.stack([torch.stack([torch.log(p[:, s0:s1].std(1).clamp(min=1e-2)) for s0, s1 in SEAS], 1) for p in (slow, fast)], 1)
        X.append(st.numpy()); G.append(gs)                               # (years, 2, 4, N)
    X, G = np.concatenate(X), np.concatenate(G)
    A = np.stack([np.ones(len(G)), G - G.mean()], 1)
    c = np.linalg.lstsq(A, X.reshape(len(G), -1), rcond=None)
    b = c[0][1].reshape(X.shape[1:])                                     # slopes (2, 4, N), per K
    r = X.reshape(len(G), -1) - A @ c[0]
    se = (np.sqrt((r ** 2).sum(0) / (len(G) - 2) / ((G - G.mean()) ** 2).sum())).reshape(X.shape[1:])
    d = b[0] - b[1]; sed = np.sqrt(se[0] ** 2 + se[1] ** 2)
    print(v, "slope slow mean %+.4f fast mean %+.4f per K | diff: mean %+.4f, rms %.4f, rms of its s.e. %.4f, share |z|>2: %.2f"
          % (b[0].mean(), b[1].mean(), d.mean(), np.sqrt((d ** 2).mean()), np.sqrt((sed ** 2).mean()), (np.abs(d / sed) > 2).mean()))
