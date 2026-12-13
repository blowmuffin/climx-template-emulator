"""Divergence pass 10b, diagnostic only (saved lite arrays, no emulation). Every saved three-hold lite variant is scored
against the reference it was run against (pairing from research/d10b_refs.py: identical indices, then date):
whole run per hold-out; on the build-like years of 370 and 585 (late-like and two-sided, definitions of
research/d9a_windows.py, fixed from pick geometry at K=128 before any score); all of 126. Variant values are put in only
on the chosen years (score over all 86 years, metric unchanged). Placebo: the same substitution on NDRAW random year sets
of the same size (one set of draws per hold-out, shared by all options). Flip = not adopted, late-like delta > 0 and above
the placebo's 90th percentile on both 370 and 585, 126 whole >= -0.0003. Chance flips: each placebo draw taken as a fake
build-like set, counted the same way.
usage: python -P research/d10b_rescore.py"""
import sys; sys.path.insert(0, "src")
import numpy as np
import lite
from core import nearest_picks
from driver import SSPS, Driver

E, W5 = 2, 5
NDRAW = 1000
sc, thr = lite.scorer(), lite.thresholds()
Wm = sc.W

# (tag, reference, status, note)
OPTS = [
    # best-file cfg family (ref18post)
    ("tilt1", "ref18post", "closed", "A39 tilt=1"), ("sclip02", "ref18post", "closed", "A40 sclip=0.2"),
    ("amp0.85", "ref18post", "closed", "A35 amp 0.85"), ("amp0.95", "ref18post", "closed", "A35 amp 0.95"),
    ("amp1.0", "ref18post", "closed", "A35 amp 1.0"), ("asym1212", "ref18post", "closed", "asym spread"),
    ("sw_K_96", "ref18post", "closed", "K=96"), ("sw_center_0_4", "ref18post", "closed", "center 0.4"),
    ("sw_center_0_6", "ref18post", "closed", "center 0.6"), ("sw_sdw_0_sdc_1", "ref18post", "closed", "sd_warm0 sd_cold1"),
    ("sw_spread_0", "ref18post", "closed", "spread off"), ("sw_slow_1", "ref18post", "closed", "slow=1"),
    ("sw_gearly_1", "ref18post", "closed", "gearly 1"), ("sw_gearly_3", "ref18post", "closed", "gearly 3"),
    ("sw_hist_0", "ref18post", "closed", "no hist pool"), ("sw_same_0_6_0_31", "ref18post", "closed", "same_frac (A41)"),
    ("sw_so2_0_5", "ref18post", "closed", "so2 0.5"), ("sw_tlevel_1", "ref18post", "closed", "tlevel 1"),
    ("sw_tlevel_3", "ref18post", "closed", "tlevel 3"), ("sw_tlevel_7", "ref18post", "closed", "tlevel 7"),
    ("sw_wscale_0_5_wcand_1_74", "ref18post", "closed", "wscale 0.5"), ("sw_wscale_1_5_wcand_1_74", "ref18post", "closed", "wscale 1.5 (A41)"),
    ("a31_h1850", "ref18post", "closed", "A31 hist 1850"), ("a32_h1976", "ref18post", "closed", "A32 hist 1976"),
    ("a32_h1991", "ref18post", "closed", "A32 hist 1991"), ("a33_h05", "ref18post", "closed", "A33 h 0.5"),
    ("a33_h10", "ref18post", "closed", "A33 h 1.0"), ("a33_h10_1850", "ref18post", "closed", "A33 h1.0 +1850"),
    ("qeps005", "ref18post", "closed", "A43 qeps .05"), ("qeps03", "ref18post", "closed", "A43 qeps .3"),
    ("tasder", "ref18post", "closed", "A44 tasder"), ("k200_cprconst", "ref18post", "closed", "A26 cpr const"),
    ("v15_d4t05", "ref18post", "closed", "A29 donor"), ("v15_d4t10", "ref18post", "closed", "A29 donor"),
    ("v15_d8t10", "ref18post", "closed", "A29 donor"), ("v15_d4t05ctl", "ref18post", "control", "A29 donor ctl"),
    ("r_all61", "ref18post", "closed", "A22 Kp all"), ("r_all_q10", "ref18post", "closed", "A27 Kp all qdm1"),
    ("r_200_q10", "ref18post", "closed", "A27 qdm 1.0"),
    # qdm 0.8, Kp default family (v14_off = v13_off)
    ("ref18post", "v14_off", "adopted", "A17 Kp=200"),
    ("v13_cpr05", "v14_off", "closed", "A18 cpr .5"), ("v13_cpr10", "v14_off", "closed", "A18 cpr 1"),
    ("v13_cpr05ctl", "v14_off", "control", "A18 ctl"), ("v13_csd05", "v14_off", "closed", "A19 csd .5"),
    ("v13_qmonth", "v14_off", "closed", "A20 qmonth"), ("v14_cpr05const", "v14_off", "closed", "A26 const"),
    ("v14_cpr05constctl2", "v14_off", "control", "A26 ctl"), ("v14_cpr10const", "v14_off", "closed", "A26 const 1"),
    ("q_asym", "v14_off", "closed", "asym (q)"), ("q_h1850", "v14_off", "closed", "hist 1850 (q)"),
    ("q_quad", "v14_off", "closed", "quadratic"), ("q_ws10", "v14_off", "closed", "wscale 1.0 (q)"),
    ("q_ws15", "v14_off", "closed", "wscale 1.5 (q)"),
    # 12-10 base without rain mapping (v12off = v8off = v9off = ref)
    ("qdm08", "v12off", "adopted", "A16 qdm .8"), ("qdm05", "v12off", "closed", "qdm .5"),
    ("qdm10", "v12off", "closed", "qdm 1.0"), ("prc07", "v12off", "closed", "pr_clip .7"),
    ("c5lin", "v12off", "closed", "linear driver"), ("v8s0.5", "v12off", "closed", "slow .5"),
    ("v8s1", "v12off", "closed", "slow 1"), ("dwh03", "v12off", "closed", "driver hist w .3"),
    ("gm05", "v12off", "closed", "gm05"), ("gp05", "v12off", "closed", "gp05"),
    ("hy01", "v12off", "closed", "hy01"), ("hy10", "v12off", "closed", "hy10"), ("hy51", "v12off", "closed", "hy51"),
    ("sel04", "v12off", "closed", "so2_sel .4"), ("sel08", "v12off", "closed", "so2_sel .8"),
    ("so2a", "v12off", "closed", "so2 a"), ("so2b", "v12off", "closed", "so2 b"),
    ("b2m0", "v12off", "closed", "B1 b2m0"), ("b2m1", "v12off", "closed", "B1 b2m1"),
    ("b4m0", "v12off", "closed", "B1 b4m0"), ("b4m1", "v12off", "closed", "B1 b4m1"),
    ("b6m0", "v12off", "closed", "B1 b6m0"), ("b6m1", "v12off", "closed", "B1 b6m1"),
    ("b2m0perm", "v12off", "control", "B1 placebo"),
]


