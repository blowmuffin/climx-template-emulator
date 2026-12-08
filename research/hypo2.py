"""Diagnostic only: polar regions, frost/ice days. Is the predicted change too large where the surface is capped at melting?"""
import sys, numpy as np
sys.path.insert(0,"external/ClimX"); import rnNSE
N=["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
allc=np.concatenate([np.full(n,c) for c,n in rnNSE._MASK_RLE]); land=np.flatnonzero(allc!=-1)
code=allc[land][::3]
for k,s in (("v6a","ssp370"),("v6b","ssp126")):
    P=np.load(f"cache/{k}/loso_{s}_pred.npy").astype(np.float64); T=np.load(f"cache/{k}/loso_{s}_truth.npy").astype(np.float64)
    print(s,"reg idx  ncal nvar  nNSE(var cells) | truth mean 2015-44 / 2071-2100 | pred same | slope | cells nNSE<0")
    for r in (44,45,0,28,16,2):
        for i in (4,5,0,2):
            p,t=P[:,i][:,code==r],T[:,i][:,code==r]; v=((t-t.mean(0))**2).sum(0); ok=v/86>1e-6
            cal=ok&(t[:85]==t[0]).all(0); m=ok&~cal
            if m.sum()<3: continue
            pc=p-p.mean(0); tc=t-t.mean(0); R=1-((p-t)**2).sum(0)/np.where(ok,v,1); q=R/(2-R)
            a=(pc*tc)[:,m].sum()/(pc*pc)[:,m].sum()
            print("%3d %-5s %4d %4d  %6.3f | %7.2f %7.2f | %7.2f %7.2f | %5.2f | %4d"%(r,N[i],cal.sum(),m.sum(),q[m].mean(),t[:30][:,m].mean(),t[56:][:,m].mean(),p[:30][:,m].mean(),p[56:][:,m].mean(),a,(q[m]<0).sum()))
