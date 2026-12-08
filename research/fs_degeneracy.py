"""Build v8, degeneracy check of the fast/slow split (Driver.fast_slow, split 10 yr) for each driver fit used:
the three leave-one-out fits and the full fit. Prints the fitted amplitude of each response box, the range of
the fast and the slow part over every run of the fit (1850-2100), their correlation, and the range of the slow
part made orthogonal to the warming level (residual of a regression on [1, level] over 1850-2100 of the runs).
usage: python -P research/fs_degeneracy.py"""
import sys; sys.path.insert(0, "src")
import numpy as np
from driver import SSPS, TAUS, Driver

fits = [("hold " + h, [k for k in SSPS if k != h]) for h in SSPS] + [("full", SSPS)]
for name, train in fits:
    d = Driver().fit(train)
    print(f"{name:12s} train={train} z={np.round(d.z, 3)}")
    print("   box amplitudes q (tau " + ", ".join(f"{t:g}" for t in TAUS) + " yr): " + " ".join(f"{q:.4f}" for q in d.coef[1:]))
    keys = train + (["ssp245"] if name == "full" else [h for h in SSPS if h not in train])
    rows, G, S = [], [], []
    for k in keys:
        fs = d.fast_slow(k)
        g = d.predict(k)
        rows.append(f"{k}: fast [{fs[:, 0].min():+.3f}, {fs[:, 0].max():+.3f}] slow [{fs[:, 1].min():+.3f}, {fs[:, 1].max():+.3f}]"
                    f" at 2100 {fs[250, 0]:.3f}/{fs[250, 1]:.3f}")
        if k in train:
            sl = slice(0, None) if k == train[0] else slice(165, None)
            G.append(g[sl]); S.append(fs[sl])
    G, S = np.concatenate(G), np.concatenate(S)
    A = np.stack([np.ones(len(G)), G], 1)
    so = S[:, 1] - A @ np.linalg.lstsq(A, S[:, 1], rcond=None)[0]
    c = np.corrcoef(S[:, 0], S[:, 1])[0, 1]
    for r in rows:
        print("   " + r)
    print(f"   corr(fast, slow) over the fit sample {c:+.4f}; slow orthogonal to level: sd {so.std():.4f} K,"
          f" range [{so.min():+.3f}, {so.max():+.3f}]; degenerate: "
          + ("YES" if (S[:, 0].std() < 1e-6 or S[:, 1].std() < 1e-6 or so.std() < 1e-4) else "no"))
