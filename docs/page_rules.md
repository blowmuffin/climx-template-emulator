<!-- NOTE: Kaggle Markdown: write inline math as \\( ... \\). -->
## ENTRY IN THIS COMPETITION CONSTITUTES YOUR ACCEPTANCE OF THESE OFFICIAL COMPETITION RULES.

**[See Section 3.18 for defined terms](rules#18.-terms)**

*The Competition named below is a skills-based competition to promote and further the field of data science. You must register via the Competition Website to enter. To enter the Competition, you must agree to these Official Competition Rules, which incorporate by reference the provisions and content of the Competition Website and any Specific Competition Rules herein (collectively, the "Rules"). Please read these Rules carefully before entry to ensure you understand and agree. You further agree that Submission in the Competition constitutes agreement to these Rules. You may not submit to the Competition and are not eligible to receive the prizes associated with this Competition unless you agree to these Rules. These Rules form a binding legal agreement between you and the Competition Sponsor with respect to the Competition. Your competition Submissions must conform to the requirements stated on the Competition Website. Your Submissions will be scored based on the evaluation metric described on the Competition Website. Subject to compliance with the Competition Rules, Prizes, if any, will be awarded to Participants with the best scores, based on the merits of the data science models submitted. See below for the complete Competition Rules.*

**You cannot sign up to Kaggle from multiple accounts and therefore you cannot enter or submit from multiple accounts.**

<h3>1. COMPETITION-SPECIFIC TERMS</h3>

<h4>1. COMPETITION TITLE</h4>
ClimX: Extreme-aware climate model emulation

<h4>2. COMPETITION SPONSOR</h4>
Image and Signal Processing Laboratory, Universitat de València, València, Spain

<h4>3. COMPETITION SPONSOR ADDRESS</h4>
València, Spain (full address to be provided on the competition page)

<h4>4. COMPETITION WEBSITE</h4>
https://www.kaggle.com/competitions/climx-main-track

<h4>5. TOTAL PRIZES AVAILABLE</h4>
**€3,300** in cash prizes, provided by ESA Φ-lab: **€1,800** for first place, **€1,000** for second place, and **€500** for third place.

<h4>6. WINNER LICENSE TYPE</h4>
Open-source (MIT or Apache 2.0) for top-ranked participants to be eligible for prizes and final ranking.

<h4>7. DATA ACCESS AND USE</h4>
Competition Use only. The Competition Data may be used only for participating in this competition and on Kaggle forums, subject to the Competition Rules and the competition page.

### 2. COMPETITION-SPECIFIC RULES

In addition to the provisions of the General Competition Rules, you understand and agree to these Competition-Specific Rules required by the Competition Sponsor:

#### Official rules summary (challenge constraints)

These summarize the core constraints of the ClimX challenge as described in the challenge materials:

- You may only use the data provided by the organizers as weather/climate training data. **External CMIP6 data and models pre-trained on CMIP6 are prohibited**.
- **Submissions must be made via Kaggle**. Deterministic entries go to the main track and probabilistic entries go to the separate UQ track.
- Teams are limited to **ten (10)** members; team mergers are allowed up to one month prior to the deadline.
- Organizers may perform validity checks and may require training/inference code and weights to verify legitimacy and reproducibility.
- Models must predict the daily target variables first; the submitted indices must be computed from those outputs with the official index code rather than predicted directly. The only operation allowed on computed indices is aggregation across realizations of the same emulator (an unweighted mean for the main track, or empirical quantiles for the UQ track). Fitted or tuned transforms of index maps, such as per-cell bias correction, temporal smoothing, or weighted blending of indices from different models, count as direct index prediction and are not allowed; apply such operations to the daily fields instead. Using training-scenario indices in losses, validation, or model selection is allowed, as long as the model output remains daily fields.
- Leaderboard files must use the full \\(192\times288\\) grid and contain 86 annual maps per index (exactly \\(4{,}755{,}456\\) rows in time–latitude–longitude order). Participants may use either native-resolution predictions from the Hugging Face release or the starter notebook's nearest-neighbor upscaling of lite-grid predictions; both are scored against full-resolution ground truth.
- To be eligible for prizes and final ranking, top teams must open-source their solution (code + weights) under an **MIT or Apache 2.0** license.
- Comparing model variants on the leaderboard is allowed, but systematically fitting parameters or hyperparameters to leaderboard scores is not. Parameters and hyperparameters should be justifiable from the training data; values that cannot be justified during the finalist checks may lead to disqualification.

#### 1. Team limits

- The maximum team size is **ten (10)**.
- Team mergers are allowed up to one month prior to the deadline (see Timeline on the competition page).

#### 2. Submission limits

Submission limits follow Kaggle’s competition settings (see the competition page).

#### 3. Competition timeline

ClimX is a persistent benchmark, launched through an independent online challenge. The current schedule is:

- **September 1, 2026**: challenge opens
- **December 15, 2026**: submissions close, the leaderboard freezes, and finalist reproducibility checks begin
- **After reproducibility checks**: final rankings and ESA Φ-lab prize winners announced

Any updates will be reflected on the competition page and the public website.

#### Prizes and publication

The prizes stated in Section 1.5 are funded by ESA Φ-lab and will be awarded to the top three eligible teams in the final ranking.

The challenge results will be submitted as a competition paper to a leading peer-reviewed journal in the field. The top three teams will be invited to contribute as co-authors, subject to meaningful scientific contributions and the journal's authorship requirements.

#### 4. Competition data

##### a. Data access and use (external data restriction)

The goal of ClimX is to provide a fair benchmark for climate emulators trained on the provided NorESM2-MM data.

The organizer-provided competition data comprises the Kaggle lite/debug release and the full-resolution Hugging Face release. The lite release is not the evaluation resolution, but its predictions can be converted into a valid full-grid submission with the documented nearest-neighbor upscaling workflow. The Hugging Face release supports native-resolution modeling and is recommended for competitive entries.

- **Prohibited**: external CMIP6 data and any models pre-trained on CMIP6 (including NorESM2-MM).
- **Allowed**: standard open-source software libraries for ML, scientific computing, and visualization.

##### b. Data security

You agree not to transmit, duplicate, publish, redistribute, or otherwise provide the Competition Data to any party not participating in the Competition, except as permitted by Kaggle and these Rules.

#### 5. Validity checks and reproducibility

To protect the integrity of the leaderboard:

- Organizers may run validity checks on submissions.
- If a submission is suspicious, it may be **temporarily removed** while being reviewed.
- Organizers may require teams to provide training code, inference code, and model weights to verify that results are legitimate and reproducible.

#### 6. Open-source requirement for top participants

To be eligible for prizes and final ranking, top-ranked participants must open-source:

- training code and inference code
- model weights

under an **MIT or Apache 2.0** license.

#### 7. Questions and organizer contact

- Public technical questions: GitHub issues in the ClimX repository.
- Competition discussion: Kaggle discussion forum.
- Private organizer contact: **oscar.pellicer@uv.es**.
