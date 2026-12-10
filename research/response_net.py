"""BUILD v11 stage 0 (plans/BUILD_v11_trained.md): does a small SHARED network reduce the held-out error of the
forced response of local monthly means? Diagnostic only, lite grid, local CPU; nothing here touches an index.

Baseline: per cell and month  mean = a + b * g  (g = driver warming level), fitted on hist (from HIST0) + the
training SSPs, as research/response_z.py kind 'g'. Target of the network: the baseline's residual on the training
runs (monthly means of tas, tasmax, tasmin). One network for all cells, months and years, inputs:
  year: g, fast and slow part of g, 21-yr rate of g (K/decade)       (control 'a': g only)
  aerosol: log1p(E/E_hist) of SO2 and BC_AX at the cell and of their 3x3 means (control 'a': none;
           control 'b': maps of another run, see AMAP)
  month sin/cos, latitude, land share, a learned 6-number vector per cell.
Inner check (the guard): inside the outer training SSPs, leave each out in turn (baseline AND network refitted on
hist + the other one), score z2 on the left-out run for every checkpoint epoch; w in [0, 1] minimises the mean
of the two folds' z2 (z2 is quadratic in w), the epoch with the lowest such z2 is kept. Then baseline + network
are fitted on all outer training runs and baseline + w * correction is scored on the outer hold-out.
The outer hold-out enters nothing: the driver is fitted on the training SSPs only (as response_z.py), the
baseline, standardisation, network, w and epochs only see hist + training SSPs.

Usage: python -P research/response_net.py [configs=full,a,b] [holds=ssp126,ssp370,ssp585] [hist0=1961] [seed=0]
"""
import sys; sys.path.insert(0, "src")
import time
import numpy as np
import torch
import lite
from core import MONTH
from driver import SSPS, Driver

torch.set_num_threads(4)
ARGS = dict(a.split("=", 1) for a in sys.argv[1:])
CONFIGS = ARGS.get("configs", "full,a,b").split(",")
HOLDS = ARGS.get("holds", ",".join(SSPS)).split(",")
HIST0 = int(ARGS.get("hist0", 1961))
SEED = int(ARGS.get("seed", 0))
EPOCHS = [int(e) for e in ARGS.get("epochs", "1,2,3,5,8,12,20").split(",")]
BATCH, LR, WD, HID, EMB = 2048, 2e-3, 1e-4, 64, 6

aer = np.load("cache/lite_aer.npz")
SC = lite.scorer()
W = SC.W.sum(0); W = W / W.sum()
N = len(W)
LAND = np.flatnonzero(W > 0)
V3 = ["tas", "tasmax", "tasmin"]
SEAS = {"DJF": [11, 0, 1], "JJA": [5, 6, 7], "ann": list(range(12))}
NLAT, NLON = len(lite.META["lat"]), len(lite.META["lon"])
LAT = np.repeat(np.array(lite.META["lat"]), NLON)


def land_share():
    """Share of the full-res cells of each lite block that lie in a scored AR6 land region (cos-lat weighted)."""
    import xarray as xr
    from common import upscale_nearest
    from common import CLIMX
    sys.path.insert(0, str(CLIMX))
    import rnNSE
    lat, lon = np.array(lite.META["lat"]), np.array(lite.META["lon"])
    ids = xr.Dataset({"id": (("lat", "lon"), np.arange(NLAT * NLON, dtype=float).reshape(NLAT, NLON))},
                     coords=dict(lat=lat, lon=lon))
    idf = upscale_nearest(ids)["id"].transpose("lat", "lon").values.astype(int).reshape(-1)
    codes = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE])
    cosw = np.repeat(np.cos(np.deg2rad(np.asarray(rnNSE._LATS))), rnNSE._NLON)
    tot, land = np.zeros(N), np.zeros(N)
    np.add.at(tot, idf, cosw); np.add.at(land, idf, cosw * (codes >= 0))
    return land / tot


LSHARE = land_share()


def monthly(key, v):
    a = lite.arrays(key)[v].numpy()
    return np.stack([a[:, MONTH == m].mean(1) for m in range(12)], 1)          # (years, 12, N)


MM = {k: np.stack([monthly(k, v) for v in V3], -1) for k in ["hist"] + SSPS}   # (years, 12, N, 3)


