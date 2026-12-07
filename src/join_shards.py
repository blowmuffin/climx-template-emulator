"""Join the shard outputs of a sharded CPU build (kernels/emu_body.py with CFG['shard']) into the submission.

Run: .venv/Scripts/python.exe -P src/join_shards.py <dir with shard_<name>_*.npz> <name> [out_dir]
Writes <out_dir>/<name>.parquet (float32 columns, pipeline.write_submission) and <name>_f64.parquet
(the same values as float64, the dtype of the file that scored) and prints both SHA-256 sums.
Every grid cell must be covered exactly once, by shards of one configuration."""
from __future__ import annotations

import glob
import hashlib
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def join(src_dir: str, name: str):
    files = sorted(glob.glob(os.path.join(src_dir, "**", f"shard_{name}_*.npz"), recursive=True))
    assert files, f"no shard_{name}_*.npz under {src_dir}"
    full, seen, cfg0 = None, None, None
    for f in files:
        z = np.load(f)
        cfg = json.loads(str(z["cfg"]))
        for k in ("shard", "threads", "batch"):            # these do not change the values
            cfg.pop(k, None)
        cfg0 = cfg0 or cfg
        assert cfg == cfg0, f"{f}: other configuration"
        if full is None:
            n = int(z["n_grid"])
            full = np.full((86, 15, n), np.nan, np.float32)
            seen = np.zeros(n, np.int32)
        flat, idx = z["flat"], z["idx"]
        assert idx.shape == (86, 15, len(flat)) and np.isfinite(idx).all(), f
        full[:, :, flat] = idx
        seen[flat] += 1
        print(f"{os.path.basename(f)}: {len(flat)} cells")
    assert (seen == 1).all(), f"cells covered 0 times: {(seen == 0).sum()}, more than once: {(seen > 1).sum()}"
    return full, cfg0


if __name__ == "__main__":
    src_dir, name = sys.argv[1], sys.argv[2]
    out = sys.argv[3] if len(sys.argv) > 3 else src_dir
    full, cfg = join(src_dir, name)
    from pipeline import write_submission
    p32 = os.path.join(out, f"{name}.parquet")
    df = write_submission(full, p32)
    p64 = os.path.join(out, f"{name}_f64.parquet")
    d64 = df.astype({c: np.float64 for c in df.columns if c != "row_id"})
    d64.to_parquet(p64, index=False)
    print("cfg", json.dumps(cfg))
    print("rows", len(df), "\n", p32, sha(p32), "\n", p64, sha(p64))
