# ICONI 2026 synthetic evidence-verification benchmark — Phase 1

Version: `iconi-synthetic-phase1-v1`. Construction and shuffle seed: `20261205`.
Purpose: a synthetic claim-to-source verification fixture for “Fault Injection for Evaluating Large Language Model Evidence Verification Architectures.” This release contains no actual published research findings, real researcher identities, verification-model responses, or experimental architecture comparisons.

## Actual contents

| Subject area | Sources | Supported | Numerical | Causal | Scope | Attribution | Contradiction | Unsupported inference | Items |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| LLM accuracy and reasoning | 10 | 10 | 5 | 5 | 5 | 5 | 5 | 5 | 40 |
| GPU inference performance | 10 | 10 | 5 | 5 | 5 | 5 | 5 | 5 | 40 |
| Quantization and compression | 10 | 10 | 5 | 5 | 5 | 5 | 5 | 5 | 40 |
| Fine-tuning and LoRA | 10 | 10 | 5 | 5 | 5 | 5 | 5 | 5 | 40 |
| Multimodal and generative AI | 10 | 10 | 5 | 5 | 5 | 5 | 5 | 5 | 40 |
| **Total** | **50** | **50** | **25** | **25** | **25** | **25** | **25** | **25** | **200** |

Every source has one supported claim and three corrupted claims. The supported/unsupported split is 50/150. Each source is an explicitly fictional experimental vignette with named model comparisons, hardware and decoding or training conditions, a test-set size, point estimates, an invented paired-bootstrap interval, a qualitative variability finding, an exploratory association, researcher roles, and an explicit limitation. Intervals and statistical outcomes are stipulated synthetic fixtures, not calculations from hidden raw observations. The stated bootstrap procedure describes the fictional experiment; the generator does not simulate or resample raw trials. No p-values are asserted.

## Construction

Fifty authored parameter records cover ten distinct configurations per subject. Common prose templates turn those records into source passages. Researcher identifiers and model-family names are fictional within this dataset; coincidental matches to real names do not assert a relationship. Hardware product names identify plausible configurations only; measurements are not vendor performance claims. All numerical results are invented.

Twenty-five supported claims paraphrase absolute differences, including percentage-point changes. Twenty-five express baseline-relative percentage improvements or reductions, rounded to one decimal place using decimal round-half-up. A relative change is `abs(model - comparator) / comparator * 100`; a percentage-point change is the difference between the two percentage values. This prevents exact string matching from being sufficient for every supported item.

For five sources per subject, the corruption set is numerical/causal/scope; the other five use attribution/contradiction/inference. Each mutation targets one designated dimension:

- Numerical: add 0.7 to the reported absolute effect magnitude, preserving identities, metric, direction, and tested population. The claim concerns the stated point estimates, even when the modified number lies inside an uncertainty interval.
- Causal: strengthen an explicitly confounded observational cache-flag association into a causal conclusion about the same metric. Omitting the observational qualification is part of this single causal-strength mutation.
- Scope: extend an ordering from the tested sample to the task family under the same configuration, keeping the metric and ordering fixed.
- Attribution: assign experiment design and measurement collection to the code auditor rather than the experiment lead. Do not swap additional results or model identities.
- Contradiction: change “no detectable difference” in run-to-run variability to “a detectable difference,” retaining the same models and analysis. The source reports an outcome of a detectability test, not proof of exact equality.
- Unsupported inference: retain the measured comparison verbatim and append a conclusion about an unmeasured property, such as privacy protection or energy use. This changes the inferred outcome, rather than the input population.

Claims receive reproducible opaque identifiers before a single seeded shuffle. Identifiers contain no fault-class code. Subject grouping and fault scheduling are construction artifacts: source-number parity reveals which three fault types were assigned, so source identifiers must not be treated as semantic features. Pass only passage and claim text to a verification model when possible; keep identifiers in the experiment harness for joins. Item order is reproducible for the Python standard-library implementation; byte-for-byte regeneration is checked on the execution environment.

## Files and model boundary

