"""Pass 11b idea 8 free count (diagnostic): is daily tasmax / tasmin pinned at 273.15 K (melting surfaces)? Share of
cell-days in a 0.1 K bin centred on 273.15 versus the mean share of the neighbouring 0.1 K bins (272.65..273.05 and
273.25..273.65), per lite cell, hist 1961-2014 + SSPs. Lite cells average 16x16 native cells, which smears a pin, so a
spike here is a lower bound. Kill: no cell with a ratio above 2."""
import json, numpy as np
meta = json.load(open("cache/lite_meta.json")); lat = np.repeat(np.asarray(meta["lat"], float), len(meta["lon"]))
for v in ("tasmax", "tasmin", "tas"):
    c0 = 0; cn = 0
    for k in ("hist", "ssp126", "ssp370", "ssp585"):
        a = np.load(f"cache/lite_{k}_{v}.npy", mmap_mode="r")
        a = np.asarray(a[-54:] if k == "hist" else a).reshape(-1, a.shape[-1])
        c0 = c0 + (np.abs(a - 273.15) < 0.05).sum(0)
        cn = cn + sum((np.abs(a - (273.15 + d)) < 0.05).sum(0) for d in (-0.4, -0.3, -0.2, -0.1, 0.1, 0.2, 0.3, 0.4)) / 8
    r = c0 / np.maximum(cn, 1)
    top = np.argsort(-r)[:6]
    print(f"{v}: cells with ratio >2: {(r > 2).sum()}, >1.5: {(r > 1.5).sum()} of {r.size}; top " + ", ".join(f"lat {lat[i]:.0f} r {r[i]:.2f} n {c0[i]}" for i in top))

# native check: a pin our mapping breaks would show as a same-sign ID / FD offset in polar land cells on every hold-out
import sys; sys.path.insert(0, "external/ClimX"); import rnNSE
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]
latc = np.repeat(np.asarray(rnNSE._LATS), NL)[cells]
for band, m in (("lat>=60N", latc >= 60), ("lat<=-60", latc <= -60)):
    for ii, name in ((5, "ID"), (4, "FD")):
        out = []
        for key, ref in (("ssp370", "v23a"), ("ssp126", "v23b"), ("ssp585", "v19c")):
            T = np.load(f"cache/{ref}/loso_{key}_truth.npy", mmap_mode="r")[:, ii][:, m].astype(float)
            P = np.load(f"cache/{ref}/loso_{key}_pred.npy", mmap_mode="r")[:, ii][:, m].astype(float)
            sd = T.std(0); ok = sd > 1e-6; z = ((P - T).mean(0)[ok] / sd[ok])
            out.append(f"{key} offset/sd mean {z.mean():+.3f} (share>0 {np.mean(z > 0):.2f}, n {ok.sum()})")
        print(f"{band} {name}: " + " | ".join(out))
