# Reproducing the released analyses

## Quick start

**Produce:** a browser-readable report with reproduced metrics, primary and post-review sensitivity results, and five plots in PNG, PDF and SVG. The calculation uses the **2,800 recorded model responses**; it does not rerun the model.

**Requirements:** Python 3.10+ with `venv` and `pip`, Git (or download and extract the repository), and an internet connection for cloning and installing NumPy, SciPy and Matplotlib. No GPU, model weights or private configuration is needed. After installation, reproduction runs offline.

### macOS / Linux

Run these commands in a terminal. The complete workflow was tested on macOS in a fresh clone and Python environment; Linux was not tested directly.

```bash
git clone https://github.com/raygarcia/iconi-2026-evidence-verification.git
cd iconi-2026-evidence-verification
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-reproduce.txt
python3 reproduce.py
```

### Windows (Command Prompt; not tested directly)

Install Python 3.10+ with the Python launcher (`py`) and Git before starting. This is the Windows equivalent of the workflow above; a Windows end-to-end run has **not** been verified.

```bat
git clone https://github.com/raygarcia/iconi-2026-evidence-verification.git
cd iconi-2026-evidence-verification
py -3 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements-reproduce.txt
python reproduce.py
```

### Open the report

- **Report:** open `SUMMARY.html` in the new `iconi-reproduced-results` folder **beside** the repository. From the repository folder, the relative path is `../iconi-reproduced-results/SUMMARY.html`.
- **Text version:** `SUMMARY.md` contains the same report in Markdown.
- **Other outputs:** `figures/`, `metrics/`, `historical/`, `post-review/`, `reproduction.log` and `provenance.json` are inside that results folder.
- **Success:** the command exits successfully and prints `PASS: fresh plots and results written to ...`, followed by the report's absolute path. It checks recalculated primary metrics against the archive, including confidence limits.
- **Failure:** the command exits with an error and does not publish a completed results folder. Install missing dependencies, resolve a snapshot mismatch by using a clean checkout, or choose a new output folder as directed by the error. The frozen source artifacts are preserved.

To repeat the run, choose a **new** folder outside the repository:

```bash
python reproduce.py --output-dir ../iconi-results-second-run
```

Use this command with the environment activated. Existing output folders are never overwritten. To revisit a previous run, open its `SUMMARY.html`; you do not need to rerun the calculations.

## Deeper dive

The quick start shows you the results. This section explains how to interpret them, what the checks establish, and how to run individual analyses.

### Understanding the results

- **Evaluation:** four verification architectures, one model (Qwen 3.5 27B Q4_K_M), 200 claims and 50 fictional source passages. A and B use one response per claim; C and D combine six.
- **Primary result:** C scores 90% accuracy, versus A and B at 86% and D at 86.5%. Its zero observed false acceptances comes with a 40% false rejection rate. The C–A difference is not statistically significant after the prespecified Holm adjustment (p=0.222).
- **Accuracy:** fraction of all claims classified correctly. Always rejecting claims gives 75% accuracy on this benchmark's 50 supported / 150 unsupported split.
- **Balanced accuracy:** average of supported-claim acceptance and unsupported-claim rejection. It gives the two classes equal weight.
- **False acceptance rate (FAR):** fraction of unsupported claims accepted as supported.
- **False rejection rate (FRR):** fraction of supported claims rejected as unsupported.
- **Sensitivity results:** alternative scoring sets or aggregation thresholds help assess dependence on label interpretation and decision rules. They supplement the frozen primary experiment.
- **Limits:** synthetic templates and invented source-study measurements, ambiguous scope wording, and evaluation of one model limit generalization. Author review and later corrections are not independent validation of ground truth.

Read the [protocol](phase2/scientific_protocol.json), [original findings and measurements](phase2/EXPERIMENTAL_HANDOFF.md), [dataset card](phase1/DATASET_CARD.md) and [author-review limitations](human_adjudication/LIMITATIONS_AND_ASSISTANCE.md). The quick-start report explains its tables and embeds all five plots; you can also [view the archived plots without running code](phase2/figures/).

<a id="verify-the-snapshot-and-scientific-inputs"></a>

### Understanding the verification checks

<a id="what-the-launcher-checks"></a>

The launcher runs these checks before generating results. To run only the checks, without plots or extra packages, use Python 3.10+ from the repository root:

