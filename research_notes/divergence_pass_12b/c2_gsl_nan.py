import sys; sys.path.insert(0,"src"); sys.path.insert(0,"external/ClimX")
import numpy as np, xarray as xr, cftime, torch
from src import indices_xclim as I
import fastidx as F
n=365*3
t=xr.cftime_range("2020-01-01",periods=n,freq="D",calendar="noleap")
def mk(f):
    doy=np.arange(n)%365
    v=np.stack([f(doy,k) for k in range(5)],1)  # (n,5 cells)
    da=xr.DataArray(v.astype("float32"),dims=("time","cell"),coords={"time":t},attrs={"units":"K"})
    return xr.Dataset({"tas":da})
cases=[lambda d,k:np.full_like(d,268.0,dtype=float),   # never >=5C
       lambda d,k:np.full_like(d,290.0,dtype=float),   # always warm
       lambda d,k:278.15+10*np.sin(2*np.pi*(d-110)/365),
       lambda d,k:278.15+25*np.sin(2*np.pi*(d-110)/365),
       lambda d,k:np.where(d<200,285.0,270.0)]
for k,c in enumerate(cases):
    ds=mk(lambda d,kk,c=c:c(d,kk))
    g=I.gsl(ds).isel(cell=0).values
    x=torch.tensor(ds.tas.values[:365,:1],dtype=torch.float32)
    print(k,"official",g,"fast yr0",F.growing_season(x).numpy())
