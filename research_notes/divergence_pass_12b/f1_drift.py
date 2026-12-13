import sys; sys.path.insert(0,"src")
import numpy as np, json
from core import month_matrix, MONTH
m=json.load(open("cache/lite_meta.json"))
lat=np.array(m["lat"]); nlon=len(m["lon"])
a=np.load("cache/lite_hist_tasmax.npy")      # (years, 365?, N)
print(a.shape)
yrs=m["hist"]["years"]; nd=m["hist"]["ndays"]
sel=[j for j,(y,n) in enumerate(zip(yrs,nd)) if n==365 and y>=1961]
x=a[sel].astype(np.float64)                   # (n,365,N)
M=month_matrix()
clim=x.mean(0)                                # (365,N) multi-year mean per day
mm=np.stack([clim[MONTH==k].mean(0) for k in range(12)])   # monthly clim means (12,N)
interp=M@mm                                   # (365,N) as in Response.level
seg=[np.flatnonzero(MONTH==k) for k in range(12)]
tot=np.empty((12,x.shape[2])); res=np.empty_like(tot)
for k,s in enumerate(seg):
    d=x[:,s]                                   # (n,days,N)
    mk=d.mean(1,keepdims=True)
    tot[k]=((d-mk)**2).mean((0,1))             # current: about each year's own month mean (std over days of the month, averaged)
    res[k]=((d-interp[s][None])**2).mean((0,1))# apply(): anomaly about the fitted seasonal curve, incl. monthly anomaly
    # share
w=np.cos(np.deg2rad(lat))[:,None].repeat(nlon,1).reshape(-1)
lat_f=np.repeat(lat,nlon)
for name,msk in (("all",np.ones_like(lat_f,bool)),("|lat|<30",abs(lat_f)<30),("30-60",(abs(lat_f)>=30)&(abs(lat_f)<60)),(">60",abs(lat_f)>=60)):
    r=(res[:,msk]*w[msk]).sum(1)/w[msk].sum(); t=(tot[:,msk]*w[msk]).sum(1)/w[msk].sum()
    print(name,"var(resid about fitted curve)/var(within-month): ",np.round(r/t,2))
