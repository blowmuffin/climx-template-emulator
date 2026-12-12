"""Pass 5, C4 / R4 (diagnostic only): the zero-side mirror of the saturated-cell rule.
Per index and hold-out: scored cells whose truth has only 1-5 non-modal years out of 86, their nNSE contribution in
total-score units (mean over regions of sum_w x / den, divided by 15), and counterfactual bounds when the prediction
in those cells is (a) the exact constant modal value, (b) the exact truth mean (x = 0), (c) max(x, 0) (only the
negative rare cells lifted to 0). Classes by modal value: zero (mode == 0), sat (mode >= 364, the A14 side), other.
Also counts of cells with nNSE < -0.5 and counts of rare cells per index and region."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.cos(np.deg2rad(np.repeat(np.asarray(rnNSE._LATS), NL)[cells]))
REG = np.unique(codes); W = np.stack([(codes == r) * cosw for r in REG])
IDX = "TXx TNn SU TR FD ID WSDI CSDI GSL Rx5day CDD CWD R95p R10mm SDII".split()

def nnse(T, P):
    var = T.var(0); valid = var > 1e-6
    r2 = 1 - ((T - P) ** 2).mean(0) / np.maximum(var, 1e-6)
    return np.where(valid, r2 / (2 - r2), 0.0), valid

def part(x, valid, sel):
    """Contribution of the cells in sel to the index score (mean over regions with valid cells)."""
    den = W @ valid.astype(float); ok = den > 0
    return float(((W @ (x * sel))[ok] / den[ok]).mean())

def mode_of(T):
    """Modal value per cell and number of years that differ from it."""
    S = np.sort(T, 0); n, C = S.shape
    best = np.ones(C, int); run = np.ones(C, int); mode = S[0].copy()
    for t in range(1, n):
        same = S[t] == S[t - 1]; run = np.where(same, run + 1, 1)
        up = run > best; best = np.where(up, run, best); mode = np.where(up, S[t], mode)
    return mode, n - best

RUNS = (("ssp370", "v22a", "v23a", "v22a"), ("ssp126", "v22b", "v23b", "v22b"), ("ssp585", "v22c", "v19c", "v22c"))
grand = {}
for key, tdir, rdir, kdir in RUNS:
    T = np.load(f"cache/{tdir}/loso_{key}_truth.npy").astype(np.float64)
    T2 = np.load(f"cache/{rdir}/loso_{key}_truth.npy").astype(np.float64)
    P = np.load(f"cache/{rdir}/loso_{key}_pred.npy").astype(np.float64)
    Pk = np.load(f"cache/{kdir}/loso_{key}_pred.npy").astype(np.float64)
    print(f"\n===== {key}: truth {tdir}, reference pred {rdir} (rain = control variant), K=48 pred {kdir}; "
          f"truth files equal: {bool(np.array_equal(T, T2))}; shape {T.shape}")
    print("idx     cls   nvalid nrare(k=1..5: by k)            score/15   contrib   d_modal   d_mean    d_max0   "
          "n<-.5(all) n<-.5(rare) | K48: contrib  d_mean   d_max0")
    tot = np.zeros(8); regrows = []
    for i, nm in enumerate(IDX):
        Ti = T[:, i]; x, valid = nnse(Ti, P[:, i]); xk, _ = nnse(Ti, Pk[:, i])
        mode, k = mode_of(Ti); rare = valid & (k >= 1) & (k <= 5)
        xm, _ = nnse(Ti, np.broadcast_to(mode, Ti.shape))
        full = part(x, valid, valid) / 15
        for cls, sel in (("zero", rare & (mode == 0)), ("sat", rare & (mode >= 364)),
                         ("other", rare & (mode != 0) & (mode < 364))):
            if not sel.any(): continue
            c = part(x, valid, sel) / 15; dm = part(xm - x, valid, sel) / 15; d0 = -c
            dx = part(np.maximum(x, 0) - x, valid, sel) / 15
            ck = part(xk, valid, sel) / 15; dxk = part(np.maximum(xk, 0) - xk, valid, sel) / 15
            byk = "/".join(str(int((sel & (k == j)).sum())) for j in range(1, 6))
            print(f"{nm:7s} {cls:5s} {int(valid.sum()):6d} {int(sel.sum()):5d} ({byk:>22s}) {full:9.5f} {c:+9.5f} "
                  f"{dm:+9.5f} {d0:+9.5f} {dx:+9.5f} {int((valid & (x < -0.5)).sum()):9d} {int((sel & (x < -0.5)).sum()):10d}"
                  f" | {ck:+9.5f} {-ck:+9.5f} {dxk:+9.5f}")
            if cls != "sat":
                tot[:4] += (c, dm, d0, dx)
                if i >= 9: tot[4:7] += (ck, -ck, dxk)
                if i < 9: tot[7] += dx
                regrows.append((nm, cls, sel, valid, x))
    grand[key] = tot
    print(f"TOTAL {key} zero+other classes (sat excluded): contrib {tot[0]:+.5f} | d_modal {tot[1]:+.5f} | d_mean {tot[2]:+.5f} "
          f"| d_max0 {tot[3]:+.5f} (temperature idx 0-8 only: {tot[7]:+.5f}) || rain idx 9-14 with K=48 pred: contrib "
          f"{tot[4]:+.5f} d_mean {tot[5]:+.5f} d_max0 {tot[6]:+.5f}")
    print(f"-- rare cells per index and region ({key}): region:nrare/nvalid[n with nNSE<-0.5], regions with nrare>0")
    for nm, cls, sel, valid, x in regrows:
        s = " ".join(f"{r}:{int((sel & (codes == r)).sum())}/{int((valid & (codes == r)).sum())}"
                     f"[{int((sel & (codes == r) & (x < -0.5)).sum())}]" for r in REG if (sel & (codes == r)).any())
        print(f"   {nm:7s} {cls:5s} {s}")
print("\n===== SUMMARY (zero + other classes, total-score units; kill if bound < 0.0005)")
for key, t in grand.items():
    print(f"{key}: contrib {t[0]:+.5f} | bound d_modal {t[1]:+.5f} | bound d_mean {t[2]:+.5f} | bound d_max0 {t[3]:+.5f}")