def nbr(e):
    """3x3 neighbourhood mean on the lite grid (lon periodic, lat clipped); e (years, N)."""
    g = e.reshape(len(e), NLAT, NLON)
    p = np.pad(g, ((0, 0), (1, 1), (0, 0)), mode="edge")
    p = np.concatenate([p[:, :, -1:], p, p[:, :, :1]], 2)
    s = sum(p[:, 1 + di:1 + di + NLAT, 1 + dj:1 + dj + NLON] for di in (-1, 0, 1) for dj in (-1, 0, 1)) / 9
    return s.reshape(len(e), N)


def aer_feats(src):
    """(years, N, 4): log1p(E / hist-mean E) for SO2 and BC_AX at the cell and over the 3x3 neighbourhood, for the
    aerosol maps of run `src` ('hist' or an SSP)."""
    out = []
    for name in ("SO2", "BC_AX"):
        e = aer[("hist1_" if src == "hist" else src + "_") + name]
        h = aer["hist1_" + name]
        out += [np.log1p(e / (h.mean(0) + 1e-30)), np.log1p(nbr(e) / (nbr(h).mean(0) + 1e-30))]
    return np.stack(out, -1)


def year_feats(drv, key):
    """(years, 4): g, fast, slow, 21-yr rate (K/decade) of the driver for run key ('hist' or an SSP)."""
    ssp = SSPS[0] if key == "hist" else key                                       # hist forcing is common to all
    sl = slice(0, 165) if key == "hist" else slice(165, 251)
    g = drv.predict(ssp)
    rate = np.gradient(np.convolve(np.pad(g, 10, mode="edge"), np.ones(21) / 21, "valid")) * 10
    fs = drv.fast_slow(ssp)
    return np.stack([g, fs[:, 0], fs[:, 1], rate], 1)[sl]


def segment(drv, key, amap):
    """Data of one run: year features, aerosol features, truth monthly means; hist cut at HIST0."""
    h0 = HIST0 - 1850 if key == "hist" else 0
    return dict(key=key, yf=year_feats(drv, key)[h0:], af=aer_feats(amap.get(key, key))[h0:], y=MM[key][h0:])


def baseline(train_segs):
    """Per cell, month, variable: least squares on [1, g]; returns coef (2, 12, N, 3)."""
    A = np.concatenate([np.stack([np.ones(len(s["yf"])), s["yf"][:, 0]], 1) for s in train_segs])
    Y = np.concatenate([s["y"] for s in train_segs])
    coef = np.linalg.lstsq(A, Y.reshape(len(Y), -1), rcond=None)[0]
    return coef.reshape(2, 12, N, 3)


def base_pred(coef, s):
    return coef[0][None] + s["yf"][:, 0][:, None, None, None] * coef[1][None]


def design(s, cfg):
    """Continuous inputs (years, 12, N, d) and cell index, for one segment."""
    ny = len(s["yf"])
    yf = s["yf"][:, :1] if cfg == "a" else s["yf"]
    parts = [np.broadcast_to(yf[:, None, None, :], (ny, 12, N, yf.shape[1]))]
    if cfg != "a":
        parts.append(np.broadcast_to(s["af"][:, None], (ny, 12, N, 4)))
    m = 2 * np.pi * (np.arange(12) + 0.5) / 12
    mon = np.stack([np.sin(m), np.cos(m)], 1)
    parts.append(np.broadcast_to(mon[None, :, None, :], (ny, 12, N, 2)))
    parts.append(np.broadcast_to(np.stack([LAT / 90, LSHARE], 1)[None, None], (ny, 12, N, 2)))
    return np.concatenate(parts, -1).astype(np.float32)


class Net(torch.nn.Module):
    def __init__(self, d):
        super().__init__()
        self.emb = torch.nn.Embedding(N, EMB)
        self.f = torch.nn.Sequential(torch.nn.Linear(d + EMB, HID), torch.nn.SiLU(), torch.nn.Linear(HID, HID),
                                     torch.nn.SiLU(), torch.nn.Linear(HID, 3))

    def forward(self, x, c):
        return self.f(torch.cat([x, self.emb(c)], 1))


