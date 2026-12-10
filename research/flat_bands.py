"""Diagnostic only: region-weighted hold-out score when cells whose PREDICTED 86-year mean lies within tau of a bound
(0 at the low end; 365 with 364 in 2100 at the high end) are replaced by the flat bound. Index-level, enters no file."""
import sys; sys.path.insert(0, "external/ClimX")
import numpy as np, rnNSE
N=["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
m=np.concatenate([np.full(n,v) for v,n in rnNSE._MASK_RLE])
land=np.flatnonzero(m>=0); reg=m[land][::3]; lat=np.repeat(np.array(rnNSE._LATS),288)[land][::3]; w=np.cos(np.deg2rad(lat))
R=np.unique(reg); M=np.stack([(reg==k)*w for k in R])                       # (regions, cells)
def idx_score(p,t):
    v=((t-t.mean(0))**2).sum(0); ok=v/86>1e-6; r=1-((p-t)**2).sum(0)/np.maximum(v,1e-30); g=np.where(ok,r/(2-r),0.0)
    num=M@g; den=M@ok.astype(float); has=den>0
    return (num[has]/den[has]).mean()
hi=np.full((86,1),365.); hi[85]=364
taus=[0.02,0.05,0.1,0.2,0.5,1,2]
for d,s in (("cache/v12a","ssp370"),("cache/v12b","ssp126")):
    P=np.load(f"{d}/loso_{s}_pred.npy").astype(np.float64); T=np.load(f"{d}/loso_{s}_truth.npy").astype(np.float64)
    base=[idx_score(P[:,i],T[:,i]) for i in range(15)]
    print(s,"base total %.5f"%np.mean(base)); print("index end  base   | change of the index score for tau = "+" ".join(f"{t:>7g}" for t in taus)+" | cells within tau=0.1")
    for i,ends in ((2,"lh"),(3,"lh"),(4,"lh"),(5,"lh"),(8,"lh"),(6,"l"),(7,"l"),(10,"h")):
        p,t=P[:,i],T[:,i]
        for e in ends:
            row=[]
            for tau in taus:
                q=p.copy()
                if e=="l": sel=p.mean(0)<tau; q[:,sel]=0.0
                else: sel=(hi-p).mean(0)<tau; q[:,sel]=np.broadcast_to(hi,p.shape)[:,sel]
                row.append(idx_score(q,t)-base[i])
            n01=((p.mean(0)<0.1) if e=="l" else ((hi-p).mean(0)<0.1)).sum()
            print(f"{N[i]:5s} {'low ' if e=='l' else 'high'} {base[i]:6.3f} | "+" ".join(f"{x:+7.4f}" for x in row)+f" | {n01}")
