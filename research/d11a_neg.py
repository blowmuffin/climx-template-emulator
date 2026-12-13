"""Pass 11a diagnostic (research only, N1b): (region, index) pairs scoring below the zero baseline on the saved native
hold-out arrays (stride 3). Truth/pred: v23a (370), v23b (126), v19c (585); temperature indices = reference cfg, rain
indices from the last variant of each notebook (center_pr control; within 2e-4 of the reference).
Per pair: score (region mean of per-cell nNSE), decomposition of MSE/var into offset (86-yr mean error)^2, linear-trend
error, rest (noise of truth + member-mean noise + curvature); oracle score with the offset removed (size bound only);
cubic-EV ceiling. Writes cache/d11a_pairs.npz."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
COLS = ["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
AR6 = "GIC NWN NEN WNA CNA ENA NCA SCA CAR NWS NSA NES SAM SWS SES SSA NEU WCE EEU MED SAH WAF CAF NEAF SEAF WSAF ESAF MDG RAR WSB ESB RFE WCA ECA TIB EAS ARP SAS SEA NAU CAU EAU SAU NZ EAN WAN".split()
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); NL = rnNSE._NLON
land = np.flatnonzero(allc >= 0); cells = land[::3]; codes = allc[cells]
lat = np.repeat(np.asarray(rnNSE._LATS), NL)[cells]; lon = np.tile(np.arange(NL) * 1.25, len(rnNSE._LATS))[cells]
cosw = np.cos(np.deg2rad(lat)); R = np.unique(codes)
W = np.stack([(codes == r) * cosw for r in R])
t = np.arange(86); tc = (t - t.mean()) / np.sqrt(((t - t.mean()) ** 2).sum())
X = np.vander((t - 42.5) / 43, 4); H = X @ np.linalg.pinv(X)
def pairmean(x, valid):           # x: (15, n) -> (15, nR) region means over valid cells, nan where none
    num = np.einsum("rn,in->ir", W, np.where(valid, x, 0)); den = np.einsum("rn,in->ir", W, valid.astype(float))
    return np.where(den > 0, num / np.maximum(den, 1e-12), np.nan)
def nnse(mse, var): r2 = 1 - mse / np.maximum(var, 1e-6); return r2 / (2 - r2)
out = {}
for key, d in (("ssp370", "v23a"), ("ssp126", "v23b"), ("ssp585", "v19c")):
    T = np.load(f"cache/{d}/loso_{key}_truth.npy").astype(np.float64); P = np.load(f"cache/{d}/loso_{key}_pred.npy").astype(np.float64)
    T = T.transpose(1, 0, 2); P = P.transpose(1, 0, 2)      # (15, 86, n)
    var = T.var(1); valid = var > 1e-6; v = np.maximum(var, 1e-6); e = P - T
    mse = (e ** 2).mean(1); off = e.mean(1) ** 2; lin = np.einsum("t,itn->in", tc, e - e.mean(1, keepdims=True)) ** 2 / 86
    ev = np.einsum("st,itn->isn", H, T); s2 = ((T - ev) ** 2).mean(1) * 86 / 82
    eo = e - e.mean(1, keepdims=True)
    # sign of the offset relative to truth sd (for the cluster table)
    z = e.mean(1) / np.sqrt(v)
    out[key] = dict(score=pairmean(nnse(mse, var), valid), off=pairmean(off / v, valid), lin=pairmean(lin / v, valid),
                    rest=pairmean((mse - off - lin) / v, valid), nooff=pairmean(nnse((eo ** 2).mean(1), var), valid),
                    ceil=pairmean(nnse(s2, var), valid), z=pairmean(z, valid), ncell=np.einsum("rn,in->ir", (W > 0).astype(float), valid.astype(float)),
                    # predicted vs truth trend (linear slope per 86 yr, in truth sd), region mean
                    ptr=pairmean(np.einsum("t,itn->in", tc, P) * 85 / np.sqrt(((t - t.mean()) ** 2).sum()) / np.sqrt(v), valid),
                    ttr=pairmean(np.einsum("t,itn->in", tc, T) * 85 / np.sqrt(((t - t.mean()) ** 2).sum()) / np.sqrt(v), valid))
np.savez("cache/d11a_pairs.npz", **{f"{k}_{n}": a for k, dct in out.items() for n, a in dct.items()}, R=R)
K = list(out)
print("total score check:", " ".join(f"{k} {np.nanmean(np.nanmean(out[k]['score'], 1)):.5f}" for k in K))
print("\n(1) per index: score | loss in negative pairs (total-score units = sum neg / nR_i / 15) | #neg pairs, per hold-out")
for i, c in enumerate(COLS):
    s = []
    for k in K:
        sc = out[k]["score"][i]; ok = ~np.isnan(sc); nR = ok.sum(); neg = ok & (sc < 0)
        s.append(f"{np.nanmean(sc):+.3f} {sc[neg].sum() / nR / 15:+.5f} {neg.sum():2d}/{nR}")
    print(f"{c:7s} " + " | ".join(s))
tot = [sum(np.nansum(np.where(out[k]["score"][i] < 0, out[k]["score"][i], 0)) / (~np.isnan(out[k]["score"][i])).sum() / 15 for i in range(15)) for k in K]
print("all indices, loss in negative pairs:", " ".join(f"{k} {x:+.5f}" for k, x in zip(K, tot)))
print("  of which temperature (9):", " ".join(f"{k} {sum(np.nansum(np.where(out[k]['score'][i] < 0, out[k]['score'][i], 0)) / (~np.isnan(out[k]['score'][i])).sum() / 15 for i in range(9)):+.5f}" for k in K))
S = np.stack([out[k]["score"] for k in K])               # (3, 15, nR)
rob = np.all(S < 0, 0); one = (S < 0).sum(0) == 1
print(f"\npairs negative on all 3: {rob.sum()}, on exactly 1: {one.sum()}, on 2: {((S < 0).sum(0) == 2).sum()}, scored pairs {(~np.isnan(S[0])).sum()}")
# chance expectation if signs were independent with each hold-out's negative rate
pr = [(S[j] < 0)[~np.isnan(S[j])].mean() for j in range(3)]
print("negative rate per hold-out:", [f"{p:.3f}" for p in pr], "independent-chance expectation of all-3:", f"{np.prod(pr) * (~np.isnan(S[0])).sum():.1f}")
print("\n(2) robust negatives (all 3 hold-outs): index region | score 370/126/585 | offset, trend, rest (share of var) avg | score w/o offset avg | cubic ceiling avg | z(offset) 370/126/585 | cells")
rows = []
for i, r in zip(*np.nonzero(rob)):
    a = lambda n: np.mean([out[k][n][i, r] for k in K])
    rows.append((a("score"), i, r))
for sc, i, r in sorted(rows):
    print(f"{COLS[i]:7s} {AR6[R[r]] if R[r] < len(AR6) else R[r]:5s} | " + "/".join(f"{out[k]['score'][i, r]:+.3f}" for k in K)
          + f" | {np.mean([out[k]['off'][i, r] for k in K]):.3f} {np.mean([out[k]['lin'][i, r] for k in K]):.3f} {np.mean([out[k]['rest'][i, r] for k in K]):.3f}"
          + f" | {np.mean([out[k]['nooff'][i, r] for k in K]):+.3f} | {np.mean([out[k]['ceil'][i, r] for k in K]):+.3f} | "
          + "/".join(f"{out[k]['z'][i, r]:+.2f}" for k in K) + f" | {int(out['ssp370']['ncell'][i, r])}")
print("\nrobust-negative loss (total-score units) per hold-out:",
      " ".join(f"{k} {sum(out[k]['score'][i, r] / (~np.isnan(out[k]['score'][i])).sum() for i, r in zip(*np.nonzero(rob))) / 15:+.5f}" for k in K))
print("same pairs, oracle offset removed (bound, not a method):",
      " ".join(f"{k} {sum((out[k]['nooff'][i, r] - out[k]['score'][i, r]) / (~np.isnan(out[k]['score'][i])).sum() for i, r in zip(*np.nonzero(rob))) / 15:+.5f}" for k in K))
print("same pairs at the cubic ceiling (gain to ceiling):",
      " ".join(f"{k} {sum((out[k]['ceil'][i, r] - out[k]['score'][i, r]) / (~np.isnan(out[k]['score'][i])).sum() for i, r in zip(*np.nonzero(rob))) / 15:+.5f}" for k in K))
print("\nregion centroid check:", " ".join(f"{AR6[c] if c < len(AR6) else c}:{lat[codes == c].mean():+.0f},{lon[codes == c].mean():.0f}" for c in R[:46:5]))
