"""Pass 5, item A12/C5: the official index code (common.compute_indices, xclim) against src/fastidx.py on the
build's own mapped daily fields. Diagnostic only; nothing a submission reads.

What it does (local stand-in for the native check, which needs the full-resolution stores on Kaggle):
  - small local stores ($TEMP/st_a, st_b: the lite files packed exactly as kernels/store_body.py packs the
    full-resolution data: temperatures uint16 0.005 K, rain float16 mm/day; 144 "land" cells);
  - the SSP2-4.5 build path of pipeline.run with the current cfg (center, qdm, sat edit, separate rain picks),
    K reduced; the daily fields of 4 members x 86 years (2100 with 364 days) are regenerated with the same
    calls emulate_tm makes, written as float32 NetCDF (units K and kg m-2 s-1) and read back;
  - official: common.compute_indices on that file with thresholds from (A) the full-precision lite hist file
    1961-1990, (B) the store-decoded hist (what src/verify.py did);
  - fast: core.emulate_tm on the packed store with the store thresholds, the same member columns.
usage: python -P research/p5_official.py [K=16] [Kp=24] [nm=4]
"""
import sys; sys.path.insert(0, "src")
import os, tempfile, time
import numpy as np, torch
import xarray as xr

torch.set_num_threads(2)
import pipeline as P
from common import open_lite, compute_indices
from core import KG, Response, _daily_corr, emulate_tm, nearest_picks, sat_edit, truth_indices
from driver import SSPS, Driver
from fastidx import COLS
from native import Store
from verify import noleap_times

o = dict(a.split("=") for a in sys.argv[1:])
K, KP, NM = int(o.get("K", 16)), int(o.get("Kp", 24)), int(o.get("nm", 4))
LOG = open("cache/log_official_p5.txt", "w")


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


T0 = time.time()
log("p5_official", time.strftime("%Y-%m-%d %H:%M:%S"), f"K={K} K_pr={KP} members={NM}")
CFG = dict(K=K, K_pr=KP, spread=True, early=2, tlevel=5, amp=0.9, pr_clip=0.0, center=0.5,
           sat=dict(gsl=0.5, su=0.1, tr=0.2, fd=0.1, id=0.1), qdm=0.8, batch=4)
log("cfg", CFG)
T = os.environ["TEMP"]
store = Store([os.path.join(T, "st_a"), os.path.join(T, "st_b")], "cpu")
N = store.n_land
log("store land cells", N, "keys", {k: (v["years"][0], v["years"][-1]) for k, v in store.keys.items()})

# ------------------------------------------------------------------ the build path of pipeline.run, SSP2-4.5
drv = Driver().fit(SSPS)
thr = store.thresholds("land")
ctx = P.prepare(store, drv, SSPS, "land", None, CFG["early"], CFG["tlevel"], True, None, None)
pool, n = ctx["pool"], len(ctx["pool"])
g_t = drv.level("ssp245", CFG["early"])[165:]
mb = P.members(pool, ctx["g"], g_t, drv, "ssp245", CFG["early"], CFG)
Pp, Pt, src = mb["P"], mb["P_t"], mb["src"]
assert len(src) == n and mb["slow"] is None and mb["sel"] is None
resp = Response().fit(ctx["mean"], ctx["logsd"], Pp[:n], cells=None)
resp.fit_quantiles(ctx["quant"], None)
get, tails = ctx["get"], ctx["tails"]
kw = dict(batch=CFG["batch"], spread=True, amp=CFG["amp"], asym=False, pr_clip=CFG["pr_clip"], qdm=CFG["qdm"])
picksT = nearest_picks(Pp[:, 0], Pt[:, 0], K, mb["same"], (), 0.0, 1.0, mb["exclude"])
picksP = nearest_picks(Pp[:, 0], Pt[:, 0], KP, mb["same"], (), 0.0, 1.0, mb["exclude"])
center = resp.centring(ctx["mean"], Pp, picksT, CFG["center"], src, None, "cpu")
sat = P.sat_setup(get, Pp, Pt, picksT, resp, center, CFG["sat"], "land", kw, None)
smask = sat["mask"]
log("sat-qualifying cells per side (gsl su tr fd id):", smask.sum(1).tolist(), "any side:", int(smask.any(0).sum()), "of", N)
mT = np.linspace(0, K - 1, NM).astype(int)
mP = np.linspace(0, KP - 1, NM).astype(int)
log("member columns T", mT.tolist(), "P", mP.tolist(), f"| pool {n} years | setup {time.time() - T0:.0f}s")

