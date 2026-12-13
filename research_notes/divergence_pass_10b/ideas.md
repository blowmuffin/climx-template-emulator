# Divergence pass 10b (lens: re-judge closed options under build-like conditions), 2026-12-13 09:40 IST

Read: FACTS.md, IDEAS.md, logs/RUNS.md, RULES.md, research/d9a_geom.py, research/d9a_windows.py, research_notes/divergence_pass_9a/ideas.md. Not read: HANDOFF, plans, reports, LESSONS.
Scripts (diagnostic only, saved lite arrays, no emulation): `research/d10b_inventory.py` (whole scores, equality with ref18post), `research/d10b_refs.py` (pairs each variant with the reference it was run against: count of identical indices over 3 hold-outs, then date), `research/d10b_rescore.py` (the scan, random-year placebo, 1000 draws), `research/d10b_shift.py` (second placebo: the late-like mask shifted in calendar time, 77 shifts). Full outputs: `d10b_rescore_out.txt`, `d10b_shift_out.txt` in this folder. Fast scorer checked against `core.Scorer` (tilt1 370 late-like +0.0001740 both ways).

## Set-up
- Arrays: 98 tags have all three hold-outs; after removing references, arrays identical to a reference (srcfx05, srcfxpl, k200_ref, ref18pre, v15/v16/v17off, b1, v8off, v9off, ref) and the oracle, **75 non-adopted options** were scanned (4 of them controls; 3 pairs are the same temperature option on two bases with identical deltas: hy01 = sw_sdw_0_sdc_1, v8s1 = sw_slow_1, q_asym = asym1212, so 72 distinct), plus 2 adopted sanity rows (qdm08, Kp=200). Two-hold arrays (12-05..12-08, no 585) were not scanned.
- References: ref18post (best-file cfg) for the 12-11..12-13 runs; v14_off (qdm 0.8, Kp default) for v13_*, v14_*, q_*; v12off (12-10 base, no rain mapping) for qdm*, prc07, b*, hy*, sel*, so2a/b, gm05, gp05, dwh03, v8s*, c5lin. Temperature path of the three references is identical (27 of 27 temperature index arrays equal).
- Year sets (from d9a_windows, fixed by pick geometry at K=128 before scoring): 370 late-like 14 years (2043-45, 2050-58, 2061-62), 585 late-like 16 years (2040-42, 2046-58); 126 two-sided all 86. Whole-run deltas recomputed from the arrays equal the RUNS.md lines (e.g. tilt1 +0.00003 / +0.00011 / -0.00020).
- Build-weighted estimate = 56 x mean per-year late-like gain (370, 585) + 30 x per-year 126 gain (as pass 9a).

## Main table (lite; delta vs own reference; pctl = percentile of the late-like delta among 1000 random year sets of equal size)
Rows shown: every option with a late-like gain on both 370 and 585 or a build estimate above +0.0002; the other rows are in `d10b_rescore_out.txt`.

| option | whole 370 / 585 / 126 | late-like 370 (pctl, placebo p90) | late-like 585 (pctl, placebo p90) | build est | shift-placebo pctl 370 / 585 |
|---|---|---|---|---|---|
| tilt1 (A39) | +0.00003 / +0.00011 / -0.00020 | +0.00017 (87, +0.00020) | +0.00030 (100, +0.00015) | +0.00080 | 91 / 95 |
| amp 1.0 (A35) | +0.00029 / -0.00304 / -0.00036 | +0.00015 (65, +0.00039) | +0.00011 (98, -0.00016) | +0.00036 | 74 / 83 |
| amp 0.95 (A35) | +0.00058 / -0.00060 / -0.00018 | +0.00009 (50) | +0.00008 (88) | +0.00026 | 62 / 82 |
| tlevel 1 | +0.00044 / -0.00060 / -0.00030 | +0.00014 (61) | +0.00009 (83) | +0.00033 | 66 / 99 |
| linear driver c5lin (N3, closed path) | -0.00264 / -0.00536 / **-0.03297** | +0.00016 (99) | +0.00072 (100) | -0.00992 | 100 / 87 |
| gp05 | -0.00026 / +0.00098 / -0.00466 | +0.00017 (79) | +0.00043 (86) | -0.00054 | 77 / 84 |
| hist 1850 (q_h1850) | +0.00022 / -0.00002 / +0.00103 | +0.00007 (66) | +0.00002 (69) | +0.00054 | 58 / 71 |
| A31 hist 1850 / A33 h1.0+1850 | -0.00042 / 0 / +0.00151; -0.00043 / +0.00020 / +0.00111 | -0.00016; -0.00014 | +0.00008; +0.00010 | +0.00035; +0.00029 | - |
| dwh03 (driver hist weight 0.3) | -0.00018 / +0.00005 / +0.00229 | +0.00019 (81) | +0.00002 (60) | +0.00120 | 74 / 62 |
| r_all61 (A22 Kp all) | +0.00023 / -0.00060 / -0.00022 | +0.00012 (82) | -0.00001 (85) | +0.00015 | - |
| A18 / A26 rain centring (cpr05, cpr05const, cpr10const) | +0.0006..0.0009 / -0.0001..-0.0004 / -0.0003..+0.00003 | +0.00008..+0.00012 (40-58) | -0.00002..+0.00007 (53-90) | +0.0002 | - |
| A18 control (cpr05ctl) | +0.00073 / -0.00020 / +0.00005 | +0.00011 (50) | +0.00001 (76) | +0.00026 | - |
| B1 b2m0 / b4m0 / b6m0 | small | +0.00003..+0.00008 | +0.00002..+0.00005 | +0.0002..+0.0003 | - |
| B1 placebo b2m0perm | +0.00022 / +0.00002 / +0.00023 | -0.00003 (13) | +0.00002 (64) | +0.00006 | - |
| adopted: Kp=200 (ref18post vs v14_off) | +0.00064 / -0.00070 / +0.00035 | +0.00019 (81) | -0.00001 (86) | +0.00050 | - |
| adopted: qdm 0.8 (vs v12off) | +0.00311 / +0.01714 / +0.00006 | -0.00010 (3) | +0.00015 (0) | +0.00007 | - |

