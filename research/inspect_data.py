import sys, xarray as xr, pandas as pd
B='data/lite/archive/NorESM2-MM_r1i1p1f1_with_forcing_subsampled_16_'
for n in ['hist_train_1850_1931','train_ssp126','forcings_all','test_forcings_ssp245']:
    ds=xr.open_dataset(B+n+'.nc')
    print('==',n, dict(ds.sizes))
    for v in ds.data_vars: print('  ',v, ds[v].dims, ds[v].dtype, ds[v].attrs.get('units',''))
    print('  coords', list(ds.coords), ds.time.values[[0,-1]] if 'time' in ds else '')
s=pd.read_parquet('data/lite/sample_submission.parquet')
print(s.shape, list(s.columns)); print(s.head(3).to_string()); print(s.describe().T[['mean','min','max']].to_string())
