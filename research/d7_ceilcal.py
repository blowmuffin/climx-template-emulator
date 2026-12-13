"""Pass 7b idea 4: formula ceiling calibrated per index by truth-cubic/formula ratios on the three hold-outs. Diagnostic only (N1b)."""
"""Pass 7b diagnostic (N1b, research only): expected-value ceiling of the SSP2-4.5 board computed directly,
without the hold-out-to-board conversion factor. Per scored cell (stride 3) and index:
signal variance S = temporal variance of our build's member mean (v14k file), noise variance s2 = cubic-residual
variance of the training truths (dof-corrected); ceiling R2 = 1 - s2 / (S + s2*85/86). Cells our file predicts
exactly saturated (365 to 2099, 364 in 2100) count 1. Calibrated on the hold-outs: the same formula with S from
the hold-out prediction against the cubic ceiling from the hold-out truth."""
import sys, numpy as np, pyarrow.parquet as pq
sys.path.insert(0, "external/ClimX"); import rnNSE
COLS = ["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.cos(np.deg2rad(np.repeat(np.asarray(rnNSE._LATS), NL)[cells]))
W = np.stack([(codes == r) * cosw for r in np.unique(codes)])
def agg(x, valid):
    den = W @ valid.astype(float); ok = den > 0
    return float(((W @ np.where(valid, x, 0))[ok] / den[ok]).mean())
t = np.arange(86); X = np.vander((t - 42.5) / 43, 4); H = X @ np.linalg.pinv(X)
def noise(T): r = T - np.einsum("ij,jkc->ikc", H, T); return r.var(0) * 86 / 82          # 15 x n
def sat(P):  return (np.abs(P[:85] - 365).max(0) < 1e-3) & (np.abs(P[85] - 364) < 1e-3)
def ceil_formula(P, s2):
    S = P.var(0); vt = S + s2 * 85 / 86; valid = vt > 1e-6
    r2 = 1 - s2 / np.maximum(vt, 1e-6); x = r2 / (2 - r2)
    st = sat(P); x = np.where(st, 1.0, x); valid = valid | st
    return [agg(x[i], valid[i]) for i in range(15)]
def ceil_truth(T, s2):
    vt = T.var(0); valid = vt > 1e-6; r2 = 1 - s2 / np.maximum(vt, 1e-6); x = r2 / (2 - r2)
    return [agg(x[i], valid[i]) for i in range(15)]
def ours(T, P):
    vt = T.var(0); valid = vt > 1e-6; r2 = 1 - ((T - P) ** 2).mean(0) / np.maximum(vt, 1e-6)
    return [agg((r2 / (2 - r2))[i], valid[i]) for i in range(15)]
TR = {}; PR = {}
for key, ref in (("ssp370", "v23a"), ("ssp126", "v23b"), ("ssp585", "v19c")):
    TR[key] = np.load(f"cache/{ref}/loso_{key}_truth.npy").astype(np.float64)
    PR[key] = np.load(f"cache/{ref}/loso_{key}_pred.npy").astype(np.float64)
N = {k: noise(v) for k, v in TR.items()}
def line(name, v): print(f"{name:28s} total {sum(v)/15:.5f} | " + " ".join(f"{c}:{x:+.3f}" for c, x in zip(COLS, v)))

# --- d7_ceilcal: per-index calibration of the formula ceiling (pass 7b idea 4), diagnostic only (N1b)
tab = pq.read_table("subs/native_K160_v14k.parquet", columns=COLS)
P = np.stack([tab.column(c).to_numpy().reshape(86, -1)[:, cells] for c in COLS], 1).astype(np.float64)
ratios = {}
for k in TR:
    ct = np.array(ceil_truth(TR[k], N[k])); cf = np.array(ceil_formula(PR[k], N[k])); ou = np.array(ours(TR[k], PR[k]))
    ratios[k] = (ct, cf, ou)
    print(f"{k}: ours {ou.mean():.5f}  truth-cubic {ct.mean():.5f}  formula {cf.mean():.5f}")
print("index   " + " ".join(f"{c:>7s}" for c in COLS))
for k,(ct,cf,ou) in ratios.items():
    print(f"{k} c/f " + " ".join(f"{a/b if abs(b)>1e-3 else np.nan:7.2f}" for a,b in zip(ct,cf)))
for name, s2 in (("noise mean(126,370)", (N["ssp126"] + N["ssp370"]) / 2), ("noise mean(all)", sum(N.values())/3), ("noise 126", N["ssp126"]), ("noise 370", N["ssp370"])):
    f = np.array(ceil_formula(P, s2))
    for how in ("min", "median", "max"):
        r = np.array([getattr(np, how)([ratios[k][0][i] / ratios[k][1][i] for k in TR if abs(ratios[k][1][i]) > 1e-3]) for i in range(15)])
        print(f"SSP2-4.5 {name:22s} raw {f.mean():.5f}  calibrated({how}) {np.nansum(f*r)/15:.5f}")

# --- variant: calibrate each index by the best of (truth-cubic, ours) over formula on the hold-outs:
#     a lower bound on what the formula overstates for counts, an upper bound where the formula is fair (ratio ~1)
print("variant: ratio = max(truth-cubic, ours) / formula per index, SSP3-7.0 and SSP5-8.5 (interior-like) only")
for name, s2 in (("noise mean(126,370)", (N["ssp126"] + N["ssp370"]) / 2), ("noise 370", N["ssp370"]), ("noise 126", N["ssp126"])):
    f = np.array(ceil_formula(P, s2))
    r = np.array([max(max(ratios[k][0][i], ratios[k][2][i]) / ratios[k][1][i] for k in ("ssp370", "ssp585") if abs(ratios[k][1][i]) > 1e-3) for i in range(15)])
    r = np.where(np.isfinite(r), np.minimum(r, 1.5), 1.0)
    print(f"SSP2-4.5 {name:22s} raw {f.mean():.5f}  calibrated {np.sum(f*r)/15:.5f}   per index " + " ".join(f"{c}:{x:.3f}" for c, x in zip(COLS, f*r)))
