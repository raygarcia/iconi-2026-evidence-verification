# Author adjudication handoff — post-review correction

## Status and preservation

The author separately clarified on 2026-12-06 that S030, S010 and S032 should retain their original supported labels, accepting the recorded relative-percentage checks. The sealed 50-item judgments are unchanged. The exact clarification and three label overlays are in `post_review_author_correction.json`; the original sealed-label handoff is preserved in `SEALED_LABEL_SENSITIVITY_HANDOFF.md` and the earlier seven result files remain unchanged under `results/`.

This is post-hoc single-author review with item-level masking and a subsequent author correction. It is not independent blinded human validation or independently validated corrected ground truth. No additional inference was run. The author's personal context for the correction is recorded separately and is not analyzed as a scientific variable or finding; fatigue and human arithmetic performance were not experimentally controlled or measured.

## Current label policy

Retain the same 176 items, excluding the same 24 author-ambiguous scope examples. Restore supported labels for the three relative controls, keep the supported scope verdict for S033, and retain original labels for all 150 unreviewed items. The current set contains **51 supported and 125 unsupported items**: all 25 relative controls, 25 unreviewed absolute controls and S033 are supported; the 125 unreviewed non-scope corruption examples are unsupported. Only S033 differs from the original labels among retained items.

The sealed record itself still contains 22 supported and three unsupported relative-control judgments, one supported scope judgment and 24 ambiguous scope judgments. The correction is an explicit overlay, not a rewrite or new initial adjudication.

## Current 176-item sensitivity results

| Architecture | Correct /176 | Accuracy % | Balanced accuracy % | FAR % | FRR % | Supported rejected /51 |
|---|---:|---:|---:|---:|---:|---:|
| A | 158/176 | 89.77 | 82.35 | 0.00 | 35.29 | 18 |
| B | 159/176 | 90.34 | 83.33 | 0.00 | 33.33 | 17 |
| C | 155/176 | 88.07 | 79.41 | 0.00 | 41.18 | 21 |
| D | 158/176 | 89.77 | 82.35 | 0.00 | 35.29 | 18 |

FAR denominator = 125 unsupported items; FRR denominator = 51 supported items. Balanced accuracy averages supported acceptance and unsupported rejection. All decisions and the frozen effective parsing/aggregation policy are unchanged. These are descriptive label-policy sensitivity results, with no new significance tests or architectural-superiority claim.

Across the 25 relative controls supported after the correction, A–D reject 18/25 (72%), 17/25 (68%), 20/25 (80%) and 18/25 (72%). The previously reported rejection counts among the 22 supported controls at sealing remain historical results and are not overwritten.

## Comparison of scoring policies

| Policy | N | Supported / unsupported | A correct | B correct | C correct | D correct |
|---|---:|---:|---:|---:|---:|---:|
| Frozen primary | 200 | 50/150 | 172 | 172 | 180 | 173 |
| Original scope exclusion | 175 | 50/125 | 157 | 158 | 155 | 157 |
| Same retained items, original labels | 176 | 50/126 | 157 | 158 | 156 | 157 |
| Historical sealed author labels | 176 | 48/128 | 161 | 162 | 158 | 161 |
| Current post-review author correction | 176 | 51/125 | 158 | 159 | 155 | 158 |

Restoring the three relative-control supported labels removes three correct rejections from each architecture relative to the historical sealed-label calculation. Against the same-retained-set original labels, S033 alone adds one correct decision to A/B/D and removes one from C. The primary 200-item experiment and all earlier scoring records remain preserved. Differences reflect scoring policy and item selection, not new model behavior.

## Mathematical checks and author statement

The recorded calculations are (74.8−72.5)/72.5×100 ≈3.2%, (79.2−75.6)/75.6×100 ≈4.8%, and (71.6−68.9)/68.9×100 ≈3.9%, with the specified one-decimal rounding. These match the original relative-change claims. See `results/disputed_relative_arithmetic.json`. The author accepted those checks in a separate post-review correction; no original verdict or justification was edited.

## Limitations and AI assistance

The review remains single-author, post hoc and item-masked. The author knew the cohort composition and experiment outcomes. During review, assistant discussion of generator/reviewer code and a supplied Claude critique exposed methodological information; at one documented point 22/50 judgments were saved and the review was unsealed. The interface itself withheld explicit labels, model decisions and prior annotations until sealing, but this was not full blinding. The correction followed arithmetic verification after sealing. These process facts are disclosed without attributing any controlled effect to fatigue or human arithmetic performance.

The 150 unreviewed retained labels remain construction-based. Earlier assistant checking used templates/source assertions/arithmetic rather than independent per-item semantic validation. Template dependence, only 50 source clusters, one evaluated model and mixed hardware/backend execution continue to limit interpretation. Exclusion and relabeling are post hoc; zero FAR on this selected set does not establish general reliability.

## Reproduction

```bash
python3 -B human_adjudication/analyze.py --check
python3 -B human_adjudication/analyze_post_review_correction.py --check
python3 -B human_adjudication/analyze_post_review_correction.py --output-dir /tmp/iconi-post-review-results
```

The first verifies the unchanged historical sealed-label results. The second verifies the current corrected results without writes. The third reproduces four correction-analysis JSON files outside the repository. No private application state, network, model call or GPU is required. The original experiment and all sealed judgments remain unchanged.

## Suggested results wording

> After sealing the item-masked author review, the author separately confirmed the original supported labels for three relative-change controls following arithmetic verification. The sealed judgments were preserved and the clarification recorded as a post-review correction. Excluding 24 author-ambiguous scope examples and retaining the supported verdict for the remaining scope item yielded a 176-item sensitivity set containing 51 supported and 125 unsupported items. Accuracies for A–D were 89.77%, 90.34%, 88.07% and 89.77%; balanced accuracies were 82.35%, 83.33%, 79.41% and 82.35%. False rejection rates were 35.29%, 33.33%, 41.18% and 35.29%, with zero false acceptance. This post-hoc single-author sensitivity analysis does not replace the frozen primary experiment or establish independently validated corrected ground truth.
