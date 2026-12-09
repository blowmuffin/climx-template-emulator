"""Checks of the sharded v8fs build (plans/BUILD_v8_fastslow.md stage D) against v7 and the full-res truths.

Run: .venv/Scripts/python.exe -P research/check_v8.py <shard dir> <name> <parquet> [v7 parquet] [v7 CPU shard dir]
- parquet: rows, columns, row_id, finite, dtypes, common.check_submission
- precipitation indices (Rx5day..SDII) against v7: the GPU file (subs/native_K128_v7.parquet) and, where they
  exist, the CPU shards of v7 (cache/v8: climx-emu-v8s0..s4, same code path as this build: must be identical)
- GSL calendar cells (365 in 2015-2099, 364 in 2100) on land, v8fs vs v7
- land means on every 3rd land cell vs the SSP1-2.6 / SSP3-7.0 (cache/cv1) and SSP5-8.5 (cache/cv7c) truths
- table of land-mean differences v8fs - v7 per index for 2015-44, 2043-72, 2071-2100 (plain mean over land
  cells), with the rms over land cells of the period-mean difference"""
from __future__ import annotations

import glob
import os
import sys

import numpy as np
import pyarrow.parquet as pq

COLS = ["TXx", "TNn", "SU", "TR", "FD", "ID", "WSDI", "CSDI", "GSL", "Rx5day", "CDD", "CWD", "R95p", "R10mm", "SDII"]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PERIODS = [("2015-44", slice(0, 30)), ("2043-72", slice(28, 58)), ("2071-2100", slice(56, 86))]


def shards(src, name):
    fs = sorted(glob.glob(os.path.join(src, "**", f"shard_{name}_land*.npz"), recursive=True))
    z = [np.load(f) for f in fs]
    return np.concatenate([a["idx"] for a in z], 2), np.concatenate([a["flat"] for a in z]), fs


def gsl_count(land):
    g = land[:, 8]
    return int(((g[:85] == 365).all(0) & (g[85] == 364)).sum())


def grid(pq_path):
    t = pq.read_table(pq_path)
    return t, np.stack([t.column(c).to_numpy() for c in COLS], 1).reshape(86, -1, 15).transpose(0, 2, 1)   # (86, 15, n)


if __name__ == "__main__":
    src, name, pq_path = sys.argv[1:4]
    v7_path = sys.argv[4] if len(sys.argv) > 4 else os.path.join(ROOT, "subs/native_K128_v7.parquet")
    v7cpu = sys.argv[5] if len(sys.argv) > 5 else os.path.join(ROOT, "cache/v8")
    land, flat, fs = shards(src, name)
    print(f"{len(fs)} land shards, land {land.shape}, finite {np.isfinite(land).all()}")
    t, new = grid(pq_path)
    rid = t.column("row_id").to_numpy()
    print("parquet rows", t.num_rows, "cols ok", t.column_names == ["row_id"] + COLS, "row_id ok",
          bool((rid == np.arange(len(rid))).all()), "finite", bool(np.isfinite(new).all()),
          "dtypes", sorted({str(x) for x in t.schema.types}))
    sys.path.insert(0, os.path.join(ROOT, "src"))
    from common import check_submission
    check_submission(t.to_pandas())
    print("common.check_submission: passed")
    assert np.array_equal(new[:, :, flat], land), "parquet land cells differ from the shards"
    _, v7 = grid(v7_path)
    v7l = v7[:, :, flat]
    pr = slice(9, 15)
    d = np.abs(new[:, pr] - v7[:, pr])
    print("precipitation vs v7 GPU file, max |d| per index (whole grid):", dict(zip(COLS[9:], np.round(d.max(axis=(0, 2)), 4))),
          "cells differing:", int((d.max(axis=(0, 1)) > 0).sum()), "of", d.shape[2])
    fc = sorted(glob.glob(os.path.join(v7cpu, "**", "shard_native_K128_v7_land*.npz"), recursive=True))
    for f in fc:
        z = np.load(f)
        tag = os.path.basename(f)[-14:-4]
        mine = sorted(glob.glob(os.path.join(src, "**", f"shard_{name}_{tag}.npz"), recursive=True))
        if not mine:
            continue
        m = np.load(mine[0])
        assert np.array_equal(m["flat"], z["flat"])
        same = np.array_equal(m["idx"][:, pr], z["idx"][:, pr])
        dt = np.abs(m["idx"][:, :9] - z["idx"][:, :9]).max()
        print(f"   {tag}: precipitation identical to v7 CPU shard: {same}; temperature indices max |d| {dt:.3f}")
    print("GSL calendar cells on land: v8fs", gsl_count(land), "v7", gsl_count(v7l))
    tr = {k: np.load(os.path.join(ROOT, p)) for k, p in (("126", "cache/cv1/loso_ssp126_truth.npy"),
                                                       ("370", "cache/cv1/loso_ssp370_truth.npy"),
                                                       ("585", "cache/cv7c/loso_ssp585_truth.npy"))}
    sub, sub7 = land[:, :, ::3], v7l[:, :, ::3]
    print("index   | land mean (every 3rd land cell): 126 / 370 / 585 truths, v7, v8fs, inside [min, max] of the truths")
    ok_all = True
    for i, c in enumerate(COLS):
        ms = [float(tr[k][:, i].mean()) for k in ("126", "370", "585")]
        m8 = float(sub[:, i].mean())
        ok = min(ms) <= m8 <= max(ms)
        ok_all &= ok
        print(f"{c:7s} | {ms[0]:9.3f} {ms[1]:9.3f} {ms[2]:9.3f} | {float(sub7[:, i].mean()):9.3f} {m8:9.3f}  {ok}")
    print("all land means within the range of the three truths:", ok_all)
    print("v8fs - v7 on land: mean (rms over cells of the period mean) per period")
    print("index   " + "".join(f"{p:>22s}" for p, _ in PERIODS))
    for i, c in enumerate(COLS):
        row = []
        for _, sl in PERIODS:
            dd = (land[sl, i].astype(np.float64) - v7l[sl, i]).mean(0)
            row.append(f"{dd.mean():+10.4f} ({np.sqrt((dd ** 2).mean()):8.4f})")
        print(f"{c:7s} " + "".join(f"{r:>22s}" for r in row))