# ------------------------------------------------------------------ hist for the official thresholds
li = store.land_index
hf = open_lite("hist2", ["tasmax", "tasmin", "pr"]).sel(time=slice("1960-01-01", "1991-12-31")).load()
hf = hf.transpose("time", "lat", "lon")
log("hist file units:", {v: hf[v].attrs.get("units") for v in hf.data_vars}, "dtype", {v: str(hf[v].dtype) for v in hf.data_vars})
histA = xr.Dataset({v: (("time", "lat", "lon"), hf[v].values.reshape(hf.sizes["time"], -1)[:, li][:, :, None], dict(hf[v].attrs))
                    for v in hf.data_vars}, coords=dict(time=hf.time.values, lat=np.arange(N, dtype=float), lon=[0.0]))
hy = [j for j, y, _ in store.years("hist") if 1961 <= y <= 1990]
hs = {v: np.concatenate([store.get("hist", j, "land")[v].numpy() for j in hy]) for v in ("tasmax", "tasmin", "pr")}
hs["pr"] = (hs["pr"] / np.float32(86400.0)).astype(np.float32)
histB = xr.Dataset({v: (("time", "lat", "lon"), hs[v][:, :, None]) for v in hs},
                   coords=dict(time=noleap_times(1961, 30 * 365), lat=np.arange(N, dtype=float), lon=[0.0]))
# packing error of the store against the file (base period), and the thresholds themselves
fa = histA.sel(time=slice("1961-01-01", "1990-12-31"))
for v in ("tasmax", "tasmin", "pr"):
    a, b = fa[v].values[:, :, 0].astype(np.float64), hs[v].astype(np.float64)
    sc = 86400.0 if v == "pr" else 1.0
    log(f"   store vs file, hist 1961-1990, {v}: max abs diff {np.abs(a - b).max() * sc:.3e} {'mm/day' if v == 'pr' else 'K'}")
from src import indices_xclim as I
for nm, v, q in [("tx90", "tasmax", 90.0), ("tn10", "tasmin", 10.0), ("pr95", "pr", 95.0)]:
    off = I._percentile_threshold(v, q, histA, I.DEFAULT_BASE_PERIOD, 5).transpose("dayofyear", "lat", "lon").values[:, :, 0]
    off = off * (86400.0 if v == "pr" else 1.0)
    d = np.abs(off - thr[nm].numpy())
    log(f"   threshold {nm}: official(full-precision file) vs fast(store): max abs diff {d.max():.3e}, mean {d.mean():.3e} (scale {np.abs(off).mean():.3f})")

# ------------------------------------------------------------------ fields of each member, official and fast
tmp = tempfile.mkdtemp(prefix="p5off_")
fast_all, offA_all, offB_all, fastA_all = [], [], [], []
# fast thresholds from the full-precision file (the same routine as Store.thresholds, on unpacked values)
import fastidx as F
fb = {v: fa[v].values[:, :, 0].reshape(30, 365, N) for v in ("tasmax", "tasmin", "pr")}
thrA = {"tx90": torch.from_numpy(F.percentile_doy(fb["tasmax"], 90.0)), "tn10": torch.from_numpy(F.percentile_doy(fb["tasmin"], 10.0)),
        "pr95": torch.from_numpy(F.percentile_doy(fb["pr"], 95.0) * 86400.0)}
