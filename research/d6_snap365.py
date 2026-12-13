"""Divergence pass 6, idea A1 kill test (diagnostic only, index level as a proxy for a per-(cell, year) daily-field
edit): wherever the saved native hold-out prediction of a day-count index is within delta of that year's bound
(365, 364 in 2100; bound taken as the max of the truth over cells), set it to the bound. Delta total score
(official region weights, nNSE, zero-variance truth cells masked), per index and summed. Cells A14 already edits
are at the bound in every year in the prediction and are untouched by construction; the count of edited
year-cells is printed."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.cos(np.deg2rad(np.repeat(np.asarray(rnNSE._LATS), NL)[cells]))
REG = np.unique(codes); W = np.stack([(codes == r) * cosw for r in REG])
IDX = "TXx TNn SU TR FD ID WSDI CSDI GSL Rx5day CDD CWD R95p R10mm SDII".split()
def nn(T, P):
    var = T.var(0); valid = var > 1e-6
    r2 = 1 - ((T - P) ** 2).mean(0) / np.maximum(var, 1e-6)
    return np.where(valid, r2 / (2 - r2), 0.0), valid
def sc(x, valid):
    den = W @ valid.astype(float); ok = den > 0
    return float(((W @ x)[ok] / den[ok]).mean())
DEL = (0.05, 0.1, 0.2, 0.5, 1.0)
tot = {}
for key, rdir in (("ssp370", "v23a"), ("ssp126", "v23b"), ("ssp585", "v19c")):
    T = np.load(f"cache/{rdir}/loso_{key}_truth.npy").astype(np.float64)
    P = np.load(f"cache/{rdir}/loso_{key}_pred.npy").astype(np.float64)
    print(f"\n== {key} shapes {T.shape}")
    for i in (2, 3, 4, 5, 6, 8):
        Ti, Pi = T[:, i], P[:, i]
        bnd = np.maximum(Ti.max(1), Pi.max(1))[:, None]          # per-year bound
        x, valid = nn(Ti, Pi); base = sc(x, valid)
        atb = (Pi >= bnd - 1e-6) & valid
        line = []
        for d in DEL:
            sel = (Pi >= bnd - d) & ~atb & valid
            Q = np.where(sel, bnd, Pi); g = (sc(nn(Ti, Q)[0], valid) - base) / 15
            ncell = int(sel.any(0).sum())
            tot[(key, d)] = tot.get((key, d), 0) + g
            line.append(f"d{d}:{g:+.6f}(yc{int(sel.sum())},c{ncell})")
        bu = np.unique(bnd)
        print(f"{IDX[i]:5s} bounds {bu[:3]}..{bu[-1]} at-bound yc {int(atb.sum())} | " + " ".join(line))
print("\n== SUM over SU,TR,FD,ID,WSDI,GSL")
for key in ("ssp370", "ssp126", "ssp585"):
    print(key, " ".join(f"d{d}:{tot[(key, d)]:+.6f}" for d in DEL))
for d in DEL:
    print(f"d{d}: 370+126 = {tot[('ssp370', d)] + tot[('ssp126', d)]:+.6f}")
