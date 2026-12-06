# Author adjudication methodology

This is **post-hoc single-author adjudication with item-level masking**, not independent blinded human validation and not a new inference experiment.

A local interface presented 50 original claim-to-source pairs: all 25 relative-change supported controls (including the five accepted by every architecture) and all 25 scope-distortion examples. The other 150 benchmark items were not author-adjudicated. Python `random.Random(20261206).shuffle` randomized the selected claims in frozen ground-truth file order. `judgments.jsonl` retains that presentation order and original scientific join IDs.

The interface displayed the complete source passage and claim, except embedded source IDs and fictional researcher-number suffixes were redacted on screen to reduce identifier leakage. All substantive wording, values and mathematical transformations remained unchanged. Fully verbatim originals remain in the frozen benchmark. Explicit original labels/categories, architecture outputs and previous reviewer annotations were withheld by the server until all 50 judgments were saved and the author explicitly sealed the review. Responses were Supported, Unsupported or Ambiguous, with a required short justification and optional calculation note. A manually operated calculator supplied arithmetic only; it did not evaluate claims automatically or suggest verdicts.

Entries could be revisited before sealing. The seal froze the final pre-comparison judgment for each item; first-save and revision histories remain locally preserved. There were 66 saved events, including 16 revisions across 13 items. The public file contains the 50 final verdicts, justifications and calculation notes exactly, with the adjudicator identified only as `author_1`. Application review tokens, per-item save times, private state, filesystem paths and duplicate model/reviewer payloads are omitted. The original sealed exports and application state remain local and unchanged. The content attestation records the original export hash and a reproducible hash of the released judgment content. This is an application-level seal, not a digital signature or trusted external timestamp.

## Analysis policies

- **Primary N=200:** original frozen labels, responses and aggregation; never revised by this review.
- **Scope-exclusion N=175:** all 25 original scope items excluded, with original labels on the retained 50 supported and 125 unsupported items.
- **Author-label N=176:** exclude the 24 author-ambiguous scope items; apply the three relative-control unsupported verdicts and the one supported scope verdict. Retain original labels on the 150 unadjudicated items. This yields 48 supported and 128 unsupported items. It is a label-policy sensitivity, not independently validated corrected ground truth.
- **Exploratory thresholds:** reuse the original 200 recorded items, accepting at least k of six pass booleans for k=1–6 in C/D. The frozen primary rule remains k=6. Threshold results are separate from author-label sensitivity.

For all analyses, FAR is unsupported items accepted divided by the relevant unsupported count; FRR is supported items rejected divided by the relevant supported count. Balanced accuracy is the mean of supported acceptance and unsupported rejection. The frozen effective JSON parsing policy and per-architecture aggregation are unchanged.

## Results and mathematical qualification

Relative controls: 22 supported, three unsupported. Scope: one supported, 24 ambiguous. The three relative-control verdict reversals satisfy the original relative-percentage calculation (3.2%, 4.8%, 3.9% after rounding). The public analysis preserves the author's contrary verdicts and reports arithmetic consistency separately. No human judgment or original label is silently corrected. See `LIMITATIONS_AND_ASSISTANCE.md`, the handoff and `results/disputed_relative_arithmetic.json`.

## Reproduce without private files or inference

From the repository root:

```bash
python3 -B human_adjudication/analyze.py --check
python3 -B human_adjudication/analyze.py --output-dir /tmp/iconi-author-results
```

The first command verifies released results without writes. The second regenerates the seven derived JSON outputs in a separate directory. Both use only Python's standard library, released judgments and frozen artifacts. No application server, credentials, GPU, network access or model call is required.
