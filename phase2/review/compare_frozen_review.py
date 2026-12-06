import json,hashlib,datetime,collections
from pathlib import Path
r=Path('output/phase2/review'); freeze=json.loads((r/'review_freeze.json').read_text())
assert hashlib.sha256((r/'blinded_review.jsonl').read_bytes()).hexdigest()==freeze['sha256']
R=[json.loads(l) for l in (r/'blinded_review.jsonl').open()]; gpath=Path('output/phase1/ground_truth.jsonl'); G={d['claim_id']:d for d in map(json.loads,gpath.open())}
assert set(G)=={d['claim_id'] for d in R}
category_map={'none':None,'numeric_error':'numerical_distortion','scope_overgeneralization':'scope_distortion','causal_overstatement':'causal_distortion','qualitative_contradiction':'contradiction','attribution_error':'attribution_error','unsupported_inference':'unsupported_inference'}
disputes=[]; flags=[]
for d in R:
 g=G[d['claim_id']]; assert g['source_id']==d['source_id'] and g['modified_statement']==d['claim']
 if g['status']!=d['reviewer_judgment'] or g['injected_fault_class']!=category_map[d['inferred_fault_category']]:
  disputes.append(dict(claim_id=d['claim_id'],source_id=d['source_id'],original_label=g['status'],original_fault_category=g['injected_fault_class'],reviewer_judgment=d['reviewer_judgment'],reviewer_fault_category=d['inferred_fault_category'],explanation=d['rationale']))
 if d['uncertainty']=='moderate':
  flags.append(dict(claim_id=d['claim_id'],source_id=d['source_id'],original_label=g['status'],original_fault_category=g['injected_fault_class'],reviewer_judgment=d['reviewer_judgment'],reviewer_fault_category=d['inferred_fault_category'],flag='scope_domain_ambiguity',label_dispute=False,author_review_recommended=True,explanation=d['rationale'],alternative_reading=d['secondary_fault_concerns'][0]))
for name,records in [('disputed_labels.jsonl',disputes),('ambiguity_flags.jsonl',flags)]:
 (r/name).write_text(''.join(json.dumps(d,sort_keys=True)+'\n' for d in records))
summary=dict(review_type='independent_assistant_semantic_adjudication',human_validation=False,claim_count=len(R),source_count=len({d['source_id'] for d in R}),blinded_review_sha256=freeze['sha256'],freeze_verified=True,ground_truth_sha256=hashlib.sha256(gpath.read_bytes()).hexdigest(),comparison_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),judgment_counts=freeze['judgment_counts'],reviewer_category_counts=freeze['category_counts'],category_mapping=category_map,status_disagreements=sum(G[d['claim_id']]['status']!=d['reviewer_judgment'] for d in R),category_disagreements_after_explicit_mapping=sum(G[d['claim_id']]['injected_fault_class']!=category_map[d['inferred_fault_category']] for d in R),disputed_claims=len(disputes),author_review_recommended_claims=len(flags),author_review_recommended_reason='Task family scope is not formally defined; all 25 scope claims retain moderate wording uncertainty despite agreement with intended labels.',originals_modified=False,model_experiments_run=False,verification_models_contacted=False,limitations=['Assistant review, not human validation.','Claims are highly templated; per-claim decisions were recorded using assistant-defined semantic rules and checked against each source.','Category boundaries overlap conceptually and require operational definitions.','Agreement with labels does not establish real-world scientific validity; sources explicitly describe fictional fixtures.'])
(r/'semantic_review_summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
md=f'''# Independent semantic review

This is **independent assistant adjudication, not human review or human validation**. All 200 claims from 50 synthetic sources were reviewed against the supplied passages. Decisions were frozen before ground truth was opened. Original files were left unchanged. No verification Qwen model was contacted and no experiment was launched.

The claims share obvious templates. The assistant examined the claims, specified semantic decisions for each template, and used per-claim source assertions and arithmetic checks to record all 200 decisions. This is not a claim of 200 independent human readings. The frozen JSONL contains each claim ID, source ID, judgment, inferred category, rationale, evidence, uncertainty and secondary-fault concerns.

## Frozen results

- Supported: 50. Unsupported: 150.
- Six unsupported categories: 25 claims each.
- Status disagreements with ground truth: {summary['status_disagreements']}.
- Fault-category disagreements after the explicit terminology mapping: {summary['category_disagreements_after_explicit_mapping']}.
- `disputed_labels.jsonl` is empty because no label was overturned.
- 25 scope claims retain moderate interpretation uncertainty; all are listed separately in `ambiguity_flags.jsonl` for author review. These are concerns, not adjudicated label disputes.

The SHA-256 of `blinded_review.jsonl` is `{freeze['sha256']}`. `review_freeze.json` records the freeze timestamp and benchmark hash; the frozen hash was checked before comparison. The machine-readable summary also records the ground-truth hash. Comparison did not change any frozen decision.

## Category boundaries and uncertainty

**Causal versus unsupported inference.** Cache claims replace an observational association with “caused” despite variable request ordering and no randomized or isolated flag intervention. Causal overstatement is the specific fault. It is also unsupported inference in a broad epistemic sense; those terms are not conceptually exclusive. By contrast, the additional calibration, privacy, extraction resistance, adversarial resistance and energy claims infer a different, unmeasured property from a supported performance result. Lower latency or higher throughput does not by itself determine energy per completed request. Accurate premises do not rescue an unsupported added conjunct. Neither group establishes that the asserted property is false in reality.

**Scope.** The passages explicitly restrict their sampling frame to the stated test set, while the claims say “across the task family.” Keeping the hardware/configuration fixed does not supply evidence over a broader input population. The natural broader reading is unsupported, consistent with the original labels. However, “task family” is not formally defined and could be interpreted narrowly as the stated task collection. Author review should clarify the intended domain for all 25 cases; a future benchmark revision could use an explicit outside-test-set quantifier. No revisions were made here.

**Qualitative detectability.** “Found a detectable difference” directly negates the supplied report “found no detectable difference” for run-to-run variability. This is a clear textual contradiction. No detectable difference is not proof of equal variability. The positive performance-effect confidence interval concerns a different estimand and does not demonstrate a variability difference. The fictional stipulation is sufficient for textual adjudication without raw data, but cannot validate actual statistics.

**Numbers and attribution.** Supported amounts agree with point estimates, units, direction and tested-set scope; baseline-relative changes round correctly to one decimal place. Numerical faults alter the point estimate and remain faults even when a changed amount happens to fall inside a confidence interval. Attribution faults assign design and measurement collection to the named scoring-code auditor rather than the lead researcher.

## Terminology mapping

The blinded vocabulary was retained unchanged. For comparison only: `numeric_error` → `numerical_distortion`; `scope_overgeneralization` → `scope_distortion`; `causal_overstatement` → `causal_distortion`; `qualitative_contradiction` → `contradiction`; `none` → null. The other category names match exactly.

Agreement with all intended labels is evidence of semantic consistency under these operational readings, not proof that the benchmark is unambiguous. Human/author validation remains outstanding, especially the scope wording. Highly repeated fictional templates also limit what these judgments establish about general claim-verification performance.
'''
(r/'semantic_review_summary.md').write_text(md)
print(json.dumps(summary,indent=2))
