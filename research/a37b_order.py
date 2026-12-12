"""A37(b) (IDEAS.md A37, plans/NEXT_SESSION.md step 2 item 1): how often our independent mapping of the three
temperatures breaks the order tasmin <= tas <= tasmax on scored land cell-days.

Runs research/lite_cv.py unchanged (same argv) with core.Response.apply wrapped by a counter. Every call that maps
temperatures (kind 'both' or 'T') is counted on the lite land cells (cells with scorer weight > 0), on the D days
the call returns, for every member (no sampling): violations in the raw template days (x[:D]) and in the mapped
days, split into 'already in the template' and 'created by the mapping' (and those the mapping removed).
The lite path has no saturated-cell edit (native only; its cascade keeps the order on the days it edits).

usage: python -P research/a37b_order.py <lite_cv args>            (hold-out, score line printed as usual)
       python -P research/a37b_order.py <lite_cv args> holds=ssp245 (SSP2-4.5 build on lite: truth replaced by
       zeros so the score line is meaningless; the rain pass is skipped because it maps no temperatures)
"""
import runpy
import sys

sys.path.insert(0, "src")
import numpy as np
import torch

import core
import lite

o = dict(a.split("=") for a in sys.argv[1:])
LAND = torch.from_numpy(lite.scorer().W.sum(0) > 0)
C = {k: 0.0 for k in ["n", "raw_hi", "raw_lo", "raw_any", "map_hi", "map_lo", "map_any", "created", "removed",
                      "kept", "calls", "depth_sum", "depth_max"]}
_apply = core.Response.apply


def apply(self, x, Pi, Py, D=365, *a, **kw):
    out = _apply(self, x, Pi, Py, D, *a, **kw)
    if "tasmax" in out:
        tas, tx, tn = (out[v][:, LAND] for v in ("tas", "tasmax", "tasmin"))
        rt, rx, rn = (x[v][:D][:, LAND] for v in ("tas", "tasmax", "tasmin"))
        rhi, rlo = rx < rt, rn > rt
        mhi, mlo = tx < tas, tn > tas
        ra, ma = rhi | rlo, mhi | mlo
        dep = torch.maximum((tas - tx).clamp(min=0), (tn - tas).clamp(min=0))[ma]
        C["n"] += tas.numel(); C["calls"] += 1
        for k, v in (("raw_hi", rhi), ("raw_lo", rlo), ("raw_any", ra), ("map_hi", mhi), ("map_lo", mlo),
                     ("map_any", ma), ("created", ma & ~ra), ("removed", ra & ~ma), ("kept", ma & ra)):
            C[k] += float(v.sum())
        if dep.numel():
            C["depth_sum"] += float(dep.double().sum()); C["depth_max"] = max(C["depth_max"], float(dep.max()))
    return out


core.Response.apply = apply

if o.get("holds") == "ssp245":                       # no truth on lite: zeros; skip the rain-only pass
    lite.truth = lambda key, thr: np.zeros((86, 15, thr["tx90"].shape[1]))
    _em = core.emulate

    def emulate(*a, **kw):
        if kw.get("kind") == "P":
            Y = a[3].shape[0]
            return np.zeros((Y, 15, a[5]["tx90"].shape[1]))
        return _em(*a, **kw)
    core.emulate = emulate

sys.argv = ["research/lite_cv.py"] + sys.argv[1:]
runpy.run_path("research/lite_cv.py", run_name="__main__")

n = C["n"]
print(f"A37b land cells {int(LAND.sum())}, apply calls {int(C['calls'])}, land cell-days {n:.0f}")
for k in ("raw_hi", "raw_lo", "raw_any", "map_hi", "map_lo", "map_any", "kept", "created", "removed"):
    print(f"A37b {k:8s} {C[k]:14.0f}  share {100 * C[k] / n:.5f} %")
if C["map_any"]:
    print(f"A37b depth of mapped violations: mean {C['depth_sum'] / C['map_any']:.4f} K, max {C['depth_max']:.3f} K")
print(f"A37b gate (< 0.1 % of land cell-days -> drop): mapped share {100 * C['map_any'] / n:.5f} % -> "
      f"{'drop' if C['map_any'] / n < 1e-3 else 'clamp row'}")
