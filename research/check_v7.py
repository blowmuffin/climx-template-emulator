"""Checks of a joined sharded build (plans/BUILD_v7.md stage 4) against v3 and the full-res truths.

Run: .venv/Scripts/python.exe -P research/check_v7.py <shard dir> <name> <parquet>
- land parts of the shards (store order) vs cache/b3/test_land.npy (v3): per-index rms and max |diff|,
  2015-19 vs 2020-2100
- land means on every 3rd land cell vs the SSP1-2.6 / SSP3-7.0 truths of cache/cv1 (same cells)
- GSL 365 in 2015-2099 and 364 in 2100 (cell count), as v3
- parquet: rows, columns, finite, row_id 0..n-1"""
from __future__ import annotations

import glob
import os
import sys

import numpy as np
import pyarrow.parquet as pq

COLS = ["TXx", "TNn", "SU", "TR", "FD", "ID", "WSDI", "CSDI", "GSL", "Rx5day", "CDD", "CWD", "R95p", "R10mm", "SDII"]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def land_parts(src, name):
    fs = sorted(glob.glob(os.path.join(src, "**", f"shard_{name}_land*.npz"), recursive=True))
    return np.concatenate([np.load(f)["idx"] for f in fs], 2), len(fs)


def gsl_count(land):
    g = land[:, 8]
    return int(((g[:85] == 365).all(0) & (g[85] == 364)).sum())


if __name__ == "__main__":
    src, name, pq_path = sys.argv[1:4]
    new, ns = land_parts(src, name)
    v3 = np.load(os.path.join(ROOT, "cache/b3/test_land.npy"))
    assert new.shape == v3.shape, (new.shape, v3.shape)
    print(f"{ns} land shards, land {new.shape}, finite {np.isfinite(new).all()}")
    t126, t370 = (np.load(os.path.join(ROOT, f"cache/cv1/loso_{k}_truth.npy")) for k in ("ssp126", "ssp370"))
    sub = new[:, :, ::3]
    assert sub.shape == t126.shape, (sub.shape, t126.shape)
    print("index   v7-v3 rms(all)  rms 2015-19  rms 2020+  max|d|   | land mean (every 3rd cell): 126 truth / v3 / v7 / 370 truth  inside")
    ok_all = True
    for i, c in enumerate(COLS):
        d = new[:, i] - v3[:, i]
        r = lambda a: float(np.sqrt(np.mean(a.astype(np.float64) ** 2)))
        m126, m370, m3, m7 = (float(a[:, i].mean()) for a in (t126, t370, v3[:, :, ::3], sub))
        lo, hi = min(m126, m370), max(m126, m370)
        ok = lo <= m7 <= hi
        ok_all &= ok
        print(f"{c:7s} {r(d):10.4f} {r(d[:5]):11.4f} {r(d[5:]):10.4f} {float(np.abs(d).max()):9.3f}   | "
              f"{m126:9.3f} {m3:9.3f} {m7:9.3f} {m370:9.3f}  {ok}")
    print("all land means between the truths:", ok_all)
    print("GSL 365 (2015-2099) and 364 (2100) cells: v7", gsl_count(new), "v3", gsl_count(v3))
    f = pq.ParquetFile(pq_path)
    t = f.read()
    cols = t.column_names
    rid = t.column("row_id").to_numpy()
    fin = all(np.isfinite(t.column(c).to_numpy()).all() for c in COLS)
    print("parquet rows", t.num_rows, "cols ok", cols == ["row_id"] + COLS, "row_id ok",
          bool((rid == np.arange(len(rid))).all()), "finite", fin, "dtypes", sorted({str(x) for x in t.schema.types}))
    sys.path.insert(0, os.path.join(ROOT, "src"))
    from common import check_submission
    check_submission(t.to_pandas())
    print("common.check_submission: passed")
