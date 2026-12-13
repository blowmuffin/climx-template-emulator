"""A46 counts (IDEAS A46, plans/BUILD_v18_small_options.md): read-only, lite arrays, no emulation.
(a) lag-1 autocorrelation of daily tasmax anomalies per cell-month per year, regressed on level within each SSP run.
(b) slope of monthly mean tasmax on level within dry / wet tercile of the template-month rain total."""
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import lite
from driver import Driver, SSPS

MD = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
ED = np.cumsum([0] + MD)
sc = lite.scorer()
land = sc.W.sum(0) > 0
reg = sc.W.argmax(0)
LI = np.where(land)[0]
drv = Driver().fit(list(SSPS))
lvl = {k: drv.template_level(k, 2, 5) for k in SSPS}
L = {k: lvl[k][165:] for k in SSPS}
L["hist"] = lvl["ssp126"][:165]
print("land cells", land.sum(), "regions", len(np.unique(reg[land])), "levels", {k: (round(float(v.min()), 2), round(float(v.max()), 2)) for k, v in L.items()})
out = []

def P(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)

def load(key, v, years=None):
    a = np.load(ROOT / "cache" / f"lite_{key}_{v}.npy", mmap_mode="r")
    nd = lite.META[key]["ndays"]
    a = np.asarray(a[:, :365][..., LI], dtype=np.float64)
    return a

def slope(x, Y):  # Y [n, ...] on x [n]
    xc = x - x.mean()
    return np.tensordot(xc, Y - Y.mean(0), axes=(0, 0)) / (xc ** 2).sum()

# (a)
sl = {}
for k in SSPS:
    tx = load(k, "tasmax")
    rho = np.zeros((tx.shape[0], 12, len(LI)))
    for m in range(12):
        d = tx[:, ED[m]:ED[m + 1]]
        a = d - d.mean(1, keepdims=True)
        rho[:, m] = (a[:, 1:] * a[:, :-1]).sum(1) / (a ** 2).sum(1).clip(1e-12)
    sl[k] = slope(L[k], rho)  # [12, cells] per K
S = np.stack([sl[k] for k in SSPS])  # [3,12,cells]
P("(a) median |d rho/dK| per run (cell-months):", {k: round(float(np.median(np.abs(sl[k]))), 4) for k in SSPS})
P("(a) median |d rho/dK| over all three runs pooled:", round(float(np.median(np.abs(S))), 4), "  of mean-slope:", round(float(np.median(np.abs(S.mean(0)))), 4))
sg = np.sign(S)
dis_cm = (np.abs(sg.sum(0)) < 3)
P("(a) share of cell-months with sign disagreement between the 3 runs:", round(float(dis_cm.mean()), 3))
Sc = S.mean(1)  # per cell, month-mean slope
dis_c = (np.abs(np.sign(Sc).sum(0)) < 3)
P("(a) share of cells with sign disagreement (month-mean slope per cell):", round(float(dis_c.mean()), 3))

# (b)
tx_all, pr_all, lv = [], [], []
for k in ["hist"] + list(SSPS):
    tx = load(k, "tasmax"); pr = load(k, "pr")
    if k == "hist":
        yrs = np.array(lite.META["hist"]["years"]); keep = (yrs >= 1961) & (np.array(lite.META["hist"]["ndays"]) == 365)
    else:
        keep = np.array(lite.META[k]["ndays"]) == 365
    mt = np.stack([tx[:, ED[m]:ED[m + 1]].mean(1) for m in range(12)], 1)[keep]
    mp = np.stack([pr[:, ED[m]:ED[m + 1]].sum(1) for m in range(12)], 1)[keep]
    tx_all.append(mt); pr_all.append(mp); lv.append(L[k][keep])
TX = np.concatenate(tx_all); PR = np.concatenate(pr_all); LV = np.concatenate(lv)
n = len(LV)
P("(b) pool years", n)
D = np.zeros((12, len(LI)))
for m in range(12):
    for c in range(len(LI)):
        p = PR[:, m, c]; q1, q2 = np.quantile(p, [1 / 3, 2 / 3])
        dry = p <= q1; wet = p >= q2
        def sl1(sel):
            x = LV[sel]; y = TX[sel, m, c]; xc = x - x.mean()
            return (xc * (y - y.mean())).sum() / (xc ** 2).sum()
        D[m, c] = sl1(dry) - sl1(wet)
P("(b) median dry-minus-wet slope diff (K per K), all cell-months:", round(float(np.median(D)), 3), " median |diff|:", round(float(np.median(np.abs(D))), 3))
rr = reg[LI]
P("(b) per region (index into the 46 scored regions): n cells, median signed diff, median |diff|")
mx = 0
for r in np.unique(rr):
    s = rr == r; d = D[:, s]
    med, ma = float(np.median(d)), float(np.median(np.abs(d))); mx = max(mx, abs(med))
    P(f"   region {r:2d}: cells {s.sum():3d}  median {med:+.3f}  median|.| {ma:.3f}")
P("(b) max over regions of |median signed diff|:", round(mx, 3))
(ROOT / "cache" / "log_a46_counts.txt").write_text("\n".join(out) + "\n")
