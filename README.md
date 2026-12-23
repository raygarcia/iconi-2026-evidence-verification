# ICONI 2026 Evidence Verification Experiment

Experimental artifact repository for **Fault Injection for Evaluating Large Language Model Evidence Verification Architectures**: a frozen synthetic benchmark, verification prompts, GPU inference code, recorded responses, results and scientific validation.

## Experiment contents

| Material | Location |
|---|---|
| Dataset construction, counts and limitations | [Dataset card](phase1/DATASET_CARD.md) |
| 50 fictional source passages | [sources.jsonl](phase1/sources.jsonl) |
| 200 evaluation claims | [benchmark.jsonl](phase1/benchmark.jsonl) |
| Original labels and construction contracts | [ground_truth.jsonl](phase1/ground_truth.jsonl) |
| Frozen prompts, decoding and aggregation | [Scientific protocol](phase2/scientific_protocol.json) |
| Exact 2,800 scheduled requests | [Scientific tasks](phase2/scientific_tasks.jsonl) |
| Methods, measurements and limitations | [Scientific results report](phase2/EXPERIMENTAL_HANDOFF.md) |
| Original aggregate, fault-specific and paired results | [Metrics](phase2/metrics/) |
| Raw responses, decisions and parsing flags | [responses.jsonl](phase2/responses.jsonl) |
| Blinded ground-truth review and scope ambiguity flags | [Semantic review](phase2/review/semantic_review_summary.md) |
| Original experimental plots | [Figures](phase2/figures/) |
| Recorded-data checks, error extracts and exploratory sensitivity | [Scientific validation](scientific_validation/README.md) |
| Sealed author judgments, methodology and N=176 sensitivity | [Author adjudication](human_adjudication/METHODOLOGY.md) |
| Portable release reproduction commands | [Reproducing the analyses](REPRODUCING.md) |
| Dataset generation and validation code | [Phase 1](phase1/) |
| GPU execution, monitoring and analysis code | [Phase 2 scripts](phase2/scripts/) |

Synthetic passages and claims are generated deterministically from assistant-authored fixed templates and invented experiment records. Their reported source-study measurements and intervals are fictional, with no raw source-study trials. Details and seed are recorded in the dataset card. The verification responses and GPU measurements in Phase 2 are actual recorded experimental observations.

Ground-truth review records document label interpretation and uncertainty. Ambiguity flags support the scope-exclusion sensitivity analysis. Parsing audits document how raw response text became scored decisions. These scientific checks are necessary to interpret and reproduce the reported results. The original assistant audit used template/source/arithmetic rules, not independent per-item semantic judgments. It was not human validation. The later author review is post hoc, single-author and item-masked; it also is not independent blinded validation.

## Results

All **2,800** requests completed using Qwen 3.5 27B Q4_K_M on 13 GPU workers. Scientific inference took 36.7 minutes.

| Method | Calls | Correct | Accuracy |
|---|---:|---:|---:|
| A Conventional | 200 | 172/200 | 86.0% |
| B Structured | 200 | 172/200 | 86.0% |
| C Fault specialists | 1,200 | 180/200 | 90.0% |
| D Repeated control | 1,200 | 173/200 | 86.5% |

C minus A was +4 percentage points with Holm-adjusted source-cluster p=0.222 across six primary comparisons. All methods rejected the 125 non-scope corrupted claims. Removing the 25 ambiguity-flagged scope items gives A 89.7%, B 90.3%, C 88.6% and D 89.7% accuracy on 175 items. These are conditional synthetic-benchmark results, not evidence of general architectural superiority.

Strict JSON/schema checks passed for 2,675 responses. The frozen deterministic encoding policy recovered 125 literal-newline errors while preserving decisions and raw responses. There were no request failures or retries. The supplemental threshold analysis is explicitly post hoc and does not replace the primary aggregation rule.

## Separate analysis tracks

- **Track 1 — N=200 primary:** 50 supported /150 unsupported; frozen labels and aggregation.
- **Track 2 — N=175 scope exclusion:** 50 /125; remove all 25 original scope examples.
- **Track 3 — historical sealed author-label sensitivity:** N=176, 48 /128; the four-label-change calculation remains unchanged under `human_adjudication/results/`. It is not corrected ground truth.
- **Track 4 — exploratory k-of-6:** original N=200 labels and recorded C/D outputs; thresholds do not replace the frozen k=6 primary rule.
- **Track 5 — post-review author correction:** N=176, 51 /125; restore three supported relative controls, retain the S033 supported verdict and exclude 24 ambiguous scope items. Original labels remain on 150 unreviewed items.

The author-label sensitivity analysis **does not constitute independently validated corrected ground truth**. The author separately accepted the relative-change arithmetic and restored supported labels for three controls without editing the sealed judgments. See the [post-review correction](human_adjudication/post_review_author_correction.json) and [current sensitivity results](human_adjudication/post_review_results/performance.json). Read the [mathematical checks](human_adjudication/results/disputed_relative_arithmetic.json) and [limitations/AI assistance disclosure](human_adjudication/LIMITATIONS_AND_ASSISTANCE.md). The released 50 final verdicts, justifications and calculation notes are exact; private application state and incidental save metadata are excluded.