```bash
python3 verify_repository.py
python3 phase1/validate_benchmark.py
python3 -B human_adjudication/analyze.py --check
python3 -B human_adjudication/analyze_post_review_correction.py --check
python3 -B human_adjudication/assess_scope_construction.py
```

Successful checks print `PASS`; the benchmark validator reports `"machine_errors": 0` and `"reproducibility": "byte-identical"`.

| Command | What it checks and why it matters |
| --- | --- |
| `verify_repository.py` | Compares repository files against the SHA-256 hashes in `MANIFEST.json`, detecting missing or modified files. **Why it matters:** a changed input or script can change the results; this establishes that your files match the declared snapshot before you interpret them. |
| `phase1/validate_benchmark.py` | Checks benchmark structure, counts, IDs, arithmetic and fault-construction rules, then regenerates the synthetic dataset in a temporary directory for an exact comparison. **Why it matters:** construction or bookkeeping errors could be mistaken for model errors. This checks that the benchmark follows its recorded construction rules and can be recreated exactly. |
| `human_adjudication/analyze.py --check` | Verifies the 50 recorded author judgments and their original inputs, reconstructs model decisions from saved responses, and recomputes the original and historical sensitivity results. **Why it matters:** it connects the reported scores to the recorded responses and judgments, allowing you to check how the historical label changes and exclusions affect the findings. |
| `human_adjudication/analyze_post_review_correction.py --check` | Checks the separate correction restoring three relative-change controls to supported labels and recomputes its sensitivity results while preserving the sealed judgments and historical results. **Why it matters:** it makes the effect of the later correction reproducible while keeping the original experiment and earlier analysis available for comparison. |
| `human_adjudication/assess_scope_construction.py` | Checks that all 25 scope examples use the same construction and that their sources contain sampling restrictions, including the scope claim associated with synthetic source S033, while preserving the recorded judgments. **Why it matters:** it lets readers examine whether S033's different recorded verdict accompanies a different construction or the same shared wording issue. It does not resolve the semantic ambiguity or perform another adjudication. |

The `-B` option prevents Python from creating bytecode cache files. For the two analysis commands, `--check` compares recalculated results with saved outputs without replacing them.

Passing these checks establishes file integrity and computational reproducibility. It does not independently establish that every semantic label or human judgment is correct.

The archived phase-2 validator recomputes decisions and checks the protocol but writes `phase2/VALIDATION_REPORT.json`; run it only in a separate working copy.

### Five separate analysis tracks

The table compares five analyses of the recorded model responses.

**What each row examines**

- **Primary experiment:** How did each architecture perform on all 200 claims under the original labels and decision rules?
- **Scope-exclusion sensitivity:** How do the results change when all 25 scope claims are removed?
- **Historical author-label sensitivity:** How do the results change when the sealed author judgments are applied and ambiguous claims are excluded?
- **Exploratory aggregation thresholds:** How do the results change when C and D require different numbers of supporting responses to accept a claim?
- **Post-review author-correction sensitivity:** How do the results change after the separate correction restores three relative-change controls to supported labels?

**How to read the columns**

- **Analysis:** The name and purpose of the analysis track.
- **N:** The number of claims included in that analysis, after any exclusions. This counts claims, not model calls.
- **Supported / unsupported:** The numbers of claims assigned to each reference-label class for scoring. For example, `50 / 150` means 50 supported and 150 unsupported claims. These are scoring labels, not the model's predictions; the two counts sum to N.
- **Labels and decisions:** The reference labels, exclusions and rules used to turn model responses into an accept/reject decision. For C and D, **AND** means all six responses must pass; **k-of-6** means at least k responses must pass.
- **Reproduction / saved result:** Repository paths to the script that recomputes the analysis, the saved results, or both. Use these paths to locate the evidence behind each track.

The later analyses supplement the frozen primary experiment; they do not replace it.

