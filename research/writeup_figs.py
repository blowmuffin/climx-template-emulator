"""Figures of docs/WRITEUP.md, all from files on disk (no simulated data).
Usage: .venv/Scripts/python.exe -P research/writeup_figs.py   ->  docs/figs/fig*.png
Sources: cache/annual.npz + src/driver.py (fig 2, 3), cache/lite_*.npy (fig 4, lite grid),
cache/v27{a,b,c}0 (fig 5, 6: native hold-outs of the K=160 single-pool cfg), the board scores of
EXPERIMENTS.md (fig 7).
"""
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import driver as D  # noqa: E402

OUT = ROOT / "docs" / "figs"
OUT.mkdir(parents=True, exist_ok=True)
C = ROOT / "cache"

INK, INK2, GRID = "#191919", "#666666", "#e4e4e4"
BLUE, ORANGE, AQUA, VIOLET = "#257de0", "#f47230", "#00b894", "#6a4ce2"
COL = {"hist": "#8a8a8a", "ssp126": BLUE, "ssp370": ORANGE, "ssp585": AQUA, "ssp245": INK}
NAME = {"hist": "historical", "ssp126": "SSP1-2.6", "ssp370": "SSP3-7.0", "ssp585": "SSP5-8.5",
        "ssp245": "SSP2-4.5 (target)"}
plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans", "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
                     "legend.frameon": False, "savefig.dpi": 170, "savefig.bbox": "tight",
                     "axes.titlesize": 10.5, "axes.titleweight": "bold", "axes.titlelocation": "left"})
IDX = ["TXx", "TNn", "SU", "TR", "FD", "ID", "WSDI", "CSDI", "GSL", "Rx5day", "CDD", "CWD", "R95p", "R10mm", "SDII"]
YRS = np.arange(1850, 2101)


def save(fig, name):
    fig.savefig(OUT / name)
    plt.close(fig)
    print("wrote", name)


# ---------------------------------------------------------------- fig 1: pipeline
def fig1():
    fig, ax = plt.subplots(figsize=(11, 4.6))
    ax.set_xlim(0, 113); ax.set_ylim(0, 46); ax.axis("off")

    def box(x, y, w, h, title, body, fc="#ffffff", ec=INK2):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=1.0", fc=fc, ec=ec, lw=1.1))
        ax.text(x + w / 2, y + h - 1.6, title, ha="center", va="top", fontsize=9.5, fontweight="bold", color=INK)
        ax.text(x + w / 2, y + h - 5.2, body, ha="center", va="top", fontsize=8.2, color=INK2, linespacing=1.35)

    def arrow(x0, y0, x1, y1):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1.2))

    soft = "#eef4fc"
    box(1, 27, 20, 16, "SSP2-4.5 forcings", "greenhouse-gas\nconcentrations,\nSO2 emissions\n(annual, global)")
    box(25, 27, 20, 16, "1  Warming level", "effective forcing ->\nfive response boxes\n(2 to 500 years)\n= g(y) per year", soft)
    box(49, 27, 20, 16, "2  Template picks", "for each target year:\nthe K training years\nnearest in level\n(two pools)", soft)
    box(73, 27, 22, 16, "3-6  Mapping", "each template year is\nmoved to the target level,\nper cell and month (daily\ntas, tasmax, tasmin, pr)", soft)
    box(1, 3, 44, 16, "Training data (daily, 192 x 288)",
        "historical 1850-2014, SSP1-2.6, SSP3-7.0, SSP5-8.5\nused three times: fit of the warming-level model,\npool of template years, fit of the per-cell response")
    box(49, 3, 20, 16, "7  Official indices", "15 ETCCDI indices\nper member,\nthresholds from\nhistorical 1961-1990", soft)
    box(73, 3, 22, 16, "8  Mean of members", "unweighted, over\n160 + 160 temperature and\n200 + 200 rain members\n-> 86 annual maps", soft)
    box(99, 3, 13, 16, "Submission", "15 indices x\n86 years x\n192 x 288")
    for x in (21.3, 45.3, 69.3):
        arrow(x, 35, x + 3.4, 35)
    arrow(84, 26.7, 59, 19.4)
    arrow(69.3, 11, 72.7, 11); arrow(95.3, 11, 98.7, 11)
    arrow(22, 19.3, 30, 26.7); arrow(34, 19.3, 55, 26.7); arrow(40, 19.3, 78, 26.7)
    save(fig, "fig1_pipeline.png")


