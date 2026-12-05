# 3PA-RingLWE-Colab

Educational implementation and correctness evaluation of the core three-party authenticated key agreement mechanism of Bagchi et al. (IEEE TDSC 2026), DOI [10.1109/TDSC.2025.3605524](https://doi.org/10.1109/TDSC.2025.3605524).

## Objective and architecture
Simulate TA, SD, GWN and DU in one Python runtime. TA initializes and registers entities; authentication follows SD → GWN → DU → SD, deriving SD–GWN and SD–DU keys. SD and GWN perform AES-256-GCM transfer of synthetic data. No physical hardware is necessary.

## Run in Google Colab (recommended)
The revised notebook has cleared outputs and must be rerun before claiming revised results. `3PA_RingLWE_baseline.ipynb` preserves the original executed notebook. `results/` contains the matching original experiment evidence.
1. Open [Google Colab](https://colab.research.google.com/), upload `3PA_RingLWE.ipynb`, and select CPU runtime.
2. Select Runtime → Run all. The first cell installs dependencies. The notebook generates CSV records, charts and a downloadable experiment ZIP.
3. Expected results: matching reconciliation vectors and session keys for successful runs, and rejection of the four selected negative cases. Review any failures instead of assuming success. New timings will vary.

## Run locally (optional)
Python 3.13 was used in the recorded Colab run. Install dependencies and run from the repository directory:

```bash
python -m pip install -r requirements.txt
python run_experiments.py
```

The local script exports fresh CSVs (including negative_tests.csv) and plots to the working directory; archived Colab evidence remains in `results/`. Matplotlib was not version-recorded in the original run, so it is unpinned. The local script is extracted from the notebook; only the baseline Colab run is evidenced by the archived outputs. The revised local script is not yet independently executed.

## Files
| File | Purpose |
|---|---|
| `3PA_RingLWE.ipynb` | Revised notebook; outputs cleared pending rerun |
| `3PA_RingLWE_baseline.ipynb` | Original executed notebook with archived evidence |
| `protocol.py` | Core Python implementation |
| `run_experiments.py` | Standalone experiment runner |
| `requirements.txt` | Dependencies |
| `results/` | Original CSVs, plots, environment and extracted text logs |

## Archived Colab baseline results (before review changes)

The saved Google Colab CPU run completed all 100 normal sessions successfully, with zero failures. Both independently derived session-key pairs matched in the separate demonstration. The deterministic reconciliation example and 100 random polynomial trials matched; all 458,759 scalar checks (65,537 centered coefficients for each of seven selected errors) produced zero mismatches. This is not an exhaustive test over every possible error value or parameter set.

| Negative test | Observed outcome |
|---|---|
| Expired timestamp | Rejected: timestamp |
| Modified beta | Rejected: beta |
| Incorrect password | Rejected: login |
| Modified AES-GCM ciphertext | Rejected (InvalidTag) |

| Stage | Mean time (ms) |
|---|---:|
| Setup and registration | 35.8610 |
| Authentication | 7.6431 |
| AES-GCM data transfer | 0.0711 |
| Total | 43.5752 |

| Entity | Registration (ms) | Authentication (ms) |
|---|---:|---:|
| SD | 11.4870 | 3.3404 |
| GWN | 12.1597 | 2.6402 |
| DU | 11.6613 | 1.6549 |

TA initialization mean: 0.5381 ms. Registration segments include TA work. The same 100 successful sessions are used for both timing charts. The measured durations are local computation times, not Raspberry Pi measurements or network latency. Setup and registration represent about 82.3% of the measured mean total.

![Overall timing](results/timing.png)

![Per-entity timing](results/entity_timing.png)

## Scope and limitations
The GWN registration digest check is a self-consistency check using identical inputs, not independent TA/GWN authentication. The B value uses public fields and is not independent evidence of GWN identity. The revised negative tests require the expected rejection reason (including InvalidTag for ciphertext), write `negative_tests.csv`, and fail when an unrelated rejection occurs. They still do not prove general attack resistance.
This is an adapted implementation, not an exact reproduction. See Sections 3–4 and 8 of the notebook for parameter choices, formula corrections, simulated biometric handling and assumptions on message forwarding/trusted key lookup. It excludes blockchain, PBFT, lattice data encryption and analytics. No claimed production security level or formal security proof; selected negative tests do not establish general attack resistance. Timing is single-process Colab computation, not hardware or network performance.

## Contribution and academic integrity
ChatGPT assisted with drafting code, tests and explanatory text. The student executed the notebook in Colab and provided its saved outputs and exported experimental data. Further student review and independently performed modifications/analysis should be recorded before submission. All data and displayed session keys are disposable synthetic test values, not operational credentials.

## Submission links
- PDF technical report: pending
- Five-minute demonstration video: pending
