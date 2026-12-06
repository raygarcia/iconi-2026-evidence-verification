# ICONI 2026 Scientific experiment handoff

The authorized experiment completed **2,800 unique scientific requests** on **200 claims from 50 fictional source passages**, using Qwen 3.5 27B Q4_K_M and the approved 13-worker configuration. The original dataset, prompts, task schedule and aggregation rules remained unchanged. Scientific inference took **36.7 minutes**, after worker startup and model loading.

The results below describe this fixed synthetic benchmark. They do not describe the factual truth of the fictional research passages or establish generalization to published research.

C minus A accuracy was +4.0 percentage points (source-cluster 95% interval [+1.0, +7.0], Holm p=0.2217). The source-cluster comparison does not resolve an overall accuracy difference after the prespecified Holm adjustment. C used six calls per item instead of one. Its unsupported recall was 100.0% versus A’s 93.3%, while supported acceptance was 60.0% versus 64.0%. These rates distinguish stronger fault rejection from broader rejection of valid claims.

The nominal C advantage is confined to the 25 review-flagged scope cases: C correctly rejects 25/25 versus A’s 15/25. Every architecture rejects all 125 non-scope corrupted claims. After excluding the scope cases, accuracy is A 89.7%, B 90.3%, C 88.6%, D 89.7%. Thus the ranking is sensitive to unresolved scope wording; the data do not establish a robust general advantage for decomposition.

## Aggregate verification performance

| Architecture | Correct / 200 | Accuracy with source cluster 95% interval | Balanced accuracy | Unsupported precision / recall / F1 | Abstentions |
|---|---:|---|---:|---|---:|
| A Conventional single pass | 172/200 | 86.0% [82.5, 89.5] | 78.7% | 0.886 / 0.933 / 0.909 | 0 |
| B Structured single pass | 172/200 | 86.0% [82.5, 89.5] | 79.3% | 0.891 / 0.927 / 0.908 | 0 |
| C Six fault specialists | 180/200 | 90.0% [86.5, 93.5] | 80.0% | 0.882 / 1.000 / 0.938 | 0 |
| D Six general controls | 173/200 | 86.5% [83.0, 90.0] | 79.0% | 0.887 / 0.940 / 0.913 | 0 |

Unsupported claims are the positive class for precision, recall and F1. Abstentions count as errors for accuracy, supported acceptance and unsupported recall. The dataset contains 50 supported and 150 unsupported claims; always predicting unsupported would produce 75% accuracy and 50% balanced accuracy. This reference requires no extra model calls.

## Fault specific results

| Original class | n | A correct | B correct | C correct | D correct |
|---|---:|---:|---:|---:|---:|
| supported | 50 | 32 (64.0%) | 33 (66.0%) | 30 (60.0%) | 32 (64.0%) |
| numerical_distortion | 25 | 25 (100.0%) | 25 (100.0%) | 25 (100.0%) | 25 (100.0%) |
| causal_distortion | 25 | 25 (100.0%) | 25 (100.0%) | 25 (100.0%) | 25 (100.0%) |
| scope_distortion * | 25 | 15 (60.0%) | 14 (56.0%) | 25 (100.0%) | 16 (64.0%) |
| attribution_error | 25 | 25 (100.0%) | 25 (100.0%) | 25 (100.0%) | 25 (100.0%) |
| contradiction | 25 | 25 (100.0%) | 25 (100.0%) | 25 (100.0%) | 25 (100.0%) |
| unsupported_inference | 25 | 25 (100.0%) | 25 (100.0%) | 25 (100.0%) | 25 (100.0%) |

The supported row measures correct acceptance; fault rows measure correct rejection. Per-class Wilson 95% intervals and abstention counts are in `metrics/fault_specific_metrics.csv`. * The independent review flagged all 25 scope claims for ambiguity in “across the task family”; no original label was changed.

## Paired architecture comparisons

