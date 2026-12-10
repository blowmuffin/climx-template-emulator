"""Diagnostic only: region-index entries of the score that rest on few scored cells (every 3rd cell of the hold-out arrays).
For each index with a zero bound: entries with at most 30 scored cells; their score, and the score with cells whose predicted
86-year mean is below tau set to flat zero. Index-level, enters no file."""
import sys; sys.path.insert(0, "external/ClimX")
import numpy as np, rnNSE
N=["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
m=np.concatenate([np.full(n,v) for v,n in rnNSE._MASK_RLE])
land=np.flatnonzero(m>=0); reg=m[land][::3]; lat=np.repeat(np.array(rnNSE._LATS),288)[land][::3]; w=np.cos(np.deg2rad(lat))
R=np.unique(reg)
def cellg(p,t):
    v=((t-t.mean(0))**2).sum(0); ok=v/86>1e-6; r=1-((p-t)**2).sum(0)/np.maximum(v,1e-30); return np.where(ok,r/(2-r),0.0),ok
for d,s in (("cache/v13a","ssp370"),("cache/v13b","ssp126")):
    P=np.load(f"{d}/loso_{s}_pred.npy").astype(np.float64); T=np.load(f"{d}/loso_{s}_truth.npy").astype(np.float64)
    print("=====",s); tot={0.2:0.0,0.5:0.0,1.0:0.0}
    for i in (2,3,4,5,7,8,13):
        p,t=P[:,i],T[:,i]; g,ok=cellg(p,t); nreg=sum((ok&(reg==k)).any() for k in R)
        alt={}
        for tau in tot:
            q=p.copy(); q[:,p.mean(0)<tau]=0.0; alt[tau]=cellg(q,t)[0]
        for k in R:
            c=(reg==k)&ok; n=c.sum()
            if n==0 or n>30: continue
            e=(g[c]*w[c]).sum()/w[c].sum(); pa=((reg==k)&(p.mean(0)>1.0)).sum()
            row=[(alt[tau][c]*w[c]).sum()/w[c].sum() for tau in tot]
            for tau,x in zip(tot,row): tot[tau]+=(x-e)/nreg/15
            print(f"{N[i]:5s} region {k:2d}: scored cells {n:3d} of {(reg==k).sum():4d} | cells with predicted mean > 1: {pa:4d} | entry {e:7.3f} | flat zero below 0.2 / 0.5 / 1: "+" ".join(f"{x:7.3f}" for x in row))
    print("total score change from the thin entries, tau 0.2 / 0.5 / 1:"," ".join(f"{v:+.5f}" for v in tot.values()))
