"""Diagnostic only: effective number of independent template years behind the prediction, K nearest in warming level.
Levels: 5-yr running mean of the runs' annual GMST (close to the template level); SSP2-4.5 target approximated by
0.57*SSP1-2.6 + 0.43*SSP3-7.0 of the 21-yr smoothed series. N_eff(mean) = 1/sum(w^2) of the 86-year mean;
'per-year' = K; 'change' = N_eff of (mean 2071-2100 minus mean 2015-44)."""
import numpy as np
z=np.load("cache/annual.npz")
def rm(x,w): return np.convolve(np.pad(x,w//2,mode="edge"),np.ones(w)/w,"valid")
G={k:z["G_"+k] for k in ("hist","ssp126","ssp370","ssp585")}
def pool(keys,h0=1961):
    lv=[rm(G["hist"],5)[h0-1850:-1]]+[rm(np.concatenate([G["hist"][-5:],G[k]]),5)[5:-1] for k in keys]  # drop 364-day years
    return np.concatenate(lv)
def neff(target,lv,K):
    C=np.zeros((86,len(lv)))
    for i,g in enumerate(target): C[i,np.argsort(np.abs(lv-g))[:K]]=1/K
    w=C.mean(0); d=C[56:].mean(0)-C[:30].mean(0)
    return 1/(w*w).sum(), (C>0).any(0).sum(), 2/ (d*d).sum()
S={k:rm(np.concatenate([G["hist"],G[k]]),21)[165:] for k in ("ssp126","ssp370","ssp585")}
cases={"test ssp245 (approx)":(0.57*S["ssp126"]+0.43*S["ssp370"],pool(["ssp126","ssp370","ssp585"])),
       "hold ssp126":(S["ssp126"],pool(["ssp370","ssp585"])),"hold ssp370":(S["ssp370"],pool(["ssp126","ssp585"])),"hold ssp585":(S["ssp585"],pool(["ssp126","ssp370"]))}
print("case | pool years | K: N_eff of the 86-yr mean, distinct years used, N_eff-equivalent of the late-minus-early change")
for n,(t,lv) in cases.items():
    print("%-22s %4d | "%(n,len(lv))+"  ".join("K=%d: %5.1f %4d %5.1f"%(K,*neff(t,lv,K)) for K in (64,128,180,256)))
t,lv=cases["test ssp245 (approx)"]; print("test: target level range %.2f..%.2f, pool range %.2f..%.2f"%(t.min(),t.max(),lv.min(),lv.max()))
lv2=pool(["ssp126","ssp370","ssp585"],1850); print("test with hist from 1850: pool %d | "%len(lv2)+"  ".join("K=%d: %5.1f %4d %5.1f"%(K,*neff(t,lv2,K)) for K in (128,180,256)))