| Analysis | N | Supported / unsupported | Labels and decisions | Reproduction / saved result |
|---|---:|---:|---|---|
| 1. Frozen primary experiment | 200 | 50 / 150 | Original labels; A/B single response, C/D AND of six pass booleans | `phase2/metrics/aggregate_metrics.csv`; `human_adjudication/results/performance.json` |
| 2. Scope-exclusion sensitivity | 175 | 50 / 125 | Exclude all 25 original scope items; retain original labels | `phase2/metrics/sensitivity_excluding_review_flags.csv`; `human_adjudication/results/performance.json` |
| 3. Historical sealed author-label sensitivity | 176 | 48 / 128 | Preserve the four-label-change calculation; not corrected ground truth | `human_adjudication/analyze.py`; `human_adjudication/results/performance.json` |
| 4. Exploratory aggregation thresholds | 200 | 50 / 150 | Original labels, same recorded C/D outputs; accept at k=1–6 true passes; primary remains k=6 | `scientific_validation/analyze_recorded_data.py`; `scientific_validation/exploratory_k_of_6.json` |
| 5. Post-review author-correction sensitivity | 176 | 51 / 125 | Separate correction restores three relative controls; retain S033 supported; exclude 24 ambiguous scope items | `human_adjudication/analyze_post_review_correction.py`; `human_adjudication/post_review_results/performance.json` |

The author-label sensitivity analysis **does not constitute independently validated corrected ground truth**. The three relative-control labels were restored to supported by an explicit post-review author correction after arithmetic verification. Original labels, sealed judgments and the earlier 48/128 sealed-label calculation remain preserved. The correction is an overlay, not an edited judgment.

### Reproducing individual analyses

Use the quick start for the complete report. The commands below are optional; run them from the repository root with the reproduction environment activated. Paths below use macOS/Linux syntax.

#### Post-review sensitivity

```bash
python3 -B human_adjudication/analyze_post_review_correction.py --output-dir /tmp/iconi-post-review-results
```

This generates four current sensitivity files (performance, sealed-to-corrected label mapping, relative-control rejection rates and validation) while checking preservation of the earlier results. No fatigue or human arithmetic-performance analysis is performed.

#### Historical author-label sensitivity

```bash
python3 -B human_adjudication/analyze.py --output-dir /tmp/iconi-author-results
```

This creates seven JSON files containing all three scoring sets plus a same-retained-set original-label comparison, verdict counts, the 22-control rejection rates, four label changes, ambiguous exclusions and mathematical checks. It requires no private review application files.

#### Original metrics, figures and exploratory thresholds

The launcher already recalculates the primary metrics and draws all five figures. To run the archived scripts individually, first create a disposable copy, then run them there. These commands overwrite derived outputs **in that copy**:

```bash
cd ..
cp -R iconi-2026-evidence-verification iconi-analysis-copy
cd iconi-analysis-copy
python3 phase2/scripts/analyze_experiment.py --final
python3 phase2/scripts/make_figures.py
python3 -B scientific_validation/analyze_recorded_data.py
```

The last command uses only the standard library and recomputes supplemental scientific records, including threshold sensitivity and encoding-recovery checks. It preserves the frozen primary inputs. Floating-point/plotting differences across library versions are not grounds to overwrite the archived outputs. Original statistical results and figures remain hashed in the released snapshot.

#### Scope-construction comparison

The scope claim associated with synthetic source **S033** received a supported author verdict; the other 24 scope claims were marked ambiguous. The construction check found that all 25 use the same scope operator and sampling restriction. It preserves those judgments and does not resolve the ambiguity.

```bash
python3 -B human_adjudication/assess_scope_construction.py --output /tmp/iconi-S033-assessment.json
```

See the [construction assessment](human_adjudication/S033_CONSTRUCTION_ASSESSMENT.md) for the original wording and comparison.

### Historical documentation and inference replication

Run from the repository root after cloning or extracting the tagged source archive. v1.0 preserves the original experiment artifact release. v1.1 preserves the sealed author-adjudication package and historical sensitivity. v1.2 adds the separate post-review correction and fifth track. These releases do not imply independent validation of author labels.

[`phase2/REPRODUCTION.md`](phase2/REPRODUCTION.md) is archived unchanged and contains historical workstation commands and original workspace-relative paths. The commands above are the portable release instructions. The original semantic-review script and reports are also preserved verbatim: their “independent assistant adjudication” terminology refers operationally to assistant-authored template/source/arithmetic checks, not independent per-item model or human semantic validation.

No new inference is needed to reproduce any published analysis here. A genuinely new inference replication requires model weights, separately configured GPU/SSH hosts, explicit local UUID mappings and a new output copy with an empty checkpoint. Never remove the archived observations to force the runner to resubmit them. Model weights, private application state and credentials are not distributed.
