"""Pass 5, C2 "Interior response diagnostic (R1)" (diagnostic only, index level, RULES N1b: nothing a submission reads).

On the native SSP3-7.0 hold-out (86 years x 15 indices x 9291 cells, every 3rd scored land cell) build index-level
predictions from the TRUTH index arrays of SSP1-2.6 and SSP5-8.5 only, and compare the per-cell 86-year offset
z2 = offset^2 / (sigma_n^2 / 86), sigma_n^2 = var(diff_t truth) / 2, and the score per index with the reference
emulator (cache/v23a; its rain indices 9-14 are a control variant, not exactly the reference).

Every method is one linear operator M (86 x 172) on the stacked years [ssp126 2015-2100 ; ssp585 2015-2100]:
  cal_ghg    calendar mix, local-linear smoother over Y-7..Y+7 (window mean with the window's linear trend removed,
             i.e. the window's line read at Y; truncated at the ends), weight w(Y) solving the greenhouse ERF of
             SSP3-7.0: w*ERF126 + (1-w)*ERF585 = ERF370, clipped to [0, 1]              (the item's first check)
  cal_lvl    the same, weight solving the driver's warming level (driver fitted without SSP3-7.0)
  cal_ghg_w0 calendar mix, weight as cal_ghg, no window (the single year Y of each run)
  cal_ghg_mean  calendar mix, plain window mean (trend not removed)
  lvl_K30    level-matched: plain mean of the 30 years of the two runs nearest in warming level (no calendar)
  lvl_K30ll  level-matched: local line in level through those 30 years, read at the target level
  lvl_K15x2  level-matched per run (15 nearest in each), mixed with the cal_lvl weight: smoothing as cal_*, no calendar
Noise: a mix of two single realizations carries their noise in its 86-year mean. With equal sigma_n in the three
runs E[z2 | perfect response] = 1 + |1'M|^2 / 86 ("floor"); the reference (128 members) has a floor near 1.
Kill criterion of the item: R1 is killed if z2 is not lower than ours by 0.5 or more in at least 10 regions, or the
total score is not above ours by 0.003.
"""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); sys.path.insert(0, "src")
import rnNSE, driver

NAMES = "TXx TNn SU TR FD ID WSDI CSDI GSL Rx5day CDD CWD R95p R10mm SDII".split()
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.cos(np.deg2rad(np.repeat(np.asarray(rnNSE._LATS), NL)[cells]))
REG = np.unique(codes); W = np.stack([(codes == r) * cosw for r in REG])

def cell_nnse(T, P):
    var = T.var(0); valid = var > 1e-6
    r2 = 1 - ((T - P) ** 2).mean(0) / np.maximum(var, 1e-6)
    return np.where(valid, r2 / (2 - r2), 0.0), valid

def reg_mean(x, m):
    """cos-lat mean of x over cells with mask m, per region (nan where the region has no such cell)."""
    den = W @ m.astype(float); num = W @ np.where(m, x, 0.0)
    return np.where(den > 0, num / np.maximum(den, 1e-30), np.nan)

def sc(T, P, extra=None):
    x, valid = cell_nnse(T, P)
    if extra is not None: valid = valid & extra
    return float(np.nanmean(reg_mean(x, valid)))

T370 = np.load("cache/v22a/loso_ssp370_truth.npy"); REF = np.load("cache/v23a/loso_ssp370_pred.npy")
T126 = np.load("cache/v22b/loso_ssp126_truth.npy"); T585 = np.load("cache/v22c/loso_ssp585_truth.npy")
assert T370.shape == REF.shape == T126.shape == T585.shape == (86, 15, len(cells))
chk = float(np.abs(np.load("cache/v23a/loso_ssp370_truth.npy") - T370).max()); print(f"truth v22a vs v23a max abs diff {chk:.3g}")
X = np.concatenate([T126, T585], 0)                                   # (172, 15, cells)

# ---- weights
C = {k: driver.components(driver.series(k)[0])[165:, :5].sum(1) for k in driver.SSPS}       # greenhouse ERF 2015-2100
d = driver.Driver().fit(["ssp126", "ssp585"])
L = {k: d.level(k, 2)[165:] for k in driver.SSPS}
def solve(a, b, t):
    den = a - b; w = np.where(np.abs(den) > 1e-9, (t - b) / np.where(np.abs(den) > 1e-9, den, 1), 0.5)
    return w, np.clip(w, 0, 1)
