"""Diagnostic: AR6 land regions in the official mask; their size at full res and how many distinct lite cells feed each one after NN upscaling."""
import sys; sys.path.insert(0,'src'); sys.path.insert(0,'external/ClimX')
import numpy as np, xarray as xr
from rnNSE import _decode_mask
from common import upscale_nearest, open_lite
mask, lats = _decode_mask()
regs = np.unique(mask[mask>=0])
w = np.cos(np.deg2rad(lats))[:,None]*np.ones_like(mask)
lite = open_lite('ssp126',['tas']).isel(time=0)
ids = xr.Dataset({'id': (('lat','lon'), np.arange(lite.tas.size).reshape(lite.tas.shape).astype(float))}, coords={'lat':lite.lat,'lon':lite.lon})
up = upscale_nearest(ids.expand_dims(time=[0]))['id'].values[0]
n = np.array([(mask==r).sum() for r in regs]); nl = np.array([len(np.unique(up[mask==r])) for r in regs])
latc = np.array([lats[np.where(mask==r)[0]].mean() for r in regs])
print('regions', len(regs), ' land cells', (mask>=0).sum(), ' lite cells over land', len(np.unique(up[mask>=0])))
print('full-res cells per region: min %d  median %d  max %d'%(n.min(), np.median(n), n.max()))
print('distinct lite cells per region: ', np.bincount(nl)[1:], '(count of regions fed by 1,2,3,... lite cells)')
o=np.argsort(n)
print('smallest 8 regions (id, cells, lite cells, mean lat):', [(int(regs[i]), int(n[i]), int(nl[i]), round(float(latc[i]))) for i in o[:8]])
print('share of score weight in regions fed by <=2 lite cells: %.2f'%((nl<=2).mean()))
print('polar/high-lat regions (|lat|>60):', int((np.abs(latc)>60).sum()))
