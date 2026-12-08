
# ---------------------------------------------------------------------------- Kaggle notebook body (audit)
# Appended by kernels/make.py `audit(...)` after research/audit_full.py (up to its LOCAL CLI marker).
# Expects PART (str) and OPT (dict) defined at the top of the generated file.
import shutil
import subprocess
import sys

PREFIX = "NorESM2-MM_r1i1p1f1_with_forcing_"
STEMS = {"hist1": "hist_train_1850_1931", "hist2": "hist_train_1932_2014", "ssp126": "train_ssp126",
         "ssp370": "train_ssp370", "ssp585": "train_ssp585", "forcings_all": "forcings_all",
         "ssp245": "test_forcings_ssp245"}


def find_full(stem):
    hits = [h for h in glob.glob(f"/kaggle/input/**/{PREFIX}{stem}.nc", recursive=True) if "subsampled" not in os.path.basename(h)]
    assert len(hits) >= 1, f"missing full file {stem}"
    return sorted(hits)[0]


def find_lite(stem):
    hits = glob.glob(f"/kaggle/input/**/*subsampled_16_{stem}.nc", recursive=True)
    return sorted(hits)[0] if hits else None


def metric_mask():
    if not os.path.exists("/tmp/ClimX"):
        subprocess.run(["git", "clone", "-q", "https://github.com/IPL-UV/ClimX", "/tmp/ClimX"], check=True)
        subprocess.run(["git", "-C", "/tmp/ClimX", "checkout", "-q", "142de0941414cf4b113dd44d2187b46aa53b5ae2"], check=True)
    sys.path.insert(0, "/tmp/ClimX")
    import rnNSE
    m, lats = rnNSE._decode_mask()
    return m, np.asarray(lats, np.float64)


def kaggle_main():
    out = "/kaggle/working"
    LOGFILE[0] = os.path.join(out, f"audit_{PART}.log")
    log("PART", PART, "OPT", OPT)
    log("cpu", os.cpu_count(), "disk free GB", round(shutil.disk_usage(out).free / 2**30, 1))
    try:
        import psutil
        log("ram GB", round(psutil.virtual_memory().total / 2**30, 1))
    except Exception:
        pass
    need = set(OPT.get("inventory", [])) | set(OPT.get("stats", [])) | set(OPT.get("lite", []))
    if OPT.get("base"):
        need |= {"hist2"}
    if OPT.get("join"):
        need |= {"hist1", "hist2", "ssp126", "ssp370", "ssp585"}
    if OPT.get("forcing"):
        need |= {"forcings_all", "ssp245", "ssp126", "ssp370", "ssp585", "hist1", "hist2"}
    files = {}
    for k in sorted(need):
        files[k] = find_full(STEMS[k])
        log("full", k, files[k], round(os.path.getsize(files[k]) / 2**30, 2), "GB")
        if k not in ("forcings_all", "ssp245"):
            with H5(files[k]) as f:
                assert f["lat"].shape[0] == 192 and f["lon"].shape[0] == 288, ("not the full grid", files[k], f["lat"].shape)
    for k in OPT.get("lite", []):
        files["lite_" + k] = find_lite(STEMS[k])
        log("lite", k, files["lite_" + k])
    region, lats = metric_mask()
    ref = files.get("hist2") or next(files[k] for k in files if k in ("hist1", "ssp126", "ssp370", "ssp585"))
    with H5(ref) as f:
        lat, lon = np.sort(f["lat"][:].astype(np.float64)), f["lon"][:].astype(np.float64)
    assert np.allclose(lat, lats, atol=1e-3), "latitudes differ from the metric grid"
    assert np.allclose(lon, np.arange(288) * 1.25, atol=1e-3), ("unexpected longitudes", lon[:4])
    land = (region >= 0).ravel()
    log("land cells", int(land.sum()), "regions", len(np.unique(region[region >= 0])))
    run(PART, files, land, region, OPT, out, procs=OPT.get("procs", 4))
    log("files", {f: os.path.getsize(os.path.join(out, f)) for f in os.listdir(out)})


if __name__ == "__main__":
    kaggle_main()
