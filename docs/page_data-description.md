<!-- NOTE: Kaggle Markdown: write inline math as \\( ... \\). -->
# Data

ClimX provides a two-tier dataset strategy:

- **Full dataset (Hugging Face)**: ~200GB, full-resolution NorESM2-MM daily data (NetCDF-4)
- **Lite dataset (Kaggle)**: \\(<1\\)GB, **16× spatially coarsened** “debug” dataset for quick iteration in Kaggle Notebooks

> **Required submission shape:** leaderboard files must use the full \\(192\times288\\) grid. The Kaggle-hosted \\(12\times18\\) files are a playground for prototyping and debugging; the starter notebook converts their predictions into a valid, scorable full-grid submission using nearest-neighbor upscaling. This conversion does not recover fine-scale spatial structure. For native-resolution modeling and competitive entries, use the organizer-provided [full-resolution dataset on Hugging Face](https://huggingface.co/datasets/isp-uv-es/ClimX). Each submitted index must contain 86 annual maps for SSP2-4.5 (2015–2100), giving exactly \\(4{,}755{,}456\\) rows in time–latitude–longitude order.

## Full dataset shape (full-resolution)

- **Historical**: `lat: 192, lon: 288, time: 60224`
- **Projections**: `lat: 192, lon: 288, time: 31389`

## Lite dataset shape (16× spatially coarsened)

- **Historical**: `lat: 12, lon: 18, time: 60224`
- **Projections**: `lat: 12, lon: 18, time: 31389`

The lite dataset is intended for prototyping model ideas and debugging end-to-end pipelines. A raw \\(12\times18\\) file does not match the required submission shape, but the starter notebook's nearest-neighbor upscaling produces a valid, scorable full-grid file. All entries are evaluated against full-resolution ground truth.

## Submission file format

The competition data include `sample_submission.parquet`, a ready-to-submit climatology baseline and the definitive template for row ordering and columns. Kaggle accepts either Parquet or CSV. Participant files have exactly 16 columns:

```text
row_id,TXx,TNn,SU,TR,FD,ID,WSDI,CSDI,GSL,Rx5day,CDD,CWD,R95p,R10mm,SDII
```

- `row_id` is an integer from `0` through `4755455`.
- Each row represents one year–latitude–longitude cell. Rows are ordered by year (2015–2100), then increasing latitude, then increasing longitude.
- The file contains no separate year, latitude, longitude, or `Usage` columns. If using CSV, write it without a Pandas index.
- All 15 prediction columns must be numeric and contain no missing values.

The starter notebook and `src/utils/kaggle_submission.py` in the public repository generate this format directly as CSV or Parquet.

The same benchmark data supports both Kaggle competitions:

- The **main track** for deterministic submissions: https://www.kaggle.com/competitions/climx-main-track
- The **UQ track** for probabilistic submissions: https://www.kaggle.com/competitions/climx-uq-track

## Inputs and targets

### Inputs (forcings)

Forcing variables include greenhouse gases (global) and aerosols (spatial). Some aerosol inputs are temporally sparse for certain scenarios; they are provided/interpolated at monthly resolution.

### Intermediate model outputs (daily fields)

Daily 2D maps (full-resolution: 192×288, lite-resolution: 12×18) for:

- `tas`, `tasmax`, `tasmin`
- `pr`, `huss`, `psl`, `sfcWind`

### Benchmark targets (what is scored)

**The actual benchmark targets are the 15 extreme indices** computed from daily temperature and precipitation. Your emulator must produce daily fields, but your score is determined by how well those fields reproduce the indices.

Your model must therefore output the daily target variables first, and then compute the benchmark indices from those fields. Direct prediction of the benchmark indices is not allowed.

## Loading data in a Kaggle Notebook (standard practice)

In Kaggle Notebooks attached to the main-track competition, the lite data is mounted under `/kaggle/input/climx-main-track/`.

The dataset files are:

| File | Description |
|------|-------------|
| `NorESM2-MM_r1i1p1f1_with_forcing_subsampled_16_hist_train_1850_1931.nc` | Historical training (1850–1931) |
| `NorESM2-MM_r1i1p1f1_with_forcing_subsampled_16_hist_train_1932_2014.nc` | Historical training (1932–2014) |
| `NorESM2-MM_r1i1p1f1_with_forcing_subsampled_16_train_ssp126.nc` | Training — SSP1-2.6 (2015–2100) |
| `NorESM2-MM_r1i1p1f1_with_forcing_subsampled_16_train_ssp370.nc` | Training — SSP3-7.0 (2015–2100) |
| `NorESM2-MM_r1i1p1f1_with_forcing_subsampled_16_train_ssp585.nc` | Training — SSP5-8.5 (2015–2100) |
| `NorESM2-MM_r1i1p1f1_with_forcing_subsampled_16_forcings_all.nc` | All forcing variables (all scenarios) |
| `NorESM2-MM_r1i1p1f1_with_forcing_subsampled_16_test_forcings_ssp245.nc` | Test forcings — SSP2-4.5 (inputs only) |

Typical loading pattern with xarray:

```python
import xarray as xr

BASE = "/kaggle/input/climx-main-track"

hist_early  = xr.open_dataset(f"{BASE}/NorESM2-MM_r1i1p1f1_with_forcing_subsampled_16_hist_train_1850_1931.nc")
hist_late   = xr.open_dataset(f"{BASE}/NorESM2-MM_r1i1p1f1_with_forcing_subsampled_16_hist_train_1932_2014.nc")
ssp126      = xr.open_dataset(f"{BASE}/NorESM2-MM_r1i1p1f1_with_forcing_subsampled_16_train_ssp126.nc")
ssp370      = xr.open_dataset(f"{BASE}/NorESM2-MM_r1i1p1f1_with_forcing_subsampled_16_train_ssp370.nc")
ssp585      = xr.open_dataset(f"{BASE}/NorESM2-MM_r1i1p1f1_with_forcing_subsampled_16_train_ssp585.nc")
forcings    = xr.open_dataset(f"{BASE}/NorESM2-MM_r1i1p1f1_with_forcing_subsampled_16_forcings_all.nc")
test_forc   = xr.open_dataset(f"{BASE}/NorESM2-MM_r1i1p1f1_with_forcing_subsampled_16_test_forcings_ssp245.nc")
```

## Loading the full-resolution data from Hugging Face

The full release is about 200GB, so use a local or HPC cache with sufficient storage. Using Python 3.10 or newer, clone the public repository and install the loader dependencies:

```bash
git clone https://github.com/IPL-UV/ClimX.git
cd ClimX
pip install -U huggingface-hub xarray netcdf4 dask
```

Then download only the `full/` artifacts and open them lazily with xarray/Dask:

```python
from pathlib import Path
from src.utils.hugging_face_utils import (
    get_dataset_from_hf,
    open_climx_virtual_datasets,
)

cache = Path("/path/to/climx_hf_cache")
get_dataset_from_hf(cache, variant="full")
data = open_climx_virtual_datasets(cache, variant="full")

hist = data.hist                    # historical targets + forcings
train = data.train                  # SSP1-2.6, SSP3-7.0, SSP5-8.5
test_forcings = data.test_forcings  # held-out SSP2-4.5 forcings only
```

The datasets are opened lazily; select variables and time ranges before calling `.load()` to avoid materializing the entire release in memory.

## Splits

Training data includes:

- NorESM2-MM historical (1850–2014)
- SSP1-2.6, SSP3-7.0, SSP5-8.5 (2015–2100)

Test data is the held-out:

- SSP2-4.5 (2015–2100)

## Help and tutorials

- Starter kit and baseline code: https://github.com/IPL-UV/ClimX
- Full-resolution dataset and loading instructions: https://huggingface.co/datasets/isp-uv-es/ClimX
- Competition website with FAQ and timeline: https://ipl-uv.github.io/ClimX/
- Private organizer contact: oscar.pellicer@uv.es
