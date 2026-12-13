"""Pass 7b diagnostic: metric-optimal deterministic target vs expected value, OUT OF SAMPLE.
Bootstrap world per cell: EV = cubic of the truth, noise = cubic residuals resampled over years.
The weighted target is fitted on B worlds and scored on B fresh worlds; the plain sample mean of the same
fit worlds is the control (pays the same finite-B noise). Also the analytic shrink a = 1 - 2(1-rho)/T."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
COLS = ["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
rng = np.random.default_rng(1)
t = np.arange(86); X = np.vander((t - 42.5) / 43, 4); H = X @ np.linalg.pinv(X)
def worlds(evs, rs, B):
    idx = rng.integers(0, 86, size=(B, 86)); return evs[None] + rs[idx]
def score(Y, p):
    var = Y.var(1); m = ((Y - p[None]) ** 2).mean(1) / np.maximum(var, 1e-6)
    return np.nanmean(np.where(var > 1e-6, (1 - m) / (1 + m), np.nan), 0)
def wtarget(Y, p0, it=3):
    p = p0.copy(); var = Y.var(1)
    for _ in range(it):
        m = ((Y - p[None]) ** 2).mean(1) / np.maximum(var, 1e-6)
        w = np.where(var > 1e-6, 1 / ((1 + m) ** 2 * np.maximum(var, 1e-6)), 0)
        p = (w[:, None, :] * Y).sum(0) / np.maximum(w.sum(0), 1e-30)
    return p
for key, ref in (("ssp370", "v23a"), ("ssp126", "v23b")):
    T0 = np.load(f"cache/{ref}/loso_{key}_truth.npy").astype(np.float64)
    print(f"== {key}   per index, total-score units (x1/15): weighted-target minus sample-mean (out of sample); analytic-shrink minus EV")
    tw = ts = 0
    for i, c in enumerate(COLS):
        T = T0[:, i]; valid = T.var(0) > 1e-6
        sel = np.flatnonzero(valid); sel = sel[rng.choice(len(sel), size=min(1200, len(sel)), replace=False)]
        ev = (H @ T)[:, sel]; rs = (T - H @ T)[:, sel]
        Yf = worlds(ev, rs, 600); Ye = worlds(ev, rs, 600)
        pm = Yf.mean(0); pw = wtarget(Yf, pm)
        d_w = np.nanmean(score(Ye, pw) - score(Ye, pm)) / 15
        rho = np.clip(1 - rs.var(0) / np.maximum(T[:, sel].var(0), 1e-12), 0, 1)
        a = 1 - 2 * (1 - rho) / 86; ps = ev.mean(0) + a * (ev - ev.mean(0))
        d_s = np.nanmean(score(Ye, ps) - score(Ye, ev)) / 15
        print(f"{c:6s} {d_w:+.7f}  {d_s:+.7f}"); tw += d_w; ts += d_s
    print(f"TOTAL {tw:+.6f}  {ts:+.6f}")
