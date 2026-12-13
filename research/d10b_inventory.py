"""Divergence pass 10b, diagnostic only: which saved lite arrays (three hold-outs) are identical to the best-file
reference ref18post, and the whole-run score of every three-hold tag (for picking each family's reference)."""
import sys, glob, os; sys.path.insert(0, "src")
import numpy as np
import lite
H = ["ssp370", "ssp585", "ssp126"]
sc, thr = lite.scorer(), lite.thresholds()
tags = sorted({os.path.basename(f)[len("pred_lite_ssp370_"):-4] for f in glob.glob("cache/pred_lite_ssp370_*.npy")})
tags = [t for t in tags if all(os.path.exists(f"cache/pred_lite_{h}_{t}.npy") for h in H)]
TR = {h: lite.truth(h, thr) for h in H}
R = {h: np.load(f"cache/pred_lite_{h}_ref18post.npy").astype(np.float64) for h in H}
for t in tags:
    row = []
    for h in H:
        Q = np.load(f"cache/pred_lite_{h}_{t}.npy").astype(np.float64)
        row.append(f"{h[3:]} {sc.score(TR[h], Q)[0]:.5f} eq{np.mean(np.abs(Q - R[h]) < 1e-6):.2f}")
    print(f"{t:28s} " + " | ".join(row) + f"  {os.path.getmtime(f'cache/pred_lite_ssp370_{t}.npy'):.0f}")