- `sources.jsonl`: source identifier, subject area, synthetic marker, and passage.
- `benchmark.jsonl`: **only** claim identifier, source identifier, full source passage, and claim. No truth status, fault-class field, explanation, or validation metadata is present. The fictional-source disclosure is deliberate and does not indicate whether a claim is supported.
- `ground_truth.jsonl`: a separate private answer key with source/claim identifiers, subject, supported status, designated fault, original verbatim source anchor, modified claim, explanation, validation status, review flags, and machine-checkable construction facts. A null fault denotes a supported item. The anchor for an unsupported inference supports only the preserved measured comparison, not the appended conclusion.
- `dataset_summary.csv`: actual counts derived from generated records, including pending author reviews.
- `generate_benchmark.py`: self-contained records, generation, serialization, counts, and seeded shuffle; standard library only.
- `validate_benchmark.py`: independently implemented structural, arithmetic, mutation-contract, reproduction, and hash checks; standard library only. It does not call or import the generator to determine numeric correctness. It executes the generator in a temporary directory solely for byte-level reproduction checks.
- `freeze_manifest.json`: SHA-256 digests of all seven requested deliverables, version, seed, counts, and validation/review state. The manifest itself is not self-hashed or a digital signature.

Do not provide the answer key, generator, validator, summary, card, or manifest to verification models. Keep them outside the experiment's model-readable context and attach only the public claim/passage fields. No prompt-development examples were created or included. If development examples are needed later, create a separate source collection without reusing these sources, claims, or identifiers. Do not tune prompts or thresholds on this evaluation set.

## Validation findings and exceptions

The supplied audit passes with **0 machine-validation exceptions**. It verifies exact totals and per-subject balance, one supported and three distinct corrupted claims per source, unique identifiers, complete joins, verbatim source anchors, status consistency, public-field allowlisting, decimal arithmetic, effect direction, percentage bounds, source/contract agreement, interval bounds, all seven exact transformation contracts, byte-identical regeneration, and frozen hashes. It verifies interval consistency, not empirical coverage or statistical significance from raw data, which do not exist.

**200 records are flagged `independent_semantic_review_pending`.** Their status is `machine_checked_author_review_required`. These are review exceptions, not machine failures. Semantic labels and single-fault intent were reviewed during construction by the generating assistant and checked against independently implemented deterministic rules, but have not received independent human or external semantic adjudication. Deterministic validation supplies a non-model authority for arithmetic and construction consistency; it cannot independently settle all natural-language interpretations. Do not describe this release as independently semantically validated or publish definitive experimental conclusions before author review.

The author should inspect all source/claim pairs with particular attention to causal-strength versus unsupported inference, scope extension versus a new outcome, and detectability versus equality. Record any ambiguous or secondary faults in a separate adjudication log keyed by claim identifier. Review flags are deliberately conservative and cover supported paraphrases as well as corrupted claims. Do not silently alter this frozen version after adjudication: issue a new version and new hashes if any source, claim, or label changes. No independent reviewer or agreement score is fabricated.

Mutation sensitivity checks also confirm that the validator rejects a changed numerical claim and an extra answer-label field in the public benchmark. The final frozen audit is run twice to confirm manifest consistency.

## Reproduction and freeze

From this directory, using Python 3.10 or later:

```bash
python3 generate_benchmark.py
python3 validate_benchmark.py
```

To generate an unfrozen, byte-identical copy elsewhere:

```bash
python3 generate_benchmark.py --output-dir /tmp/iconi-phase1-reproduction
python3 validate_benchmark.py --data-dir /tmp/iconi-phase1-reproduction
```

The second command requires the two scripts and this card to be copied into the reproduction directory, because a full-release audit hashes all seven deliverables. The validator's internal temporary reproduction check needs no such manual copy and runs automatically in the original release directory.

Initial freeze is performed only after validation using:

```bash
python3 validate_benchmark.py --freeze
```

The delivered directory is already frozen. Generation in a frozen directory accepts existing byte-identical outputs and refuses missing, changed, or newly differing content. Subsequent validation checks every recorded SHA-256 digest. The evaluation files and answer key are also made read-only as an accidental-edit guard; permissions are not a cryptographic security boundary. Before any verification experiment, run the validator and archive this complete release with its manifest. Model execution should use the exact hashed `benchmark.jsonl` and `sources.jsonl`; keep answer labels isolated. No verification experiments have been executed.

## Interpretation limits

This is a compact controlled fault-injection benchmark, not a representative corpus of published research. Shared templates, repeated lexical cues, engineered class balance, source clustering, and fictional statistical summaries can make faults easier to detect and limit ecological validity. The numerical, causal, and scope types co-occur by source design. Sources, rather than individual claims, are the independent clusters for later uncertainty analysis. No raw observations, real-world performance estimates, architecture rankings, model-based adjudication, prompt optimization, or additional experimental scope are supplied.
