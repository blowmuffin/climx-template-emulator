"""Idea session 12-14 22:25: shares of 1961 (A, v27x0), 1850 (B, v28x), tilt (C, v27x1) on saved native arrays.
Weighted average of member means = mixture with member counts in that ratio, exact only if each part keeps its own count;
shares other than 1/2 are an approximation (the smaller part would have fewer members). Rule: rule.txt."""
import sys, numpy as np
sys.path.insert(0, "research"); sys.argv = ["x"]
exec(open("research/d14_mix_score.py").read().split("yr = np.arange")[0])
mixes = {"A.5B.5": (.5,.5,0), "A.67B.33": (2/3,1/3,0), "A.33B.67": (1/3,2/3,0), "A.25B.75": (.25,.75,0), "B": (0,1,0),
         "A.33B.33C.33": (1/3,1/3,1/3), "B.5C.5": (0,.5,.5), "A.5C.5": (.5,0,.5)}
tot = {k: 0.0 for k in mixes}; per = {k: [] for k in mixes}
for key, h in (("ssp370","a"),("ssp126","c"),("ssp585","b")):
    T = np.load(f"cache/v27{h}0/loso_{key}_truth.npy").astype(np.float64)
    A = np.load(f"cache/v27{h}0/loso_{key}_pred.npy").astype(np.float64)
    B = np.load(f"cache/v28{h}/loso_{key}_pred.npy").astype(np.float64)
    C = np.load(f"cache/v27{h}1/loso_{key}_pred.npy").astype(np.float64)
    a = sc(T, A)
    for k,(wa,wb,wc) in mixes.items():
        x = sc(T, wa*A+wb*B+wc*C) - a; tot[k] += x; per[k].append(x)
for k in mixes: print(f"{k:14s} 370 {per[k][0]:+.5f} 126 {per[k][1]:+.5f} 585 {per[k][2]:+.5f} sum {tot[k]:+.5f}")
