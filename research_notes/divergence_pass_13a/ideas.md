# Divergence pass 13a: stacking sub-noise gains
Started: Sun Dec 13 23:13:36 IST 2026 (from `date`). Written before any run of this pass.

## 1. Every lite option run against the current reference (or an older one where the delta transfers)
Reference R (cfg of the best checked file's lite line): `K=128 histfrom=1961 tlevel=5 gearly=2 amp=0.9 pr_clip=0 center=0.5 qdm=0.8 Kp=200`
= 0.24464 / 0.06346 / 0.28166 (370/126/585), late 0.08972 / 0.02326 / 0.10213 (`cache/log_lcv_1211_k200_ref.txt`, `1213_ref18post`).
Old reference O (same without Kp=200, 12-10): 0.24400 / 0.06311 / 0.28236, late 0.08954 / 0.02329 / 0.10371 (`1210_v13_off`).
Deltas in units of 1e-5 (parsed by `parse_logs.py` from `cache/log_lcv_*.txt`).

| option (log) | base | part | d370 | d126 | d585 | late 370/126/585 | rule |
|---|---|---|---|---|---|---|---|
| tilt=1 (1213_tilt1) | R | picks | +3 | -20 | +11 | +50/+2/0 | fails (126) - base by instruction |
| same=0.6,0.31 (1212_sw_same) | R | picks, 2015-16 only | +39 | +46 | +65 | 0/0/0 | **qualifies** |
| wscale=1.5 wcand=1.74 (1212_sw_wscale_1_5) | R | picks | +37 | +6 | +126 | +67/+10/+308 | **qualifies** (not with tilt: raises) |
| qeps=0.05 (1213_qeps005) | R | rain | +2 | -2 | +14 | +3/+1/+29 | **qualifies** (-2 >= -5) |
| csd=0.5 (1210_v13_csd05) | O | temp spread | -4 | +12 | +17 | +20/+22/+17 | **qualifies** (-4 >= -5; temperature path independent of Kp) |
| qmonth=1 (1210_v13_qmonth) | O | rain | -1 | +1 | +47 | +3/+5/+90 | **qualifies** (-1 >= -5; rain path, Kp changed since: re-run) |
| center=0.6 (sw_center_0_6) | R | temp mean | +17 | -1 | -5 | +23/-4/+3 | fails (two negatives) |
| center=0.4 | R | temp mean | -22 | -5 | +7 | | fails |
| asym=1 (1212_asym) | R | temp tails | -4 | -1 | +43 | -12/-5/+1 | fails (two negatives) |
| tasder=1 | R | tas/GSL | 0 | -1 | -1 | 0/-1/-3 | fails (no positive) |
| srcfx=0.5 | R | temp mean (hist) | 0 | 0 | 0 | 0/0/0 | no-op on lite |
| sclip=0.2 | R | temp spread | -13 | 0 | -15 | | fails |
| qeps=0.3 | R | rain | -12 | +1 | -59 | | fails |
| K=96 | R | members | -11 | +64 | +6 | +45/+164/+10 | fails (370 -11) |
| tlevel=3 / 7 / 1 | R | level | -18/+15/+44 | +19/+6/-30 | +23/-21/-60 | | fail |
| gearly=1 / 3 | R | early | -25/-24 | -43/+8 | -47/+28 | | fail |
| amp=0.85 / 0.95 / 1.0 | R | level | -142/+59/+30 | +12/-18/-36 | -138/-60/-304 | | fail |
| slow=1, so2=0.5, sdw0sdc1, spread=0, hist=0, wscale=0.5 | R | various | | | | | fail (EXPERIMENTS 12-12/13) |
| histfrom 1850/1976/1991, a33 h05/h10 | R | pool / fit weights | trade 126 vs 585 | | | | fail |
| cpr=0.5 const (1211_k200_cprconst) | R | rain centring | +18 | -9 | -16 | | fail |

Native evidence already on record (caveats, not used for selection): same -18/-3/+8 and wscale +29/+2/+92 (v26a/b/c, 12-13); csd sum +0.0002 (A19); qmonth flat (A20).

## 2. Selection rule (pre-registered)
An option enters the stack if its lite delta is >= 0 on all three hold-outs, or >= -0.00005 on exactly one and > 0 on the other two,
measured on R, or on O when the option's part is not changed by O -> R (Kp=200 changes only the rain member count).
At most one value per key. Parts: picks (same, wscale), temperature spread (csd), rain (qeps, qmonth). No temperature-mean option qualifies.
Qualifying: same=0.6,0.31; wscale=1.5 wcand=1.74; qeps=0.05; csd=0.5; qmonth=1 (5 options, 3 parts) -> kill rule (< 2) not triggered.
csd and qmonth are re-run singly on R (runs 1, 2) only to measure additivity; the stacks below are run as written whatever those show.

## 3. Runs (at most 6, one at a time, logs here)
Base B = R cfg, holds=ssp370,ssp126,ssp585.
1. d13a_csd   : B + csd=0.5 (single on R)
2. d13a_qmon  : B + qmonth=1 (single on R)
3. d13a_S0    : B + same=0.6,0.31 wscale=1.5 wcand=1.74 qeps=0.05 csd=0.5 qmonth=1   (stack without tilt)
4. d13a_S1    : B + tilt=1 same=0.6,0.31 qeps=0.05 csd=0.5 qmonth=1                  (stack with tilt; wscale cannot be combined)
Spares (5, 6): stack minus any option whose single on R fails the rule, or a leave-one-out of the largest contributor.
Additivity: stacked delta vs sum of single deltas per hold-out (singles on R; tilt single = 1213_tilt1).
Expected from additivity: S0 370+126 = +136 (e-5); S1 = +76.

## 4. Gate for a native test (pre-registered)
The stack passes lite only if: d370 + d126 >= +0.00100 AND no hold-out delta < -0.00030 AND late delta >= 0 on 370 and on 585
(deltas against R for S0; S1 judged against R as well and also reported against tilt=1).
Kill rule: if the stack's 370+126 sum < +0.00100, the stacking lens is closed with these numbers.

## 5. Results (written after the runs; finished Mon Dec 14 00:12:36 IST 2026 from `date`)
Logs `log_d13a_*.txt` here. Deltas against R in 1e-5 (late in brackets).

| run | 370 | 126 | 585 | 370+126 | sum of singles (370/126/585) |
|---|---|---|---|---|---|
| csd=0.5 single on R | -3 (+20) | +12 (+23) | +17 (+17) | +9 | |
| qmonth=1 single on R | -1 (-1) | -2 (-2) | +54 (+105) | -3 | fails the rule on R (two negatives) |
| **S0** same+wscale+qeps+csd+qmonth | **+73 (+89)** | **+64 (+34)** | **+250 (+427)** | **+137** | +74 / +60 / +276 |
| S1 tilt+same+qeps+csd+qmonth | +45 (+79) | +36 (+23) | +152 (+153) | +81 | +40 / +34 / +161 |
| S1 against tilt=1 | +42 | +56 | +141 | +98 | |
| S0nq (S0 without qmonth; spare 1) | +73 (+85) | +66 (+33) | +204 (+337) | +139 | +75 / +62 / +222 |
| S0ns (S0 without same; spare 2) | +34 (+89) | +17 (+34) | +191 (+427) | +51 | +35 / +14 / +211 |

Additivity: the stacks match the sum of singles to within 4e-5 on 370 and 126 (585: -26 for S0, -9 for S1, -18 S0nq). Effects add.

Gate (section 4): S0 PASSES lite (+0.00137 >= +0.00100; min hold-out delta +0.00064; late +89 / +427 >= 0). S0nq passes as well (+0.00139),
and is the cleaner stack (qmonth failed its single on R and adds 0 on 370+126). S1 (with tilt) FAILS (+0.00081 against R, +0.00098 against tilt).
Leave-one-out: without `same` the stack is +0.00051 (fails). About 62 % of the 370+126 gain is `same=0.6,0.31`, which lost natively
(-18 / -3 / +8, v26a/b/c, 12-13); `wscale=1.5 wcand=1.74` gained natively (+29 / +2 / +92). The lite pass therefore rests mostly on an option
whose native record is negative on 370; and wscale cannot be combined with tilt (raises), so the stack competes with the tilt file rather than adding to it.

Native gate proposed (write into IDEAS.md before any run; runner decides): S0nq = R + same=0.6,0.31 wscale=1.5 wcand=1.74 qeps=0.05 csd=0.5,
three native hold-outs at stride 3 against the best checked file's cfg (with tilt=1): sum 370+126 >= +0.0005 AND no hold-out < -0.0003 AND late >= 0 on 370 and 585.
Expected natively from the singles on record: same -21 + wscale +31 + csd ~+20 (A19 sum) + qeps ~0 = about +0.0003 on 370+126, minus tilt's own native gain: likely FAILS.
The lens is not closed by its kill rule on lite, but its native expectation is below the line; recommend at most one native run, or none.
