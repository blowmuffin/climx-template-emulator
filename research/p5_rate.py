"""Pass 5, item C3 (diagnostic only): does the gap between the target run's warming rate and the mean warming rate of
its picked template years explain the reference emulator's per-cell offset over 20-year windows?

Offsets: reference native hold-out prediction minus truth, nine temperature indices, every 3rd scored land cell,
window means, divided by the cell's temporal sd of the truth (so cells and indices pool). Cells with zero truth
variance are masked.
Picks (reconstruction, not the saved picks): Driver fitted on the two training SSPs; pool = hist 1961-2014 + the two
training SSPs 2015-2099, level = template_level(key, early=2, window=5); target level = level(hold, early=2);
the 128 pool years nearest in level per target year.
Rate = least-squares slope of the forced level (Driver.predict) over a centred 21-year window (K per decade).
Gap(t) = rate of the target run at t - mean rate of the 128 picks of t; window mean over 20 years.
Regressions, cos-lat weighted, per region and index, slope shared by the cells of the region:
  A (as specified): offset_z[c, w] = a + b * gap[w]; share of the total variance over cells and windows.
  B: same after removing each cell's own mean over windows (share of the time-varying part).
Controls: gap series reversed in time; window-mean target level in place of the gap; slope from the other hold-out.
Usage: .venv/Scripts/python.exe -P research/p5_rate.py > cache/log_rate_p5.txt
"""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); sys.path.insert(0, "src")
import rnNSE
from driver import Driver, SSPS

NAMES = "TXx TNn SU TR FD ID WSDI CSDI GSL".split()
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.cos(np.deg2rad(np.repeat(np.asarray(rnNSE._LATS), NL)[cells]))
REG = np.unique(codes)
FILES = {"ssp370": ("v22a", "v23a"), "ssp126": ("v22b", "v23b"), "ssp585": ("v22c", "v19c")}
K, HALF = 128, 10


def slope(x):
    """Centred 21-year least-squares slope (K per decade), window truncated at the ends."""
    out = np.zeros(len(x))
    for i in range(len(x)):
        a, b = max(0, i - HALF), min(len(x), i + HALF + 1)
        t = np.arange(a, b) - np.arange(a, b).mean()
        out[i] = 10 * (t * (x[a:b] - x[a:b].mean())).sum() / (t ** 2).sum()
    return out


def gap_series(hold):
    train = [k for k in SSPS if k != hold]
    d = Driver().fit(train)
    g_t = d.level(hold, 2)[165:]; r_t = slope(d.predict(hold))[165:]
    gp, rp, src = [], [], []
    for key in ["hist"] + train:
        kk = train[0] if key == "hist" else key
        tl = d.template_level(kk, 2, 5); r = slope(d.predict(kk))
        yrs = range(1961, 2015) if key == "hist" else range(2015, 2100)
        for y in yrs:
            gp.append(tl[y - 1850]); rp.append(r[y - 1850]); src.append(key)
    gp, rp, src = np.array(gp), np.array(rp), np.array(src)
    idx = np.argsort(np.abs(gp[None] - g_t[:, None]), 1)[:, :K]
    return r_t - rp[idx].mean(1), g_t, r_t, rp[idx].mean(1), np.abs(gp[idx] - g_t[:, None]).mean(1), \
        (src[idx] == "hist").mean(1)


def windows(step):
    return [(s, s + 20) for s in range(0, 86 - 20 + 1, step)]


def wls(Y, x, w):
    """Y (W, C) offsets, x (W,) predictor, w (C,) weights (0 = masked). Shared intercept and slope.
    Returns sse_A, sst_A, sse_B, sst_B, slope_A, slope_B."""
    ww = np.broadcast_to(w, Y.shape); sw = ww.sum()
    if sw <= 0: return 0, 0, 0, 0, np.nan, np.nan
    xb = x.mean(); ym = (ww * Y).sum() / sw; xc = x - xb
    sxx = (ww * xc[:, None] ** 2).sum()
    b = (ww * xc[:, None] * (Y - ym)).sum() / sxx if sxx > 0 else 0.0
    sst = (ww * (Y - ym) ** 2).sum(); sse = (ww * (Y - ym - b * xc[:, None]) ** 2).sum()
    Yc = Y - Y.mean(0)                                   # per-cell mean over windows removed
    bB = (ww * xc[:, None] * Yc).sum() / sxx if sxx > 0 else 0.0
    sstB = (ww * Yc ** 2).sum(); sseB = (ww * (Yc - bB * xc[:, None]) ** 2).sum()
    return sse, sst, sseB, sstB, b, bB


