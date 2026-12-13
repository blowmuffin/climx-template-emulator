"""Divergence pass 8a (audit): calendar bounds and edge values of a submission file, scored land cells only.
Usage: python -P research/d8a_bounds.py subs/<file>.parquet"""
import sys, numpy as np, pyarrow.parquet as pq
sys.path.insert(0, "external/ClimX"); import rnNSE
COLS = ["TXx", "TNn", "SU", "TR", "FD", "ID", "WSDI", "CSDI", "GSL", "Rx5day", "CDD", "CWD", "R95p", "R10mm", "SDII"]
CNT = ["SU", "TR", "FD", "ID", "WSDI", "CSDI", "GSL", "CDD", "CWD", "R10mm"]
allc = np.concatenate([np.full(n, c) for c, n in rnNSE._MASK_RLE]); land = allc >= 0
t = pq.read_table(sys.argv[1])
print("schema:", t.schema.names[:3], "...", [str(t.schema.field(c).type) for c in t.schema.names[:3]])
rid = t.column("row_id").to_numpy()
print("row_id 0..n-1:", bool((rid == np.arange(len(rid))).all()), len(rid))
for c in COLS:
    a = t.column(c).to_numpy().reshape(86, -1)
    L = a[:, land]
    msg = f"{c:6s} min {L.min():9.4f} max {L.max():9.4f}"
    if c in CNT:
        mx = L[:85].max(); mx100 = L[85].max()
        msg += f" | max 2015-2099 {mx:.4f} (>365: {(L[:85] > 365).sum()}) max 2100 {mx100:.4f} (>364: {(L[85] > 364.0001).sum()})"
        sat = (L[:85] == 365).all(0)
        if sat.any():
            v = L[85, sat]
            msg += f" | cells 365 all 2015-99: {sat.sum()}, 2100==364: {(v == 364).sum()}, other: {np.unique(v[v != 364])[:5]}"
        near = (L[:85] >= 364.5).all(0) & ~sat
        if near.any():
            msg += f" | near-sat (>=364.5 all yrs, not exact): {near.sum()}"
        z = (L == 0).all(0)
        msg += f" | all-zero cells {z.sum()}"
        # non-integer predicted values in cells whose prediction is constant are fine; count negative
        msg += f" | neg {(L < 0).sum()}"
    print(msg)
