"""Diagnostic only (never enters a submission, RULES N1b): how well does a per-cell regression of the annual
indices on the warming level, fitted on the training runs, score on a held-out scenario (lite)? It measures
the head-room of a noise-free expected-value estimate over the daily-field emulator."""
import sys; sys.path.insert(0, "src")
import numpy as np, lite
from driver import Driver, series
from fastidx import COLS
sc, thr = lite.scorer(), lite.thresholds()
T = {k: lite.truth(k, thr).astype(np.float64) for k in ["hist", "ssp126", "ssp370", "ssp585"]}
print({k: v.shape for k, v in T.items()})
for hold in ["ssp370", "ssp126", "ssp585"]:
    train = [k for k in ["ssp126", "ssp370", "ssp585"] if k != hold]
    drv = Driver().fit(train)
    gh = drv.predict(train[0])[:165]
    for h0 in (1961, 1850):
        G = [gh[h0 - 1850:]] + [drv.predict(k)[165:] for k in train]
        Y = [T["hist"][h0 - 1850:]] + [T[k] for k in train]
        g = np.concatenate(G); y = np.concatenate(Y)
        gt = drv.predict(hold)[165:]
        ne = 2; common = np.mean([(series(k)[1] - drv.predict(k))[165:165 + ne] for k in train], 0)
        gt = gt.copy(); gt[:ne] += common
        for deg in (1, 2):
            X = np.stack([g ** d for d in range(deg + 1)], 1); Xt = np.stack([gt ** d for d in range(deg + 1)], 1)
            B = np.linalg.lstsq(X, y.reshape(len(g), -1), rcond=None)[0]
            p = (Xt @ B).reshape(86, 15, -1)
            for i, c in enumerate(COLS):                      # saturating day counts: clip to the year's length
                if c in ("SU", "TR", "FD", "ID", "GSL", "CDD", "CWD", "R10mm"):
                    cap = np.full(86, 365.0); cap[85] = 364.0
                    p[:, i] = np.clip(p[:, i], 0, cap[:, None])
            tot, per = sc.score(T[hold], p); lt, _ = sc.score(T[hold][56:], p[56:])
            print(f"hold={hold} hist>={h0} deg={deg}: nNSE={tot:.5f} late={lt:.5f}  " + " ".join(f"{c}={v:.3f}" for c, v in zip(COLS, per)))