def offsets(hold, wins):
    tdir, pdir = FILES[hold]
    T = np.load(f"cache/{tdir}/loso_{hold}_truth.npy")[:, :9].astype(np.float64)
    P = np.load(f"cache/{pdir}/loso_{hold}_pred.npy")[:, :9].astype(np.float64)
    var = T.var(0); valid = var > 1e-6
    D = (P - T) / np.sqrt(np.maximum(var, 1e-6))
    Y = np.stack([D[a:b].mean(0) for a, b in wins])      # (W, 9, C)
    return Y, valid


def table(Ys, xs, valids, label):
    """Ys / xs / valids: lists over hold-outs (stacked along windows with a hold-specific intercept removed by
    centring each hold-out's x and Y separately is NOT done: one intercept per hold-out is fitted by stacking
    after demeaning per hold-out and region-index)."""
    res = {}
    for r in list(REG) + [-1]:
        m = np.ones(len(codes), bool) if r == -1 else codes == r
        acc = np.zeros(4); per = []
        for i in range(9):
            Yl, xl = [], []
            w = cosw * m
            for Y, x, v in zip(Ys, xs, valids):
                w = w * v[i]
            for Y, x, v in zip(Ys, xs, valids):
                ww = np.broadcast_to(w, Y[:, i].shape)
                ym = (ww * Y[:, i]).sum() / max(ww.sum(), 1e-12)
                Yl.append(Y[:, i] - ym); xl.append(x - x.mean())
            s = wls(np.concatenate(Yl), np.concatenate(xl), w)
            acc += s[:4]; per.append(1 - s[0] / s[1] if s[1] > 0 else np.nan)
        res[r] = (1 - acc[0] / acc[1], 1 - acc[2] / acc[3], per)
    return res


def show(title, res, ctrl=None, lvl=None):
    print(f"\n== {title} ==")
    print("region |  A all9   B all9 | A ctrl-rev  B ctrl-rev | A level  B level | A per index " + " ".join(f"{n:>5s}" for n in NAMES))
    for r in list(REG) + [-1]:
        a, b, per = res[r]
        c = ctrl[r] if ctrl else (np.nan, np.nan); l = lvl[r] if lvl else (np.nan, np.nan)
        print(f"{'ALL' if r == -1 else int(r):>6} | {a:7.4f} {b:7.4f} | {c[0]:9.4f} {c[1]:10.4f} | {l[0]:7.4f} {l[1]:7.4f} |             "
              + " ".join(f"{p:5.3f}" for p in per))
    mx = max(res[r][0] for r in REG); mxB = max(res[r][1] for r in REG)
    nA = sum(res[r][0] >= 0.05 for r in REG); nB = sum(res[r][1] >= 0.05 for r in REG)
    print(f"regions with share >= 5 %: A {nA}/{len(REG)}  B {nB}/{len(REG)}" + (f" | reversed control: A {sum(ctrl[r][0] >= 0.05 for r in REG)}/{len(REG)}  B {sum(ctrl[r][1] >= 0.05 for r in REG)}/{len(REG)}" if ctrl else "")
          + f" | median over regions: A {np.median([res[r][0] for r in REG]):.4f}  B {np.median([res[r][1] for r in REG]):.4f}" + (f" | reversed: A {np.median([ctrl[r][0] for r in REG]):.4f}  B {np.median([ctrl[r][1] for r in REG]):.4f}" if ctrl else ""))
    print(f"max over regions: A {mx:.4f}  B {mxB:.4f}" + (f" | reversed control: A {max(ctrl[r][0] for r in REG):.4f}  B {max(ctrl[r][1] for r in REG):.4f}" if ctrl else ""))


