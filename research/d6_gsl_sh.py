"""Divergence pass 6, idea A4 (diagnostic): per-region GSL offset z = mean(pred - truth) / (sd_truth / sqrt(86)),
region-mean over scored cells with nonzero truth variance, on the three saved native hold-outs; southern regions
(region-mean latitude < -10) listed. Kill: fewer than 3 southern regions with |z| > 2 of the same sign on all three."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
lat = np.repeat(np.asarray(rnNSE._LATS), NL)[cells]
REG = np.unique(codes)
Z = {}
for key, rdir in (("ssp370", "v23a"), ("ssp126", "v23b"), ("ssp585", "v19c")):
    T = np.load(f"cache/{rdir}/loso_{key}_truth.npy")[:, 8].astype(np.float64)
    P = np.load(f"cache/{rdir}/loso_{key}_pred.npy")[:, 8].astype(np.float64)
    valid = T.var(0) > 1e-6
    for r in REG:
        m = valid & (codes == r)
        if m.sum() == 0: continue
        t = T[:, m].mean(1); p = P[:, m].mean(1)
        Z.setdefault(r, {})[key] = ((p - t).mean() / (t.std() / np.sqrt(86) + 1e-9), (p - t).mean(), m.sum(), lat[m].mean())
south = [r for r in Z if len(Z[r]) == 3 and Z[r]["ssp370"][3] < -10]
n = 0
for r in sorted(south, key=lambda r: Z[r]["ssp370"][3]):
    zs = [Z[r][k][0] for k in ("ssp370", "ssp126", "ssp585")]
    same = all(abs(z) > 2 for z in zs) and (all(z > 0 for z in zs) or all(z < 0 for z in zs)); n += same
    print(f"region {r:3d} lat {Z[r]['ssp370'][3]:6.1f} cells {Z[r]['ssp370'][2]:4d} z " + " ".join(f"{z:+6.2f}" for z in zs)
          + " off " + " ".join(f"{Z[r][k][1]:+6.2f}" for k in ("ssp370", "ssp126", "ssp585")) + (" *" if same else ""))
print(f"southern regions with |z|>2 same sign on all three: {n} of {len(south)}")
nall = sum(1 for r in Z if len(Z[r]) == 3 and all(abs(Z[r][k][0]) > 2 for k in Z[r]) and len({np.sign(Z[r][k][0]) for k in Z[r]}) == 1)
print(f"all regions with |z|>2 same sign on all three: {nall} of {sum(1 for r in Z if len(Z[r]) == 3)}")
