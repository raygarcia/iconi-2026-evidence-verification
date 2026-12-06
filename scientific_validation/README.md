# Scientific validation of recorded responses

These records audit the completed 2,800-call experiment. They require no new inference and do not alter the frozen primary results.

Run `python3 -B scientific_validation/analyze_recorded_data.py` from the repository root. It reads the frozen data, original labels, archived response parser and recorded outputs; it writes only files in this directory.

| Output | Scientific purpose |
|---|---|
| `supported_false_rejections.jsonl` | All 20 supported items rejected by at least one primary architecture; source passages, claims, expected labels, A–D decisions, individual probe decisions and verbatim model reasons. These are error-analysis records, not explanations of hidden model reasoning. |
| `exploratory_k_of_6.json` | Post-hoc aggregation sensitivity for C/D at thresholds 1–6, including accuracy, balanced accuracy, FAR, FRR and confusion counts. |
| `parsing_by_architecture.json` | Strict parsing and encoding-recovery counts by architecture. |
| `recovery_audit.jsonl` | Per-request confirmation that all 125 encoding recoveries preserve the original decision literal and agree with decoding the original control characters. |
| `worker_assignments.json` | Scientific calls by architecture, anonymous GPU, exact device label and backend version. |
| `results_with_baseline.json` | Primary method metrics, scope-exclusion sensitivity, API tokens per item and a deterministic always-reject baseline. |
| `analysis_summary.json` | Counts and compact summary of the checks. |
| `input_integrity.json` | SHA-256 hashes confirming scientific input files were unchanged by this analysis. |

## Labels and ambiguity

Original labels and their construction contracts are in `phase1/ground_truth.jsonl`. The separate blinded review, its freeze record and all 25 scope ambiguity flags are retained under `phase2/review/`. These records explain why some labels admit alternative readings and why a sensitivity analysis excludes those items. Agreement with intended labels is not independent human validation, and no original label was changed.

## Parsing

A has 17 strict failures out of 200 responses; B and C have none; D has 108 out of 1,200. All 125 recovered cases contain one literal newline inside the JSON reason string. The frozen parser escapes literal control characters inside strings, then reparses and checks the schema. Independent character-level checks preserve the `supported` boolean and the decoded reason. Raw text and strict failure flags remain in the response archive.

## Exploratory thresholds and baseline

For k-of-6 results, accept when at least k recorded pass booleans are true; reject otherwise. This is equivalent to rejection at 7−k false votes. The frozen C/D rule is k=6. Other thresholds are exploratory reuse of the same evaluation set, not prespecified primary results or held-out validation. C probes check different fault dimensions; D repeats general verification, so their votes have different meanings.

The always-reject baseline uses no model tokens. It scores 75% accuracy, 50% balanced accuracy, zero false acceptance and 100% false rejection on the 50/150 supported/unsupported split. FAR = unsupported accepted /150; FRR = supported rejected /50. Scope-exclusion accuracy uses 175 items; tokens/item sums API input and output counters over each method's calls and divides by 200.

## Worker interpretation

The pool contains eleven RTX 3060 GPUs, one A100-PCIE-40GB and one Tesla PG500-216. Backends are the archived versions 0.30.10 and 0.34.4. Dynamic scheduling and mixed hardware/backend configurations do not identify a causal hardware explanation for observed decision differences.
