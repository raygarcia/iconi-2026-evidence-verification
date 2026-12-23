# Reproducing the released analyses

## Quick start

Generate fresh plots and a readable results summary from the released model responses. You need **Python 3.10 or newer**. No GPU or model downloads are needed.

1. Download and extract the repository, or clone it:

   ```bash
   git clone https://github.com/raygarcia/iconi-2026-evidence-verification.git
   cd iconi-2026-evidence-verification
   ```

2. Create an environment and install the plotting packages (macOS/Linux):

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python3 -m pip install -r requirements-reproduce.txt
   ```

   On Windows, activate with `.venv\Scripts\activate` in Command Prompt instead of `source .venv/bin/activate`.

3. Run the reproduction launcher:

   ```bash
   python3 reproduce.py
   ```

4. Open **`../iconi-reproduced-results/SUMMARY.html`** in your browser. It includes the primary results, a separate post-review sensitivity table, explanations and all five plots. `SUMMARY.md` provides the same report as text. The output folder also contains PNG/PDF/SVG figures, recalculated metric tables, sensitivity JSON files, a run log and input/software provenance.

The launcher runs the release checks, recalculates primary metrics in a temporary copy, checks them against the archive, and generates fresh plots. It leaves the released data and results unchanged. Package installation needs internet access; the reproduction run makes no model or network calls.

Outputs go in a **new folder beside the repository**. To choose another location or repeat the run, use a fresh folder:

```bash
python3 reproduce.py --output-dir ../iconi-results-second-run
```

An existing output folder is never overwritten. The launcher rejects output paths inside the repository. If a check fails, it stops with an error rather than publishing a completed results folder.

## Deeper dive

The quick start shows you the results. This deeper dive explains how they were produced, what the verification checks establish, and how to explore the analyses yourself. It distinguishes the original experiment from the later sensitivity analyses, explains why those comparisons matter, and provides commands for regenerating individual outputs. All analyses use the recorded model responses, so you can examine the evidence without rerunning the models or using a GPU.

<a id="verify-the-snapshot-and-scientific-inputs"></a>

### What the launcher checks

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
| `human_adjudication/assess_scope_construction.py` | Checks that all 25 scope examples use the same construction and that their sources contain sampling restrictions, including S033, while preserving the recorded judgments. **Why it matters:** it lets readers examine whether S033's different recorded verdict accompanies a different construction or the same shared wording issue. It does not resolve the semantic ambiguity or perform another adjudication. |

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

### Regenerate current post-review sensitivity separately

```bash
python3 -B human_adjudication/analyze_post_review_correction.py --output-dir /tmp/iconi-post-review-results
```

This generates four current sensitivity files (performance, sealed-to-corrected label mapping, relative-control rejection rates and validation) while checking preservation of the earlier results. No fatigue or human arithmetic-performance analysis is performed.

### Regenerate historical sealed-label outputs separately

```bash
python3 -B human_adjudication/analyze.py --output-dir /tmp/iconi-author-results
```

This creates seven JSON files containing all three scoring sets plus a same-retained-set original-label comparison, verdict counts, the 22-control rejection rates, four label changes, ambiguous exclusions and mathematical checks. It requires no private review application files.

### Original metric, figure and threshold analysis

For rerunning the original NumPy/SciPy/Matplotlib analysis, use the documented version ranges in `requirements-analysis.txt`. Use a separate working copy because these archived scripts overwrite derived outputs there:

```bash
python3 phase2/scripts/analyze_experiment.py --final
python3 phase2/scripts/make_figures.py
python3 -B scientific_validation/analyze_recorded_data.py
```

The last command uses only the standard library and recomputes supplemental scientific records, including threshold sensitivity and encoding-recovery checks. It preserves the frozen primary inputs. Floating-point/plotting differences across library versions are not grounds to overwrite the archived outputs. Original statistical results and figures remain hashed in the released snapshot.

### Historical documentation and inference replication

Run from the repository root after cloning or extracting the tagged source archive. v1.0 preserves the original experiment artifact release. v1.1 preserves the sealed author-adjudication package and historical sensitivity. v1.2 adds the separate post-review correction and fifth track. These releases do not imply independent validation of author labels.

`phase2/REPRODUCTION.md` is archived unchanged and contains historical workstation commands and original workspace-relative paths. The commands above are the portable release instructions. The original semantic-review script and reports are also preserved verbatim: their “independent assistant adjudication” terminology refers operationally to assistant-authored template/source/arithmetic checks, not independent per-item model or human semantic validation.

No new inference is needed to reproduce any published analysis here. A genuinely new inference replication requires model weights, separately configured GPU/SSH hosts, explicit local UUID mappings and a new output copy with an empty checkpoint. Never remove the archived observations to force the runner to resubmit them. Model weights, private application state and credentials are not distributed.

### S033 construction comparison

`python3 -B human_adjudication/assess_scope_construction.py` verifies the recorded 25-item operator comparison. Use `--output /tmp/iconi-S033-assessment.json` to regenerate its JSON outside the repository. This is a construction check, not a new human adjudication or inference experiment. S033's supported sealed verdict is unchanged; all 25 use the same scope operator and test-set restriction. See `human_adjudication/S033_CONSTRUCTION_ASSESSMENT.md`.
