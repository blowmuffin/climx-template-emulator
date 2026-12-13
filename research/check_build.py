"""One-off checks of an unsharded build against v7 (pattern of research/check_v8.py)."""
import glob, os, sys, hashlib
import numpy as np, pyarrow.parquet as pq
ROOT, pq_path, shard_dir, shard_name = sys.argv[1:5]
sys.path.insert(0, os.path.join(ROOT, "research")); sys.path.insert(0, os.path.join(ROOT, "src"))
from check_v8 import COLS, PERIODS, grid, gsl_count
fs = sorted(glob.glob(os.path.join(shard_dir, "**", f"shard_{shard_name}_land*.npz"), recursive=True))
flat = np.concatenate([np.load(f)["flat"] for f in fs])
t, new = grid(pq_path)
rid = t.column("row_id").to_numpy()
print("rows", t.num_rows, "cols ok", t.column_names == ["row_id"] + COLS, "row_id ok", bool((rid == np.arange(len(rid))).all()),
      "finite", bool(np.isfinite(new).all()), "dtypes", sorted({str(x) for x in t.schema.types}))
from common import check_submission
df = t.to_pandas(); check_submission(df); print("common.check_submission: passed")
_, v7 = grid(os.path.join(ROOT, os.environ.get("CHECK_PREV", "subs/native_K128_v11kp.parquet")))
land, v7l = new[:, :, flat], v7[:, :, flat]
print("land cells", len(flat), "GSL calendar cells: new", gsl_count(land), "v7", gsl_count(v7l))
oc = np.setdiff1d(np.arange(new.shape[2]), flat)
print("ocean cells max |new - v7| per index:", dict(zip(COLS, np.round(np.abs(new[:, :, oc] - v7[:, :, oc]).max(axis=(0, 2)), 4))))
tr = {k: np.load(os.path.join(ROOT, p)) for k, p in (("126", "cache/cv1/loso_ssp126_truth.npy"), ("370", "cache/cv1/loso_ssp370_truth.npy"), ("585", "cache/cv7c/loso_ssp585_truth.npy"))}
sub, sub7 = land[:, :, ::3], v7l[:, :, ::3]
ok_all = True
for i, c in enumerate(COLS):
    ms = [float(tr[k][:, i].mean()) for k in ("126", "370", "585")]
    m8 = float(sub[:, i].mean()); ok = min(ms) <= m8 <= max(ms); ok_all &= ok
    row = []
    for _, sl in PERIODS:
        dd = (land[sl, i].astype(np.float64) - v7l[sl, i]).mean(0)
        row.append(f"{dd.mean():+9.4f} ({np.sqrt((dd ** 2).mean()):8.4f})")
    print(f"{c:7s} | {ms[0]:9.3f} {ms[1]:9.3f} {ms[2]:9.3f} | prev {float(sub7[:, i].mean()):9.3f} new {m8:9.3f} {ok} | " + " ".join(row))
print("all land means within the range of the three truths:", ok_all)
if len(sys.argv) > 5:
    p64 = sys.argv[5]
    d64 = df.astype({c: np.float64 for c in df.columns if c != "row_id"}); d64.to_parquet(p64, index=False)
    for p in (pq_path, p64):
        print(p, hashlib.sha256(open(p, "rb").read()).hexdigest(), os.path.getsize(p))
