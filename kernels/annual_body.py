"""ClimX: annual global series from the full-resolution files (private kernel).
Writes annual_native.npz with the same layout as cache/annual.npz (research/build_annual.py):
  F_<key> (years, 10): ln CO2, CH4, N2O, CFC11eq, CF2CL2, then the global (cos-lat) means of the monthly
                       emission maps BC_AX, BC_N, OM_NI, SO2, SO4_PR averaged over each year
  G_<key> (years,)   : annual global-mean tas (cos-lat weights, native grid)   [hist = 1850-2014]
"""
import glob, os, re, time
from multiprocessing import Pool
import h5py
import numpy as np

T0 = time.time()
OUT = os.environ.get("CLIMX_OUT", "/kaggle/working")
STEMS = {"hist1": "hist_train_1850_1931", "hist2": "hist_train_1932_2014", "ssp126": "train_ssp126",
         "ssp370": "train_ssp370", "ssp585": "train_ssp585", "ssp245": "test_forcings_ssp245"}
GHG = ["CO2_LBC", "CH4_LBC", "N2O_LBC", "CFC11eq_LBC", "CF2CL2_LBC"]
AER = ["BC_AX", "BC_N", "OM_NI", "SO2", "SO4_PR"]


def log(*a):
    print(f"[{time.time() - T0:7.0f}s]", *a, flush=True)


def find(stem):
    hits = [h for h in glob.glob(f"/kaggle/input/**/*{stem}.nc", recursive=True) if "subsampled" not in os.path.basename(h)]
    hits += glob.glob(os.path.join(os.environ.get("CLIMX_IN", "."), f"*{stem}.nc"))
    assert hits, stem
    return hits[0]


def years_of(f):
    t = f["time"][:].astype(np.float64)
    u = f["time"].attrs["units"]; u = u.decode() if isinstance(u, bytes) else str(u)
    m = re.match(r"days since (\d+)-(\d+)-(\d+)", u); y0, mo, dd = (int(x) for x in m.groups())
    cum = np.cumsum([0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30])
    return (y0 + np.floor((t + cum[mo - 1] + dd - 1) / 365.0)).astype(int)


def work(key):
    path = find(STEMS[key])
    out = {}
    with h5py.File(path, "r") as f:
        lat = f["lat"][:].astype(np.float64)
        assert len(lat) == 192 or "CLIMX_IN" in os.environ, (path, len(lat))     # the full grid, not the lite files
        print("   ", key, path, "grid", len(lat), "x", len(f["lon"]), flush=True)
        w = np.cos(np.deg2rad(lat)); w = w / w.sum()
        g = np.stack([np.log(f["CO2_LBC"][0].astype(np.float64))] + [f[v][0].astype(np.float64) for v in GHG[1:]], 1)
        aer = []
        for v in AER:
            a = f[v][0].astype(np.float64)                       # (months, lat, lon)
            gm = (a.mean(-1) * w).sum(-1)                        # global mean per month
            aer.append(gm.reshape(-1, 12).mean(1))
        ny = g.shape[0]
        out["F_" + key] = np.concatenate([g, np.stack(aer, 1)[:ny]], 1)
        if "tas" in f:
            d = f["tas"]
            yrs = years_of(f)
            gm = np.empty(len(yrs))
            for s in range(0, len(yrs), 73):
                a = d[0, s:s + 73].astype(np.float64)            # (days, lat, lon)
                gm[s:s + 73] = (a.mean(-1) * w).sum(-1)
                if s % (73 * 50) == 0:
                    print(f"   {key} day {s}/{len(yrs)}  {time.time() - T0:.0f}s", flush=True)
            uy = np.unique(yrs)
            out["G_" + key] = np.array([gm[yrs == y].mean() for y in uy])
            out["Y_" + key] = uy
    return out


if __name__ == "__main__":
    res = {}
    with Pool(4) as pool:
        for o in pool.imap_unordered(work, list(STEMS)):
            res.update(o); log("done", [k for k in o])
    res["G_hist"] = np.concatenate([res.pop("G_hist1"), res.pop("G_hist2")])
    res["F_hist2_check"] = res.pop("F_hist2")
    np.savez(f"{OUT}/annual_native.npz", **res)
    log({k: v.shape for k, v in res.items()})
    log("G_hist head", np.round(res["G_hist"][:3], 3), "ssp126 head", np.round(res["G_ssp126"][:3], 3))