wg_raw, wg = solve(C["ssp126"], C["ssp585"], C["ssp370"]); wl_raw, wl = solve(L["ssp126"], L["ssp585"], L["ssp370"])
yy = [0, 5, 15, 25, 35, 45, 55, 65, 75, 85]
print("year            " + " ".join(f"{2015 + y:7d}" for y in yy))
for nm, v in (("ERF ghg 126", C["ssp126"]), ("ERF ghg 370", C["ssp370"]), ("ERF ghg 585", C["ssp585"]), ("w126 ghg raw", wg_raw),
              ("w126 ghg clip", wg), ("level 126", L["ssp126"]), ("level 370", L["ssp370"]), ("level 585", L["ssp585"]),
              ("w126 lvl raw", wl_raw), ("w126 lvl clip", wl)):
    print(f"{nm:15s} " + " ".join(f"{v[y]:7.3f}" for y in yy))
print(f"years with ghg weight clipped: {int((wg != wg_raw).sum())}; level weight clipped: {int((wl != wl_raw).sum())}")

# ---- operators
def smoother(h=7, detrend=True):
    S = np.zeros((86, 86))
    for y in range(86):
        idx = np.arange(max(0, y - h), min(86, y + h + 1))
        if detrend:
            A = np.stack([np.ones(len(idx)), idx - y], 1); S[y, idx] = np.linalg.pinv(A)[0]
        else:
            S[y, idx] = 1.0 / len(idx)
    return S
def cal(w, S): return np.concatenate([w[:, None] * S, (1 - w)[:, None] * S], 1)
tl = np.concatenate([d.template_level(k, 2)[165:] for k in ("ssp126", "ssp585")])           # level of the 172 template years
tgt = L["ssp370"]
def lvl(K, loclin):
    M = np.zeros((86, 172))
    for y in range(86):
        idx = np.argsort(np.abs(tl - tgt[y]))[:K]
        if loclin:
            A = np.stack([np.ones(K), tl[idx] - tgt[y]], 1); M[y, idx] = np.linalg.pinv(A)[0]
        else:
            M[y, idx] = 1.0 / K
    return M
def lvl_per_run(K, w):
    M = np.zeros((86, 172))
    for y in range(86):
        for off, ww in ((0, w[y]), (86, 1 - w[y])):
            idx = np.argsort(np.abs(tl[off:off + 86] - tgt[y]))[:K] + off; M[y, idx] = ww / K
    return M
S7 = smoother(7, True)
METH = {"cal_ghg": cal(wg, S7), "cal_lvl": cal(wl, S7), "cal_ghg_w0": cal(wg, np.eye(86)), "cal_ghg_mean": cal(wg, smoother(7, False)),
        "lvl_K30": lvl(30, False), "lvl_K30ll": lvl(30, True), "lvl_K15x2": lvl_per_run(15, wl)}
floor = {k: 1 + float((M.sum(0) ** 2).sum()) / 86 for k, M in METH.items()}; floor["ref"] = 1.0
ML = {k: float((M @ tl - tgt).mean()) for k, M in METH.items()}
print("\nmethod        z2 floor (perfect response)   mean level of the mix minus target level (K)   share of weight on ssp126")
for k, M in METH.items(): print(f"{k:13s} {floor[k]:6.3f} {ML[k]:+8.3f} {M[:, :86].sum() / 86:6.3f}")

# ---- scores and offsets
keys = ["ref"] + list(METH)
S_ = {k: np.zeros(15) for k in keys}; S2 = {k: np.zeros(15) for k in keys}       # score per index; same without cells that vary only in 2100
Zm = {k: np.full((15, len(REG)), np.nan) for k in keys}; Zmed = {k: np.zeros(15) for k in keys}; Zall = {k: np.zeros(15) for k in keys}
OFF = {k: np.zeros(15) for k in keys}                                           # cos-lat mean over cells of offset^2 / var_t(truth)
nval = np.zeros(15, int); nsat = np.zeros(15, int)
for i in range(15):
    T = T370[:, i].astype(np.float64); Xi = X[:, i].astype(np.float64)
    var = T.var(0); valid = var > 1e-6; notsat = T[:85].var(0) > 1e-6
    s2n = np.diff(T, axis=0).var(0) / 2; zok = valid & (s2n > 1e-6)
    nval[i] = valid.sum(); nsat[i] = (valid & ~notsat).sum()
    for k in keys:
        P = REF[:, i].astype(np.float64) if k == "ref" else np.tensordot(METH[k], Xi, axes=(1, 0))
        S_[k][i] = sc(T, P); S2[k][i] = sc(T, P, notsat)
        off = (P - T).mean(0); z2 = np.minimum(off ** 2 / np.maximum(s2n, 1e-6) * 86, 100.0)
        Zm[k][i] = reg_mean(z2, zok); Zmed[k][i] = np.median(z2[zok]); Zall[k][i] = float((z2 * cosw)[zok].sum() / cosw[zok].sum())
        OFF[k][i] = float((off ** 2 / np.maximum(var, 1e-6) * cosw)[valid].sum() / cosw[valid].sum())