def main():
    G = {h: gap_series(h) for h in SSPS}
    for h in SSPS:
        gap, g_t, r_t, r_p, dist, fh = G[h]
        print(f"{h}: per 20-year window (2015-34, 2035-54, 2055-74, 2075-94): target rate "
              + " ".join(f"{r_t[a:b].mean():.3f}" for a, b in windows(20)) + " | pick rate "
              + " ".join(f"{r_p[a:b].mean():.3f}" for a, b in windows(20)) + " | gap "
              + " ".join(f"{gap[a:b].mean():+.3f}" for a, b in windows(20)) + " K/decade | mean |level dist| "
              + " ".join(f"{dist[a:b].mean():.3f}" for a, b in windows(20)) + " | hist share "
              + " ".join(f"{fh[a:b].mean():.2f}" for a, b in windows(20)))
    for step, lab in ((20, "4 non-overlapping 20-year windows 2015-2094"), (5, "14 sliding 20-year windows, step 5 (overlapping)")):
        wins = windows(step)
        dat = {}
        for h in SSPS:
            Y, v = offsets(h, wins)
            x = np.array([G[h][0][a:b].mean() for a, b in wins]); lv = np.array([G[h][1][a:b].mean() for a, b in wins])
            dat[h] = (Y, v, x, lv)
        for h in SSPS:
            Y, v, x, lv = dat[h]
            show(f"{h}, {lab}", table([Y], [x], [v], h), table([Y], [x[::-1]], [v], h), table([Y], [lv], [v], h))
        Ys = [dat[h][0] for h in ("ssp370", "ssp585")]; vs = [dat[h][1] for h in ("ssp370", "ssp585")]
        show(f"ssp370 + ssp585 pooled, one slope per region and index, {lab}",
             table(Ys, [dat[h][2] for h in ("ssp370", "ssp585")], vs, ""),
             table(Ys, [dat[h][2][::-1] for h in ("ssp370", "ssp585")], vs, ""),
             table(Ys, [dat[h][3] for h in ("ssp370", "ssp585")], vs, ""))
        # partial share (B form): what the gap adds to the window-mean target level, per region, indices pooled
        for h in SSPS:
            Y, v, x, lv = dat[h]
            for nm, xx in (("gap", x), ("reversed gap", x[::-1]), ("window index", np.arange(len(x), dtype=float))):
                out = []
                for r in list(REG) + [-1]:
                    m = np.ones(len(codes), bool) if r == -1 else codes == r
                    s1 = s2 = st = 0.0
                    for i in range(9):
                        w = cosw * m * v[i]
                        if w.sum() <= 0: continue
                        Yc = Y[:, i] - Y[:, i].mean(0)
                        for X, which in ((np.stack([lv - lv.mean()], 1), 1), (np.stack([lv - lv.mean(), xx - xx.mean()], 1), 2)):
                            num = X.T @ (Yc * w).sum(1); beta = np.linalg.lstsq(X.T @ X * w.sum(), num, rcond=None)[0]
                            e = (w * (Yc - (X @ beta)[:, None]) ** 2).sum()
                            if which == 1: s1 += e
                            else: s2 += e
                        st += (w * Yc ** 2).sum()
                    out.append((s1 - s2) / st if st > 0 else np.nan)
                o = np.array(out[:-1])
                print(f"partial B, {h}, {nm} added to level, {lab}: ALL {out[-1]:.4f} | median region {np.nanmedian(o):.4f} | max {np.nanmax(o):.4f} | regions >= 5 %: {int((o >= 0.05).sum())}/{len(o)}")
        # slope fitted on one hold-out, applied to the other (B form: per-cell mean removed)
        for fit, app in (("ssp370", "ssp585"), ("ssp585", "ssp370")):
            Yf, vf, xf, _ = dat[fit]; Ya, va, xa, _ = dat[app]
            out = []
            for r in list(REG) + [-1]:
                m = np.ones(len(codes), bool) if r == -1 else codes == r
                sse = sst = 0.0
                for i in range(9):
                    w = cosw * m * vf[i] * va[i]
                    bB = wls(Yf[:, i], xf, w)[5]
                    if not np.isfinite(bB): continue
                    Yc = Ya[:, i] - Ya[:, i].mean(0); xc = xa - xa.mean()
                    sst += (w * Yc ** 2).sum(); sse += (w * (Yc - bB * xc[:, None]) ** 2).sum()
                out.append(1 - sse / sst if sst > 0 else np.nan)
            print(f"transfer B (slope from {fit}, applied to {app}), {lab}: regions "
                  + " ".join(f"{o:+.3f}" for o in out[:-1]) + f" | ALL {out[-1]:+.3f}")


if __name__ == "__main__":
    main()
