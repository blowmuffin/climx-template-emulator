"""Build v9 research tools (nothing a submission reads).

  python -P research/v9_scores.py window tags=a,b[,..] [ref=v8off] [holds=ssp370,ssp126,ssp585]
      Scores saved lite predictions cache/pred_lite_<hold>_<tag>.npy against the lite truth (same scorer as
      research/lite_cv.py) over: all years, 2071-2100, 2015-2040, and the in-range years (target level of the
      held-out run, leave-one-out driver fit with the v7 template settings, not above the highest template level
      of its pool). One line per tag and hold-out with the four totals and their differences to the reference.
  python -P research/v9_scores.py picks [scales=0,0.2,0.4,0.8] [K=128]
      Template-choice diagnostic of so2_sel (no emulation): per period the share of members by source run,
      mean |level difference|, mean |log-sulphur difference|, distinct templates, share changed from scale 0;
      for the three leave-one-out fits and the full fit with target SSP2-4.5.
v7 lite settings: hist from 1961, tlevel=5, gearly=2 (template level = fit + early anomaly + 5-yr residual).
"""
import sys; sys.path.insert(0, "src")
import numpy as np
import lite
from core import nearest_picks
from driver import SSPS, Driver, series
from pipeline import members, pick_table

HISTFROM, TLEVEL, GEARLY = 1961, 5, 2
WIN = {"all": slice(0, 86), "2071-2100": slice(56, 86), "2015-2040": slice(0, 26)}


def pool_levels(drv, train):
    pool, g = [], []
    for key in ["hist"] + train:
        gg = drv.template_level(train[0] if key == "hist" else key, GEARLY, TLEVEL, 1.0)
        gg = gg[:165] if key == "hist" else gg[165:]
        for j, nd in enumerate(lite.META[key]["ndays"]):
            y = lite.META[key]["years"][j]
            if nd == 365 and y >= HISTFROM:
                pool.append((key, j, y)); g.append(gg[j])
    return pool, np.array(g)


def target_level(drv, train, key):
    g_t = drv.predict(key)[165:].copy()
    g_t[:GEARLY] += np.mean([(series(k)[1] - drv.predict(k))[165:165 + GEARLY] for k in train], 0)
    return g_t


def window(o):
    tags = o["tags"].split(","); ref = o.get("ref", "v8off")
    holds = o.get("holds", "ssp370,ssp126,ssp585").split(",")
    sc, thr = lite.scorer(), lite.thresholds()
    for hold in holds:
        train = [k for k in SSPS if k != hold]
        drv = Driver().fit(train)
        _, g = pool_levels(drv, train)
        g_t = target_level(drv, train, hold)
        inr = np.flatnonzero(g_t <= g.max())
        yrs = 2015 + inr
        contiguous = len(inr) == 0 or (inr[-1] - inr[0] + 1 == len(inr))
        print(f"{hold}: in-range years {yrs.min()}-{yrs.max()} ({len(inr)} years{'' if contiguous else ', not contiguous'}); "
              f"max template level {g.max():.3f}, target level 2100 {g_t[-1]:.3f}")
        tr = lite.truth(hold, thr)
        wins = dict(WIN, inrange=inr)

        def scores(tag):
            p = np.load(f"cache/pred_lite_{hold}_{tag}.npy")
            return {w: sc.score(tr[s], p[s])[0] for w, s in wins.items()}

        r0 = scores(ref)
        for tag in [ref] + [t for t in tags if t != ref]:
            r = r0 if tag == ref else scores(tag)
            print(f"  {tag:>12s} {hold}: " + "  ".join(f"{w} {r[w]:.5f} ({r[w] - r0[w]:+.5f})" for w in wins), flush=True)


def picks(o):
    scales = [float(x) for x in o.get("scales", "0,0.2,0.4,0.8").split(",")]
    K = int(o.get("K", 128))
    for hold in SSPS + ["ssp245"]:
        train = SSPS if hold == "ssp245" else [k for k in SSPS if k != hold]
        drv = Driver().fit(train)
        pool, g = pool_levels(drv, train)
        g_t = target_level(drv, train, hold)
        base = None
        print(f"== target {hold} (fit on {'+'.join(train)}), pool {len(pool)} years, K={K}")
        for s in scales:
            mb = members(pool, g, g_t, drv, hold, GEARLY, dict(so2_sel=1.0))
            sel = dict(mb["sel"], x2_scale=s)
            pk = nearest_picks(mb["P"][:, 0], mb["P_t"][:, 0], K, mb["same"], (), 0.0, 1.0, mb["exclude"], **sel)
            if base is None:
                base = pk
            for r in pick_table(pool, mb["src"], pk, sel["x2_pool"], sel["x2_tgt"], mb["P"][:, 0], mb["P_t"][:, 0], base):
                sh = r["share"]
                print(f"| {hold} | {s:g} | {r['period']} | {sh['hist']:.2f} | {sh['ssp126']:.2f} | {sh['ssp370']:.2f} | "
                      f"{sh['ssp585']:.2f} | {r['dg']:.3f} | {r['dx']:.3f} | {r['distinct']} | {r['changed']:.2f} |")


if __name__ == "__main__":
    mode = sys.argv[1]
    o = dict(a.split("=") for a in sys.argv[2:])
    {"window": window, "picks": picks}[mode](o)
