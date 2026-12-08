"""Diagnostic only: distribution of per-cell nNSE on the native hold-out arrays; where is score lost in a few cells?"""
import numpy as np
N=["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
for k,s in (("v6a","ssp370"),("v6b","ssp126")):
    P=np.load(f"cache/{k}/loso_{s}_pred.npy").astype(np.float64); T=np.load(f"cache/{k}/loso_{s}_truth.npy").astype(np.float64)
    print(s); print("idx    cells  mean   | n<-0.2  loss   | calT  nnse_cal | lowvar(sd<1) n  mean | truth-sat-most n mean")
    for i,n in enumerate(N):
        p,t=P[:,i],T[:,i]; v=((t-t.mean(0))**2).sum(0); ok=v/86>1e-6
        r=1-((p-t)**2).sum(0)/np.where(ok,v,1); q=r/(2-r); q=np.where(ok,q,np.nan)
        m=np.nanmean(q); bad=(q<-0.2)
        cal=ok&(t[:85]==t[0]).all(0)&(t[85]==t[0]-1)
        low=ok&(t.std(0)<1)&~cal
        mode=np.median(t,0); most=ok&~cal&((t==mode).mean(0)>0.7)
        f=lambda mk: (int(mk.sum()), np.nanmean(q[mk]) if mk.any() else np.nan)
        print("%-6s %5d %6.3f | %5d %7.4f | %5d %6.3f | %5d %6.3f | %5d %6.3f"%(n,ok.sum(),m,bad.sum(),np.nansum(np.where(bad,q,0))/ok.sum(),*f(cal),*f(low),*f(most)))