hdr = "idx     " + " ".join(f"{k:>12s}" for k in keys)
def table(title, D, fmt="{:12.5f}", rel=False):
    print("\n" + title); print(hdr)
    for i in range(15):
        print(f"{NAMES[i]:7s} " + " ".join(fmt.format(D[k][i] - (D["ref"][i] if rel and k != "ref" else 0)) for k in keys))
table("nNSE per index (ref absolute; methods minus ref). Rain rows: ref is a control variant", S_, rel=True)
print("temp9/15 " + " ".join(f"{(S_[k][:9].sum() - (S_['ref'][:9].sum() if k != 'ref' else 0)) / 15:12.5f}" for k in keys))
print("rain6/15 " + " ".join(f"{(S_[k][9:].sum() - (S_['ref'][9:].sum() if k != 'ref' else 0)) / 15:12.5f}" for k in keys))
print("all15/15 " + " ".join(f"{(S_[k].sum() - (S_['ref'].sum() if k != 'ref' else 0)) / 15:12.5f}" for k in keys))
print("\nsame totals without the cells whose truth varies only in 2100 (saturated cells; a smoothed mix cannot hit 364):")
print("valid cells per index      " + " ".join(f"{n}" for n in nval)); print("of them saturated-only     " + " ".join(f"{n}" for n in nsat))
print("temp9/15 " + " ".join(f"{(S2[k][:9].sum() - (S2['ref'][:9].sum() if k != 'ref' else 0)) / 15:12.5f}" for k in keys))
print("all15/15 " + " ".join(f"{(S2[k].sum() - (S2['ref'].sum() if k != 'ref' else 0)) / 15:12.5f}" for k in keys))
table("offset z2 per index: cos-lat mean over cells (capped at 100 per cell), absolute", Zall, "{:12.3f}")
print("floor    " + " ".join(f"{floor[k]:12.3f}" for k in keys))
table("offset z2 per index: median over cells, absolute", Zmed, "{:12.3f}")
table("offset^2 / var_t(truth), cos-lat mean over valid cells (the R2 lost to the 86-year offset), absolute", OFF, "{:12.4f}")

print(f"\nregions: {len(REG)}. Per region: mean over indices of the region's cos-lat mean z2; count of regions where")
print("ref - method >= 0.5 (raw), and where (ref - 1) - (method - floor) >= 0.5 (noise-corrected); also <= -0.5.")
for lab, sl in (("temp 0-8", slice(0, 9)), ("rain 9-14 (ref = control variant)", slice(9, 15)), ("all 15", slice(0, 15))):
    zr = np.nanmean(Zm["ref"][sl], 0)
    print(f"  {lab}: ref mean over regions {np.nanmean(zr):.3f}")
    for k in METH:
        zk = np.nanmean(Zm[k][sl], 0); dd = zr - zk; dc = dd + (floor[k] - 1)
        print(f"    {k:13s} mean {np.nanmean(zk):7.3f} | lower by >=0.5: raw {int((dd >= 0.5).sum()):2d}, corrected {int((dc >= 0.5).sum()):2d}"
              f" | higher by >=0.5: raw {int((dd <= -0.5).sum()):2d}, corrected {int((dc <= -0.5).sum()):2d} | mean diff raw {np.nanmean(dd):+.3f} corr {np.nanmean(dc):+.3f}")
zr = np.nanmean(Zm["ref"][:9], 0); zk = np.nanmean(Zm["cal_ghg"][:9], 0)
print("\nper region, temp indices: code, ref z2, cal_ghg z2, cal_lvl z2, lvl_K30ll z2")
z3 = np.nanmean(Zm["cal_lvl"][:9], 0); z4 = np.nanmean(Zm["lvl_K30ll"][:9], 0)
for j, r in enumerate(REG): print(f"  {int(r):3d} {zr[j]:7.2f} {zk[j]:7.2f} {z3[j]:7.2f} {z4[j]:7.2f}")