Note on the adopted rows: qdm 0.8 has +0.017 on 585 whole and nothing on the late-like years; its gain is in the far late years. The build-like reweighting would have rated the biggest rain gain we have at about zero, so it is not a better gate than whole runs; it just weights a different set of years.

## Flips and chance (written criterion: not adopted, late-like > 0 and > placebo p90 on both 370 and 585, 126 whole >= -0.0003)
- **Random-year placebo (1000 draws): 0 flips of 75.** Chance gives 0.44 flips per draw (distribution over draws 749 / 147 / 62 / 20 / 12 / 4 / 5 / 0 / 0 / 1 for 0..9 flips). tilt1 misses on 370: +0.00017 sits at the 87th percentile (p90 +0.00020); on 585 it is at the 100th.
- **Calendar-shift placebo (77 shifts of the same block mask, same shift on both hold-outs): 1 flip (tilt1, 91st / 95th).** Chance gives 0.97 flips per shift (52 of 77 shifts give 0, 25 give at least 1, max 9). One flip is what chance gives.
- Weak criterion (late-like > 0 on both, 126 >= -0.0003): 17 of 75, about what sign coin-flips give (75 x 1/4 x share passing 126).
- tilt1 is also not a blind member of the scan: the late-like definition was written in pass 9a with tilt's mechanism in mind, so its rank is subject to selection.

**Blunt verdict: no flip beats chance.** Re-judging 75 closed options on build-like years does not reopen any of them. The only borderline row is tilt1, which is already queued (A47 / Q2).

## What the scan does show (a pattern, not a flip)
Every option that makes late mapped temperatures warmer is positive on the late-like years of both 370 and 585: tilt (+0.00017 / +0.00030), amp 1.0 (+0.00015 / +0.00011), amp 0.95, tlevel 1, gp05, and the linear driver (+0.00016 / +0.00072, 99th / 100th random-year percentile). That is one mechanism seen five times (the cold signed pick gap in one-sided years times the 0.1 that amp 0.9 leaves unmapped), not five pieces of evidence. All of them except tilt pay for it on 126 (two-sided) or across the whole run. tilt is the one that targets only the gap, and it is the cheapest legal form of the lever; its size on lite is about +0.0008 build-weighted, below the 0.001 lite noise of a two-hold-out sum.

## Pre-registered native test (survivor: tilt1 only, borderline; this sharpens A47, does not replace it)
- Run: A47 as queued (K=160 ref and K=160+tilt, one variant per notebook, 370 and 585 at stride 3, then 126). Score with d9a_windows logic on the native arrays and add the two placebos of this pass (1000 random sets, 77 calendar shifts) on the native arrays.
- Kill if any of: native late-like delta on 370 or 585 is <= 0; on either hold-out it is below the 80th percentile of the native random-year placebo; sum of the two late-like deltas < +0.0002; 126 whole < -0.0004; 370 + 585 whole sum < -0.0005.
- Pass makes tilt a candidate for the build-weighted gate only; it still needs the user's yes and a blind review before any upload, and the expected board effect stays at +0.0003..+0.0006 (pass 9a), inside one upload's noise.

## Ideas (as asked by the lens)
| # | Idea | p | Rules | Size | Kill test | Status |
|---|---|---|---|---|---|---|
| 1 | Reopen any closed option on build-like years | - | fine | none found | this scan: 0 / 75 flips (random placebo), 1 / 75 at chance level (shift placebo) | **closed by this pass** |
| 2 | tilt on build geometry | 8 % | fine | <= +0.0008 lite | A47 with the kill line above | queued already (Q2) |
| 3 | A build-weighted gate in place of whole runs | 4 % | fine | - | qdm 0.8 (adopted, +0.017 on 585) scores ~0 on late-like years: the reweighting discards the years where real gains live; use it only as a second view, never as the gate | **not recommended as a gate** |