n_edit = 0
for m in range(NM):
    rT, rP = int(mT[m]), int(mP[m])
    t1 = time.time()
    f = {v: [] for v in ("tas", "tasmax", "tasmin", "pr")}
    for y in range(86):
        D = 364 if y == 85 else 365
        i = int(picksT[y, rT])
        X = resp.apply(get(i), Pp[i], Pt[y], D, kind="T", pr_clip=CFG["pr_clip"], corr=_daily_corr(center, y),
                       spread=True, amp=CFG["amp"], asym=False, qdm=CFG["qdm"])
        X2 = sat_edit(X, smask)
        n_edit += sum(int((X2[v] != X[v]).sum()) for v in ("tas", "tasmax", "tasmin"))
        for v in ("tas", "tasmax", "tasmin"):
            f[v].append(X2[v].numpy())
        j = int(picksP[y, rP])
        f["pr"].append(resp.apply_pr(get(j)["pr"], Pp[j], Pt[y], CFG["pr_clip"], units="kg", qdm=CFG["qdm"])[:D].numpy())
    f = {v: np.concatenate(a).astype(np.float32) for v, a in f.items()}
    nd = f["tas"].shape[0]
    assert nd == 86 * 365 - 1
    units = dict(tas="K", tasmax="K", tasmin="K", pr="kg m-2 s-1")
    ds = xr.Dataset({v: (("time", "lat", "lon"), f[v][:, :, None], dict(units=units[v])) for v in f},
                    coords=dict(time=noleap_times(2015, nd), lat=np.arange(N, dtype=float), lon=[0.0]))
    path = os.path.join(tmp, f"member{m}.nc")
    ds.to_netcdf(path, encoding={v: dict(dtype="float32") for v in f})
    dsr = xr.open_dataset(path).load()
    assert all(dsr[v].dtype == np.float32 and np.array_equal(dsr[v].values, ds[v].values) for v in f), "NetCDF round trip"
    assert dsr.time.dt.calendar == "noleap"
    oA = compute_indices(dsr, histA)
    oB = compute_indices(dsr, histB)
    dsr.close(); os.remove(path)
    offA_all.append(np.stack([oA[c].values[:, :, 0] for c in COLS], 1))
    offB_all.append(np.stack([oB[c].values[:, :, 0] for c in COLS], 1))
    # fast path: the build's own code on the packed store, this member only (centring and sat mask from all members)
    rt = emulate_tm(get, tails, Pp, Pt, picksT[:, [rT]], resp, thr, kind="T", center=center,
                    sat=dict(mask=smask, stats={}), **kw)
    rp = emulate_tm(get, tails, Pp, Pt, picksP[:, [rP]], resp, thr, kind="P", **kw)
    fast_all.append(rt + rp)
    rt2 = emulate_tm(get, tails, Pp, Pt, picksT[:, [rT]], resp, thrA, kind="T", center=center,
                     sat=dict(mask=smask, stats={}), **kw)
    rp2 = emulate_tm(get, tails, Pp, Pt, picksP[:, [rP]], resp, thrA, kind="P", **kw)
    fastA_all.append(rt2 + rp2)
    log(f"member {m} (T col {rT}, P col {rP}): {time.time() - t1:.0f}s; official shape {offA_all[-1].shape}")
os.rmdir(tmp)
fast, offA, offB = np.stack(fast_all), np.stack(offA_all), np.stack(offB_all)        # (NM, 86, 15, N)
log("temperature values changed by the sat edit in the written fields:", n_edit)
assert np.isfinite(offA).all() and np.isfinite(offB).all() and np.isfinite(fast).all()

# ------------------------------------------------------------------ report
yrs = store.years("ssp126")
tr126 = truth_indices(lambda j: store.get("ssp126", j, "land"), len(yrs), [nd for _, _, nd in yrs], thr)
sd_t = tr126.std(0)                                               # (15, N) truth sd of the low-signal run
anysat = smask.any(0).numpy()


