"""Diagnostic only: hold-out nNSE per AR6 region (rows) and index (columns), native arrays (86, 15, every 3rd scored cell)."""
import sys; sys.path.insert(0, "external/ClimX")
import numpy as np, rnNSE
N=["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
m=np.concatenate([np.full(n,v) for v,n in rnNSE._MASK_RLE]); assert m.size==192*288
land=np.flatnonzero(m>=0); reg=m[land][::3]; lat=np.repeat(np.array(rnNSE._LATS),288)[land][::3]; w=np.cos(np.deg2rad(lat))
for d,s in (("cache/v12a","ssp370"),("cache/v12b","ssp126")):
    P=np.load(f"{d}/loso_{s}_pred.npy").astype(np.float64); T=np.load(f"{d}/loso_{s}_truth.npy").astype(np.float64)
    assert P.shape[2]==reg.size, (P.shape, reg.size)
    v=((T-T.mean(0))**2).sum(0); ok=v/86>1e-6; r=1-((P-T)**2).sum(0)/np.maximum(v,1e-30); g=r/(2-r)   # (15, cells)
    rows=[]
    for k in np.unique(reg):
        c=reg==k; row=[]
        for i in range(15):
            mm=c&ok[i]; row.append((g[i,mm]*w[mm]).sum()/w[mm].sum() if mm.any() else np.nan)
        rows.append((k,c.sum(),row))
    A=np.array([r_[2] for r_ in rows]); tot=np.nanmean(A,0)
    print(s,"region-weighted total",round(float(np.mean(tot)),5)); print("reg cells  mean | "+" ".join(f"{n:>6s}" for n in N))
    for k,n,row in sorted(rows,key=lambda x:np.nanmean(x[2])):
        print(f"{k:3d} {n:5d} {np.nanmean(row):6.3f} | "+" ".join(f"{x:6.3f}" for x in row))
    print("ALL       %6.3f | "%np.mean(tot)+" ".join(f"{x:6.3f}" for x in tot))
