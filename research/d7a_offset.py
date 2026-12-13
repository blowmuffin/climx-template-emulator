"""Divergence pass 7a, diagnostic only (enters no file). What is the per-cell 86-year offset made of?
Per (hold-out, index), shares of the truth's temporal variance, region-weighted like the metric:
  obs   = (mean_t(P - T))^2                       observed offset of the reference prediction (K=128)
  truth = sigma^2/86, sigma^2 = cubic-residual variance of the truth   (truth's own 86-yr-mean noise)
  pool  = 0.6 * (mean_t(P48 - P128))^2  (nested-subset sampling: var(e48-e128) = s^2(1/48-1/128); e128 part = s^2/128)
  rem   = obs - truth - pool
Coherence: z = e / sqrt(sigma^2/86).  corr of z across hold-outs (same cells); corr of z between the two halves
(2015-57, 2058-2100) inside one hold-out (truth noise is independent between halves); spatial lag-1 corr of z
(next sampled cell in the same latitude row) against the same statistic of a pure-noise null field
(mean_t of s_t * truth residual with one random sign sequence s_t shared by all cells).
Arrays: temperature reference = v23a / v23b / v19c (last variants change rain only); K=48 = v22a/b/c last variant;
rain reference = v22a/b/c (K_pr=200 qdm 0.8, unchanged by K)."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
lat_idx = cells // NL
cosw = np.repeat(np.cos(np.deg2rad(np.asarray(rnNSE._LATS))), NL)[cells]
W = np.stack([(codes == r) * cosw for r in np.unique(codes)])
COLS = ["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
t = np.linspace(-1, 1, 86); X = np.stack([t**k for k in range(4)], 1); H = X @ np.linalg.pinv(X)
rng = np.random.default_rng(0); s = rng.choice([-1.0, 1.0], 86)
nb = np.flatnonzero((lat_idx[1:] == lat_idx[:-1]) & (np.diff(cells) <= 6))  # neighbour pairs (<= 6 grid cells apart)
def rmean(x, valid):
    den = W @ valid.astype(float); ok = den > 0; return float(((W @ (x * valid))[ok] / den[ok]).mean())
def corr(a, b, m):
    a, b = a[m], b[m]; a = a - a.mean(); b = b - b.mean(); return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))
HO = (("ssp370", "v23a", "v22a"), ("ssp126", "v23b", "v22b"), ("ssp585", "v19c", "v22c"))
Z, V = {}, {}
print("share of var_t(truth), region mean | obs offset, truth floor, pool est, remainder | z2 | corr halves | spatial z vs null")
for key, dref, d48 in HO:
    T = np.load(f"cache/{dref}/loso_{key}_truth.npy").astype(np.float64)
    T2 = np.load(f"cache/{d48}/loso_{key}_truth.npy").astype(np.float64)
    assert np.allclose(T, T2)
    P = np.load(f"cache/{dref}/loso_{key}_pred.npy").astype(np.float64)
    P48 = np.load(f"cache/{d48}/loso_{key}_pred.npy").astype(np.float64)
    P[:, 9:] = P48[:, 9:]  # rain reference from v22 (K_pr=200, qdm 0.8)
    print(key)
    for i, c in enumerate(COLS):
        tr = T[:, i]; var = tr.var(0); valid = var > 1e-6; v = np.maximum(var, 1e-6)
        res = tr - H @ tr; sig2 = (res**2).mean(0) * 86 / 82
        e = (P[:, i] - tr).mean(0); obs = e**2; fl = sig2 / 86
        pool = 0.6 * (P48[:, i] - P[:, i]).mean(0)**2 if i < 9 else np.zeros_like(e)
        rem = obs - fl - pool
        z = e / np.sqrt(np.maximum(fl, 1e-12)); Z[(key, c)] = z; V[(key, c)] = valid
        e1 = (P[:43, i] - tr[:43]).mean(0); e2 = (P[43:, i] - tr[43:]).mean(0)
        null = (s[:, None] * res).mean(0) / np.sqrt(np.maximum(fl, 1e-12))
        m = valid[nb] & valid[nb + 1]
        sp = corr(z[nb], z[nb + 1], m); spn = corr(null[nb], null[nb + 1], m)
        print(f"  {c:7s} obs {rmean(obs/v, valid):.4f} truth {rmean(fl/v, valid):.4f} pool {rmean(pool/v, valid):.4f} rem {rmean(rem/v, valid):+.4f}"
              f" | z2 {rmean(np.minimum(z**2, 400), valid):5.2f} | halves {corr(e1, e2, valid):+.2f} | spatial {sp:+.2f} null {spn:+.2f}")
print("cross-hold-out corr of z (same cell, same index): 370-126, 370-585, 126-585")
for c in COLS:
    out = []
    for a, b in (("ssp370", "ssp126"), ("ssp370", "ssp585"), ("ssp126", "ssp585")):
        m = V[(a, c)] & V[(b, c)]; out.append(corr(np.clip(Z[(a, c)], -20, 20), np.clip(Z[(b, c)], -20, 20), m))
    print(f"  {c:7s} " + " ".join(f"{x:+.2f}" for x in out))
