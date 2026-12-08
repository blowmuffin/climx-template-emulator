"""Diagnostic only: is the truth's year-to-year noise white? Variance ratio of block means of the truth index series
(residual about a quadratic in time): VR(m) = m * var(block means) / var(residual). White noise gives about 1 (a bit less after detrending)."""
import numpy as np
N=["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
y=np.arange(86.)-42.5; X=np.stack([np.ones(86),y,y*y],1)
for k,s in (("v6a","ssp370"),("v6b","ssp126")):
    T=np.load(f"cache/{k}/loso_{s}_truth.npy").astype(np.float64)
    print(s,"VR for blocks of 5 / 10 / 20 years, and lag-1 autocorrelation (median over cells)")
    for i,n in enumerate(N):
        t=T[:,i]; r=t-X@np.linalg.lstsq(X,t,rcond=None)[0]; v=r.var(0); ok=v>0.05*np.median(v[v>0])
        r=r[:,ok]; v=v[ok]; out=[]
        for m in (5,10,20):
            nb=86//m; b=r[:nb*m].reshape(nb,m,-1).mean(1); out.append(np.median(m*(b*b).mean(0)/v))
        ac=np.median((r[1:]*r[:-1]).mean(0)/v)
        print("%-7s %5.2f %5.2f %5.2f  %+5.2f"%(n,*out,ac))
