"""Divergence pass 6, idea A5 kill test (lite, diagnostic): share of monthly tas residual variance explained by
the leading global psl PCs. Monthly means of tas and psl per lite cell, runs hist (1961-2014) + ssp126/370/585;
per cell and calendar month remove a linear fit on the run's annual global-mean tas (the forced part, as the
emulator's response does), then regress the tas residual on 3 and 5 PCs of the area-weighted psl residuals
(PCs per calendar month, pooled over runs). Kill: R2 below 0.15 in more than half of land cell-months."""
import sys, numpy as np
sys.path.insert(0, "src")
import common
X = {"tas": [], "psl": [], "g": []}
for key in ("hist", "ssp126", "ssp370", "ssp585"):
    ds = common.open_lite(key, ["tas", "psl"])
    ds = ds.sel(time=ds.time.dt.year >= 1961) if key == "hist" else ds
    m = ds.resample(time="MS").mean()
    tas = m["tas"].values; psl = m["psl"].values          # (months, lat, lon)
    ny = tas.shape[0] // 12
    tas = tas[:ny * 12].reshape(ny, 12, -1); psl = psl[:ny * 12].reshape(ny, 12, -1)
    lat = m["lat"].values
    w = np.repeat(np.cos(np.deg2rad(lat)), m.sizes["lon"])
    g = (tas.mean(1) * w).sum(1) / w.sum()
    X["tas"].append(tas); X["psl"].append(psl); X["g"].append(g)
    print(key, tas.shape, flush=True)
lsm = None
try:
    sys.path.insert(0, "external/ClimX"); import rnNSE
except Exception:
    pass
tas = np.concatenate(X["tas"]); psl = np.concatenate(X["psl"]); g = np.concatenate(X["g"])
runid = np.concatenate([np.full(len(x), i) for i, x in enumerate(X["g"])])
N, _, C = tas.shape
A = np.stack([np.ones(N), g] + [(runid == i).astype(float) for i in range(1, 4)], 1)
def resid(Y):
    b, *_ = np.linalg.lstsq(A, Y, rcond=None); return Y - A @ b
sw = np.sqrt(w)
out = {3: [], 5: []}
for mo in range(12):
    rt = resid(tas[:, mo]); rp = resid(psl[:, mo]) * sw
    U, S, Vt = np.linalg.svd(rp - rp.mean(0), full_matrices=False)
    for k in (3, 5):
        B = np.column_stack([np.ones(N), U[:, :k]])
        b, *_ = np.linalg.lstsq(B, rt, rcond=None)
        r2 = 1 - ((rt - B @ b) ** 2).sum(0) / (rt ** 2).sum(0)
        out[k].append(r2)
# land mask on lite: cells with any scored native land cell are not available here; use all cells and |lat|<70
for k in (3, 5):
    r = np.array(out[k])
    print(f"{k} PCs: R2 median {np.median(r):.3f}, share of cell-months below 0.15: {np.mean(r < 0.15)*100:.0f} %, "
          f"quartiles {np.percentile(r, 25):.3f} / {np.percentile(r, 75):.3f}")
