import sys; sys.path.insert(0,'src')
import numpy as np
from analog import annual_gmst, annual_forcing, running
from common import daily
from sklearn.linear_model import RidgeCV
G={k: running(annual_gmst(daily(k,['tas'])),11) for k in ['ssp126','ssp370','ssp585']}
for k,g in G.items(): print(k, 'GMST 2015-24 %.2f  2050 %.2f  2091-2100 %.2f'%(g[:10].mean(), g[35], g[-10:].mean()))
# ssp245 forcing position between scenarios: ln CO2 and SO2 in 2050/2100
for k in ['ssp126','ssp245','ssp370','ssp585']:
    F=annual_forcing(k); print(k,'CO2(2050,2100)=%.0f,%.0f'%(np.exp(F[35,0]),np.exp(F[-1,0])), 'SO2 2015/2100 ratio %.2f'%(F[-1,8]/F[0,8]))