def report(name, off, fast=None, what="store path, store thresholds"):
    fast = globals()["fast"] if fast is None else fast
    log(f"\n=== fast ({what}) minus official ({name}); {NM} members x 86 years x {N} cells ===")
    log(f"{'index':7s} {'max|d|':>10s} {'mean|d|':>10s} {'n>1e-3':>7s} {'of':>7s} | {'max|d|/sd':>10s} {'mean|d|/sd':>11s} {'cells sd=0':>10s} {'d!=0 there':>10s}"
        f" | {'member-mean max|d|/sd':>21s} | {'max|d|/sd126':>12s} | {'y2100 max|d|':>12s} {'sat cells max|d|':>16s}")
    worst = 0.0
    for i, c in enumerate(COLS):
        d = (fast[:, :, i] - off[:, :, i]).astype(np.float64)       # (NM, 86, N)
        ad = np.abs(d)
        sd = off[:, :, i].astype(np.float64).std(1)                 # (NM, N) interannual sd of the member's own series
        ok = sd > 1e-3
        rel = np.where(ok[:, None, :], ad / np.where(ok, sd, 1.0)[:, None, :], np.nan)
        dm = np.abs(d.mean(0))                                      # member mean, (86, N)
        sdm = off[:, :, i].astype(np.float64).mean(0).std(0)
        okm = sdm > 1e-3
        relm = np.where(okm[None], dm / np.where(okm, sdm, 1.0)[None], np.nan)
        ok6 = sd_t[i] > 1e-3
        rel6 = np.where(ok6[None, None], ad / np.where(ok6, sd_t[i], 1.0)[None, None], np.nan)
        zero_bad = int((ad.max(1)[~ok] > 0).sum())
        mx = np.nanmax(rel) if ok.any() else 0.0
        worst = max(worst, mx)
        log(f"{c:7s} {ad.max():10.3e} {ad.mean():10.3e} {(ad > 1e-3).sum():7d} {ad.size:7d} | {mx:10.3e} {np.nanmean(rel):11.3e} "
            f"{int((~ok).sum()):10d} {zero_bad:10d} | {np.nanmax(relm) if okm.any() else 0.0:21.3e} | "
            f"{np.nanmax(rel6) if ok6.any() else 0.0:12.3e} | {ad[:, 85].max():12.3e} {ad[:, :, anysat].max() if anysat.any() else 0.0:16.3e}")
    log(f"worst max|d|/sd over the 15 indices: {worst:.3e}  -> kill criterion 'every index < 1e-3 sd': {'MET' if worst < 1e-3 else 'NOT MET'}")
    return worst


wA = report("A: thresholds from the full-precision lite hist file", offA)
wB = report("B: thresholds from the store-decoded hist", offB)
fastA = np.stack(fastA_all)
wC = report("A: thresholds from the full-precision lite hist file", offA, fastA, "store fields, fast thresholds from the full-precision file")
# signed part of the difference under A: per-cell bias over members and years, and the random part per member-year
log("\n=== A, signed: d = fast(store thresholds) - official(full-precision thresholds); sd = truth sd of SSP1-2.6 (store), cells with sd > 1e-3 ===")
log(f"{'index':7s} {'mean d':>10s} {'cell bias/sd max':>16s} {'rms':>10s} {'mean b2/var':>12s} | {'sd(d)/sd per member-year: mean':>30s} {'-> /sqrt(128)':>13s}")
for i in (6, 7, 12):
    d = (fast[:, :, i] - offA[:, :, i]).astype(np.float64)
    ok = sd_t[i] > 1e-3
    b = d.mean((0, 1))[ok] / sd_t[i][ok]
    r = d.reshape(-1, N).std(0)[ok] / sd_t[i][ok]
    log(f"{COLS[i]:7s} {d.mean():10.3e} {np.abs(b).max():16.3e} {np.sqrt((b ** 2).mean()):10.3e} {(b ** 2).mean():12.3e} | "
        f"{r.mean():30.3e} {r.mean() / np.sqrt(128):13.3e}")
# where A differs: detail of the percentile indices
for i in (6, 7, 12):
    d = fast[:, :, i] - offA[:, :, i]
    nz = np.argwhere(np.abs(d) > 1e-3)
    log(f"\n{COLS[i]} (A): {len(nz)} member-year-cells differ by > 1e-3; distinct cells {len(np.unique(nz[:, 2])) if len(nz) else 0}")
    for mm, yy, cc in nz[:8]:
        log(f"   member {mm} year {2015 + yy} cell {cc}: fast {fast[mm, yy, i, cc]:.4f} official {offA[mm, yy, i, cc]:.4f} "
            f"(member sd {offA[mm, :, i, cc].std():.3f})")
log(f"\nsat-qualifying cells: index equals the days of the year in both paths? "
    + " ".join(f"{COLS[i]}:{bool(np.array_equal(fast[:, :, i][:, :, smask[s].numpy()], offA[:, :, i][:, :, smask[s].numpy()]))}"
               for s, i in ((0, 8), (1, 2), (2, 3), (3, 4), (4, 5))))
log(f"done {time.time() - T0:.0f}s", time.strftime("%Y-%m-%d %H:%M:%S"))
