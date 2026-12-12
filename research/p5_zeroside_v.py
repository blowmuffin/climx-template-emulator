"""Skeptic variant of p5_zeroside.py (diagnostic only): realizable zero-side rule. Cells are chosen by the
PREDICTION's own mean rate (no truth), prediction set to exact 0 there; delta of total score over all valid cells.
Also: oracle zero-bound split by cell concentration, and a per-year version (years with pred < L set to 0)."""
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
LIMS = (0.05, 0.1, 0.2, 0.3, 0.5, 1.0, 2.0)
tot = {}
for key, rdir in (("ssp370", "v23a"), ("ssp126", "v23b"), ("ssp585", "v19c")):
    T = np.load(f"cache/{rdir}/loso_{key}_truth.npy").astype(np.float64)
    P = np.load(f"cache/{rdir}/loso_{key}_pred.npy").astype(np.float64)
    print(f"\n== {key}  (delta total score; cell rule: pred mean < L -> 0 | year rule: pred(year) < L -> 0)")
    for i in (2, 3, 4, 5, 7):
        Ti, Pi = T[:, i], P[:, i]; x, valid = nn(Ti, Pi); base = sc(x, valid)
        pm = Pi.mean(0); tm = Ti.mean(0)
        a = []; b = []; n = []
        for L in LIMS:
            sel = valid & (pm < L); Q = np.where(sel, 0.0, Pi); a.append((sc(nn(Ti, Q)[0], valid) - base) / 15); n.append(int(sel.sum()))
            Q = np.where(Pi < L, 0.0, Pi); b.append((sc(nn(Ti, Q)[0], valid) - base) / 15)
            tot[(key, "cell", L)] = tot.get((key, "cell", L), 0) + a[-1]; tot[(key, "year", L)] = tot.get((key, "year", L), 0) + b[-1]
        print(f"{IDX[i]:5s} cell " + " ".join(f"L{L}:{v:+.5f}(n{m})" for L, v, m in zip(LIMS, a, n)))
        print(f"{IDX[i]:5s} year " + " ".join(f"L{L}:{v:+.5f}" for L, v in zip(LIMS, b)))
        # oracle: pred mean vs truth mean in truth-rare zero cells
        k = (Ti != 0).sum(0); rare = valid & (k >= 1) & (k <= 5) & (np.median(Ti, 0) == 0)
        xm = nn(Ti, np.zeros_like(Ti))[0]; g = (xm - x) * rare * cosw
        den = W @ valid.astype(float); gr = np.where(den > 0, (W @ ((xm - x) * rare)) / np.maximum(den, 1e-12), 0) / (den > 0).sum() / 15
        o = np.argsort(-gr)
        print(f"      oracle zero-bound {gr.sum():+.5f}; top regions " + " ".join(f"{REG[j]}:{gr[j]:+.5f}" for j in o[:4])
              + f" | rare cells: pred mean median {np.median(pm[rare]):.3f}, truth mean median {np.median(tm[rare]):.3f}, share pred>truth {np.mean(pm[rare] > tm[rare]):.2f}")
print("\n== SUM over SU,TR,FD,ID,CSDI")
for kind in ("cell", "year"):
    for key in ("ssp370", "ssp126", "ssp585"):
        print(kind, key, " ".join(f"L{L}:{tot[(key, kind, L)]:+.5f}" for L in LIMS))
print("== SUM over SU,TR only is in the lines above")
