"""Diagnostic only: region x index nNSE of the native hold-out arrays (stride 3), official region weighting."""
import sys, numpy as np
sys.path.insert(0, "external/ClimX"); import rnNSE
N=["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
allc=np.concatenate([np.full(n,c) for c,n in rnNSE._MASK_RLE]); vals,cnt=np.unique(allc,return_counts=True)
bg=-1
land=np.flatnonzero(allc!=bg); assert len(land)==27871,(len(land),vals[:5],cnt[:5])
cells=np.arange(27871)[::3]; code=allc[land][cells]; lat=np.repeat(np.asarray(rnNSE._LATS),288)[land][cells]; cw=np.cos(np.deg2rad(lat))
regs=np.unique(code)
out={}
for k,s in (("v6a","ssp370"),("v6b","ssp126")):
    P=np.load(f"cache/{k}/loso_{s}_pred.npy").astype(np.float64); T=np.load(f"cache/{k}/loso_{s}_truth.npy").astype(np.float64)
    M=np.full((len(regs),15),np.nan); U=M.copy()
    for i in range(15):
        p,t=P[:,i],T[:,i]; v=((t-t.mean(0))**2).sum(0); ok=v/86>1e-6
        def q(pp):
            r=1-((pp-t)**2).sum(0)/np.where(ok,v,1); return r/(2-r)
        a,b=q(p),q(p-p.mean(0)+t.mean(0))
        for j,r in enumerate(regs):
            m=(code==r)&ok
            if m.any(): M[j,i]=(a[m]*cw[m]).sum()/cw[m].sum(); U[j,i]=(b[m]*cw[m]).sum()/cw[m].sum()
    out[s]=(M,U)
    print(s,"total %.5f unbias %.5f"%(np.nanmean(np.nanmean(M,0)),np.nanmean(np.nanmean(U,0))))
    print("idx   "+" ".join("%6s"%n for n in N)); print("mean  "+" ".join("%6.3f"%x for x in np.nanmean(M,0)))
    print("unb-p "+" ".join("%6.3f"%x for x in (np.nanmean(U,0)-np.nanmean(M,0))))
    print("nvalid"+" ".join("%6d"%x for x in np.isfinite(M).sum(0)))
    print("reg  lat  n   mean  | per index")
    for j,r in enumerate(regs):
        m=code==r
        print("%3d %5.0f %4d %6.3f | "%(r,lat[m].mean(),m.sum(),np.nanmean(M[j]))+" ".join("%6.2f"%x for x in M[j]))
