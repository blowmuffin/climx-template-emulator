"""Pass 11a: are the robust-negative pairs a fixable bias (same-sign offset on all hold-outs, spurious trend) or realization noise
(offset sign flips, pred trend ~ truth trend)? Reads cache/d11a_pairs.npz from d11a_neg.py."""
import numpy as np
COLS = ["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
AR6 = "GIC NWN NEN WNA CNA ENA NCA SCA CAR NWS NSA NES SAM SWS SES SSA NEU WCE EEU MED SAH WAF CAF NEAF SEAF WSAF ESAF MDG RAR WSB ESB RFE WCA ECA TIB EAS ARP SAS SEA NAU CAU EAU SAU NZ EAN WAN".split()
d = np.load("cache/d11a_pairs.npz"); K = ["ssp370", "ssp126", "ssp585"]; g = lambda n: np.stack([d[f"{k}_{n}"] for k in K])
S, Z, C, PT, TT, OFF = g("score"), g("z"), g("ceil"), g("ptr"), g("ttr"), g("off")
nR = (~np.isnan(S)).sum(2)                       # (3,15)
ok = ~np.isnan(S).any(0); rob = ok & np.all(S < 0, 0)
same = np.all(Z > 0, 0) | np.all(Z < 0, 0)
print(f"robust negatives {rob.sum()}; same-sign offset on all 3: {(rob & same).sum()} (chance 1/4 -> {rob.sum()/4:.0f})")
print("correlation of pair offset z between hold-outs (all scored pairs, rain / temperature):")
for nm, sl in (("rain", slice(9, 15)), ("temp", slice(0, 9))):
    z = Z[:, sl][:, ok[sl]]; print(f"  {nm}: 370-126 {np.corrcoef(z[0], z[1])[0,1]:+.2f} 370-585 {np.corrcoef(z[0], z[2])[0,1]:+.2f} 126-585 {np.corrcoef(z[1], z[2])[0,1]:+.2f}; mean z over hold-outs, rms {np.sqrt((z.mean(0)**2).mean()):.3f} vs per-hold-out rms {np.sqrt((z**2).mean()):.3f}")
# excess below the cubic ceiling in robust pairs, by cluster, total-score units
def units(x, i, j): return x / nR[j, i] / 15
cl = {"Australia rain (NAU CAU EAU SAU)": lambda i, r: i >= 9 and AR6[d['R'][r]] in ("NAU", "CAU", "EAU", "SAU"),
      "other rain": lambda i, r: i >= 9 and AR6[d['R'][r]] not in ("NAU", "CAU", "EAU", "SAU"),
      "CSDI": lambda i, r: COLS[i] == "CSDI", "other temperature": lambda i, r: i < 9 and COLS[i] != "CSDI"}
print("\nrobust pairs by cluster: n | loss below zero 370/126/585 | gap to cubic ceiling 370/126/585 | same-sign offsets")
for nm, f in cl.items():
    sel = [(i, r) for i, r in zip(*np.nonzero(rob)) if f(i, r)]
    if not sel: continue
    loss = [sum(units(S[j, i, r], i, j) for i, r in sel) for j in range(3)]
    gap = [sum(units(C[j, i, r] - S[j, i, r], i, j) for i, r in sel) for j in range(3)]
    print(f"{nm:34s} {len(sel):3d} | " + "/".join(f"{x:+.5f}" for x in loss) + " | " + "/".join(f"{x:+.5f}" for x in gap) + f" | {sum(same[i, r] for i, r in sel)}")
print("\ngap to ceiling summed over ALL pairs with score < ceiling, rain indices (for scale):",
      "/".join(f"{sum(units(max(C[j,i,r]-S[j,i,r],0), i, j) for i in range(9,15) for r in range(S.shape[2]) if ok[i,r]):+.5f}" for j in range(3)))
print("\ntrend (86-yr change in truth sd), robust rain pairs: mean |pred| vs |truth|, corr(pred, truth) per hold-out")
sel = [(i, r) for i, r in zip(*np.nonzero(rob)) if i >= 9]
for j, k in enumerate(K):
    p = np.array([PT[j, i, r] for i, r in sel]); t = np.array([TT[j, i, r] for i, r in sel])
    print(f"  {k}: |pred| {np.abs(p).mean():.3f} |truth| {np.abs(t).mean():.3f} corr {np.corrcoef(p, t)[0,1]:+.2f}; same-sign pred trend on all 3 hold-outs:", end="")
print(" ", sum((np.all(PT[:, i, r] > 0) or np.all(PT[:, i, r] < 0)) for i, r in sel), "of", len(sel))
print("\nper-index pred vs truth 86-yr change (truth sd), region mean over all pairs, 370/126/585:")
for i, c in enumerate(COLS):
    print(f"  {c:7s} pred " + "/".join(f"{np.nanmean(PT[j, i]):+.2f}" for j in range(3)) + "  truth " + "/".join(f"{np.nanmean(TT[j, i]):+.2f}" for j in range(3)))
