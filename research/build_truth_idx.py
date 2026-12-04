import sys, time
sys.path.insert(0, 'src')
from common import truth_indices
for k in sys.argv[1:]:
    t=time.time(); idx=truth_indices(k)
    print(k, dict(idx.sizes), f'{time.time()-t:.0f}s', {c: float(idx[c].mean()) for c in idx.data_vars}, flush=True)
