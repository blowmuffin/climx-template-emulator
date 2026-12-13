# divergence pass 13b: per-family re-read of closed options  (2026-12-13 23:27 IST)

Files: parse.py (log parser) -> table.txt (all 337 lite lines with T-family and R-family contributions in sum-units, T=9 idx incl GSL /15, R=6 /15), delta.py (deltas vs the reference of each log group), lite_cv_tonly.py (copy of lite_cv with wscale applied to the T path only), rule.txt. Log: cache/log_lcv_1213_d13b_ws05T.txt.

Selection rule (written before the run): T-family gain >= +0.0005 on all three holds and R-family loses on at least one; and the option must be switchable per path (here by a one-line change in a copy).
Finding 1: R family is tiny in lite (ref contributions +0.0045 / -0.0061 / +0.0099 of 0.245 / 0.063 / 0.282); option effects on it are <= 0.001 except so2 (126: dR -0.011) and donor (-0.014..-0.035). Rain-only options (cpr, qmonth, donor, qeps) have dT = 0 by construction, so no hidden family split there.
Qualifying table (dT / dR in sum-units, 370 | 126 | 585):
- wscale=0.5 wcand=1.74 : dT +0.00067 +0.00066 +0.00233 ; dR -0.00086 -0.00074 +0.00027  -> QUALIFIES (only one)
- same_frac 0.6,0.31 : dT +.00027 +.00026 +.00007 (below 0.0005), a32 h1991: dT -0.0004 on 370, no. so2=0.5: dT +.0007/-.011/+.0003 no. wscale1.5: dT +.00007/0/+.0004 no.
Test (T-only wscale 0.5, Kp=200 path keeps plain picks), ref 0.24464 / 0.06346 / 0.28166:
 0.24536 / 0.06386 / 0.28400 = +0.00072 / +0.00040 / +0.00234 ; 370+126 = +0.00112 (gate +0.001: pass), no hold-out < -0.0003.
Caveats (not tested): (1) EXPERIMENTS.md 12-13 05:58: wscale=1.5 acts only at the pool edge, gave +0.00031 / +0.00002 / +0.00092 native (A41, failed its line) and its build was bit-identical to v11kp; wscale=0.5 is far less flat, so it may differ on SSP2-4.5, but this needs the offline pick check (a37a_pick_gap pattern) before any build. (2) The gain is a hold-out-edge effect (370/585 targets lie at the pool edge); 126 gain is smaller. (3) Lite only, one run each, noise ~0.001 on the sum.
Verdict: one option passes the lite gate in its one-path form; the per-family lens is otherwise closed (no other option clears +0.0005 on all three holds). Next step is the cheap offline SSP2-4.5 pick-change check, then an A41-style native hold-out with wscale=0.5 T-only.
