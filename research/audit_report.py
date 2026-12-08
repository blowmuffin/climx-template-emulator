"""Summarise the audit JSON files (research/audit_full.py) as markdown tables for docs/DATA_AUDIT.md.
Usage: .venv/Scripts/python.exe -P research/audit_report.py cache/audit/audit_*.json > cache/audit/tables.md
"""
import json
import sys

import numpy as np

FILES = ["hist1", "hist2", "ssp126", "ssp370", "ssp585", "forcings_all", "ssp245"]
DAILY = ["tas", "tasmax", "tasmin", "pr", "huss", "psl", "sfcWind"]


def merge(paths):
    R = {"inventory": {}, "time": {}, "C": {}, "D": {}, "E": None, "F": None, "G": None, "errors": [], "task_seconds": []}
    for p in paths:
        r = json.load(open(p))
        for k in ("inventory", "time", "D"):
            R[k].update(r[k])
        for key, vs in r["C"].items():
            for v, d in vs.items():
                R["C"].setdefault(key, {}).setdefault(v, {}).update(d)
        for k in ("E", "F", "G"):
            if r.get(k):
                R[k] = r[k]
        R["errors"] += [dict(e, part=r["part"]) for e in r["errors"]]
        R["task_seconds"] += [[r["part"]] + t for t in r["task_seconds"]]
    return R


def at(w):
    return f"{w[0]}, {w[1]:.2f}N, {w[2]:.2f}E" if w else "-"


def g(x, n=4):
    if isinstance(x, str):
        return x
    if x is None:
        return "-"
    if isinstance(x, (int, np.integer)):
        return f"{x:,}"
    return f"{x:.{n}g}"


def section_A(R):
    print("### A. Inventory\n")
    print("| file | GB | experiment_id | variant | parent / branch | daily vars | other vars |")
    print("|---|---|---|---|---|---|---|")
    for k in FILES:
        I = R["inventory"].get(k)
        if not I:
            continue
        ga = I["global_attrs"]
        br = f"{ga.get('parent_experiment_id', '-')} / {ga.get('branch_time_in_parent', '-')}"
        print(f"| {I['file'].replace('NorESM2-MM_r1i1p1f1_with_forcing_', '')} | {I['bytes'] / 2**30:.2f} | {ga.get('experiment_id', '-')} | "
              f"{ga.get('variant_label', '-')} | {br} | {', '.join(I['daily_vars'])} | {', '.join(I['other_vars'])} |")
    print()
    for k in FILES:
        I = R["inventory"].get(k)
        if I and I.get("forcing_scenario"):
            print(f"- `{k}` forcing_scenario = {I['forcing_scenario']}")
    print("\n| file | variable | shape | dtype | chunks | compression | _FillValue | units | long_name |")
    print("|---|---|---|---|---|---|---|---|---|")
    for k in FILES:
        I = R["inventory"].get(k)
        if not I:
            continue
        for v, d in sorted(I["datasets"].items()):
            a = d["attrs"]
            print(f"| {k} | {v} | {d['shape']} | {d['dtype']} | {d['chunks']} | {d['compression']}{d['compression_opts'] or ''}"
                  f"{'+shuffle' if d['shuffle'] else ''} | {a.get('_FillValue', '-')} | {a.get('units', '-')} | {str(a.get('long_name', '-'))[:50]} |")
    print()


