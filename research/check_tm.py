"""emulate_tm (template-major) must equal emulate (member-major) on lite."""
import sys; sys.path.insert(0, "src")
import numpy as np, torch
import lite
from core import VARS, Response, emulate, emulate_tm, monthly_stats, nearest_picks, pool_tails
from driver import Driver
train, hold = ["ssp126", "ssp585"], "ssp370"
drv = Driver().fit(train)
pool, g = [], []
for key in ["hist"] + train:
    gg = drv.predict(train[0] if key == "hist" else key); gg = gg[:165] if key == "hist" else gg[165:]
    for j, nd in enumerate(lite.META[key]["ndays"]):
        if nd == 365 and (key != "hist" or j >= 111):
            pool.append((key, j)); g.append(gg[j])
g = np.array(g); get = lambda i: {v: lite.arrays(pool[i][0])[v][pool[i][1]] for v in VARS}
mean, logsd = monthly_stats(get, len(pool)); resp = Response().fit(mean, logsd, g[:, None]); thr = lite.thresholds()
g_t = drv.predict(hold)[165:]; picks = nearest_picks(g, g_t, 6)
a = emulate(get, g[:, None], g_t[:, None], picks, resp, thr, batch=3)
b = emulate_tm(get, pool_tails(get, len(pool)), g[:, None], g_t[:, None], picks, resp, thr, batch=5)
print("max abs diff", np.abs(a - b).max(), "max rel", (np.abs(a - b) / (np.abs(a) + 1e-9)).max(), a.shape)
