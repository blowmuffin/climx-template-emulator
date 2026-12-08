"""Diagnostic only: where the native hold-out score is lost. Uses loso_<s>_pred/truth.npy (86,15,cells)."""
import sys, numpy as np
from scipy.ndimage import uniform_filter1d
N=["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
def nnse(p,t):
    v=((t-t.mean(0))**2).sum(0); ok=v/len(t)>1e-6
    r=1-((p-t)**2).sum(0)[ok]/v[ok]; return (r/(2-r)).mean()
for k,s in (("v6a","ssp370"),("v6b","ssp126")):
    P=np.load(f"cache/{k}/loso_{s}_pred.npy").astype(np.float64); T=np.load(f"cache/{k}/loso_{s}_truth.npy").astype(np.float64)
    y=np.arange(86.)-42.5
    rows={}
    for i,n in enumerate(N):
        p,t=P[:,i],T[:,i]
        pc=p-p.mean(0); tc=t-t.mean(0)
        a=(pc*tc).sum(0)/np.maximum((pc*pc).sum(0),1e-12)
        ps=uniform_filter1d(p,11,axis=0,mode="nearest")
        X=np.stack([np.ones(86),y,y*y],1); poly=X@np.linalg.lstsq(X,t,rcond=None)[0]
        rows[n]=[nnse(p,t), nnse(pc+t.mean(0),t), nnse(a*pc+t.mean(0),t), nnse(np.clip(a,0,None)*0+0.8*pc+t.mean(0),t), nnse(ps,t), nnse(uniform_filter1d(t,21,axis=0,mode="nearest"),t), nnse(poly,t)]
    A=np.array(list(rows.values()))
    print(s,"cells",P.shape[2]); print("%-7s %7s %7s %7s %7s %7s | %7s %7s"%("idx","pred","unbias","optscl","x0.8unb","smooth11","orc_rm21","orc_poly2"))
    for n,r in rows.items(): print("%-7s "%n+" ".join("%7.3f"%v for v in r[:5])+" | "+" ".join("%7.3f"%v for v in r[5:]))
    print("%-7s "%"MEAN"+" ".join("%7.3f"%v for v in A.mean(0)[:5])+" | "+" ".join("%7.3f"%v for v in A.mean(0)[5:]))