| Comparison right minus left | Accuracy difference pp | Source cluster 95% interval pp | Right only / left only correct | Cluster sign flip p | Holm adjusted p | Exact McNemar p diagnostic |
|---|---:|---|---:|---:|---:|---:|
| B − A | +0.0 | [-2.0, +2.0] | 2 / 2 | 1 | 1 | 1 |
| C − A | +4.0 | [+1.0, +7.0] | 10 / 2 | 0.03695 | 0.2217 | 0.03857 |
| D − A | +0.5 | [+0.0, +1.5] | 1 / 0 | 1 | 1 | 1 |
| C − B | +4.0 | [+0.5, +7.5] | 11 / 3 | 0.05575 | 0.2787 | 0.05737 |
| D − B | +0.5 | [-1.5, +2.5] | 3 / 2 | 1 | 1 | 1 |
| D − C | -3.5 | [-6.5, -0.5] | 2 / 9 | 0.06525 | 0.2787 | 0.06543 |

The six primary comparisons use a two-sided paired sign-flip test on 50 source-cluster score differences (20,000 Monte Carlo draws, plus-one correction), with Holm adjustment over the six comparisons. Pointwise paired intervals resample whole sources 10,000 times; they are not simultaneous multiplicity-adjusted intervals. Each source supplies four claims. Item-level exact McNemar values are diagnostics because they ignore within-source dependence. Tests are conditional on this synthetic set and source-exchangeability assumptions; architecture conditions were not randomized research populations.

## Scientific protocol and invariants

Prompts, schema, task manifest, original dataset hashes and aggregation rules were frozen before the first scientific request in `scientific_freeze.json`. The complete system/user messages for every request are in `scientific_tasks.jsonl`; per-request message hashes are retained with results. No expected label or injected class was supplied to the model. C received the six fixed specialist definitions for every item, rather than the item’s ground-truth fault class.

A uses one conventional overall verification call. B uses one call instructed to locate evidence, compare it and decide, with those steps performed internally; this prompt does not prove that the model followed those steps. C uses six separate dimension-specific pass/fail calls and AND aggregation. Each C call passes when its designated fault is absent, even if another fault exists. D uses six separate calls with exactly the same prompt as A and AND aggregation. All calls use the same boolean/reason schema. If any required call lacks a valid effective response, the architecture abstains on that item.

The six D calls have identical temperature-zero decoding and seed. They are independently executed requests, not independent stochastic samples or six statistical replicates. D is a compute-matched repetition control. Architecture C differs in specialist prompts, and its additional prompt tokens are measured rather than hidden.

All workers use the same byte-verified GGUF Q4_K_M model, embedded tokenizer, recorded chat template, context 4096, output cap 80, seed 20261205, temperature 0, top_k 20, top_p 1, presence penalty 0, repeat penalty 1, think=false, F16 KV cache and disabled flash attention. GPU placement matches readiness: A100 and V100-class workers fully resident; RTX workers retain 36 or 37 of 66 reported placement layers on GPU. CPU threads per worker remain two. Backend versions remain rig2 0.30.10 and rig3 0.34.4; no infrastructure upgrade or model change occurred.

The source-stratified schedule uses five waves of ten sources (two per subject), randomized within wave using seed 20261206, through one continuous shared queue without wave barriers. Completed source-block comparisons were reported descriptively at 40, 80, 120, 160 and 200 items. No interim result changed prompts, labels, aggregation, sample size or stopping rules. Scientific requests were never automatically retried; checkpoints prevent duplicate resubmission.

## Structured response reliability

HTTP-completed scientific calls: 2800/2800; request failures: 0. Strict schema-valid JSON: 2675/2800. Literal control-character encoding errors recovered: 125. Effective valid responses: 2800/2800. Pure JSON syntax failures: 125; schema-only failures: 0; length-stopped responses: 0.

The approved uniform recovery policy first attempts strict JSON parsing and schema validation. Only literal control characters inside JSON strings may be escaped before a second strict parse. It never repairs truncation, arbitrary syntax, booleans, numbers or claims. Every raw response, strict flag, recovered response and recovery flag is retained in `responses.jsonl`. The primary analysis uses effective valid responses; strict-only item metrics are preserved below.

