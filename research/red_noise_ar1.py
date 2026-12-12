"""Diagnostic only: how red is the truth's year-to-year noise, and how much of the 86-year offset between any
emulator and the truth is therefore irreducible. Per cell and index: lag-1 autocorrelation of the residual from a
cubic in time, mapped to an AR(1) coefficient by simulation through the same cubic removal; the truth's 86-year
mean then has noise variance (share of the residual variance) v(phi) from the same simulation (white: 1/86 = 0.0116)."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
cosw = np.repeat(np.cos(np.deg2rad(np.asarray(rnNSE._LATS))), NL)[cells]
W = np.stack([(codes == r) * cosw for r in np.unique(codes)])
COLS = ["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
t = np.linspace(-1, 1, 86); X = np.stack([t**k for k in range(4)], 1); M = np.eye(86) - X @ np.linalg.pinv(X)
def rmean(x, valid):
    den = W @ valid.astype(float); ok = den > 0; return float(((W @ (x * valid))[ok] / den[ok]).mean())
rng = np.random.default_rng(0); phis = np.linspace(-0.1, 0.6, 15); r1s, vm = [], []
for phi in phis:                                   # AR(1), unit innovation; 20000 series
    e = rng.standard_normal((20000, 186)); x = np.zeros_like(e)
    for k in range(1, 186): x[:, k] = phi * x[:, k - 1] + e[:, k]
    x = x[:, 100:]; r = x @ M
    r1s.append(float((r[:, 1:] * r[:, :-1]).sum() / (r ** 2).sum()))
    vm.append(float(x.mean(1).var() / (r.var(1).mean() * 86 / 82)))      # noise variance of the 86-year mean / residual variance
print("simulation: phi -> lag-1 of cubic residual, variance of the 86-year mean as share of residual variance")
for p, a, b in zip(phis, r1s, vm): print(f"  {p:5.2f} {a:7.3f} {b:7.4f}")
print("index: lag-1 of the truth's cubic residual (region mean) -> phi -> irreducible offset share of the residual variance; x noise share = share of the truth's variance")
for key, d in (("ssp370","v22a"),("ssp126","v22b"),("ssp585","v22c")):
    T = np.load(f"cache/{d}/loso_{key}_truth.npy").astype(np.float64); print(key)
    for i, c in enumerate(COLS):
        tr = T[:, i]; var = tr.var(0); valid = var > 1e-6; r = M @ tr
        den = (r ** 2).sum(0); r1 = np.where(den > 0, (r[1:] * r[:-1]).sum(0) / np.maximum(den, 1e-12), 0)
        a = rmean(r1, valid); phi = float(np.interp(a, r1s, phis)); v = float(np.interp(a, r1s, vm))
        ns = rmean(r.var(0) * 86 / 82 / np.maximum(var, 1e-6), valid)
        print(f"  {c:7s} lag1 {a:+.3f} phi {phi:+.2f} mean-noise {v:.4f} (white 0.0116) noise share {ns:.3f} -> irreducible offset {v*ns:.4f}")
