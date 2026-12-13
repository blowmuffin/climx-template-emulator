"""Divergence pass 10b, diagnostic only: for each three-hold lite array, how many of the 15 indices (summed over the
three hold-outs, max 45) are identical to each candidate reference (ref18post = best cfg, v14_off = qdm08 Kp default,
v12off = 12-10 base), to pair every variant with the reference it was run against."""
import sys, glob, os; sys.path.insert(0, "src")
import numpy as np
H = ["ssp370", "ssp585", "ssp126"]
REFS = ["ref18post", "v14_off", "v12off"]
tags = sorted({os.path.basename(f)[len("pred_lite_ssp370_"):-4] for f in glob.glob("cache/pred_lite_ssp370_*.npy")})
tags = [t for t in tags if all(os.path.exists(f"cache/pred_lite_{h}_{t}.npy") for h in H)]
R = {(r, h): np.load(f"cache/pred_lite_{h}_{r}.npy") for r in REFS for h in H}
for t in tags:
    c = []
    for r in REFS:
        n = 0
        for h in H:
            Q = np.load(f"cache/pred_lite_{h}_{t}.npy")
            n += int(sum(np.allclose(Q[:, i], R[(r, h)][:, i], atol=1e-6) for i in range(15)))
        c.append(n)
    print(f"{t:28s} " + " ".join(f"{r}={n:2d}" for r, n in zip(REFS, c)))
