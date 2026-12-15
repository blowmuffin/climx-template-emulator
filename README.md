# ClimX main track — template-mapping emulator

Emulates NorESM2-MM daily fields for SSP2-4.5 (2015–2100) from the organizers' training data and the SSP2-4.5 forcings, computes the 15 extreme indices from the daily fields, and averages them over the members of the one emulator. Method and limits: `docs/MODEL_CARD.md`. Research log: `EXPERIMENTS.md`, `LESSONS.md`, `PREDICTIONS.md`. Licence: MIT.

**Start with the writeup: [docs/WRITEUP.md](docs/WRITEUP.md)** (method, figures, validation, results, what did not work). Final public score 0.10526.

![Pipeline](docs/figs/fig1_pipeline.png)

## Layout
- `src/driver.py` — global warming level from the forcings (fitted on the training runs).
- `src/core.py` — the emulator: response fit, mapping of template days, members, scoring helper.
- `src/fastidx.py` — the 15 indices, same definitions as the official `indices_xclim.py` (checked against it).
- `src/native.py`, `src/pipeline.py` — full-resolution stores, hold-out runs, test build, submission writer.
- `src/verify.py` — writes a member's daily fields in the organizers' layout and runs the official index code on them.
- `src/lite.py`, `research/` — lite-grid experiments and diagnostics; nothing here enters a submission.
- `kernels/` — the Kaggle notebooks as scripts (`make.py` builds the folders): `store_body.py` (repack of the organizers' files), `emu_body.py` (hold-outs and builds), `verify_body.py`, `annual_body.py`.

## Reproduce a submission
1. **Data.** The organizers' full-resolution NetCDF files (`isp-uv-es/ClimX`, folder `full/`) and the lite files.
2. **Annual series for the driver:** `python -P research/build_annual.py` → `cache/annual.npz`.
3. **Stores** (about 1 h on 4 CPUs, 26 GB): run `kernels/store_body.py` with `PART = "A"` and `PART = "B"` (`CLIMX_IN` = folder with the files, `CLIMX_OUT` = output folder). SHA-256 sums of the source files are checked against the Hugging Face release.
4. **Build** (about 25 min on one 16 GB GPU): run `kernels/emu_body.py` with the configuration recorded for the submission in `EXPERIMENTS.md` (`CLIMX_STORE_ROOTS` = the two store folders). It writes `<name>.parquet`.
5. **Check with the official code:** `kernels/verify_body.py`.

No random numbers are used; a rebuild gives the same file up to floating-point differences between machines.