| Architecture | Strict-only accuracy | Strict-only abstentions | Effective accuracy | Effective abstentions |
|---|---:|---:|---:|---:|
| A | 77.5% | 17 | 86.0% | 0 |
| B | 86.0% | 0 | 86.0% | 0 |
| C | 90.0% | 0 | 90.0% | 0 |
| D | 74.0% | 25 | 86.5% | 0 |

## Computational expenditure

| Architecture | Calls | Input tokens | Output tokens | Summed worker service hours | Median / p95 service seconds | Allocated sampled GPU energy Wh |
|---|---:|---:|---:|---:|---|---:|
| A | 200 | 90,668 | 6,957 | 0.553 | 3.00 / 23.25 | 36.10 |
| B | 200 | 96,868 | 6,873 | 0.715 | 18.09 / 24.30 | 44.04 |
| C | 1200 | 624,008 | 39,813 | 3.358 | 3.12 / 24.78 | 230.55 |
| D | 1200 | 544,008 | 41,636 | 3.281 | 2.97 / 23.44 | 218.05 |

Scientific makespan: 36.74 minutes. Throughput: 1.270 completed logical calls/s. Total API-reported tokens: 1,450,831. Allocated GPU time: 7.961 GPU-hours. Sampled gross GPU energy: 0.5310 kWh. Sampled GPU-busy equivalent time: 1.607 hours. Energy coverage was recorded for 13 GPUs.

rig2: peak non-available RAM 127.3 GiB, mean whole-host CPU busy 36.1%; rig3: peak non-available RAM 140.5 GiB, mean whole-host CPU busy 36.6%. These are whole-host measurements, not exclusive model PSS or CPU energy.

GPU power is integrated from read-only two-second samples, with per-architecture allocation by the active request interval on each GPU. Gross allocation includes baseline GPU power during service; idle/scheduling power outside request intervals remains separate. Worker service time includes backend work and RPC/collection latency and is not GPU kernel time. API token counters may include cached prefixes. CPU energy, whole-system wall energy, FLOPs and monetary cost were not measured and are not inferred. Architectures ran concurrently, so per-architecture service hours do not equal experiment makespan.

A and D have identical prompt prefixes and can share cached prefixes across conditions; the measured timings are mixed-workload costs, not isolated cold-cache architecture benchmarks. Exact worker-by-architecture counts and sampled GPU/CPU/RAM traces are retained in `metrics/worker_architecture_counts.csv`, `metrics/host_resource_summary.csv` and `metrics/gpu_resource_summary.csv`. Hardware-dependent latency and mixed backends limit causal interpretation of fine-grained timing differences. No extra hardware benchmark or model configuration was introduced.

## Independent semantic review and sensitivity

One separate assistant conducted a blinded source-to-claim review of all 200 items and froze its per-claim judgments before reading ground truth or any verification-model response. It agreed with all 200 binary labels and all mapped fault categories. This is assistant adjudication, not human validation. The evaluated Qwen model was not the ground-truth authority. Original arithmetic checks and the original dataset remain unchanged.

The reviewer identified 25 moderate scope-wording ambiguities but proposed no overturned binary labels. `review/disputed_labels.jsonl` therefore has no label disputes; `review/ambiguity_flags.jsonl` records the 25 concerns with source/claim IDs and alternative readings. Original-label results remain primary. The prespecified sensitivity excludes those items, leaving 175 claims (50 supported and 125 unsupported); a change in accuracy partly reflects the changed class mixture, so balanced accuracy is also reported.

| Architecture | n after exclusions | Accuracy | Balanced accuracy |
|---|---:|---:|---:|
| A | 175 | 89.7% | 82.0% |
| B | 175 | 90.3% | 83.0% |
| C | 175 | 88.6% | 80.0% |
| D | 175 | 89.7% | 82.0% |

Human author review of the scope wording remains appropriate before publication. No label was modified or selected to favor an architecture.

## Specialist target specificity

The specialist diagnostic matrix shows substantial off-target rejection. In this run, all six C specialists rejected all numerical-distortion, attribution-error and contradiction cases, even when that fault was outside their assigned dimension. Therefore the C results do not establish accurate fault localization or successful separation into independent expert mechanisms. They measure the frozen prompted workflow and its AND rule. No prompt ablation or corrective rerun was performed.