def section_B(R):
    print("### B. Axes\n")
    print("| file | first | last | steps | years | years not 365 days (missing) | gaps | dups | calendar | time of day |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for k in FILES:
        t = R["time"].get(k)
        if not t or "error" in t:
            continue
        odd = "; ".join(f"{y}: {n} ({', '.join(t['odd_years_detail'][y]['missing_days'])})" for y, n in t["years_not_365"].items()) or "none"
        print(f"| {k} | {t['first']} | {t['last']} | {t['n_steps']:,} | {t['n_years']} | {odd} | {t['n_gaps']} | {t['n_duplicates']} | "
              f"{t['calendar']} | {t['frac_of_day']} |")
    lats = {k: np.asarray(I["datasets"]["lat"]["values"]) for k, I in R["inventory"].items() if "lat" in I["datasets"]}
    lons = {k: np.asarray(I["datasets"]["lon"]["values"]) for k, I in R["inventory"].items() if "lon" in I["datasets"]}
    k0 = next(iter(lats))
    print(f"\nlat equal across files: {all(np.array_equal(lats[k0], x) for x in lats.values())}; "
          f"lon equal: {all(np.array_equal(lons[k0], x) for x in lons.values())}; lat[0], lat[-1] = {lats[k0][0]:.4f}, {lats[k0][-1]:.4f}; "
          f"lon[0], lon[-1] = {lons[k0][0]}, {lons[k0][-1]}\n")


def section_C(R):
    print("### C. Values (all years read unless stated)\n")
    print("| file | var | years read | non-finite | fill | stuck days | min (where) | max (where) | global mean first -> last year |")
    print("|---|---|---|---|---|---|---|---|---|")
    for k in FILES:
        C = R["C"].get(k)
        if not C:
            continue
        for v in DAILY:
            if v not in C:
                continue
            d = C[v]
            ys = sorted(d, key=int)
            mn = min(ys, key=lambda y: d[y]["min"])
            mx = max(ys, key=lambda y: d[y]["max"])
            tot = lambda f: sum(d[y][f] for y in ys)
            print(f"| {k} | {v} | {len(ys)} ({ys[0]}-{ys[-1]}) | {tot('nonfinite')} | {tot('fill')} | {tot('stuck_days')} | "
                  f"{g(d[mn]['min'])} ({at(d[mn]['min_at'])}) | {g(d[mx]['max'])} ({at(d[mx]['max_at'])}) | "
                  f"{g(d[ys[0]]['gmean'], 5)} -> {g(d[ys[-1]]['gmean'], 5)} |")
    print("\nPrecipitation:\n")
    print("| file | negative values | most negative (kg m-2 s-1) | largest daily (mm/day, where) | share of exact zeros |")
    print("|---|---|---|---|---|")
    for k in FILES:
        d = R["C"].get(k, {}).get("pr")
        if not d:
            continue
        ys = sorted(d, key=int)
        mx = max(ys, key=lambda y: d[y]["max"])
        print(f"| {k} | {sum(d[y]['neg'] for y in ys):,} | {g(min(d[y]['min'] for y in ys))} | {d[mx]['max_mm_day']:.1f} "
              f"({at(d[mx]['max_at'])}) | {np.mean([d[y]['zero_frac'] for y in ys]):.4f} |")
    print("\nTemperature consistency (counts of cell-days over all years; tolerance 0.01 K unless stated):\n")
    print("| file | tasmax<tasmin | ... by >0.1 K | ... on land | tas>tasmax | ... by >0.5 K | tas<tasmin | ... by >0.5 K | worst tasmax-tasmin | worst tas-tasmax | worst tasmin-tas |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for k in FILES:
        t = R["C"].get(k, {}).get("_temp_consistency")
        if not t:
            continue
        s = lambda f: sum(x[f] for x in t.values())
        print(f"| {k} | {s('tx_lt_tn'):,} | {s('tx_lt_tn_01'):,} | {s('tx_lt_tn_land'):,} | {s('tas_gt_tx'):,} | {s('tas_gt_tx_05'):,} | "
              f"{s('tas_lt_tn'):,} | {s('tas_lt_tn_05'):,} | {min(x['worst_tx_minus_tn'] for x in t.values()):.3f} | "
              f"{max(x['worst_tas_minus_tx'] for x in t.values()):.3f} | {max(x['worst_tn_minus_tas'] for x in t.values()):.3f} |")
    print()


def section_D(R, annual="cache/annual.npz", annual_lite="cache/annual_lite.npz"):
    print("### D. Consistency with earlier series and with the lite release\n")
    z, zl = np.load(annual), np.load(annual_lite)
    print("| file | years | max abs diff vs cache/annual.npz G_ (K) | mean diff vs annual_lite.npz G_ (K) | sd of that diff | max abs |")
    print("|---|---|---|---|---|---|")
    for k, gk, y0 in (("hist1", "G_hist", 1850), ("hist2", "G_hist", 1850), ("ssp126", "G_ssp126", 2015),
                      ("ssp370", "G_ssp370", 2015), ("ssp585", "G_ssp585", 2015)):
        d = R["C"].get(k, {}).get("tas")
        if not d:
            continue
        ys = np.array(sorted(int(y) for y in d))
        gm = np.array([d[str(y)]["gmean"] for y in ys])
        a, b = z[gk][ys - y0], zl[gk][ys - y0]
        print(f"| {k} | {len(ys)} | {np.abs(gm - a).max():.2e} | {(gm - b).mean():+.4f} | {(gm - b).std():.4f} | {np.abs(gm - b).max():.4f} |")
    print("\nLite field against the full field (sample days of one year per file):\n")
    print("| file | year | var | lite coords = block-mean coords | block mean rms / corr | cos-lat block mean rms | best sub-sample (offset) rms / corr |")
    print("|---|---|---|---|---|---|---|")
    for k in FILES:
        D = R["D"].get(k)
        if not D:
            continue
        for v in ("tas", "pr"):
            x = D[v]
            sc = 86400.0 if v == "pr" else 1.0
            print(f"| {k} | {D['year']} | {v} | lat {D['lite_lat_minus_blockmean_lat']:.1e}, lon {D['lite_lon_minus_blockmean_lon']:.1e} | "
                  f"{x['block_mean']['rms'] * sc:.3g} / {x['block_mean']['corr']:.6f} | {x['block_mean_coslat']['rms'] * sc:.3g} | "
                  f"{x['best_subsample']['rms'] * sc:.3g} / {x['best_subsample']['corr']:.4f} ({x['best_subsample_offset']}) |")
    print("(pr in mm/day)\n")


def section_E(R):
    E = R["E"]
    if not E:
        return
    print("### E. Join between historical and the scenarios; separation of the three runs\n")
    for v in ("tas", "pr"):
        r = E[v]
        u = "K" if v == "tas" else "mm/day"
        print(f"**{v}** (land, cos-lat weighted rms, {u}). Last historical day {r['hist_last_day']}. Day-to-day step in the last historical year: "
              f"median {r['daily_step_rms_last_hist_year']['median']:.3f}, p95 {r['daily_step_rms_last_hist_year']['p95']:.3f}, max {r['daily_step_rms_last_hist_year']['max']:.3f}; "
              f"two-day step: median {r['two_day_step_rms_last_hist_year']['median']:.3f}, p95 {r['two_day_step_rms_last_hist_year']['p95']:.3f}.\n")
        print("| scenario | first day | rms(first SSP day - last hist day) | land-mean jump | SSP daily step median / p95 | steps into 1 Jan (2016...) |")
        print("|---|---|---|---|---|---|")
        for k in ("ssp126", "ssp370", "ssp585"):
            s = r[k]
            print(f"| {k} | {s['first_day']} | {s['jump_rms_hist_last_to_ssp_first']:.3f} | {s['jump_landmean']:+.3f} | "
                  f"{s['daily_step_rms_median']:.3f} / {s['daily_step_rms_p95']:.3f} | {', '.join(f'{x:.3f}' for x in s['new_year_steps_rms'])} |")
        print("\n| pair | identical first days | long-run rms | ratio day 0 / 1 / 2 / 5 / 10 / 15 / 20 / 30 / 60 / 365 | first day 7-day ratio > 0.5 / > 0.9 |")
        print("|---|---|---|---|---|")
        for p, s in r["pairs"].items():
            ra = s["ratio_at_day"]
            print(f"| {p} | {s['identical_first_days']} | {s['long_run_rms']:.3f} | "
                  f"{' / '.join(f'{ra[d]:.3f}' for d in ('0', '1', '2', '5', '10', '15', '20', '30', '60', '365') if d in ra)} | "
                  f"{s['first_day_7d_ratio_gt_0.5']} / {s['first_day_7d_ratio_gt_0.9']} |")
        print()
    h = E.get("hist1_to_hist2_tas")
    if h:
        print(f"hist1 -> hist2 ({h['last_day_hist1']} -> {h['first_day_hist2']}): tas step rms {h['jump_rms']:.3f} K against "
              f"median {h['other_steps_median']:.3f}, max {h['other_steps_max']:.3f} of the 58 neighbouring steps.\n")


def section_F(R):
    F = R["F"]
    if not F:
        return
    print("### F. Scored cells and base-period thresholds\n")
    print(f"Base period {F['base_years']}, land cells {F['n_land']:,}, regions {F.get('n_regions')}. Cells per region: "
          f"{', '.join(f'{k}:{v}' for k, v in F.get('cells_per_region', {}).items())}\n")
    print("```")
    for v in ("pr", "tasmax", "tasmin"):
        print(v, json.dumps({k: x for k, x in F[v].items()}, default=str))
    print("```\n")


def section_G(R):
    G = R["G"]
    if not G:
        return
    print("### G. Forcing fields\n")
    print(f"Scenarios in forcings_all: {G['scenarios']}\n")
    print("| variable | shape | same as per-scenario files (max rel diff) | first differing month index per pair | rel rms diff by year 2015-2020 (pairs with ssp245) |")
    print("|---|---|---|---|---|")
    for v, r in G.items():
        if not isinstance(r, dict) or "shape" not in r or v == "hist1_vs_hist2_forcing":
            continue
        comp = "; ".join(f"{k}: {x['max_rel']:.1e}" if isinstance(x, dict) and x.get("max_rel") is not None else f"{k}: {x}"
                         for k, x in r.get("vs_scenario_files", {}).items())
        if "pairs" in r:
            fm = ", ".join(f"{p}: {s['first_month_differing']}" for p, s in r["pairs"].items())
            yr = "; ".join(f"{p}: " + "/".join(f"{x:.3f}" for x in s["rel_rms_by_year_2015_2020"]) for p, s in r["pairs"].items() if "ssp245" in p)
        else:
            fm = ", ".join(f"{p}: {s}" for p, s in r["pairs_first_year_differing"].items())
            yr = "-"
        print(f"| {v} | {r['shape']} | {comp} | {fm} | {yr} |")
    h = G.get("hist1_vs_hist2_forcing")
    if h:
        print(f"\nForcing fields in hist1 and hist2 identical: {all(x['identical'] for x in h.values())} ({len(h)} variables)\n")


def timing(R):
    print("### Task timing\n")
    print("| part | section | file | group | years | seconds |")
    print("|---|---|---|---|---|---|")
    for t in R["task_seconds"]:
        print("| " + " | ".join(str(x) for x in t) + " |")
    if R["errors"]:
        print("\nERRORS:", [(e["part"], e["task"]) for e in R["errors"]])


if __name__ == "__main__":
    sys.stdout.reconfigure(newline="\n")
    R = merge(sys.argv[1:])
    for f in (section_A, section_B, section_C, section_D, section_E, section_F, section_G, timing):
        f(R)
