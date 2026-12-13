"""Pass 7b diagnostic (research only): are the anti-correlated per-cell 86-yr offsets of the native hold-outs an
aerosol fingerprint? Offset z_h = mean_t(pred - truth)/sd(truth) per scored cell. Pairs (a, b): z_a - z_b against
the difference of the two scenarios' 2015-2100 mean emissions in the cell's lite block (SO2, BC). Placebo: the same
emission map rotated in longitude by 6 and 9 lite cells (120 and 180 deg). Pearson r over valid cells, cos-lat weighted."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
COLS = ["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]
ilat, ilon = cells // NL, cells % NL; lite = (ilat // 16) * 18 + ilon // 16
cosw = np.cos(np.deg2rad(np.asarray(rnNSE._LATS)[ilat]))
A = np.load("cache/lite_aer.npz")
def emis(s, sp): return A[f"{s}_{sp}"].mean(0).reshape(12, 18)
def wr(x, y, w):
    x = x - np.average(x, weights=w); y = y - np.average(y, weights=w)
    return float(np.average(x * y, weights=w) / np.sqrt(np.average(x * x, weights=w) * np.average(y * y, weights=w)))
Z = {}
for key, ref in (("ssp370", "v23a"), ("ssp126", "v23b"), ("ssp585", "v19c")):
    T = np.load(f"cache/{ref}/loso_{key}_truth.npy").astype(np.float64); P = np.load(f"cache/{ref}/loso_{key}_pred.npy").astype(np.float64)
    sd = T.std(0); Z[key] = (np.where(sd > 1e-3, (P - T).mean(0) / np.maximum(sd, 1e-3), np.nan), sd > 1e-3)
for a, b in (("ssp370", "ssp126"), ("ssp585", "ssp370"), ("ssp585", "ssp126")):
    print(f"== offset z({a}) - z({b})  vs  emissions({a}) - emissions({b}); placebo = rotated maps")
    for sp in ("SO2", "BC_AX"):
        E = emis(a, sp) - emis(b, sp); E = np.sign(E) * np.log1p(np.abs(E) / np.abs(E).mean())
        line = []
        for c in ("TXx", "TNn", "SU", "TR", "WSDI", "FD", "ID", "Rx5day", "R95p"):
            i = COLS.index(c); ok = Z[a][1][i] & Z[b][1][i]
            d = (Z[a][0][i] - Z[b][0][i])[ok]; w = cosw[ok]
            r0 = wr(d, E.ravel()[lite[ok]], w)
            rp = [wr(d, np.roll(E, k, 1).ravel()[lite[ok]], w) for k in (6, 9)]
            line.append(f"{c}:{r0:+.2f}({rp[0]:+.2f},{rp[1]:+.2f})")
        print(f" {sp:5s} " + " ".join(line))
    i = COLS.index("TXx"); ok = Z[a][1][i] & Z[b][1][i]
    print(f" corr of offsets z({a}) with z({b}), TXx: {wr(Z[a][0][i][ok], Z[b][0][i][ok], cosw[ok]):+.2f}")
