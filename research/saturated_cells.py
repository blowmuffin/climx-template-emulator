"""Diagnostic only (nothing a submission reads): saturated cells of the count indices on the native hold-outs.
Part 1: prediction against a flat saturated series (365, 364 in 2100) by band of the predicted mean dip.
Part 2: calibration of the predicted dips against the truth. Arrays: cache/v12a, cache/v12b (86, 15, cells)."""
import numpy as np
N=["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
def f(p,t):
    v=((t-t.mean(0))**2).sum(0); ok=v/86>1e-6; r=1-((p-t)**2).sum(0)/np.maximum(v,1e-30); return np.where(ok,r/(2-r),np.nan), ok
ref=np.full((86,1),365.); ref[85]=364
edges=[0,1e-6,0.02,0.05,0.1,0.2,0.5,1,2,5]
for d,s in (("cache/v12a","ssp370"),("cache/v12b","ssp126")):
    P=np.load(f"{d}/loso_{s}_pred.npy").astype(np.float64); T=np.load(f"{d}/loso_{s}_truth.npy").astype(np.float64)
    for i in (8,2,3,4,5):
        p,t=P[:,i],T[:,i]
        dev=(ref-p).mean(0)                       # predicted mean dip per year
        g,ok=f(p,t); gr,_=f(np.broadcast_to(ref,p.shape),t)
        nv=ok.sum(); out=[]; tot=0
        for a,b in zip(edges[:-1],edges[1:]):
            m=(dev>=a)&(dev<b)
            nvalid=(m&ok).sum()
            if m.sum()==0: continue
            ga=np.nansum(g[m]); gb=np.nansum(gr[m])
            out.append(f"[{a:g},{b:g}) n={m.sum()} valid={nvalid} pred {ga/max(nvalid,1):6.3f} flat {gb/max(nvalid,1):6.3f} d={ (gb-ga)/nv:+.4f}")
            if a>0 and gb>ga: tot+=(gb-ga)/nv
        print(s,N[i],"valid",nv,"| index gain if flat used where better by band:",round(tot,4)); [print("    ",o) for o in out]

# ---- part 2: calibration
N=["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL"]
ref=np.full((86,1),365.); ref[85]=364
edges=[1e-6,0.02,0.05,0.1,0.2,0.5,1,2,5,15]
for d,s in (("cache/v12a","ssp370"),("cache/v12b","ssp126")):
    P=np.load(f"{d}/loso_{s}_pred.npy").astype(np.float64); T=np.load(f"{d}/loso_{s}_truth.npy").astype(np.float64)
    for i in (8,4,2):
        p,t=P[:,i],T[:,i]
        dp=(ref-p).mean(0); dt=(ref-t).mean(0)
        print(s,N[i],"band of predicted mean dip: n | pred mean dip | truth mean dip | truth median dip | share of truth cells with zero dip in all years | truth events/yr (dip>0) | truth mean dip size per event")
        for a,b in zip(edges[:-1],edges[1:]):
            m=(dp>=a)&(dp<b)
            if m.sum()<5: continue
            ev=((ref-t[:,m])>0)
            print(f"   [{a:g},{b:g}) n={m.sum():4d} | {dp[m].mean():6.3f} | {dt[m].mean():6.3f} | {np.median(dt[m]):6.3f} | {(dt[m]==0).mean():.2f} | {ev.mean():.4f} | {(ref-t[:,m])[ev].mean() if ev.any() else 0:6.1f}")
