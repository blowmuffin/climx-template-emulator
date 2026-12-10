"""Diagnostic only: how much of the hold-out score depends on the year-to-year shape of the predicted series.
Region-weighted; each index's prediction is replaced per cell by (a) its own 86-year mean, (b) its own linear fit in time,
(c) its own quadratic fit, (d) an 11-year running mean, (e) mean + 0.5 x anomaly. Year 2100 keeps its predicted offset to 2099
for the fits (the 364-day year). Index-level, enters no file."""
import sys; sys.path.insert(0, "external/ClimX")
import numpy as np, rnNSE
from scipy.ndimage import uniform_filter1d
N=["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
m=np.concatenate([np.full(n,v) for v,n in rnNSE._MASK_RLE])
land=np.flatnonzero(m>=0); reg=m[land][::3]; lat=np.repeat(np.array(rnNSE._LATS),288)[land][::3]; w=np.cos(np.deg2rad(lat))
M=np.stack([(reg==k)*w for k in np.unique(reg)])
def sc(p,t):
    v=((t-t.mean(0))**2).sum(0); ok=v/86>1e-6; r=1-((p-t)**2).sum(0)/np.maximum(v,1e-30); g=np.where(ok,r/(2-r),0.0)
    num=M@g; den=M@ok.astype(float); has=den>0; return (num[has]/den[has]).mean()
y=np.arange(86.)-42.5
def fit(p,deg):
    X=np.stack([y**k for k in range(deg+1)],1); q=X@np.linalg.lstsq(X[:85],p[:85],rcond=None)[0]
    q[85]+= (p[85]-p[84]) - (q[85]-q[84]); return q
for d,s in (("cache/v13a","ssp370"),("cache/v13b","ssp126")):
    P=np.load(f"{d}/loso_{s}_pred.npy").astype(np.float64); T=np.load(f"{d}/loso_{s}_truth.npy").astype(np.float64)
    print(s,"index  base | mean-only  linear  quadratic  run11  half-anomaly   (change of the index score)"); tot=np.zeros(5)
    for i in range(15):
        p,t=P[:,i],T[:,i]; b=sc(p,t)
        alts=[np.broadcast_to(p.mean(0),p.shape), fit(p,1), fit(p,2), uniform_filter1d(p,11,axis=0,mode="nearest"), p.mean(0)+0.5*(p-p.mean(0))]
        ds=[sc(a,t)-b for a in alts]; tot+=ds
        print(f"{N[i]:6s} {b:6.3f} | "+" ".join(f"{x:+8.4f}" for x in ds))
    print("total change     | "+" ".join(f"{x:+8.4f}" for x in tot/15))
