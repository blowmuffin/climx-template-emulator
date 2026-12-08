"""Diagnostic: do the SSP runs share calendar-year GMST anomalies beyond the driver fit (solar cycle, other
forcings common to all SSPs)? LOSO: residual of the held-out run vs mean residual of the two training runs."""
import sys; sys.path.insert(0, "src")
import numpy as np
from driver import Driver, series, running
S = ["ssp126", "ssp370", "ssp585"]
for w in (1, 3, 5, 11):
    out = []
    for hold in S:
        tr = [k for k in S if k != hold]; d = Driver().fit(tr)
        r = {k: running((series(k)[1] - d.predict(k))[165:], w) if w > 1 else (series(k)[1] - d.predict(k))[165:] for k in S}
        c = np.mean([r[k] for k in tr], 0); h = r[hold]
        sl = slice(3, 86)
        cc = np.corrcoef(c[sl], h[sl])[0, 1]
        hs = running((series(hold)[1] - d.predict(hold))[165:], 11)   # what the emulator needs: smooth level error
        e0 = np.sqrt((hs[sl] ** 2).mean()); e1 = np.sqrt(((hs - running(c, 11) if w == 1 else hs - running(c, 11))[sl] ** 2).mean())
        out.append(f"{hold}: corr {cc:+.2f}  rms 11y-level err {e0:.3f} -> minus common {e1:.3f}  (mean err {hs[sl].mean():+.3f}, common mean {c[sl].mean():+.3f})")
    print(f"window {w}:\n  " + "\n  ".join(out))
