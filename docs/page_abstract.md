<!--
  NOTE: Kaggle Markdown math rendering quirks (hard-won):
  - Inline math: use \\( ... \\), NOT $ ... $.
  - Display math: use multi-line $$\n...\n$$ format — single-line $$...$$ breaks when
    the content contains ^ or _ (markdown italics/bold kicks in before KaTeX sees it).
  - \mathrm{} works in display math; \text{} also works but NOT when immediately
    followed by a subscript _{...} in display math — use a plain letter instead.
  - \in inside a subscript (e.g. \sum_{p \in V_k}) does NOT render — use : instead
    (e.g. \sum_{p: V_k}).
  - \mathcal{} does NOT render — use \Omega, \Phi, etc. or plain letters.
  - Avoid \cos\phi_i inside a fraction's sum subscript — pull it out as a named variable.
  - R^2_{ij} (superscript + subscript on same token) can fail — define as R^2_p or
    use a plain letter like r_p.
  - gt_{ij} can be mis-tokenised as HTML &gt; — use y_{ij} or another name.
  - \qquad joining two equations in one $$ block can break rendering — use separate blocks.
-->
# ClimX Challenge: Launching an extreme-aware climate-emulation benchmark

[![ESA Φ-lab logo](https://raw.githubusercontent.com/IPL-UV/ClimX/main/docs/imgs/esa_philab_logo_blue.png)](https://philab.esa.int/)

*Prizes provided by ESA Φ-lab*

ClimX is a persistent benchmark for **fast and accurate machine learning emulators** of the NorESM2-MM Earth System Model, with evaluation focused on **climate extremes** rather than mean climate alone. This Kaggle challenge is a time-bounded launch event intended to seed benchmark use and establish an initial community leaderboard.

The challenge runs from September 1 through **December 15, 2026**, but the benchmark, data, code, and evaluation protocol remain available afterward. Main-track prizes totalling **€3,300** are provided by **ESA Φ-lab**, and the challenge results will be submitted as a competition paper to a leading peer-reviewed journal.

## What you will do

You will train a model that can emulate **daily**, ~\\(1^\circ\\) climate fields for 7 surface variables (native NorESM2-MM grid, \\(192 \times 288\\)):

- `tas`, `tasmax`, `tasmin`
- `pr`, `huss`, `psl`, `sfcWind`

However, it’s important to be clear about the **target of the benchmark**:

- The **leaderboard targets are 15 climate extreme indices** derived from daily temperature and precipitation (ETCCDI-style indices; implemented in [climpact](https://climpact-sci.org/indices/)).
- The daily fields are an **intermediate output** your emulator produces (useful for diagnostics and for computing the indices).
- Your model must therefore predict the daily target variables first; direct prediction of the leaderboard indices is not allowed.

Models can use:

- **Forcings**: greenhouse gases + aerosols for the target period
- Optionally, **past climate state** (autoregressive emulation)

Conceptually:

$$
x_t = g(f_t, f_{t-1}, \dots, f_{t-\alpha}, x_{t-1}, x_{t-2}, \dots, x_{t-\beta})
$$

Training uses historical + several SSP scenarios; testing is on the held-out **SSP2-4.5** scenario.

## Timeline

- **September 1, 2026**: challenge opens
- **December 15, 2026**: submissions close, the leaderboard freezes, and finalist reproducibility checks begin
- **After reproducibility checks**: final rankings and ESA Φ-lab prize winners announced


## Prizes

[![ESA Φ-lab logo](https://raw.githubusercontent.com/IPL-UV/ClimX/main/docs/imgs/esa_philab_logo_blue.png)](https://philab.esa.int/)

Prizes totalling **€3,300** are provided by **ESA Φ-lab** (European Space Agency):

- **1st place:** €1,800
- **2nd place:** €1,000
- **3rd place:** €500

Prizes are awarded to the top three teams on the official leaderboard metric (see Evaluation), subject to the open-source and reproducibility requirements in the rules.

## Publication

The challenge results will be submitted as a competition paper to a leading peer-reviewed journal in the field. The top three teams will be invited to contribute as co-authors, subject to meaningful scientific contributions and the journal's authorship requirements.

## Data access (two-tier strategy)

To keep the challenge accessible while enabling large-scale training:

- **Kaggle (lite/debug dataset)**: \\(<1\\)GB, **\\(16\times\\) spatially coarsened** version for rapid prototyping in Kaggle Notebooks.
- **Hugging Face (full dataset)**: ~200GB, **full-resolution** daily NorESM2-MM data for large-scale training.

> **Leaderboard files must use the full-resolution grid.** The Kaggle-hosted \\(12\times18\\) lite dataset is a playground for prototyping and debugging. The starter notebook uses nearest-neighbor upscaling to convert lite-grid predictions into a valid, scorable \\(192\times288\\) submission; this checks the complete pipeline but does not recover fine-scale spatial structure. For native-resolution modeling and competitive entries, use the organizer-provided [full-resolution dataset on Hugging Face](https://huggingface.co/datasets/isp-uv-es/ClimX). Each submitted index must contain 86 annual maps for SSP2-4.5 (2015–2100): \\(86\times192\times288=4{,}755{,}456\\) rows in time–latitude–longitude order. The competition data include a ready-to-submit climatology example, `sample_submission.parquet`.

ClimX uses two Kaggle competition pages:

- **Main track**: deterministic submissions scored with region-wise nNSE.
- **UQ track**: probabilistic submissions scored with the analogous CRPS-based metric.

## Why extremes (the point of the benchmark)

Averages can look “good” while missing the rare events that drive impacts. ClimX scores models on **15 extreme indices** derived from daily temperature and precipitation. These indices answer policy-relevant questions like:

- How intense do the hottest days become? (TXx)
- How often do we cross heat-stress thresholds? (SU, TR)
- Do droughts become longer and more persistent? (CDD)
- Do floods become more intense and multi-day? (Rx5day)
- Does rainfall become more “tail-dominated”? (R95pTOT)

## Metric

The primary leaderboard metric is the region-wise **normalized Nash–Sutcliffe efficiency (nNSE)**, averaged over 15 climate extreme indices. This prioritizes reproducing physically meaningful extremes rather than average climate.

For each index \\(v\\) and grid cell \\(p=(i,j)\\), an index-specific validity mask excludes cells with negligible temporal variability. A cell belongs to \\(V_{kv}\\) when it lies in AR6 land region \\(k\\) and \\(\text{Var}_t(y_{pv}) > 10^{-6}\\). Variance is the population variance over time (`ddof=0`). The cell-level \\(R^2_p = 1 - \text{MSE}_p / \text{Var}(y_p)\\) is transformed into the normalized Nash–Sutcliffe efficiency:

$$\text{nNSE}_p = \frac{R^2_p}{2 - R^2_p}$$

This maps \\(R^2\\) to \\((-1, 1]\\). Let \\(c_p\\) be the cosine-latitude weight. The area-weighted regional score is:

$$N_{kv} = \frac{\sum_{p: V_{kv}} c_p \, e_p}{\sum_{p: V_{kv}} c_p}$$

where \\(N_{kv} = \text{nNSE}_{kv}\\), \\(e_p = \text{nNSE}_p\\).

Regional scores are averaged uniformly over valid regions \\(K_v\\), then across all indices \\(V\\):

$$S_v = \frac{1}{|K_v|} \sum_{k \in K_v} \mathrm{nNSE}_{kv}$$

$$S = \frac{1}{|V|} \sum_{v \in V} S_v$$

Under this definition, \\(S=1\\) indicates perfect agreement, \\(S=0\\) corresponds to a mean predictor, and \\(S \to -1\\) represents pathological performance.

The implementation uses the embedded AR6 land-region raster on the \\(192\times288\\) competition grid. Submission rows must be in time–latitude–longitude order before reshaping. NaN and infinite predictions are invalid. The exact reference implementation is published as [`rnNSE.py`](https://github.com/IPL-UV/ClimX/blob/main/rnNSE.py).

## Quick links

- [Kaggle main track](https://www.kaggle.com/competitions/climx-main-track)
- [Kaggle UQ track](https://www.kaggle.com/competitions/climx-uq-track)
- [Full dataset (training)](https://huggingface.co/datasets/isp-uv-es/ClimX)
- [Public benchmark repository](https://github.com/IPL-UV/ClimX)
- [Website](https://ipl-uv.github.io/ClimX/)

## FAQ and tutorials

**Q: Where should I start?**

Start with the public repository for loaders, baselines, metrics, and submission templates.

**Q: What is the recommended workflow?**

Validate your pipeline with the lite dataset and the starter notebook's nearest-neighbor upscaling. This produces a scorable full-grid submission. For native-resolution predictions, train and run on the full-resolution Hugging Face release. Use `sample_submission.parquet` as the definitive row and column template; the starter notebook and repository utility generate the same format.

**Q: How do I avoid invalid submissions?**

Start from `sample_submission.parquet`, and use the public evaluation code and starter templates before your first Kaggle submission.

**Q: How do I contact the organizers?**

Use Kaggle discussions for competition questions, GitHub issues for code and documentation issues, or email **oscar.pellicer@uv.es** for private matters.
