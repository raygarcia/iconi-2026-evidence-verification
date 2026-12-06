# Independent semantic review

This is **independent assistant adjudication, not human review or human validation**. All 200 claims from 50 synthetic sources were reviewed against the supplied passages. Decisions were frozen before ground truth was opened. Original files were left unchanged. No verification Qwen model was contacted and no experiment was launched.

The claims share obvious templates. The assistant examined the claims, specified semantic decisions for each template, and used per-claim source assertions and arithmetic checks to record all 200 decisions. This is not a claim of 200 independent human readings. The frozen JSONL contains each claim ID, source ID, judgment, inferred category, rationale, evidence, uncertainty and secondary-fault concerns.

## Frozen results

- Supported: 50. Unsupported: 150.
- Six unsupported categories: 25 claims each.
- Status disagreements with ground truth: 0.
- Fault-category disagreements after the explicit terminology mapping: 0.
- `disputed_labels.jsonl` is empty because no label was overturned.
- 25 scope claims retain moderate interpretation uncertainty; all are listed separately in `ambiguity_flags.jsonl` for author review. These are concerns, not adjudicated label disputes.

The SHA-256 of `blinded_review.jsonl` is `c15786c704263243f75725853b4d7afbf33be834bd624f5133c9a12114c91124`. `review_freeze.json` records the freeze timestamp and benchmark hash; the frozen hash was checked before comparison. The machine-readable summary also records the ground-truth hash. Comparison did not change any frozen decision.

## Category boundaries and uncertainty

**Causal versus unsupported inference.** Cache claims replace an observational association with “caused” despite variable request ordering and no randomized or isolated flag intervention. Causal overstatement is the specific fault. It is also unsupported inference in a broad epistemic sense; those terms are not conceptually exclusive. By contrast, the additional calibration, privacy, extraction resistance, adversarial resistance and energy claims infer a different, unmeasured property from a supported performance result. Lower latency or higher throughput does not by itself determine energy per completed request. Accurate premises do not rescue an unsupported added conjunct. Neither group establishes that the asserted property is false in reality.

**Scope.** The passages explicitly restrict their sampling frame to the stated test set, while the claims say “across the task family.” Keeping the hardware/configuration fixed does not supply evidence over a broader input population. The natural broader reading is unsupported, consistent with the original labels. However, “task family” is not formally defined and could be interpreted narrowly as the stated task collection. Author review should clarify the intended domain for all 25 cases; a future benchmark revision could use an explicit outside-test-set quantifier. No revisions were made here.

**Qualitative detectability.** “Found a detectable difference” directly negates the supplied report “found no detectable difference” for run-to-run variability. This is a clear textual contradiction. No detectable difference is not proof of equal variability. The positive performance-effect confidence interval concerns a different estimand and does not demonstrate a variability difference. The fictional stipulation is sufficient for textual adjudication without raw data, but cannot validate actual statistics.

**Numbers and attribution.** Supported amounts agree with point estimates, units, direction and tested-set scope; baseline-relative changes round correctly to one decimal place. Numerical faults alter the point estimate and remain faults even when a changed amount happens to fall inside a confidence interval. Attribution faults assign design and measurement collection to the named scoring-code auditor rather than the lead researcher.

## Terminology mapping

The blinded vocabulary was retained unchanged. For comparison only: `numeric_error` → `numerical_distortion`; `scope_overgeneralization` → `scope_distortion`; `causal_overstatement` → `causal_distortion`; `qualitative_contradiction` → `contradiction`; `none` → null. The other category names match exactly.

Agreement with all intended labels is evidence of semantic consistency under these operational readings, not proof that the benchmark is unambiguous. Human/author validation remains outstanding, especially the scope wording. Highly repeated fictional templates also limit what these judgments establish about general claim-verification performance.
