"""Diagnostic only: is the per-cell mean offset of the native hold-outs noise or bias?
z2 = n * (window-mean pred - window-mean truth)^2 / s2, s2 = truth variance about its linear trend in the window.
Pure sampling noise gives mean z2 = 1 + n/N_pool (about 1.2-1.5); larger = systematic bias."""
import numpy as np
N=["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
W=[(0,30),(28,58),(56,86),(0,86)]
for k,s in (("v6a","ssp370"),("v6b","ssp126")):
    P=np.load(f"cache/{k}/loso_{s}_pred.npy").astype(np.float64); T=np.load(f"cache/{k}/loso_{s}_truth.npy").astype(np.float64)
    print(s,"  mean z2 (trimmed 1%) | median z2 | mean signed offset/s  per window 2015-44, 2043-72, 2071-2100, all")
    for i,n in enumerate(N):
        row=[]
        for a,b in W:
            p,t=P[a:b,i],T[a:b,i]; m=b-a; x=np.arange(m)-(m-1)/2
            sl=(x[:,None]*(t-t.mean(0))).sum(0)/(x*x).sum(); r=t-t.mean(0)-x[:,None]*sl
            s2=(r*r).sum(0)/(m-2); ok=s2>0.05*np.median(s2[s2>0]) if (s2>0).any() else s2>0
            d=(p.mean(0)-t.mean(0))[ok]; z2=m*d*d/s2[ok]; z2t=np.sort(z2)[:int(len(z2)*0.99)]
            row.append((z2t.mean(),np.median(z2),(d/np.sqrt(s2[ok])).mean()))
        print("%-7s"%n+" ".join("%5.2f"%r[0] for r in row)+" | "+" ".join("%5.2f"%r[1] for r in row)+" | "+" ".join("%+5.2f"%r[2] for r in row))