def train_net(train_segs, coef, cfg, eval_segs, epochs):
    """Train on the baseline residual of train_segs (land cells, loss weighted by land weight); return
    {epoch: [correction (years, 12, N, 3) for each eval segment]} at the checkpoint epochs."""
    X = np.concatenate([design(s, cfg)[:, :, LAND].reshape(-1, design(s, cfg).shape[-1]) for s in train_segs])
    R = np.concatenate([(s["y"] - base_pred(coef, s))[:, :, LAND].reshape(-1, 3) for s in train_segs])
    C = np.concatenate([np.broadcast_to(LAND, (len(s["yf"]), 12, len(LAND))).reshape(-1) for s in train_segs])
    mu, sd = X.mean(0), X.std(0) + 1e-6                                           # standardisation: training only
    rs = R.std(0)
    wt = W[C] / W[LAND].mean()
    X = torch.from_numpy((X - mu) / sd).float(); Rt = torch.from_numpy(R / rs).float()
    Ct = torch.from_numpy(C).long(); wt = torch.from_numpy(wt).float()
    torch.manual_seed(SEED); gen = torch.Generator().manual_seed(SEED)
    net = Net(X.shape[1])
    opt = torch.optim.AdamW(net.parameters(), lr=LR, weight_decay=WD)
    ev = [(torch.from_numpy((design(s, cfg).reshape(-1, X.shape[1]) - mu) / sd).float(),
           torch.from_numpy(np.tile(np.arange(N), len(s["yf"]) * 12)).long(), len(s["yf"])) for s in eval_segs]
    out = {}
    for ep in range(1, max(epochs) + 1):
        net.train()
        perm = torch.randperm(len(X), generator=gen)
        for i in range(0, len(X), BATCH):
            b = perm[i:i + BATCH]
            loss = (wt[b, None] * (net(X[b], Ct[b]) - Rt[b]) ** 2).mean()
            opt.zero_grad(); loss.backward(); opt.step()
        if ep in epochs:
            net.eval()
            with torch.no_grad():
                out[ep] = [net(x, c).numpy().reshape(ny, 12, N, 3) * rs for x, c, ny in ev]
    return out


def seasonal(m):
    """(years, 12, N, 3) -> (years, 3 seasons, N, 3)."""
    return np.stack([m[:, s].mean(1) for s in SEAS.values()], 1)


WIN = ((0, 30), (28, 58), (56, 86))


def z2_terms(P, T, C=None):
    """Land-weighted z2 per (var, window, season) of prediction P against truth T, as response_z.py; with a
    correction C also the quadratic terms so that z2(P + w C) = z0 + b w + a w^2 (arrays (3, 3, 3))."""
    P, T = seasonal(P), seasonal(T)
    C = seasonal(C) if C is not None else np.zeros_like(P)
    z0, b, a = (np.zeros((3, 3, 3)) for _ in range(3))
    for wi, (lo, hi) in enumerate(WIN):
        t = T[lo:hi]; n = hi - lo; x = np.arange(n) - (n - 1) / 2
        tm = t.mean(0)
        r = t - tm - x[:, None, None, None] * ((x[:, None, None, None] * (t - tm)).sum(0) / (x * x).sum())
        s2 = (r * r).sum(0) / (n - 2)                                             # (season, N, var)
        e, c = P[lo:hi].mean(0) - tm, C[lo:hi].mean(0)
        for arr, val in ((z0, e * e), (b, 2 * e * c), (a, c * c)):
            arr[:, wi, :] = ((n * val / s2) * W[None, :, None]).sum(1).T          # (var, season)
    return z0, b, a


def table(z):
    """z (var, window, season) -> one line as response_z.py: windows 1,2,3 for DJF | JJA | annual, mean."""
    zz = z.mean(0)
    return " | ".join(" ".join("%5.2f" % zz[w, s] for w in range(3)) for s in range(3)) + "  mean %.2f" % zz.mean()


def decadal(P, T):
    """rmse (K) of decadal-mean errors, land-weighted, mean of the three variables: monthly / annual-mean."""
    d = (P - T)[:80].reshape(8, 10, 12, N, 3).mean(1)
    mon = np.sqrt((d ** 2 * W[None, None, :, None]).sum(2).mean((0, 1))).mean()
    ann = np.sqrt((d.mean(1) ** 2 * W[None, :, None]).sum(1).mean(0)).mean()
    return mon, ann


def amap_for(cfg, hold):
    """Aerosol-map assignment. Control b: the two training SSPs swap maps, the hold-out takes the maps of the next
    SSP in the cycle 126 -> 370 -> 585 -> 126 (a training SSP); hist keeps its own. The hold-out's own maps
    therefore enter nothing in control b."""
    if cfg != "b":
        return {}
    A, B = [k for k in SSPS if k != hold]
    return {A: B, B: A, hold: SSPS[(SSPS.index(hold) + 1) % 3]}


