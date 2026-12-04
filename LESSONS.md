# LESSONS.md

## Findings that hold
- F1 (12-04): the score rewards the **expected** index trajectory under the forcing; unpredictable internal variability must be averaged away. Averaging indices over more realizations of one emulator raised lite CV from 0.083 (K=4) to 0.145 (K=16) with nothing else changed. Precipitation indices need the most realizations (all near 0 at K=16; temperature indices 0.2–0.5).
- F2 (12-04): with the official code the truth `R95p` is in mm (SSP3-7.0 lite mean 175), so it is scored. The sample submission's `R95p` (~1e-7) is in other units; never copy its values.
- F3 (12-04): the last year (2100) has 364 days in the files (ends 12-30); code that builds year blocks must pad it.

## Things that did not work
- B1's forcing -> GMST ridge (no inertia): fine on held-out SSP3-7.0 (0.18 K), fails on SSP1-2.6 (0.71 K, nNSE -0.20), and puts SSP2-4.5 in 2015 0.25 K below every training scenario. The global warming level must come from a model with memory (or be anchored to the shared 2015 state).

## Mistakes and their guards
(none yet)

## Questions the leaderboard will answer
- How far below the lite CV a lite-grid, NN-upscaled emulator lands on full-res truth (ledger row 1), i.e. how much full resolution is worth.
