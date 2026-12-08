"""Diagnostic only: do held-out scenarios share per-cell period-mean anomalies (truth - emulated expectation)?
Native, stride-3 land cells, hold-out arrays of v6a (ssp370) and v6b (ssp126)."""
import numpy as np
N=["TXx","TNn","SU","TR","FD","ID","WSDI","CSDI","GSL","Rx5day","CDD","CWD","R95p","R10mm","SDII"]
D={}
for k,s in (("v6a","ssp370"),("v6b","ssp126")):
    D[s]=np.load(f"cache/{k}/loso_{s}_truth.npy").astype(np.float64)-np.load(f"cache/{k}/loso_{s}_pred.npy").astype(np.float64)
T370=np.load("cache/v6a/loso_ssp370_truth.npy").astype(np.float64)
sd=T370.std(0)  # (15,cells)
per=[(0,5),(5,10),(10,20),(20,30),(30,50),(50,86)]
print("corr over cells of period-mean (truth-pred)/sd between ssp370 and ssp126 hold-outs")
print("idx     "+" ".join(f"{2015+a}-{2014+b}" for a,b in per))
for i,n in enumerate(N):
    ok=sd[i]>1e-3; row=[]
    for a,b in per:
        x=D["ssp370"][a:b,i].mean(0)[ok]/sd[i][ok]; y=D["ssp126"][a:b,i].mean(0)[ok]/sd[i][ok]
        row.append(np.corrcoef(x,y)[0,1])
    print("%-7s "%n+" ".join("%9.2f"%v for v in row))
