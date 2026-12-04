"""ClimX emulator run on the packed full-resolution stores (private kernel).
The project sources are embedded below by kernels/make.py and written to /tmp/proj/src."""
import base64, glob, json, os, subprocess, sys, time

PROJ = os.environ.get("CLIMX_PROJ", "/tmp/proj")
os.makedirs(f"{PROJ}/src", exist_ok=True); os.makedirs(f"{PROJ}/cache", exist_ok=True)
for name, b64 in EMBED.items():
    dst = f"{PROJ}/cache/{name}" if name.endswith(".npz") else f"{PROJ}/src/{name}"
    open(dst, "wb").write(base64.b64decode(b64))
os.environ["CLIMX_CACHE"] = f"{PROJ}/cache"
sys.path.insert(0, f"{PROJ}/src")
OUT = os.environ.get("CLIMX_OUT", "/kaggle/working")
if not os.path.exists("/tmp/ClimX") and os.path.exists("/kaggle"):
    subprocess.run(["git", "clone", "-q", "https://github.com/IPL-UV/ClimX", "/tmp/ClimX"], check=True)
    subprocess.run(["git", "-C", "/tmp/ClimX", "checkout", "-q", "142de0941414cf4b113dd44d2187b46aa53b5ae2"], check=True)

import numpy as np
import torch
import pipeline as P
from native import Store

dev = "cuda" if torch.cuda.is_available() else "cpu"
P.log("device", dev, torch.__version__, "| cfg", json.dumps(CFG))
roots = os.environ["CLIMX_STORE_ROOTS"].split(os.pathsep) if "CLIMX_STORE_ROOTS" in os.environ else None
store = Store(roots, dev)
P.log("store keys", {k: (v["years"][0], v["years"][-1], v["dir"]) for k, v in store.keys.items()}, "land", store.n_land, "ocean", store.n_ocean)
res = {}
for hold in CFG.get("holds", []):
    tot, per, truth, pred = P.loso(store, hold, CFG)
    res[hold] = dict(total=tot, per=[float(x) for x in per])
    np.save(f"{OUT}/loso_{hold}_pred.npy", pred.astype(np.float32)); np.save(f"{OUT}/loso_{hold}_truth.npy", truth.astype(np.float32))
json.dump(dict(cfg=CFG, loso=res), open(f"{OUT}/result.json", "w"))
if CFG.get("test"):
    full, land = P.build_test(store, CFG)
    np.save(f"{OUT}/test_land.npy", land.astype(np.float32))
    df = P.write_submission(full, f"{OUT}/{CFG['name']}.parquet")
    P.log("submission written", df.shape, "land means:", {c: round(float(land[:, i].mean()), 3) for i, c in enumerate(P.COLS)})
    P.log("year 2099 vs 2100 land mean GSL:", float(land[84, 8].mean()), float(land[85, 8].mean()))
P.log("done")