## Validate and reproduce

Read-only checks from this repository root:

```bash
python3 phase1/validate_benchmark.py
python3 verify_repository.py
python3 -B human_adjudication/analyze.py --check
python3 -B human_adjudication/analyze_post_review_correction.py --check
python3 -B human_adjudication/assess_scope_construction.py
```

These commands check the integrity and reproducibility of the archived data and results. They make no new AI-model or network calls and do not require a GPU.

| Command | What it checks |
| --- | --- |
| `phase1/validate_benchmark.py` | Checks benchmark structure, counts, IDs, arithmetic and fault-construction rules. It also regenerates the synthetic dataset in a temporary directory and verifies an exact match with the archived dataset. |
| `verify_repository.py` | Compares repository files against the SHA-256 hashes in `MANIFEST.json`, detecting missing or modified files. |
| `human_adjudication/analyze.py --check` | Verifies the 50 recorded author judgments and their original inputs, reconstructs model decisions from saved responses, and recomputes the original and historical sensitivity results for comparison with the archived results. |
| `human_adjudication/analyze_post_review_correction.py --check` | Checks the separate correction that restores three relative-change controls to supported labels, then recomputes the corresponding sensitivity results while preserving the sealed judgments and historical results. |
| `human_adjudication/assess_scope_construction.py` | Checks that all 25 scope examples use the same construction and that their sources contain sampling restrictions, including S033. It preserves the recorded judgments; it does not perform another adjudication. |

The `-B` option prevents Python from creating bytecode cache files. For the two analysis commands, `--check` compares recalculated results with saved outputs without replacing them.

Passing these checks establishes file integrity and computational reproducibility. It does not independently establish that every semantic label or human judgment is correct.

To recompute the supplemental scientific checks from recorded data:

```bash
python3 -B scientific_validation/analyze_recorded_data.py
```

That command makes no model or network calls. The [scientific validation guide](scientific_validation/README.md) describes its outputs. `MANIFEST.json` verifies this snapshot; `COPY_MANIFEST.json` retains original archival hashes and identifies sanitized copies. [Anonymization](ANONYMIZATION.md) explains hardware metadata changes.

To recompute primary metrics and plots, use an environment with NumPy, SciPy and Matplotlib (see `requirements-analysis.txt`) and a separate working copy:

```bash
python3 phase2/scripts/analyze_experiment.py --final
python3 phase2/scripts/make_figures.py
```

These commands analyze saved observations and overwrite derived files in the working copy. They do not run inference. Historical reproduction documents retain original `output/phase2` paths; use the repository paths shown here. Scientific review scripts preserve the historical procedure and are not a substitute for a new blinded review.

## GPU replication configuration

The archived scientific runner is `phase2/scripts/run_experiment.py`. The portable SSH adapter takes local host addresses, an SSH identity and anonymous-to-local GPU UUID mappings from an ignored configuration file. Copy `hosts.example.json` to `hosts.local.json`, configure it locally, and set `ICONI_HOST_CONFIG` to that path. No actual network addresses, SSH credentials or model weights are distributed.

The recorded experiment is fully checkpointed. A new replication needs a separate output copy and an intentionally empty checkpoint; preserve the original observations and frozen prompts. See [reproduction details](phase2/REPRODUCTION.md). Backend versions, GPU models, worker placement and measured power/resource traces are retained for reproducibility. Persistent GPU UUIDs are anonymized consistently so joins remain valid.

## Snapshot and leakage check

Tag `iconi-2026-experiment-v1.0` preserves the original artifact release. `iconi-2026-experiment-v1.1` preserves the sealed author-adjudication package and its historical four-label-change sensitivity. `iconi-2026-experiment-v1.2` adds the separate post-review correction, fifth analysis track and [S033 construction assessment](human_adjudication/S033_CONSTRUCTION_ASSESSMENT.md). See [PUBLICATION_READINESS_HANDOFF.md](PUBLICATION_READINESS_HANDOFF.md) and [REPRODUCING.md](REPRODUCING.md). Run `./scan_sensitive_data.sh --include-ignored --json /private/tmp/iconi-leakage-scan.json` before sharing. The offline scanner reports locations without displaying matched values. Exit codes: 0 no findings, 1 review findings, 2 incomplete checks. It is a heuristic check, not proof that all sensitive data is absent.

## License and citation

- **Software:** [MIT](LICENSE).
- **Research content:** [CC BY 4.0](LICENSE-DATA), including benchmark/prompt content, recorded results and the released human-adjudication records, to the extent applicable rights are controlled by the licensor.
- [LICENSING.md](LICENSING.md) defines the scopes, including research content embedded in scripts, attribution and third-party exclusions.
- [CITATION.cff](CITATION.cff) provides the preferred citation for this reproducibility package. No unpublished-paper DOI or ORCID is assumed.

`iconi-2026-experiment-v1.3` adds licensing and citation metadata only. v1.0, v1.1 and v1.2 releases and all experimental artifacts/human judgments remain unchanged. Manuscript preparation and editorial files are maintained separately from this experimental repository.