def geom(hold):
    train = [k for k in SSPS if k != hold]
    drv = Driver().fit(train)
    g = []
    for key in ["hist"] + train:
        gg = drv.template_level(train[0] if key == "hist" else key, E, W5)
        off = 0 if key == "hist" else 165
        g += [gg[off + j] for j, nd in enumerate(lite.META[key]["ndays"]) if nd == 365 and lite.META[key]["years"][j] >= 1961]
    g = np.array(g); gt = drv.level(hold, E)[165:]
    dg = g[nearest_picks(g, gt, 128)] - gt[:, None]
    up, gap = (dg > 0).mean(1), dg.mean(1)
    return (up >= 0.15) & (up <= 0.45) & (gap >= -0.45) & (gap <= -0.10), (up >= 0.40) & (up <= 0.65) & (np.abs(gap) < 0.12)


class Fast:
    """Score of P with Q substituted on year masks M (n, 86): same formula as core.Scorer.score."""
    def __init__(self, T, P, Q):
        T, P, Q = (np.asarray(a, np.float64) for a in (T, P, Q))
        self.var = T.var(0)                                   # (15, N)
        self.valid = self.var > 1e-6
        self.mse = ((T - P) ** 2).mean(0)
        self.D = ((T - Q) ** 2 - (T - P) ** 2)                # (86, 15, N)

    def score(self, M):
        M = np.atleast_2d(M).astype(np.float64)
        mse = self.mse[None] + np.einsum("ky,yin->kin", M, self.D) / 86.0
        r2 = 1.0 - mse / np.maximum(self.var, 1e-6)[None]
        n = np.where(self.valid[None], r2 / (2.0 - r2), 0.0)
        out = np.empty((M.shape[0], 15))
        for i in range(15):
            v = self.valid[i].astype(np.float64)
            den = Wm @ v; ok = den > 0
            num = (n[:, i] * v[None]) @ Wm.T
            out[:, i] = (num[:, ok] / den[ok]).mean(1)
        return np.nanmean(out, 1)


rng = np.random.default_rng(10)
HO = ["ssp370", "ssp585", "ssp126"]
TR = {h: lite.truth(h, thr) for h in HO}
masks, draws = {}, {}
for h in HO:
    ll, two = geom(h)
    masks[h] = (ll, two)
    k = int(ll.sum()) if h != "ssp126" else 0
    if k:
        draws[h] = np.zeros((NDRAW, 86), bool)
        for j in range(NDRAW):
            draws[h][j, rng.choice(86, k, replace=False)] = True
    print(f"# {h}: late-like {ll.sum()} years {[2015 + i for i in np.flatnonzero(ll)]}; two-sided {two.sum()}")

