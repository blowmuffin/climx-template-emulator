"""ClimX: fast index engine vs the official index code on a sample of full-resolution land cells (private kernel)."""
import base64, importlib, os, subprocess, sys

PROJ = os.environ.get("CLIMX_PROJ", "/tmp/proj")
os.makedirs(f"{PROJ}/src", exist_ok=True); os.makedirs(f"{PROJ}/cache", exist_ok=True)
for name, b64 in EMBED.items():
    dst = f"{PROJ}/cache/{name}" if name.endswith(".npz") else f"{PROJ}/src/{name}"
    open(dst, "wb").write(base64.b64decode(b64))
os.environ["CLIMX_CACHE"] = f"{PROJ}/cache"
sys.path.insert(0, f"{PROJ}/src")
if os.path.exists("/kaggle"):
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "xclim==0.59.1", "cftime"], check=True)
    os.makedirs(f"{PROJ}/external", exist_ok=True)
    if not os.path.exists(f"{PROJ}/external/ClimX"):
        subprocess.run(["git", "clone", "-q", "https://github.com/IPL-UV/ClimX", f"{PROJ}/external/ClimX"], check=True)
        subprocess.run(["git", "-C", f"{PROJ}/external/ClimX", "checkout", "-q", "142de0941414cf4b113dd44d2187b46aa53b5ae2"], check=True)
import torch
import pipeline as P
import verify
from native import Store
import xclim, xarray, numpy
P.log("xclim", xclim.__version__, "xarray", xarray.__version__, "numpy", numpy.__version__)
roots = os.environ["CLIMX_STORE_ROOTS"].split(os.pathsep) if "CLIMX_STORE_ROOTS" in os.environ else None
store = Store(roots, "cpu")
verify.run(store, **CFG)
P.log("done")
