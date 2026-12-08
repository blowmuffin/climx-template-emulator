"""Diagnostic only: cells whose truth sits at one value in most years (near-saturated count indices).
How much score is there, and what would a perfect expected-value prediction get? Native hold-out arrays, stride 3."""
import numpy as np
from scipy.ndimage import uniform_filter1d
N=["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
def q(p,t,v): r=1-((p-t)**2).sum(0)/v; return r/(2-r)
for k,s in (("v6a","ssp370"),("v6b","ssp126")):
    P=np.load(f"cache/{k}/loso_{s}_pred.npy").astype(np.float64); T=np.load(f"cache/{k}/loso_{s}_truth.npy").astype(np.float64)
    print(s); print("idx  class        n  share | pred  unbias  smooth-truth  mode+dip | mean |pred-truth| bias (days) | truth years off mode")
    for i in (2,3,4,5,8):
        p,t=P[:,i],T[:,i]; v=((t-t.mean(0))**2).sum(0); ok=v/86>1e-6
        mode=np.round(np.median(t[:85],0)); frac=(t[:85]==mode).mean(0)
        cal=ok&(frac==1)&(t[85]==mode-1)
        top=mode>=364.5
        for name,m in (("sat>=95%",ok&~cal&top&(frac>=0.95)),("sat 70-95%",ok&~cal&top&(frac>=0.7)&(frac<0.95)),("sat 30-70%",ok&top&(frac>=0.3)&(frac<0.7)),("cal exact",cal),("all valid",ok)):
            if m.sum()<5: continue
            pp,tt,vv=p[:,m],t[:,m],v[m]
            sm=uniform_filter1d(tt[:85],21,axis=0,mode="nearest"); sm=np.concatenate([sm,sm[-1:]-1])   # smooth truth, with the 2100 dip
            md=np.concatenate([np.repeat(mode[m][None],85,0),mode[m][None]-1])
            print("%-4s %-11s %5d %5.2f | %5.2f %6.2f %8.2f %10.2f | %6.2f | %5.1f"%(N[i],name,m.sum(),m.sum()/ok.sum(),q(pp,tt,vv).mean(),q(pp-pp.mean(0)+tt.mean(0),tt,vv).mean(),q(sm,tt,vv).mean(),q(md,tt,vv).mean(),np.abs(pp.mean(0)-tt.mean(0)).mean(),(tt[:85]!=mode[m]).sum(0).mean()))
