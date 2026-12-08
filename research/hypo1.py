"""Diagnostic only (native hold-out arrays, stride 3): four hypotheses.
H1 amplitude: pooled slope of truth on prediction anomalies (1 = right size of the predicted change).
H3 where in time the squared error sits: share of error per 3 periods against share of truth variance.
H5 edge years: mean standardized error in 2015, 2016, 2099, 2100.
H7 common year signal: land-mean standardized error per year, correlation between the two hold-outs."""
import numpy as np
N=["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
E={}
for k,s in (("v6a","ssp370"),("v6b","ssp126")):
    P=np.load(f"cache/{k}/loso_{s}_pred.npy").astype(np.float64); T=np.load(f"cache/{k}/loso_{s}_truth.npy").astype(np.float64)
    print(s); print("idx      H1slope  H1slope_trend | err share 15-44 45-72 73-00 (truth var share) | z 2015  2016  2099  2100")
    E[s]=[]
    for i,n in enumerate(N):
        p,t=P[:,i],T[:,i]; pc=p-p.mean(0); tc=t-t.mean(0); v=(tc*tc).sum(0); ok=v/86>1e-6
        cal=(t[:85]==t[0]).all(0)
        m=ok&~cal
        a=(pc*tc)[:,m].sum()/(pc*pc)[:,m].sum()
        y=np.arange(86.)-42.5; bp=(y[:,None]*pc).sum(0)/(y*y).sum(); bt=(y[:,None]*tc).sum(0)/(y*y).sum()
        sd=np.sqrt(v/86); w=m&(sd>0)
        a2=((bp*bt)/sd**2)[w].sum()/((bp*bp)/sd**2)[w].sum()
        e=((p-t)-(p-t).mean(0))/np.where(w,sd,1); e=e[:,w]; tt=(tc/np.where(w,sd,1))[:,w]
        sh=[(e[a_:b_]**2).sum()/(e**2).sum() for a_,b_ in ((0,30),(30,58),(58,86))]
        st=[(tt[a_:b_]**2).sum()/(tt**2).sum() for a_,b_ in ((0,30),(30,58),(58,86))]
        z=((p-t)/np.where(w,sd,1))[:,w].mean(1); E[s].append(z)
        print("%-7s %7.2f %7.2f | %4.2f %4.2f %4.2f (%4.2f %4.2f %4.2f) | %+5.2f %+5.2f %+5.2f %+5.2f"%(n,a,a2,*sh,*st,z[0],z[1],z[84],z[85]))
print("H7 correlation over years of land-mean standardized error, 370 vs 126 (raw / after removing an 11-yr running mean)")
def hp(x):
    k=np.ones(11)/11; return x-np.convolve(np.pad(x,5,mode="edge"),k,"valid")
for i,n in enumerate(N):
    a,b=E["ssp370"][i],E["ssp126"][i]; print("%-7s %+5.2f %+5.2f"%(n,np.corrcoef(a,b)[0,1],np.corrcoef(hp(a),hp(b))[0,1]))
