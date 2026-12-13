"""Divergence pass 10b, second placebo (diagnostic only): the late-like year mask of 370 / 585 shifted in calendar time
(circular, every shift 5..81 years, 77 masks of the same shape and size), so the placebo keeps the block structure of the
real mask. Reports each option's percentile among the shifted masks and the chance flip count under this placebo.
usage: python -P research/d10b_shift.py"""
import sys, io, contextlib; sys.path.insert(0, "src"); sys.path.insert(0, "research")
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    sys.argv = ["x"]
    import d10b_rescore as R          # reruns the main scan silently (NDRAW random draws), then reuse its objects
HO = ["ssp370", "ssp585"]
SH = list(range(5, 82))
out, cnt = [], np.zeros(len(SH), int)
for tag, ref, status, note in R.OPTS:
    r = {}
    for h in HO + ["ssp126"]:
        P = np.load(f"cache/pred_lite_{h}_{ref}.npy"); Q = np.load(f"cache/pred_lite_{h}_{tag}.npy")
        f = R.Fast(R.TR[h], P, Q); b = f.score(np.zeros(86))[0]
        if h == "ssp126":
            r[h] = f.score(np.ones(86))[0] - b; continue
        ll = R.masks[h][0]
        M = np.array([np.roll(ll, s) for s in SH])
        pl = f.score(M) - b; d = f.score(ll)[0] - b
        r[h] = (d, (pl < d).mean() * 100, np.percentile(pl, 90), pl)
    ok126 = r["ssp126"] >= -0.0003
    flip = status != "adopted" and ok126 and all(r[h][0] > 0 and r[h][0] > r[h][2] for h in HO)
    if status != "adopted":
        a = (r["ssp370"][3] > 0) & (r["ssp370"][3] > r["ssp370"][2])
        b = (r["ssp585"][3] > 0) & (r["ssp585"][3] > r["ssp585"][2])
        cnt += (a & b & ok126).astype(int)   # same shift on both: keeps the correlation of calendar windows
    out.append(f"{tag:28s} 370 {r['ssp370'][0]:+.5f} pct {r['ssp370'][1]:3.0f} p90 {r['ssp370'][2]:+.5f} | "
               f"585 {r['ssp585'][0]:+.5f} pct {r['ssp585'][1]:3.0f} p90 {r['ssp585'][2]:+.5f} | 126 {r['ssp126']:+.5f} {'FLIP' if flip else ''}")
print("\n".join(out))
print(f"# shift placebo: {len(SH)} shifts; flips {sum('FLIP' in o for o in out)}; chance flips per shift: mean {cnt.mean():.2f}, "
      f"max {cnt.max()}, distribution {np.bincount(cnt).tolist()}")
