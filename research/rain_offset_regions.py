"""Diagnostic only: where the 86-year offset of the rain indices sits, by scoring region and hold-out.
Per cell: offset share = (mean_t(pred - truth))^2 / var_t(truth); expected from the truth's own noise about 0.012 + pool part."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
lat = np.repeat(np.asarray(rnNSE._LATS), NL)[cells]; lon = np.tile(np.arange(NL) * 360.0 / NL, len(rnNSE._LATS))[cells]; cosw = np.cos(np.deg2rad(lat))
regs = np.unique(codes); out = {}
for key, d in (("ssp370","v22a"),("ssp126","v22b"),("ssp585","v22c")):
    T = np.load(f"cache/{d}/loso_{key}_truth.npy").astype(np.float64); P = np.load(f"cache/{d}/loso_{key}_pred.npy").astype(np.float64)
    for name, idx in (("rain", range(9, 15)), ("temp", (0, 1, 6))):
        s = np.zeros(len(cells)); sg = np.zeros(len(cells))
        for i in idx:
            v0 = T[:, i].var(0); ok = v0 > 1e-6; var = np.maximum(v0, 1e-6); e = (P[:, i] - T[:, i]).mean(0) * ok; s += e**2 / var / len(idx); sg += e / np.sqrt(var) / len(idx)
        out[key, name] = [(float(np.average(s[codes == r], weights=cosw[codes == r])), float(np.average(sg[codes == r], weights=cosw[codes == r]))) for r in regs]
print("region code, cells, mean lat, mean lon | offset share rain: 370 126 585 (signed mean offset in sd units) | temp (TXx, TNn, WSDI): 370 126 585")
rows = []
for k, r in enumerate(regs):
    m = codes == r
    rows.append((out["ssp370","rain"][k][0], f"{r:3d} {m.sum():5d} {lat[m].mean():+6.1f} {np.rad2deg(np.angle(np.exp(1j*np.deg2rad(lon[m])).mean()))%360:6.1f} | " +
        " ".join(f"{out[s,'rain'][k][0]:.3f}({out[s,'rain'][k][1]:+.2f})" for s in ("ssp370","ssp126","ssp585")) + " | " +
        " ".join(f"{out[s,'temp'][k][0]:.3f}({out[s,'temp'][k][1]:+.2f})" for s in ("ssp370","ssp126","ssp585"))))
for _, t in sorted(rows, reverse=True): print(t)