# ---------------------------------------------------------------- fig 2: warming level
def fig2():
    d = D.Driver().fit(D.SSPS)
    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    g_h = D.series("ssp126")[1][:165]
    ax.plot(YRS[:165], g_h, color=COL["hist"], lw=0.8, alpha=0.9)
    for k in D.SSPS:
        g = D.series(k)[1]
        ax.plot(YRS[165:], g[165:], color=COL[k], lw=0.8, alpha=0.75)
        p = d.predict(k)
        ax.plot(YRS[165:], p[165:], color=COL[k], lw=2)
        ax.text(2101.5, p[250], NAME[k], color=INK, va="center", fontsize=9)
    ax.plot(YRS[:165], d.predict("ssp126")[:165], color=COL["hist"], lw=2)
    p = d.level("ssp245", early=2)
    ax.plot(YRS[165:], p[165:], color=INK, lw=2.2, ls=(0, (5, 2)))
    ax.text(2101.5, p[250], NAME["ssp245"], color=INK, va="center", fontsize=9, fontweight="bold")
    ax.text(1856, g_h.max() + 0.25, "thin: the climate model's annual global-mean temperature\nthick: fitted warming level   dashed: prediction for the target",
            fontsize=8.5, color=INK2, va="bottom")
    ax.set_xlim(1850, 2100); ax.set_xlabel("year"); ax.set_ylabel("global-mean near-surface temperature (K)")
    ax.set_title("Warming level from the forcings")
    fig.subplots_adjust(right=0.82)
    save(fig, "fig2_warming_level.png")
    return d


# ---------------------------------------------------------------- fig 3: template picks
def pool(d, start):
    """(level, year, key) of the pool years: historical from `start` to 2013 and the three SSPs 2015-2099
    (years with 365 days)."""
    lev, yr, key = [], [], []
    h = d.template_level("ssp126", early=2, window=5)
    for y in range(start, 2014):
        lev.append(h[y - 1850]); yr.append(y); key.append("hist")
    for k in D.SSPS:
        t = d.template_level(k, early=2, window=5)
        for y in range(2015, 2100):
            lev.append(t[y - 1850]); yr.append(y); key.append(k)
    return np.array(lev), np.array(yr), np.array(key)


def fig3(d):
    g = d.level("ssp245", early=2)
    lev, yr, key = pool(d, 1961)
    K = 160
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    for k in ["hist"] + D.SSPS:
        m = key == k
        ax.scatter(yr[m], lev[m], s=9, color=COL[k], alpha=0.35, linewidths=0, label=NAME[k])
    ax.plot(YRS[165:], g[165:], color=INK, lw=2, ls=(0, (5, 2)), label=NAME["ssp245"])
    dist = []
    for y in range(2015, 2101):
        o = np.argsort(np.abs(lev - g[y - 1850]))[:K]
        dist.append(np.abs(lev[o] - g[y - 1850]).mean())
    for y in (2030, 2060, 2090):
        o = np.argsort(np.abs(lev - g[y - 1850]))[:K]
        lo, hi = lev[o].min(), lev[o].max()
        ax.axhspan(lo, hi, color=VIOLET, alpha=0.10, lw=0)
        ax.scatter(yr[o], lev[o], s=13, facecolors="none", edgecolors=VIOLET, linewidths=0.7)
        ax.scatter([y], [g[y - 1850]], s=60, color=INK, zorder=5, edgecolors="white", linewidths=1.5)
        ax.text(1963, hi + 0.03, f"target {y}: its {K} nearest years span {lo:.2f} to {hi:.2f} K", fontsize=8.5,
                color=INK, va="bottom")
    ax.set_xlim(1960, 2101); ax.set_xlabel("year of the training run"); ax.set_ylabel("warming level (K)")
    ax.set_title("Template years of three target years (1961 pool, K = 160)")
    ax.legend(loc="lower right", fontsize=8.5, ncol=1, markerscale=1.6)
    save(fig, "fig3_template_picks.png")
    print("  pool size 1961:", len(lev), " mean |level distance| of the 160 picks, average over target years: %.3f K" % np.mean(dist),
          " min/max over years %.3f / %.3f" % (min(dist), max(dist)))
    l2 = pool(d, 1850)[0]
    d2 = [np.abs(np.sort(np.abs(l2 - g[y - 1850]))[:K]).mean() for y in range(2015, 2101)]
    print("  pool size 1850:", len(l2), " mean distance %.3f K" % np.mean(d2))


