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
for k in TR:
    print(f"== hold-out {k}")
    line("ours (actual)", ours(TR[k], PR[k]))
    line("ceiling, truth cubic", ceil_truth(TR[k], N[k]))
    line("ceiling, formula S=pred", ceil_formula(PR[k], N[k]))
tab = pq.read_table("subs/native_K160_v14k.parquet", columns=COLS)
P = np.stack([tab.column(c).to_numpy().reshape(86, -1)[:, cells] for c in COLS], 1).astype(np.float64)
print("== SSP2-4.5 build v14k (board 0.10524)")
for name, s2 in (("noise mean(126,370)", (N["ssp126"] + N["ssp370"]) / 2), ("noise mean(all three)", (N["ssp126"] + N["ssp370"] + N["ssp585"]) / 3),
                 ("noise 126", N["ssp126"]), ("noise 370", N["ssp370"])):
    line("ceiling " + name, ceil_formula(P, s2))
