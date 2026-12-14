# 3PA-RingLWE-Colab

Educational implementation and correctness evaluation of the core three-party authenticated key agreement mechanism of Bagchi et al. (IEEE TDSC 2026), DOI [10.1109/TDSC.2025.3605524](https://doi.org/10.1109/TDSC.2025.3605524).

**Final submission:** [Open the executed notebook](3PA_RingLWE.ipynb) · [Latest experiment records](results/) · [Previous-run archive](results/baseline/)

The root notebook is the only recommended Colab entry point. The baseline is retained for traceability only; it is not an alternative submission.

## Objective and architecture
Simulate TA, SD, GWN and DU in one Python runtime. TA initializes and registers entities; authentication follows SD → GWN → DU → SD, deriving SD–GWN and SD–DU keys. SD and GWN perform AES-256-GCM transfer of synthetic data. No physical hardware is necessary.

## Run in Google Colab (recommended)
The revised notebook was executed in Google Colab on December 5, 2026. Its saved outputs and `results/` contain the matching latest experiment evidence. The original run remains archived in `results/baseline/3PA_RingLWE_baseline.ipynb` and `results/baseline/`. A future rerun produces different timings; update the documented values only with the matching exported evidence.
1. Open [Google Colab](https://colab.research.google.com/), upload `3PA_RingLWE.ipynb`, and select CPU runtime.
2. Select Runtime → Run all. The first cell installs dependencies. The notebook generates CSV records, charts and a downloadable experiment ZIP.
3. Expected results: matching reconciliation vectors and session keys for successful runs, and rejection of the four selected negative cases. Review any failures instead of assuming success. New timings will vary.

## Run locally (optional)
Python 3.13 was used in the recorded Colab run. Install dependencies and run from the repository directory:

```bash
python -m pip install -r requirements.txt
python run_experiments.py
```

The local script exports fresh CSVs (including negative_tests.csv) and plots to the working directory; archived Colab evidence remains in `results/`. Matplotlib was not version-recorded in the original run, so it is unpinned. The local script is extracted from the notebook; the revised Colab run is evidenced by the saved notebook and exported files. The optional standalone script was independently smoke-tested using the exact GitHub script versions in a separate Linux Python 3.13.5 environment (NumPy 2.3.5, pandas 2.2.3, matplotlib 3.10.8, cryptography 46.0.4). All 100 normal sessions, both key-pair checks, the reconciliation checks and all four expected-rejection tests passed. This supplementary test did not use the exact pinned Colab dependencies; its timings are not included in the archived Colab measurements.

## Files
| File | Purpose |
|---|---|
| `3PA_RingLWE.ipynb` | Revised, executed notebook with saved outputs and matching results |
| `results/baseline/3PA_RingLWE_baseline.ipynb` | Earlier executed notebook, preserved as a baseline |
| `protocol.py` | Core Python implementation |
| `run_experiments.py` | Standalone experiment runner |
| `requirements.txt` | Dependencies |
| `results/` | Latest Colab CSVs, plots, environment and extracted text logs |
| `results/baseline/` | Previous notebook and raw experiment evidence, preserved unchanged |
| `results/local_validation.txt` | Separate local functional smoke test (not Colab performance) |

## Observed results — revised Colab run (December 5, 2026)

The saved Google Colab CPU run completed all 100 normal sessions successfully, with zero failures. Both independently derived session-key pairs matched in the separate demonstration. The deterministic reconciliation example and 100 random polynomial trials matched; all 458,759 scalar checks (65,537 centered coefficients for each of seven selected errors) produced zero mismatches. This is not an exhaustive test over every possible error value or parameter set.

| Negative test | Expected rejection | Observed rejection | Result |
|---|---|---|---|
| Expired timestamp | timestamp | timestamp | PASS |
| Modified beta | beta | beta | PASS |
| Incorrect password | login | login | PASS |
| Modified AES-GCM ciphertext | InvalidTag | InvalidTag | PASS |

All four tests reached their intended rejection condition. See [`negative_tests.csv`](results/negative_tests.csv) for the exact recorded outcomes.

| Stage | Mean time (ms) |
|---|---:|
| Setup and registration | 76.0779 |
| Authentication | 16.9920 |
| AES-GCM data transfer | 0.1635 |
| Total | 93.2334 |

| Entity | Registration (ms) | Authentication (ms) |
|---|---:|---:|
| SD | 25.3442 | 7.5477 |
| GWN | 25.4869 | 5.9676 |
| DU | 24.0515 | 3.4658 |

TA initialization mean: 1.1744 ms. Registration segments include TA work. The same 100 successful sessions are used for both timing charts. The measured durations are local computation times, not Raspberry Pi measurements or network latency. Setup and registration represent about 81.6% of the measured mean total.

![Overall timing](results/timing.png)

![Per-entity timing](results/entity_timing.png)

### Timing variability and baseline comparison

Both archived Colab runs used 100 successful sessions each. The core protocol computation is unchanged; the revision strengthens the negative-test criteria and documentation. The baseline and revised measurements are independent runs, not a controlled speed comparison.

| Run | Mean total (ms) | Sample SD (ms) | Median (ms) | Min (ms) | Max (ms) |
|---|---:|---:|---:|---:|---:|
| Baseline | 43.5752 | 11.9227 | 36.9643 | 35.4279 | 81.3540 |
| Revised (reported result) | 93.2334 | 29.1509 | 83.8850 | 38.1074 | 198.9159 |

The total per trial is the sum of setup/registration, authentication and AES transfer durations; the sample standard deviation is computed over these 100 per-trial totals (denominator n−1). The observed means differ by approximately 2.14×. Cloud runtime allocation, scheduling and load may contribute, but were not monitored or controlled; the cause of the difference cannot be established. No trials were removed, no values were averaged across runs, and no speedup or slowdown is attributed to the revision. For a controlled comparison, repeat both versions on a fixed environment with documented hardware, warm-up and multiple independent runs. The archived revised run is the source of the reported 93.2334 ms, not a representative hardware benchmark.

## Scope and limitations
The GWN registration digest check is a self-consistency check using identical inputs, not independent TA/GWN authentication. The B value uses public fields and is not independent evidence of GWN identity. The revised negative tests require the expected rejection reason (including InvalidTag for ciphertext), write `negative_tests.csv`, and fail when an unrelated rejection occurs. They still do not prove general attack resistance.
This is an adapted implementation, not an exact reproduction. See Sections 3–4 and 8 of the notebook for parameter choices, formula corrections, simulated biometric handling and assumptions on message forwarding/trusted key lookup. It excludes blockchain, PBFT, lattice data encryption and analytics. No claimed production security level or formal security proof; selected negative tests do not establish general attack resistance. Timing is single-process Colab computation, not hardware or network performance.

## Student Contribution

- Selection and study of the reference paper.
- Analysis of the three-party authentication and key agreement protocol.
- Understanding and analysis of Ring-LWE, Cha, and Mod₂ operations.
- Definition of the implementation scope and experimental objectives.
- Execution of the protocol implementation in Google Colab.
- Collection and verification of experimental results.

AI-assisted tools were used to support code development, debugging, testing.

All data and displayed session keys are disposable synthetic test values, not operational credentials.

## Submission links
- PDF technical report: [Traditional Chinese report, 13 A4 pages](docs/technical_report_zh-TW.pdf)
- Editable report: [Word source](docs/technical_report_zh-TW.docx)
- Five-minute demo preparation: [Chinese narration and screen sequence](docs/demo_script_zh-TW.md)
- Five-minute demonstration video: pending AI narration, Chinese subtitles and final video export. The linked script is preparation material, not a finished video.

The report uses the December 5, 2026 revised Colab evidence (100/100 successful sessions, four expected-rejection checks, 93.2334 ms mean total). The report includes two Colab timing figures and five original execution-output screenshots supplied by the student, covering the environment, reconciliation checks, matching session keys, normal and negative tests, and per-entity timings. Teacher access and course-system submission remain to be completed.

