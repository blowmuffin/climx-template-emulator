"""Diagnostic: cost of losing resolution, mimicked one level down on lite truth (SSP3-7.0).
Oracle = 21-yr running mean of the truth (perfect forced trend). Variants:
  native     : oracle at 12x18
  coarse2    : oracle block-averaged 2x2 (6x9), then NN back to 12x18  -> sub-grid mean bias + lost local trend
  coarse2+mc : coarse2 trajectory, but each cell's own 86-yr mean restored (anomaly from coarse, climatology native)
"""
import sys; sys.path.insert(0,'src')
import numpy as np, xarray as xr
from common import truth_indices, score_indices
tr = truth_indices(sys.argv[1] if len(sys.argv)>1 else 'ssp370')
orc = tr.rolling(time=21, center=True, min_periods=1).mean()
def coarse(d):
    c = d.coarsen(lat=2, lon=2).mean()
    return c.interp(lat=d.lat, lon=d.lon, method='nearest', kwargs={'fill_value':'extrapolate'})
c2 = coarse(orc)
mc = c2 - c2.mean('time') + orc.mean('time')
for n,p in [('native',orc),('coarse2',c2),('coarse2+own mean',mc)]:
    tot, per = score_indices(tr, p, per_index=True)
    print(f'{n:18s} {tot:.3f}  ' + ' '.join(f'{k}={v:.2f}' for k,v in per.items()))