## Repeated control consistency

Within the six D calls, 4/200 items had differing valid boolean decisions. Comparing the D calls with the corresponding A call, 4/200 items had at least one disagreement. These identical-prompt/seed comparisons can reveal execution or numerical variation, but do not isolate a hardware cause. Per-item worker assignments are in `metrics/repeated_control_consistency.csv`. No additional consistency calls were made.

## Figures and artifacts

**fig1_overall_accuracy** — Accuracy on 200 frozen synthetic claims, with abstentions counted as errors. Error bars are 95% source-cluster bootstrap intervals (50 source clusters, 10000 resamples). The 75% line is a deterministic class-prevalence reference, not an additional model experiment. A conventional single pass; B structured single pass; C AND of six specialized fault checks; D AND of six general checks identical to A.
Files: `figures/fig1_overall_accuracy.pdf`, `.svg`, `.png` (450 dpi).

**fig2_fault_specific_performance** — Acceptance of 50 supported claims and rejection of 25 claims in each fault class. Values use the original frozen labels and approved uniform encoding recovery; per-class Wilson intervals are in fault_specific_metrics.csv. * All 25 scope examples were flagged for wording ambiguity by the independent blinded assistant review. Exclusion sensitivity is reported separately.
Files: `figures/fig2_fault_specific_performance.pdf`, `.svg`, `.png` (450 dpi).

**fig3_paired_comparisons** — Paired right-minus-left accuracy differences on the same 200 claims. Pointwise intervals resample whole source clusters and are not simultaneous multiplicity-adjusted intervals. P-values use the prespecified source-level paired sign-flip test (20000 draws); Holm adjustment covers the six primary architecture comparisons. These are conditional synthetic-benchmark comparisons, not proof of generalization to published research.
Files: `figures/fig3_paired_comparisons.pdf`, `.svg`, `.png` (450 dpi).

**fig4_computational_expenditure** — Actual scientific invocation counts, API-reported token counts, and summed acquisition-to-response worker service time. Service-time sums are not experiment wall time or GPU kernel time; architectures ran concurrently on a shared heterogeneous worker pool. Prefix caching and CPU offloading were active. Sampled GPU energy and allocation details appear in computational_expenditure.csv and resource_totals.json.
Files: `figures/fig4_computational_expenditure.pdf`, `.svg`, `.png` (450 dpi).

**figS1_specialist_rejections** — Rejection rates for each fault-specific C call, grouped by the designated injected class. Diagonal rejection detects the intended fault; off-diagonal rejection may reflect false alarms or category overlap. C rejects an item if any of its six valid specialist calls rejects. Scope ambiguity and synthetic-template limitations apply.
Files: `figures/figS1_specialist_rejections.pdf`, `.svg`, `.png` (450 dpi).

Core artifacts: `scientific_protocol.json`, `scientific_tasks.jsonl`, `scientific_freeze.json`, `execution_manifest.json`, `worker_configuration.json`, `responses.jsonl`, `metrics/`, `review/`, `figures/`, `logs/`, and the scripts directory. All six paired comparisons and all class metrics are machine readable. Original Phase 1 and frozen protocol hashes are checked at completion. Reproduction uses the existing local runtimes; see `REPRODUCTION.md`.

## Interpretation limits

This is one instruction-tuned model and one frozen synthetic dataset, not a survey of model families. Sources and corruptions are highly templated, class prevalence is engineered, and 25 scope labels retain wording uncertainty. Shared source prefixes permit caching. Deterministic repetitions are dependent; claim-level comparisons share source clusters. A structured prompt does not establish an observed internal reasoning trace, and specialist calls may overlap semantically. Mixed hardware/backend placement is recorded, with no additional ablation. Reported differences should be described as conditional benchmark outcomes under the frozen prompts and AND rules, not universal superiority of an architecture.

All authorized scientific requests have completed. No further experiment, prompt adjustment, label edit or infrastructure change is part of this handoff.
