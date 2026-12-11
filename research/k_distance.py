import numpy as np
z=np.load("cache/annual.npz")
def rm(x,w): return np.convolve(np.pad(x,w//2,mode="edge"),np.ones(w)/w,"valid")
G={k:z["G_"+k] for k in ("hist","ssp126","ssp370","ssp585")}
def pool(keys,h0=1961):
    return np.concatenate([rm(G["hist"],5)[h0-1850:-1]]+[rm(np.concatenate([G["hist"][-5:],G[k]]),5)[5:-1] for k in keys])
S={k:rm(np.concatenate([G["hist"],G[k]]),21)[165:] for k in ("ssp126","ssp370","ssp585")}
cases={"test245":(0.57*S["ssp126"]+0.43*S["ssp370"],pool(["ssp126","ssp370","ssp585"])),
 "hold126":(S["ssp126"],pool(["ssp370","ssp585"])),"hold370":(S["ssp370"],pool(["ssp126","ssp585"])),"hold585":(S["ssp585"],pool(["ssp126","ssp370"]))}
Ks=(48,72,96,128,160,200,256)
print("mean |level distance| (K): all years / 2071-2100;  K:",Ks)
for n,(t,lv) in cases.items():
    D=np.array([[np.sort(np.abs(lv-g))[:K].mean() for K in Ks] for g in t])
    R=np.array([[(np.sort(np.abs(lv-g))[:K]**2).mean()**.5 for K in Ks] for g in t])
    print("%-8s n=%d mean "%(n,len(lv))+" ".join("%.2f/%.2f"%(a,b) for a,b in zip(D.mean(0),D[56:].mean(0))))
    print("%-8s      rms  "%n+" ".join("%.2f/%.2f"%(a,b) for a,b in zip((R**2).mean(0)**.5,(R[56:]**2).mean(0)**.5)))