# check of the fast scorer against core.Scorer on one case
_P = np.load("cache/pred_lite_ssp370_ref18post.npy"); _Q = np.load("cache/pred_lite_ssp370_tilt1.npy")
_R = _P.astype(np.float64).copy(); _R[masks["ssp370"][0]] = _Q[masks["ssp370"][0]]
_f = Fast(TR["ssp370"], _P, _Q)
print(f"# fast-scorer check: {(_f.score(masks['ssp370'][0]) - _f.score(np.zeros(86)))[0]:+.7f} vs "
      f"{sc.score(TR['ssp370'], _R)[0] - sc.score(TR['ssp370'], _P)[0]:+.7f}")

rows, chance = [], []
for tag, ref, status, note in OPTS:
    r = dict(tag=tag, ref=ref, status=status, note=note)
    for h in HO:
        P = np.load(f"cache/pred_lite_{h}_{ref}.npy"); Q = np.load(f"cache/pred_lite_{h}_{tag}.npy")
        f = Fast(TR[h], P, Q)
        b = f.score(np.zeros(86))[0]
        r[h + "_whole"] = f.score(np.ones(86))[0] - b
        if h == "ssp126":
            continue
        ll, two = masks[h]
        r[h + "_ll"] = f.score(ll)[0] - b
        r[h + "_two"] = f.score(two)[0] - b
        pl = f.score(draws[h]) - b
        r[h + "_p90"] = np.percentile(pl, 90); r[h + "_p50"] = np.percentile(pl, 50)
        r[h + "_pct"] = (pl < r[h + "_ll"]).mean() * 100
        r[h + "_pl"] = pl
    n370, n585 = masks["ssp370"][0].sum(), masks["ssp585"][0].sum()
    r["est"] = 56 * 0.5 * (r["ssp370_ll"] / n370 + r["ssp585_ll"] / n585) + 30 * r["ssp126_whole"] / 86
    r["flip"] = (status != "adopted" and r["ssp370_ll"] > 0 and r["ssp585_ll"] > 0 and r["ssp370_ll"] > r["ssp370_p90"]
                 and r["ssp585_ll"] > r["ssp585_p90"] and r["ssp126_whole"] >= -0.0003)
    rows.append(r)

print("\n| option | ref | status | whole 370 | whole 585 | whole 126 | late-like 370 (pctl) | late-like 585 (pctl) | placebo p50/p90 370 | placebo p50/p90 585 | two-sided 370 / 585 | build est | flip |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in rows:
    print(f"| {r['tag']} ({r['note']}) | {r['ref']} | {r['status']} | {r['ssp370_whole']:+.5f} | {r['ssp585_whole']:+.5f} | {r['ssp126_whole']:+.5f} | "
          f"{r['ssp370_ll']:+.5f} ({r['ssp370_pct']:.0f}) | {r['ssp585_ll']:+.5f} ({r['ssp585_pct']:.0f}) | "
          f"{r['ssp370_p50']:+.5f}/{r['ssp370_p90']:+.5f} | {r['ssp585_p50']:+.5f}/{r['ssp585_p90']:+.5f} | "
          f"{r['ssp370_two']:+.5f} / {r['ssp585_two']:+.5f} | {r['est']:+.5f} | {'FLIP' if r['flip'] else ''} |")

# chance: placebo draw j as a fake late-like set (370 and 585 draws are independent)
scan = [r for r in rows if r["status"] != "adopted"]
cnt = np.zeros(NDRAW, int)
for r in scan:
    a = (r["ssp370_pl"] > 0) & (r["ssp370_pl"] > r["ssp370_p90"])
    b = (r["ssp585_pl"] > 0) & (r["ssp585_pl"] > r["ssp585_p90"])
    cnt += (a & b & (r["ssp126_whole"] >= -0.0003)).astype(int)
nflip = sum(r["flip"] for r in rows)
print(f"\n# options scanned (not adopted): {len(scan)}; flips observed: {nflip}; "
      f"chance flips per placebo draw: mean {cnt.mean():.2f}, P(>= observed) {(cnt >= nflip).mean():.3f}, "
      f"distribution {np.bincount(cnt).tolist()}")
# sign-agreement count, weaker criterion: late-like > 0 on both and 126 >= -0.0003
weak = sum((r["ssp370_ll"] > 0) & (r["ssp585_ll"] > 0) & (r["ssp126_whole"] >= -0.0003) for r in scan)
print(f"# weak criterion (late-like > 0 on both, 126 >= -0.0003): {weak} of {len(scan)}")