# ---------------------------------------------------------------- fig 4: per-cell response (lite grid)
def fig4(d):
    meta = json.load(open(C / "lite_meta.json"))
    print("  lite meta keys:", list(meta.keys()))
    lat = np.array(meta.get("lat", [])); lon = np.array(meta.get("lon", []))
    cell = 9 * 18 + 1 if not len(lat) else int(np.argmin(np.abs(lat - 50))) * 18 + int(np.argmin(np.abs(lon - 20)))
    label = "one cell of the coarse development grid" if not len(lat) else \
        f"one cell of the coarse development grid ({lat[cell // 18]:.0f} N, {lon[cell % 18]:.0f} E)"
    days = slice(181, 212)                                   # July in the 365-day calendar
    lev, mu, sd, key = [], [], [], []
    h = d.template_level("ssp126", early=2, window=5)
    x = np.load(C / "lite_hist_tasmax.npy", mmap_mode="r")
    for y in range(1961, 2014):
        v = np.asarray(x[y - 1850, days, cell]); lev.append(h[y - 1850]); mu.append(v.mean()); sd.append(v.std()); key.append("hist")
    keep = {}
    for k in D.SSPS:
        x = np.load(C / f"lite_{k}_tasmax.npy", mmap_mode="r"); t = d.template_level(k, early=2, window=5)
        for y in range(2015, 2100):
            v = np.asarray(x[y - 2015, days, cell]); lev.append(t[y - 1850]); mu.append(v.mean()); sd.append(v.std()); key.append(k)
            if k == "ssp585" and y == 2040:
                keep = dict(v=v.copy(), g=t[y - 1850])
    lev, mu, sd, key = map(np.array, (lev, mu, sd, key))
    A = np.stack([np.ones_like(lev), lev], 1)
    cm = np.linalg.lstsq(A, mu, rcond=None)[0]; cs = np.linalg.lstsq(A, np.log(sd), rcond=None)[0]
    fig, axs = plt.subplots(1, 3, figsize=(12.5, 3.9))
    gx = np.linspace(lev.min(), lev.max(), 50)
    for k in ["hist"] + D.SSPS:
        m = key == k
        axs[0].scatter(lev[m], mu[m], s=10, color=COL[k], alpha=0.55, linewidths=0, label=NAME[k])
        axs[1].scatter(lev[m], sd[m], s=10, color=COL[k], alpha=0.55, linewidths=0)
    axs[0].plot(gx, cm[0] + cm[1] * gx, color=INK, lw=2)
    axs[1].plot(gx, np.exp(cs[0] + cs[1] * gx), color=INK, lw=2)
    axs[0].set_title("July mean of daily maximum temperature"); axs[0].set_xlabel("warming level of the year (K)"); axs[0].set_ylabel("K")
    axs[0].legend(fontsize=8, loc="upper left", markerscale=1.5)
    axs[1].set_title("Day-to-day spread within July"); axs[1].set_xlabel("warming level of the year (K)"); axs[1].set_ylabel("K")
    gy = d.level("ssp245", early=2)[2080 - 1850]
    v, gi = keep["v"], keep["g"]
    mui, muy = cm[0] + cm[1] * gi, cm[0] + cm[1] * gy
    new = mui + 0.9 * (muy - mui) + (v - mui) * np.exp(cs[1] * (gy - gi))
    dd = np.arange(1, 32)
    axs[2].plot(dd, v, color=AQUA, lw=2, marker="o", ms=3.5, label=f"template: SSP5-8.5, 2040 (level {gi:.2f} K)")
    axs[2].plot(dd, new, color=INK, lw=2, marker="o", ms=3.5, label=f"mapped to SSP2-4.5, 2080 (level {gy:.2f} K)")
    axs[2].set_title("One template July before and after mapping"); axs[2].set_xlabel("day of July"); axs[2].set_ylabel("K")
    axs[2].legend(fontsize=8, loc="upper center"); axs[2].set_ylim(v.min() - 0.8, new.max() + 4.5)
    fig.suptitle("Per-cell response, shown for " + label, x=0.01, ha="left", fontsize=9.5, color=INK2, y=1.02)
    fig.tight_layout()
    save(fig, "fig4_response.png")
    print("  slope of July mean %.2f K per K, of log spread %.3f per K" % (cm[1], cs[1]))


# ---------------------------------------------------------------- fig 5: one cell, truth against emulated mean
def fig5():
    p = np.load(C / "v27a0" / "loso_ssp370_pred.npy"); t = np.load(C / "v27a0" / "loso_ssp370_truth.npy")
    yrs = np.arange(2015, 2101)
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 3.8))
    for ax, i in zip(axs, (0, 6)):
        tv, pv = t[:, i].astype(np.float64), p[:, i].astype(np.float64)
        var = tv.var(0)
        ok = var > 1e-6
        r2 = 1 - ((tv - pv) ** 2).mean(0) / np.where(ok, var, 1)
        n = np.where(ok, r2 / (2 - r2), np.nan)
        med = np.nanmedian(n)
        c = int(np.nanargmin(np.abs(n - med)))
        ax.plot(yrs, tv[:, c], color=ORANGE, lw=1.3, label="climate model (one realization)")
        ax.plot(yrs, pv[:, c], color=INK, lw=2.2, label="emulator (mean of members)")
        unit = "K" if i == 0 else "days per year"
        ax.set_title(f"{IDX[i]} in one land cell (score of this cell {n[c]:.2f}, the median cell)")
        ax.set_xlabel("year"); ax.set_ylabel(unit)
        print(f"  {IDX[i]}: median cell nNSE {med:.3f}")
    axs[0].legend(fontsize=8.5, loc="upper left")
    fig.suptitle("SSP3-7.0 held out of training, full resolution", x=0.01, ha="left", fontsize=9.5, color=INK2, y=1.02)
    fig.tight_layout()
    save(fig, "fig5_one_cell.png")


