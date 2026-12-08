"""Read-only audit of the ClimX NetCDF files (plans/AUDIT_full.md, sections A-G).

Streams the daily maps with h5py (no xarray, no cftime; the noleap calendar is decoded by hand) and
never holds more than one batch of BATCH daily maps per variable, except where a section needs a block
on purpose (F: 30 base years of land cells; E: the first five scenario years of land cells).
The same code runs locally on the lite files (12 x 18) and in a private Kaggle CPU notebook on the
full files (192 x 288): kernels/make.py `audit(...)` copies everything above the LOCAL CLI marker into
the notebook and appends kernels/audit_body.py.

Local dry run on the lite files:
  .venv/Scripts/python.exe -P research/audit_full.py lite [years=2] [procs=1]
writes cache/audit/audit_lite.json and .log.
"""
import glob
import json
import os
import re
import time

import h5py
import numpy as np

T0 = time.time()
DAILY = ["tas", "tasmax", "tasmin", "pr", "huss", "psl", "sfcWind"]
TEMPS = ["tas", "tasmax", "tasmin"]
AER = ["BC_AX", "BC_N", "OM_NI", "SO2", "SO4_PR"]
GHG = ["CO2_LBC", "CH4_LBC", "N2O_LBC", "CFC11eq_LBC", "CF2CL2_LBC"]
BATCH = 73
CUM = np.cumsum([0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30])
LOGFILE = [None]


def H5(path):
    """Read-only handle; a 64 MB chunk cache so whole-array chunks (lite files) are not re-decompressed per batch."""
    return h5py.File(path, "r", rdcc_nbytes=64 << 20, rdcc_nslots=1009)


def log(*a):
    s = f"[{time.time() - T0:7.0f}s pid{os.getpid()}] " + " ".join(str(x) for x in a)
    print(s, flush=True)
    if LOGFILE[0]:
        with open(LOGFILE[0], "a", encoding="utf-8") as fh:
            fh.write(s + "\n")


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        o = float(o)
    if isinstance(o, float) and not np.isfinite(o):
        return str(o)
    if isinstance(o, bytes):
        return o.decode("utf-8", "replace")
    return o


def sval(v, n=300):
    if isinstance(v, bytes):
        v = v.decode("utf-8", "replace")
    if isinstance(v, np.ndarray):
        if v.dtype.kind in "SO":
            v = [x.decode("utf-8", "replace") if isinstance(x, bytes) else str(x) for x in v.ravel()]
        else:
            v = v.ravel().tolist()
        if len(v) == 1:
            v = v[0]
    if isinstance(v, np.generic):
        v = v.item()
    s = v if isinstance(v, (int, float)) else str(v)
    return s[:n] if isinstance(s, str) else s