def run(cfg, hold, log):
    t0 = time.time()
    train = [k for k in SSPS if k != hold]
    drv = Driver().fit(train)                                                      # training SSPs only
    amap = amap_for(cfg, hold)
    seg = {k: segment(drv, k, amap) for k in ["hist"] + train}
    # inner check: leave each training SSP out, baseline + network on hist + the other one
    inner = {ep: [np.zeros((3, 3, 3))] * 3 for ep in EPOCHS}
    for lo in train:
        tr = [seg["hist"]] + [seg[k] for k in train if k != lo]
        coef = baseline(tr)
        P = base_pred(coef, seg[lo])
        corr = train_net(tr, coef, cfg, [seg[lo]], EPOCHS)
        for ep in EPOCHS:
            z0, b, a = z2_terms(P, seg[lo]["y"], corr[ep][0])
            wf = float(np.clip(-b.mean() / (2 * a.mean()), 0, 1))
            log(f"    fold out={lo} epoch {ep:2d}: baseline z2 {z0.mean():.3f}  own w {wf:.3f} -> "
                f"{(z0 + b * wf + a * wf * wf).mean():.3f}  (w=1: {(z0 + b + a).mean():.3f})")
            inner[ep] = [inner[ep][0] + z0 / 2, inner[ep][1] + b / 2, inner[ep][2] + a / 2]
    best = None
    for ep in EPOCHS:
        z0, b, a = (q.mean() for q in inner[ep])
        w = float(np.clip(-b / (2 * a), 0, 1)) if a > 0 else 0.0
        zi = z0 + b * w + a * w * w
        log(f"  inner {cfg} hold={hold} epoch {ep:2d}: baseline z2 {z0:.3f}  w {w:.3f}  z2 {zi:.3f}  (w=1: {z0 + b + a:.3f})")
        if best is None or zi < best[2]:
            best = (ep, w, zi, z0)
    ep, w = best[:2]
    # outer: hist + both training SSPs; the hold-out is only predicted and scored
    tr = [seg["hist"]] + [seg[k] for k in train]
    coef = baseline(tr)
    seg_h = segment(drv, hold, amap)
    P = base_pred(coef, seg_h)
    T = seg_h["y"]
    C = train_net(tr, coef, cfg, [seg_h], [ep])[ep][0]
    z0, _, _ = z2_terms(P, T)
    zn, _, _ = z2_terms(P + w * C, T)
    z1, _, _ = z2_terms(P + C, T)
    return dict(ep=ep, w=w, inner=best[2], inner0=best[3], z0=z0, zn=zn, z1=z1, dec0=decadal(P, T),
                decn=decadal(P + w * C, T), crms=float(np.sqrt(((w * C).mean(0) ** 2 * W[None, :, None]).sum(1).mean())),
                secs=time.time() - t0)


def main():
    def log(s):
        print(s, flush=True)
    log(f"response_net: hist from {HIST0}, seed {SEED}, epochs checked {EPOCHS}, net {HID}x2 SiLU, emb {EMB}, "
        f"batch {BATCH}, lr {LR}, wd {WD}, land cells {len(LAND)}")
    log("z2 rows: windows 1,2,3 for DJF | JJA | annual (mean of tas, tasmax, tasmin), land-weighted, as response_z.py")
    res = {}
    for cfg in CONFIGS:
        for hold in HOLDS:
            r = run(cfg, hold, log)
            res[(cfg, hold)] = r
            log(f"hold={hold} baseline      {table(r['z0'])}")
            log(f"hold={hold} {cfg:4s} w={r['w']:.3f} {table(r['zn'])}   (epoch {r['ep']}, inner z2 {r['inner0']:.3f}->{r['inner']:.3f})")
            log(f"hold={hold} {cfg:4s} w=1     {table(r['z1'])}")
            log(f"hold={hold} {cfg:4s} decadal rmse K monthly/annual: baseline {r['dec0'][0]:.4f}/{r['dec0'][1]:.4f}  "
                f"net {r['decn'][0]:.4f}/{r['decn'][1]:.4f}  rms of applied mean correction {r['crms']:.4f} K  "
                f"({r['secs']:.0f} s)")
    log("SUMMARY cfg hold baseline_z2 net_z2 change w epoch")
    for (cfg, hold), r in res.items():
        log(f"SUMMARY {cfg} {hold} {r['z0'].mean():.3f} {r['zn'].mean():.3f} {r['zn'].mean() - r['z0'].mean():+.3f} "
            f"{r['w']:.3f} {r['ep']}")


if __name__ == "__main__":
    main()