# ---------------------------------------------------------------- fig 6: score per index on the hold-outs
def fig6():
    per = {}
    for dname, k in (("v27c0", "ssp126"), ("v27a0", "ssp370"), ("v27b0", "ssp585")):
        r = json.load(open(C / dname / "result.json"))["loso"][k][0]
        per[k] = (r["total"], r["per"])
    fig, ax = plt.subplots(figsize=(11.5, 4.2))
    w = 0.26
    for j, k in enumerate(("ssp126", "ssp370", "ssp585")):
        ax.bar(np.arange(15) + (j - 1) * (w + 0.02), per[k][1], width=w, color=COL[k],
               label=f"{NAME[k]} held out (all indices: {per[k][0]:.3f})")
    ax.axhline(0, color=INK2, lw=0.9)
    ax.axvline(8.5, color=INK2, lw=0.8, ls=":")
    ax.text(4, 0.66, "temperature indices", ha="center", fontsize=9, color=INK2)
    ax.text(11.5, 0.66, "precipitation indices", ha="center", fontsize=9, color=INK2)
    ax.set_xticks(np.arange(15)); ax.set_xticklabels(IDX); ax.set_ylabel("region-wise nNSE"); ax.set_ylim(-0.05, 0.72)
    ax.grid(axis="x", visible=False)
    ax.set_title("Score per index on the three hold-outs (full resolution, single-pool K = 160)")
    ax.legend(fontsize=8.5, loc="upper right", bbox_to_anchor=(1.0, 0.9))
    save(fig, "fig6_per_index.png")
    for k in per:
        print(" ", k, "%.5f" % per[k][0], np.round(per[k][1], 3).tolist())


# ---------------------------------------------------------------- fig 7: public board
def fig7():
    steps = [("12-07", "v3", "full resolution,\n128 members", 0.10185), ("12-08", "v7lin", "linear path\n(comparison)", 0.09508),
             ("12-09", "v7", "pool centring", 0.10262), ("12-10", "v9sat", "saturated cells", 0.10406),
             ("12-11", "v11kp", "rain mapping,\n200 rain members", 0.10490), ("12-12", "v14k", "160 members", 0.10524),
             ("12-13", "v17tilt", "two-sided picks", 0.10465), ("12-14", "v18h1850", "pool from 1850", 0.10508),
             ("12-15", "v19mix", "both pools\ntogether", 0.10526)]
    fig, ax = plt.subplots(figsize=(11.5, 4.3))
    x = np.arange(len(steps)); s = np.array([q[3] for q in steps])
    kept = [0, 2, 3, 4, 5, 8]
    ax.plot(x[kept], s[kept], color=BLUE, lw=2, zorder=2)
    ax.scatter(x, s, s=55, color=[BLUE if i in kept else "#b0b0b0" for i in range(len(x))], zorder=3, edgecolors="white", linewidths=1.5)
    for i, q in enumerate(steps):
        up = i not in (1, 6, 7)
        ax.text(i, s[i] + (0.0006 if up else -0.0007), f"{q[3]:.5f}", ha="center", va="bottom" if up else "top", fontsize=8.5, color=INK)
    ax.axhline(0.10015, color=INK2, lw=0.9, ls=":")
    ax.text(len(x) - 0.55, 0.10015 - 0.00015, "public analog-year recipe, 0.10015", ha="right", va="top", fontsize=8.5, color=INK2)
    ax.set_xticks(x); ax.set_xticklabels([f"{q[0]}\n{q[1]}\n{q[2]}" for q in steps], fontsize=8)
    ax.set_ylim(0.0935, 0.1068); ax.set_ylabel("public score (region-wise nNSE)"); ax.grid(axis="x", visible=False)
    ax.set_title("Public score of each upload (blue: the line of kept changes; grey: comparison or not kept)")
    save(fig, "fig7_board.png")


if __name__ == "__main__":
    fig1()
    d = fig2()
    fig3(d)
    fig4(d)
    fig5()
    fig6()
    fig7()