# --------------------------------------------------------------------------- axes
def decode_noleap(t, units):
    """Time values -> (year, day of year 0..364, fractional day) for a noleap calendar."""
    m = re.match(r"\s*(days|hours|minutes|seconds) since (\d+)-(\d+)-(\d+)(?:[ T](\d+):(\d+):?([\d.]*))?", units)
    assert m, units
    unit, y0, mo, dd = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4))
    hh = float(m.group(5) or 0) + float(m.group(6) or 0) / 60
    scale = {"days": 1.0, "hours": 1 / 24, "minutes": 1 / 1440, "seconds": 1 / 86400}[unit]
    n = y0 * 365 + CUM[mo - 1] + dd - 1 + hh / 24 + np.asarray(t, np.float64) * scale
    day = np.floor(n + 1e-9)
    return (day // 365).astype(int), (day % 365).astype(int), n - day


def date_str(y, doy):
    mo = int(np.searchsorted(CUM, doy, side="right"))
    return f"{int(y):04d}-{mo:02d}-{int(doy - CUM[mo - 1]) + 1:02d}"


def attr(d, k, default=None):
    v = d.attrs.get(k, default)
    return v.decode() if isinstance(v, bytes) else (str(v) if v is not None and not isinstance(v, (int, float)) else v)


def dim_names(f, v):
    d = f[v]
    out = []
    try:
        for i in range(d.ndim):
            sc = list(d.dims[i].values())
            out.append(sc[0].name.split("/")[-1] if sc else None)
        if all(out):
            return tuple(out)
    except Exception:
        pass
    left = {k: len(f[k]) for k in ("time", "lat", "lon") if k in f}
    out = []
    for n in d.shape:
        hit = [k for k, s in left.items() if s == n]
        out.append(hit[0] if hit else "extra")
        if hit:
            del left[hit[0]]
    return tuple(out)


def axes(path):
    """Daily time axis decoded, lat/lon, and orientation of a file with daily data."""
    with H5(path) as f:
        t = f["time"][:]
        u, cal = attr(f["time"], "units"), attr(f["time"], "calendar", "noleap")
        yr, doy, frac = decode_noleap(t, u)
        lat, lon = f["lat"][:].astype(np.float64), f["lon"][:].astype(np.float64)
    return dict(t=t, units=u, calendar=cal, year=yr, doy=doy, frac=frac, lat=lat, lon=lon, flip=bool(lat[0] > lat[-1]))


def read_days(d, names, i0, i1, flip):
    sl = tuple(slice(i0, i1) if n == "time" else (slice(None) if n in ("lat", "lon") else 0) for n in names)
    a = d[sl]
    rem = [n for n in names if n in ("time", "lat", "lon")]
    a = np.transpose(a, [rem.index("time"), rem.index("lat"), rem.index("lon")])
    return a[:, ::-1] if flip else a


# --------------------------------------------------------------------------- A, B, G: inventory
def inventory(path):
    out = {"file": os.path.basename(path), "bytes": os.path.getsize(path), "datasets": {}}
    with H5(path) as f:
        out["global_attrs"] = {k: sval(v) for k, v in f.attrs.items()}
        def visit(name, d):
            if not isinstance(d, h5py.Dataset):
                return
            r = {"shape": list(d.shape), "dtype": str(d.dtype), "chunks": list(d.chunks) if d.chunks else None,
                 "compression": d.compression, "compression_opts": sval(d.compression_opts) if d.compression_opts is not None else None,
                 "shuffle": d.shuffle, "h5_fillvalue": sval(d.fillvalue) if d.dtype.kind not in "SO" else None,
                 "dims": list(dim_names(f, name)) if d.ndim and name not in ("time", "lat", "lon") else None,
                 "attrs": {k: sval(v, 200) for k, v in d.attrs.items()
                           if k not in ("DIMENSION_LIST", "REFERENCE_LIST") and not k.startswith("_Netcdf4")}}
            if d.ndim == 1 and d.size <= 200000:
                x = d[:]
                if x.dtype.kind in "SO":
                    r["values"] = [sval(v) for v in x]
                else:
                    x = x.astype(np.float64)
                    dx = np.diff(x)
                    r["summary"] = {"n": len(x), "first": x[0], "last": x[-1], "min": np.nanmin(x), "max": np.nanmax(x),
                                    "monotonic_increasing": bool((dx > 0).all()) if len(dx) else True,
                                    "diff_values": np.unique(np.round(dx, 6))[:20] if len(dx) else []}
                    if name in ("lat", "lon"):
                        r["values"] = x
                    u = attr(d, "units")
                    if u and " since " in u:
                        y, dy, fr = decode_noleap(x, u)
                        r["decoded"] = {"first": date_str(y[0], dy[0]), "last": date_str(y[-1], dy[-1]),
                                        "frac_of_day": np.unique(np.round(fr, 4))[:5]}
            out["datasets"][name] = r
        f.visititems(visit)
        names = set(out["datasets"])
        out["daily_vars"] = sorted(v for v in names if "time" in (out["datasets"][v]["dims"] or []))
        out["other_vars"] = sorted(v for v in names - set(out["daily_vars"]) - {"time", "lat", "lon"})
        if "forcing_scenario" in f:
            out["forcing_scenario"] = [sval(x) for x in f["forcing_scenario"][:]]
    return out


def time_report(path):
    """B: first and last date, days per year, gaps and duplicates of the daily axis."""
    ax = axes(path)
    t = ax["t"].astype(np.float64)
    d = np.diff(t)
    yrs, cnt = np.unique(ax["year"], return_counts=True)
    odd = {int(y): int(c) for y, c in zip(yrs, cnt) if c != 365}
    gaps = np.flatnonzero(d != 1)
    first_last = {}
    for y in odd:
        sel = np.flatnonzero(ax["year"] == y)
        dd = ax["doy"][sel]
        missing = sorted(set(range(365)) - set(dd.tolist()))
        first_last[y] = {"first": date_str(y, dd.min()), "last": date_str(y, dd.max()),
                         "missing_days": [date_str(y, m) for m in missing][:10]}
    return {"units": ax["units"], "calendar": ax["calendar"], "n_steps": len(t),
            "first": date_str(ax["year"][0], ax["doy"][0]), "last": date_str(ax["year"][-1], ax["doy"][-1]),
            "frac_of_day": np.unique(np.round(ax["frac"], 4))[:5], "n_years": len(yrs),
            "first_year": int(yrs[0]), "last_year": int(yrs[-1]), "years_not_365": odd, "odd_years_detail": first_last,
            "n_gaps": int((d > 1).sum()), "n_duplicates": int((d == 0).sum()), "n_backwards": int((d < 0).sum()),
            "gap_positions": [[date_str(ax["year"][i], ax["doy"][i]), float(d[i])] for i in gaps[:10]],
            "lat_ascending_in_file": not ax["flip"], "nlat": len(ax["lat"]), "nlon": len(ax["lon"])}


# --------------------------------------------------------------------------- C: values per variable and year
def task_stats(args):
    """C for a group of daily variables (read together) over a range of years of one file."""
    path, group, years, land = args
    ax = axes(path)
    w = np.cos(np.deg2rad(np.sort(ax["lat"])))
    W = np.repeat(w[:, None], len(ax["lon"]), 1)
    Wl = W * land.reshape(W.shape)
    res = {v: {} for v in group}
    tmp = {}
    t0 = time.time()
    with H5(path) as f:
        ds = {v: (f[v], dim_names(f, v)) for v in group}
        fills = {}
        for v in group:
            fv = f[v].attrs.get("_FillValue", None)
            fills[v] = float(np.ravel(fv)[0]) if fv is not None else None
            fills[v] = fills[v] if fills[v] is not None and np.isfinite(fills[v]) else None
        prev = {}
        first_pos = int(np.flatnonzero(ax["year"] == years[0])[0])
        if first_pos > 0:
            for v in group:
                prev[v] = read_days(ds[v][0], ds[v][1], first_pos - 1, first_pos, ax["flip"])[0]
        for y in years:
            pos = np.flatnonzero(ax["year"] == y)
            assert len(pos) and (np.diff(pos) == 1).all(), (path, y)
            acc = {v: dict(n=0, nonfinite=0, fill=0, min=np.inf, max=-np.inf, min_at=None, max_at=None,
                           gsum=0.0, lsum=0.0, stuck=0, neg=0, zero=0) for v in group}
            viol = dict(tx_lt_tn=0, tx_lt_tn_01=0, tx_lt_tn_land=0, tas_gt_tx=0, tas_gt_tx_05=0, tas_lt_tn=0,
                        tas_lt_tn_05=0, worst_tx_minus_tn=np.inf, worst_tas_minus_tx=-np.inf, worst_tn_minus_tas=-np.inf)
            for s in range(0, len(pos), BATCH):
                i0, i1 = int(pos[s]), int(pos[min(s + BATCH, len(pos)) - 1]) + 1
                arr = {}
                for v in group:
                    a = read_days(ds[v][0], ds[v][1], i0, i1, ax["flip"])
                    arr[v] = a
                    A = acc[v]
                    fin = np.isfinite(a)
                    nf = int(a.size - fin.sum())
                    A["n"] += a.shape[0]
                    A["nonfinite"] += nf
                    if fills[v] is not None:
                        A["fill"] += int((a == fills[v]).sum())
                    if nf:
                        aa = np.where(fin, a, np.nan)
                        gm = np.nansum(aa * W, (1, 2)) / np.maximum((W * fin).sum((1, 2)), 1e-12)
                        lm = np.nansum(aa * Wl, (1, 2)) / np.maximum((Wl * fin).sum((1, 2)), 1e-12)
                        amin, amax = np.nanargmin(aa), np.nanargmax(aa)
                    else:
                        gm = (a * W).sum((1, 2)) / W.sum()
                        lm = (a * Wl).sum((1, 2)) / Wl.sum()
                        amin, amax = int(np.argmin(a)), int(np.argmax(a))
                    A["gsum"] += float(gm.sum())
                    A["lsum"] += float(lm.sum())
                    for key, idx in (("min", amin), ("max", amax)):
                        val = float(a.flat[idx])
                        if (key == "min" and val < A["min"]) or (key == "max" and val > A["max"]):
                            k, i, j = np.unravel_index(idx, a.shape)
                            A[key] = val
                            A[key + "_at"] = [date_str(y, ax["doy"][i0 + k]), float(np.sort(ax["lat"])[i]), float(ax["lon"][j])]
                    p = prev.get(v)
                    for k in range(a.shape[0]):
                        if p is not None and np.array_equal(a[k], p, equal_nan=True):
                            A["stuck"] += 1
                        p = a[k]
                    prev[v] = a[-1].copy()
                    if v == "pr":
                        A["neg"] += int((a < 0).sum())
                        A["zero"] += int((a == 0).sum())
                if all(v in arr for v in TEMPS):
                    tx, tn, ta = arr["tasmax"], arr["tasmin"], arr["tas"]
                    dxn = tx - tn
                    viol["tx_lt_tn"] += int((dxn < 0).sum())
                    viol["tx_lt_tn_01"] += int((dxn < -0.1).sum())
                    viol["tx_lt_tn_land"] += int(((dxn < 0) & land.reshape(1, *W.shape)).sum())
                    viol["tas_gt_tx"] += int((ta > tx + 0.01).sum())
                    viol["tas_gt_tx_05"] += int((ta > tx + 0.5).sum())
                    viol["tas_lt_tn"] += int((ta < tn - 0.01).sum())
                    viol["tas_lt_tn_05"] += int((ta < tn - 0.5).sum())
                    viol["worst_tx_minus_tn"] = min(viol["worst_tx_minus_tn"], float(np.nanmin(dxn)))
                    viol["worst_tas_minus_tx"] = max(viol["worst_tas_minus_tx"], float(np.nanmax(ta - tx)))
                    viol["worst_tn_minus_tas"] = max(viol["worst_tn_minus_tas"], float(np.nanmax(tn - ta)))
            for v in group:
                A = acc[v]
                r = {"ndays": A["n"], "nonfinite": A["nonfinite"], "fill": A["fill"], "min": A["min"], "max": A["max"],
                     "min_at": A["min_at"], "max_at": A["max_at"], "gmean": A["gsum"] / A["n"], "lmean": A["lsum"] / A["n"],
                     "stuck_days": A["stuck"]}
                if v == "pr":
                    r.update(neg=A["neg"], zero_frac=A["zero"] / (A["n"] * W.size), max_mm_day=A["max"] * 86400.0)
                res[v][int(y)] = r
            if all(v in group for v in TEMPS):
                res.setdefault("_temp_consistency", {})[int(y)] = viol
            if (y - years[0]) % 10 == 0:
                log(f"   C {os.path.basename(path)[-24:]} {'+'.join(group)} year {y} ({y - years[0] + 1}/{len(years)}) "
                    f"{time.time() - t0:.0f}s")
    return ("C", path, group, res, time.time() - t0)


# --------------------------------------------------------------------------- D: lite vs full, one sample year
def task_lite(args):
    path, lite_path, year, vars_, step = args
    t0 = time.time()
    ax, lx = axes(path), axes(lite_path)
    out = {"year": int(year), "full": os.path.basename(path), "lite": os.path.basename(lite_path)}
    fl, ll = np.sort(ax["lat"]), np.sort(lx["lat"])
    nb, mb = len(fl) // len(ll), len(ax["lon"]) // len(lx["lon"])
    out["block"] = [nb, mb]
    out["lite_lat_minus_blockmean_lat"] = float(np.abs(fl.reshape(len(ll), nb).mean(1) - ll).max())
    out["lite_lon_minus_blockmean_lon"] = float(np.abs(ax["lon"].reshape(-1, mb).mean(1) - lx["lon"]).max())
    out["lite_lat_in_full_lat"] = int(sum(np.isclose(fl, x, atol=1e-4).any() for x in ll))
    w = np.cos(np.deg2rad(fl)).reshape(len(ll), nb)
    pf = np.flatnonzero(ax["year"] == year)[::step]
    pl = np.flatnonzero(lx["year"] == year)[::step]
    assert len(pf) == len(pl) and (ax["doy"][pf] == lx["doy"][pl]).all()
    with H5(path) as f, H5(lite_path) as g:
        for v in vars_:
            F = np.stack([read_days(f[v], dim_names(f, v), int(i), int(i) + 1, ax["flip"])[0] for i in pf]).astype(np.float64)
            L = np.stack([read_days(g[v], dim_names(g, v), int(i), int(i) + 1, lx["flip"])[0] for i in pl]).astype(np.float64)
            n = F.shape[0]
            B = F.reshape(n, len(ll), nb, -1, mb).mean((2, 4))
            Ba = (F.reshape(n, len(ll), nb, -1, mb) * w[None, :, :, None, None]).sum((2, 4)) / (w.sum(1)[None, :, None] * mb)
            def cmp(X):
                return {"rms": float(np.sqrt(((X - L) ** 2).mean())), "maxabs": float(np.abs(X - L).max()),
                        "corr": float(np.corrcoef(X.ravel(), L.ravel())[0, 1])}
            sub = {}
            for i0 in range(nb):
                for j0 in range(mb):
                    sub[(i0, j0)] = float(np.sqrt(((F[:, i0::nb, j0::mb] - L) ** 2).mean()))
            best = min(sub, key=sub.get)
            out[v] = {"n_days": n, "lite_sd": float(L.std()), "block_mean": cmp(B), "block_mean_coslat": cmp(Ba),
                      "best_subsample_offset": list(best), "best_subsample": cmp(F[:, best[0]::nb, best[1]::mb]),
                      "centre_subsample": cmp(F[:, nb // 2::nb, mb // 2::mb])}
    log("   D done", os.path.basename(path)[-24:], f"{time.time() - t0:.0f}s")
    return ("D", path, None, out, time.time() - t0)


# --------------------------------------------------------------------------- E: join and separation of runs
def read_block(path, var, pos, land, flip, names=None):
    with H5(path) as f:
        d, nm = f[var], dim_names(f, var)
        out = np.empty((len(pos), int(land.sum())), np.float32)
        for s in range(0, len(pos), BATCH):
            i0, i1 = int(pos[s]), int(pos[min(s + BATCH, len(pos)) - 1]) + 1
            assert i1 - i0 == min(BATCH, len(pos) - s)
            a = read_days(d, nm, i0, i1, flip)
            out[s:s + a.shape[0]] = a.reshape(a.shape[0], -1)[:, land]
    return out


def task_join(args):
    hist1, hist2, ssps, land, ndays, long_from = args
    t0 = time.time()
    out = {"n_days_compared": ndays, "long_run_days": [long_from, ndays]}
    ah = axes(hist2)
    lat = np.sort(ah["lat"])
    wl = np.repeat(np.cos(np.deg2rad(lat))[:, None], len(ah["lon"]), 1).ravel()[land]
    wl = wl / wl.sum()
    rms = lambda x: np.sqrt((x ** 2 * wl).sum(-1))
    runs = {k: axes(p) for k, p in ssps.items()}
    for v in ("tas", "pr"):
        sc = 86400.0 if v == "pr" else 1.0
        y14 = np.flatnonzero(ah["year"] == ah["year"].max())
        H = read_block(hist2, v, y14, land, ah["flip"]) * sc
        dd = rms(np.diff(H, axis=0))
        r = {"hist_last_day": date_str(ah["year"][y14[-1]], ah["doy"][y14[-1]]),
             "daily_step_rms_last_hist_year": {"median": float(np.median(dd)), "p95": float(np.percentile(dd, 95)),
                                               "max": float(dd.max())},
             "two_day_step_rms_last_hist_year": {"median": float(np.median(rms(H[2:] - H[:-2]))),
                                                 "p95": float(np.percentile(rms(H[2:] - H[:-2]), 95)),
                                                 "max": float(rms(H[2:] - H[:-2]).max())}}
        S = {}
        for k, p in ssps.items():
            ax = runs[k]
            pos = np.arange(ndays)
            S[k] = read_block(p, v, pos, land, ax["flip"]) * sc
            step = rms(np.diff(S[k], axis=0))
            jan1 = [i for i in range(1, ndays) if ax["doy"][i] == 0]
            r[k] = {"first_day": date_str(ax["year"][0], ax["doy"][0]),
                    "jump_rms_hist_last_to_ssp_first": float(rms(S[k][0] - H[-1])),
                    "jump_landmean": float(((S[k][0] - H[-1]) * wl).sum()),
                    "daily_step_rms_median": float(np.median(step)), "daily_step_rms_p95": float(np.percentile(step, 95)),
                    "new_year_steps_rms": [float(step[i - 1]) for i in jan1],
                    "landmean_first_days": [float((S[k][i] * wl).sum()) for i in range(5)],
                    "hist_landmean_last_days": [float((H[-i] * wl).sum()) for i in (3, 2, 1)]}
        keys = list(S)
        pairs = {}
        for a in range(len(keys)):
            for b in range(a + 1, len(keys)):
                D = rms(S[keys[a]] - S[keys[b]])
                ref = float(D[long_from:].mean())
                ratio = D / ref
                sm = np.convolve(ratio, np.ones(7) / 7, mode="same")
                first = lambda th: int(np.argmax(sm > th)) if (sm > th).any() else None
                pairs[f"{keys[a]}-{keys[b]}"] = {
                    "identical_first_days": int(np.argmax(D > 0)) if (D > 0).any() else ndays,
                    "long_run_rms": ref, "ratio_at_day": {str(i): float(ratio[i]) for i in
                                                          (0, 1, 2, 3, 5, 7, 10, 15, 20, 30, 45, 60, 90, 120, 180, 270, 365, 399) if i < ndays},
                    "first_day_7d_ratio_gt_0.5": first(0.5), "first_day_7d_ratio_gt_0.9": first(0.9),
                    "ratio_first_400": np.round(ratio[:400], 4)}
        r["pairs"] = pairs
        out[v] = r
    if hist1:
        a1 = axes(hist1)
        last = np.flatnonzero(a1["year"] == a1["year"].max())[-30:]
        H1 = read_block(hist1, "tas", last, land, a1["flip"])
        H2 = read_block(hist2, "tas", np.arange(30), land, ah["flip"])
        st = rms(np.diff(np.concatenate([H1, H2]), axis=0))
        out["hist1_to_hist2_tas"] = {"last_day_hist1": date_str(a1["year"][last[-1]], a1["doy"][last[-1]]),
                                     "first_day_hist2": date_str(ah["year"][0], ah["doy"][0]),
                                     "jump_rms": float(st[29]), "other_steps_median": float(np.median(np.delete(st, 29))),
                                     "other_steps_max": float(np.delete(st, 29).max())}
    log("   E done", f"{time.time() - t0:.0f}s")
    return ("E", None, None, out, time.time() - t0)


# --------------------------------------------------------------------------- F: scored cells, base-period thresholds
def task_base(args):
    path, land, region, years = args
    t0 = time.time()
    ax = axes(path)
    out = {"base_years": [int(years[0]), int(years[-1])], "n_land": int(land.sum())}
    if region is not None:
        codes, cnt = np.unique(region[region >= 0], return_counts=True)
        out["cells_per_region"] = {int(c): int(n) for c, n in zip(codes, cnt)}
        out["n_regions"] = len(codes)
    pos = np.flatnonzero((ax["year"] >= years[0]) & (ax["year"] <= years[-1]))
    ny = len(years)
    assert len(pos) == ny * 365, ("base period has short years", len(pos))
    lat = np.sort(ax["lat"])
    latl = np.repeat(lat[:, None], len(ax["lon"]), 1).ravel()[land]
    lonl = np.repeat(ax["lon"][None, :], len(lat), 0).ravel()[land]
    regl = region.ravel()[land] if region is not None else np.zeros(int(land.sum()), int)
    idx = (np.arange(365)[:, None] + np.arange(-2, 3)[None, :]) % 365          # 5-day window, wrapped
    for v, qs in (("pr", (90, 95, 99)), ("tasmax", (85, 90, 95)), ("tasmin", (5, 10, 15))):
        X = read_block(path, v, pos, land, ax["flip"]).reshape(ny, 365, -1)
        if v == "pr":
            X = X * 86400.0
        Q = np.empty((3, 365, X.shape[-1]), np.float32)
        for d in range(365):
            Q[:, d] = np.percentile(X[:, idx[d]].reshape(-1, X.shape[-1]), qs, axis=0, method="median_unbiased")
        r = {"quantiles": list(qs)}
        if v == "pr":
            p95 = Q[1]
            zero_d = (p95 <= 0).sum(0)
            r.update(cells_p95_zero_any_doy=int((zero_d > 0).sum()), cells_p95_zero_all_doy=int((zero_d == 365).sum()),
                     cells_p95_lt_0p1mm_any=int(((p95 < 0.1).sum(0) > 0).sum()),
                     cells_p95_lt_1mm_any=int(((p95 < 1.0).sum(0) > 0).sum()),
                     cells_p95_lt_1mm_all=int(((p95 < 1.0).sum(0) == 365).sum()),
                     celldoy_p95_zero_frac=float((p95 <= 0).mean()),
                     wetdays_ge1mm_per_year_quantiles={str(q): float(x) for q, x in zip(
                         (0, 1, 5, 50), np.percentile((X >= 1).sum((0, 1)) / ny, (0, 1, 5, 50)))},
                     cells_lt_5_wetdays_per_year=int(((X >= 1).sum((0, 1)) / ny < 5).sum()),
                     cells_with_exact_zero_days_frac_gt_50pct=int(((X == 0).mean((0, 1)) > 0.5).sum()),
                     neg_values=int((X < 0).sum()))
            worst = np.argsort(-zero_d)[:15]
            r["worst_cells_p95_zero_doys"] = [[float(latl[i]), float(lonl[i]), int(regl[i]), int(zero_d[i])] for i in worst if zero_d[i] > 0]
            if region is not None:
                byreg = {}
                for c in np.unique(regl):
                    m = regl == c
                    if (zero_d[m] > 0).any():
                        byreg[int(c)] = [int((zero_d[m] > 0).sum()), int(m.sum())]
                r["regions_with_p95_zero_cells"] = byreg
        else:
            spread = Q[2] - Q[0]
            flat = (spread < 0.01).sum(0)
            r.update(celldoy_spread_lt_0p01K=int((spread < 0.01).sum()), celldoy_spread_lt_0p1K=int((spread < 0.1).sum()),
                     cells_any_doy_spread_lt_0p01K=int((flat > 0).sum()),
                     cells_any_doy_spread_lt_0p1K=int(((spread < 0.1).sum(0) > 0).sum()),
                     spread_quantiles_K={str(q): float(x) for q, x in zip((0, 0.1, 1, 50), np.percentile(spread, (0, 0.1, 1, 50)))})
            # ties: share of base samples exactly equal to the threshold value (pinned surfaces, e.g. melting ice at 273.15 K)
            thr = Q[1]
            ties = np.zeros(X.shape[-1])
            for d in range(0, 365, 5):
                S = X[:, idx[d]].reshape(-1, X.shape[-1])
                ties = np.maximum(ties, (np.abs(S - thr[d]) < 1e-3).mean(0))
            r["cells_max_tie_share_gt_10pct"] = int((ties > 0.1).sum())
            r["most_common_value_near_273K_cells"] = int(((np.abs(thr - 273.15) < 0.05).sum(0) > 30).sum())
            worst = np.argsort(-flat)[:10]
            r["worst_cells_flat_doys"] = [[float(latl[i]), float(lonl[i]), int(regl[i]), int(flat[i])] for i in worst if flat[i] > 0]
        out[v] = r
        log(f"   F {v} done {time.time() - t0:.0f}s")
        del X
    return ("F", path, None, out, time.time() - t0)


# --------------------------------------------------------------------------- G: forcing fields
def task_forcing(args):
    forcings_all, test245, train, hist1, hist2 = args        # train: {key: path}
    t0 = time.time()
    out = {}
    sub = {}
    with H5(forcings_all) as f:
        scen = [sval(x) for x in f["forcing_scenario"][:]]
        lat = f["lat"][:].astype(np.float64)
        w = np.cos(np.deg2rad(lat))
        out["scenarios"] = scen
        for v in AER + GHG:
            if v not in f:
                out[v] = "missing"
                continue
            d = f[v]
            names = dim_names(f, v)
            A = d[...].astype(np.float64)
            r = {"shape": list(A.shape), "dims": list(names)}
            if A.ndim == 4:
                nm = A.shape[1]
                gm = (A.mean(-1) * w).sum(-1) / w.sum()                    # (S, months)
                r["global_mean_by_year_2015_2025"] = {s: gm[i, :132].reshape(-1, 12).mean(1) for i, s in enumerate(scen)}
                pairs = {}
                for i in range(len(scen)):
                    for j in range(i + 1, len(scen)):
                        D = A[i] - A[j]
                        rel = np.sqrt((D ** 2).mean((1, 2))) / np.maximum(np.sqrt((A[j] ** 2).mean((1, 2))), 1e-30)
                        same = np.flatnonzero(np.abs(D).max((1, 2)) > 0)
                        pairs[f"{scen[i]}-{scen[j]}"] = {
                            "rel_rms_by_year_2015_2020": rel[:72].reshape(6, 12).mean(1),
                            "maxabs_by_year_2015_2020": np.abs(D[:72]).reshape(6, 12, -1).max((1, 2)),
                            "first_month_differing": int(same[0]) if len(same) else None,
                            "rel_rms_by_decade": rel[:nm - nm % 120].reshape(-1, 120).mean(1)}
                r["pairs"] = pairs
            else:
                r["first_values"] = {s: A[i, :8] for i, s in enumerate(scen)}
                r["pairs_first_year_differing"] = {f"{scen[i]}-{scen[j]}": (int(np.argmax(A[i] != A[j])) if (A[i] != A[j]).any() else None)
                                                   for i in range(len(scen)) for j in range(i + 1, len(scen))}
            # identical to the per-scenario files?
            comp = {}
            for key, p in list(train.items()) + [("ssp245", test245)]:
                if p is None or key not in scen:
                    continue
                with H5(p) as g:
                    if v not in g:
                        comp[key] = "missing in file"
                        continue
                    B = g[v][...].astype(np.float64)
                    a = A[scen.index(key)]
                    B = B.reshape(a.shape) if B.size == a.size else B
                    comp[key] = {"same_shape": B.shape == a.shape,
                                 "maxabs": float(np.abs(B - a).max()) if B.shape == a.shape else None,
                                 "max_rel": float(np.abs(B - a).max() / max(np.abs(a).max(), 1e-30)) if B.shape == a.shape else None,
                                 "dtype_file": str(g[v].dtype)}
            r["vs_scenario_files"] = comp
            if A.ndim == 4:
                sub[v] = A[:, :, ::4, ::4].copy()                  # every 4th cell, for the ratio check below
            out[v] = r
            del A
            log(f"   G {v} done {time.time() - t0:.0f}s")
    ratios = {}
    for a, b in (("SO2", "SO4_PR"), ("BC_AX", "BC_N"), ("BC_AX", "OM_NI"), ("SO2", "BC_AX")):
        if a in sub and b in sub:
            m = (sub[a] > 0) & (sub[b] > 0)
            q = sub[b][m] / sub[a][m]
            ratios[f"{b}/{a}"] = {"n_positive_pairs": int(m.sum()), "zero_in_one_only": int(((sub[a] > 0) ^ (sub[b] > 0)).sum()),
                                  "ratio_quantiles_0_1_50_99_100": np.percentile(q, (0, 1, 50, 99, 100)) if m.any() else None}
    out["aerosol_ratios_every_4th_cell"] = ratios
    if hist1 and hist2:
        hh = {}
        with H5(hist1) as f, H5(hist2) as g:
            for v in AER + GHG:
                if v in f and v in g:
                    a, b = f[v][...], g[v][...]
                    hh[v] = {"shape": [list(a.shape), list(b.shape)], "identical": bool(a.shape == b.shape and np.array_equal(a, b, equal_nan=True))}
        out["hist1_vs_hist2_forcing"] = hh
    log("   G done", f"{time.time() - t0:.0f}s")
    return ("G", None, None, out, time.time() - t0)


# --------------------------------------------------------------------------- driver
def plan_tasks(files, land, region, opt):
    """files: {key: path} for hist1, hist2, ssp126, ssp370, ssp585, forcings_all, ssp245; opt: which sections/years."""
    tasks = []
    for key in opt.get("stats", []):
        p = files[key]
        ax = axes(p)
        yrs = [int(y) for y in np.unique(ax["year"])]
        if opt.get("years"):
            yrs = yrs[:opt["years"]]
        with H5(p) as f:
            dv = [v for v in DAILY if v in f]
        thin = opt.get("thin_extra", 1)
        nchunk = opt.get("temp_chunks", 3)
        for c in np.array_split(np.array(yrs), nchunk):
            if len(c):
                tasks.append((task_stats, (p, [v for v in TEMPS if v in dv], [int(x) for x in c], land)))
        for v in dv:
            if v not in TEMPS:
                yy = yrs if v == "pr" else yrs[::thin]
                tasks.append((task_stats, (p, [v], yy, land)))
    for key in opt.get("lite", []):
        if files.get("lite_" + key):
            yrs = np.unique(axes(files[key])["year"])
            year = opt.get("lite_year", {}).get(key, int(yrs[len(yrs) // 2]))
            tasks.append((task_lite, (files[key], files["lite_" + key], year, ("tas", "pr"), opt.get("lite_step", 6))))
    if opt.get("base"):
        tasks.append((task_base, (files["hist2"], land, region, opt["base"])))
    if opt.get("join"):
        nd, lf = opt["join"]
        tasks.append((task_join, (files.get("hist1"), files["hist2"],
                                  {k: files[k] for k in ("ssp126", "ssp370", "ssp585")}, land, nd, lf)))
    if opt.get("forcing"):
        tasks.append((task_forcing, (files["forcings_all"], files.get("ssp245"),
                                     {k: files[k] for k in ("ssp126", "ssp370", "ssp585")}, files.get("hist1"), files.get("hist2"))))
    order = {task_base: 0, task_join: 1, task_forcing: 2, task_stats: 3, task_lite: 4}
    tasks.sort(key=lambda t: order[t[0]])
    return tasks


def _call(t):
    fn, a = t
    try:
        return fn(a)
    except Exception as e:                     # one failed section must not lose the others
        import traceback
        log("   FAILED", fn.__name__, repr(e))
        return ("ERR", fn.__name__, None, traceback.format_exc(), 0.0)


def run(part, files, land, region, opt, out_dir, procs=4):
    os.makedirs(out_dir, exist_ok=True)
    LOGFILE[0] = os.path.join(out_dir, f"audit_{part}.log")
    res = {"part": part, "opt": {k: v for k, v in opt.items()}, "files": {k: os.path.basename(p) for k, p in files.items() if p},
           "inventory": {}, "time": {}, "C": {}, "D": {}, "E": None, "F": None, "G": None, "errors": [], "task_seconds": []}
    jpath = os.path.join(out_dir, f"audit_{part}.json")
    def save():
        with open(jpath, "w") as fh:
            json.dump(jsonable(res), fh)
    for key in opt.get("inventory", []):
        p = files[key]
        log("inventory", key, p, round(os.path.getsize(p) / 2**30, 3), "GB")
        res["inventory"][key] = inventory(p)
        if "time" in res["inventory"][key]["datasets"] and "lat" in res["inventory"][key]["datasets"]:
            try:
                res["time"][key] = time_report(p)
            except Exception as e:
                res["time"][key] = {"error": repr(e)}
    save()
    tasks = plan_tasks(files, land, region, opt)
    log(f"{len(tasks)} tasks on {procs} processes:", [(t[0].__name__, os.path.basename(str(t[1][0]))[-20:]) for t in tasks])
    if procs > 1:
        from multiprocessing import Pool
        pool = Pool(procs, maxtasksperchild=1)
        it = pool.imap_unordered(_call, tasks)
    else:
        pool, it = None, map(_call, tasks)
    for kind, path, group, r, sec in it:
        if kind == "ERR":
            res["errors"].append({"task": path, "trace": r})
        elif kind == "C":
            key = [k for k, p in files.items() if p == path][0]
            for v, d in r.items():
                res["C"].setdefault(key, {}).setdefault(v, {}).update(d)
            res["task_seconds"].append([kind, key, "+".join(group), len(next(iter(r.values()))), round(sec, 1)])
        elif kind == "D":
            key = [k for k, p in files.items() if p == path][0]
            res["D"][key] = r
            res["task_seconds"].append([kind, key, "", 0, round(sec, 1)])
        else:
            res[kind] = r
            res["task_seconds"].append([kind, "", "", 0, round(sec, 1)])
        save()
        log("collected", kind, os.path.basename(str(path))[-24:], group or "", f"{sec:.0f}s")
    if pool:
        pool.close(); pool.join()
    save()
    log("done; json at", jpath)
    return res


# === LOCAL CLI ===
def lite_files(root="data/lite/archive"):
    stems = {"hist1": "hist_train_1850_1931", "hist2": "hist_train_1932_2014", "ssp126": "train_ssp126",
             "ssp370": "train_ssp370", "ssp585": "train_ssp585", "forcings_all": "forcings_all", "ssp245": "test_forcings_ssp245"}
    out = {}
    for k, s in stems.items():
        h = glob.glob(os.path.join(root, f"*subsampled_16_{s}.nc"))
        assert len(h) == 1, (k, h)
        out[k] = h[0]
    return out


if __name__ == "__main__":
    import sys
    kw = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a)
    part = sys.argv[1] if len(sys.argv) > 1 else "lite"
    files = lite_files()
    ax = axes(files["hist2"])
    land = (np.arange(len(ax["lat"]) * len(ax["lon"])) % 3) != 0          # fake mask on the lite grid
    region = np.where(land, np.arange(land.size) % 7, -1).reshape(len(ax["lat"]), len(ax["lon"]))
    years = int(kw["years"]) if "years" in kw else None
    opt = {"inventory": list(files), "stats": ["hist1", "hist2", "ssp126", "ssp370", "ssp585"], "years": years,
           "thin_extra": 1, "temp_chunks": 1, "lite": [], "base": list(range(1961, 1991)),
           "join": (int(kw.get("join_days", 1825)), 1095), "forcing": True}
    run(part, files, land, region, opt, kw.get("out", "cache/audit"), procs=int(kw.get("procs", 1)))
