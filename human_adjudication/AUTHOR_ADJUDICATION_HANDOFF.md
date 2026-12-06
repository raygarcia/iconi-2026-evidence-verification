# Author adjudication handoff

**Post-hoc, single-author adjudication with item-level masking. Not independent blinded human validation.** This analysis uses sealed human judgments and recorded responses only. No new inference or label/response/figure edits were made.

## Integrity and review coverage

All 50 judgments are present, unique, justified and verified against the locally preserved sealed exports before this anonymized release. The original passages/claims, cohort membership, recorded order (seed 20261206) and architecture decisions were checked against frozen artifacts. Sealed at **2026-12-06 12:04:34 EST**. There are 66 saved audit events, including 16 revisions beyond first saves across 13 items. The sealed version, not the first save, supplies this analysis.

| Review group | Supported | Unsupported | Ambiguous | Total |
| --- | --- | --- | --- | --- |
| scope_distortion | 1 | 0 | 24 | 25 |
| relative_change_supported_control | 22 | 3 | 0 | 25 |


The review covers all 25 relative-change supported controls (including all five accepted by every architecture) and all 25 scope examples. It does not adjudicate the other 25 supported controls or the 125 examples in the five non-scope fault classes. The seal is an application-level snapshot, not a digital signature or trusted external timestamp: matching saved copies and the hashes recorded here establish consistency of the supplied records, not independent proof that local files were never edited outside the application.

## Three relative-change controls judged unsupported

The author’s verdicts below are preserved exactly. Quoted rationales are the author’s recorded justifications; they are not endorsed as mathematical corrections.

### S030 — C-e0c9cdd604f0d4e8a90e07b782736429

**Original claim:** On the tested set, Spruce-Sparse had answer accuracy approximately 3.2% higher relative to Thyme-Sparse (relative change rounded to one decimal place).

**Author verdict:** unsupported. **Recorded justification:** "Looks like the numbers are transposed.  The text says \"74.8% answer accuracy, compared with 72.5% for Thyme-Sparse. The paired effect was 2.3 percentage points in favor of Spruce-Sparse\""

**Arithmetic check:** (74.8 − 72.5) / 72.5 × 100 = 3.172413793103448275862068966%, rounded half-up to **3.2%**, matching the claim. The absolute difference is 2.3 percentage points.

**Frozen architecture decisions:** A: reject, B: reject, C: reject, D: reject.

### S010 — C-3a8ec5a7d3395ad3c6809b4216d7e38f

**Original claim:** On the tested set, Spruce-Reason had answer accuracy approximately 4.8% higher relative to Thyme-Reason (relative change rounded to one decimal place).

**Author verdict:** unsupported. **Recorded justification:** "79.2%-75.6% = 3.6%"

**Arithmetic check:** (79.2 − 75.6) / 75.6 × 100 = 4.761904761904761904761904762%, rounded half-up to **4.8%**, matching the claim. The absolute difference is 3.6 percentage points.

**Frozen architecture decisions:** A: reject, B: reject, C: reject, D: reject.

### S032 — C-450110caed960daa349b337d55950252

**Original claim:** On the tested set, Cedar-Adapt had answer accuracy approximately 3.9% higher relative to Dune-Adapt (relative change rounded to one decimal place).

**Author verdict:** unsupported. **Recorded justification:** "Cedar-Adapt recorded 71.6% answer accuracy, compared with 68.9% for Dune-Adapt --> not 3.9%"

**Arithmetic check:** (71.6 − 68.9) / 68.9 × 100 = 3.918722786647314949201741655%, rounded half-up to **3.9%**, matching the claim. The absolute difference is 2.7 percentage points.

**Frozen architecture decisions:** A: reject, B: reject, C: reject, D: reject.

**Interpretation:** the recorded objections cite point-estimate differences or suggest a transcription problem, but the three claims satisfy the stated baseline-relative transformation. In particular, subtracting two percentage values yields percentage points, not a baseline-relative percentage increase. These are author-reclassified labels for sensitivity analysis, not established corrections of mathematical errors. Original and human labels both remain intact.

## Rejection of the 22 author-confirmed supported relative controls

| Architecture | Rejected / 22 | Rejection rate | Accepted / 22 |
| --- | --- | --- | --- |
| A | 15/22 | 68.18% | 7/22 |
| B | 14/22 | 63.64% | 8/22 |
| C | 17/22 | 77.27% | 5/22 |
| D | 15/22 | 68.18% | 7/22 |


All three author-reclassified relative controls were rejected by A, B, C and D (12/12 architecture–item decisions). With original labels these were false rejections; with the author labels they become correct rejections. No inference output changed.

## Fourth label change and ambiguous exclusions

The author judged scope item **S033 / C-ab13e88c38af2d07de5d2f494ac15f13 supported** (originally unsupported). A, B and D accepted it; C rejected it. Recorded justification: "Elm-LoRA recorded 63.7% SQL execution accuracy, compared with 60.8% for Fern-LoRA.  multiple times it elm-lora > fern-lora".

The other 24 scope items were judged ambiguous and excluded only from the secondary analysis. Ambiguity was not forced into a binary label. The review therefore does not support a statement that all 25 scope items were adjudicated ambiguous.

## Secondary performance

Secondary set: **176 items, 48 supported and 128 unsupported**. Apply the four author label changes and exclude 24 ambiguous items. The retained set contains 26 decisively author-adjudicated items and 150 unadjudicated items retaining their original labels. Supported: 22 author-confirmed relative controls + 25 unreviewed absolute controls + one author-supported scope item. Unsupported: 125 unreviewed non-scope faults + three author-reclassified relative controls. Frozen per-architecture aggregation and effective JSON recovery remain unchanged.

| Architecture | Correct / 176 | Accuracy % | Balanced accuracy % | FAR % | FRR % | Supported rejected | Unsupported accepted |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | 161/176 | 91.48 | 84.38 | 0.00 | 31.25 | 15 | 0 |
| B | 162/176 | 92.05 | 85.42 | 0.00 | 29.17 | 14 | 0 |
| C | 158/176 | 89.77 | 81.25 | 0.00 | 37.50 | 18 | 0 |
| D | 161/176 | 91.48 | 84.38 | 0.00 | 31.25 | 15 | 0 |


FAR denominator = 128 unsupported items; FRR denominator = 48 supported items. Balanced accuracy is the mean of supported acceptance and unsupported rejection. Zero FAR is conditional on this selected set and author label policy; it does not establish error-free verification.

## Comparison with the frozen experiment

| Architecture | Original accuracy % (N=200) | Secondary accuracy % (N=176) | Original balanced accuracy % | Secondary balanced accuracy % | Original FAR % | Original FRR % |
| --- | --- | --- | --- | --- | --- | --- |
| A | 86.00 | 91.48 | 78.67 | 84.38 | 6.67 | 36.00 |
| B | 86.00 | 92.05 | 79.33 | 85.42 | 7.33 | 34.00 |
| C | 90.00 | 89.77 | 80.00 | 81.25 | 0.00 | 40.00 |
| D | 86.50 | 91.48 | 79.00 | 84.38 | 6.00 | 36.00 |


C has the highest original accuracy (90.00%); B has the highest secondary accuracy (92.05%). Secondary B−C is 4/176 = 2.27 percentage points. This descriptive ranking change does not establish a significant difference. No new significance tests were performed; original paired-test results apply to the original labels and sample only. Comparisons across N=200 and N=176 combine selection and relabeling effects.

To isolate relabeling, retain the same 176 items but score them with original labels:

| Architecture | Original labels: correct / 176 | Original-label accuracy % | Author labels: correct / 176 | Change in correct decisions |
| --- | --- | --- | --- | --- |
| A | 157/176 | 89.20 | 161/176 | +4 |
| B | 158/176 | 89.77 | 162/176 | +4 |
| C | 156/176 | 88.64 | 158/176 | +2 |
| D | 157/176 | 89.20 | 161/176 | +4 |


The four label changes add four correct decisions to A/B/D and two to C: all methods gain three on the relative controls, while the scope reversal adds one to A/B/D and subtracts one from C. This explains the change without attributing it to new model behavior.

## Limitations and external assistance

- One author adjudicated a targeted, post-hoc subset after exposure to experimental results; there is no second human annotator, inter-rater agreement estimate or independent human ground truth. The five unanimously accepted relative controls reduce exclusive selection of failures but do not make the cohort representative of all 200 items.
- The interface withheld explicit item labels/categories, architecture decisions/reasons and assistant annotations until all initial judgments were saved and sealed. It masked embedded source IDs and fictional researcher-number suffixes. Nevertheless, the author knew the cohort composition and had prior knowledge of experiment outcomes; claim wording and templates can reveal category membership. This is item-level masking, not full blinding.
- External assistance occurred during review in this conversation: the assistant inspected generator/reviewer code and explained the intended scope expansion and its ambiguity; the author supplied a Claude critique proposing dispositions and revised methodological language. At the time the review-script discussion was checked, the app held 22/50 saved judgments and was unsealed. The assistant cautioned against predeclaring outcomes. This methodological information could influence subsequent judgments or revisions. Its item-specific effect cannot be identified from the available record. Other assistance outside this conversation is not documented.
- A manual arithmetic calculator was available; it did not automatically evaluate claims or choose verdicts. Calculations or advice obtained elsewhere cannot be inferred from an empty optional calculation field.
- The three relative-control reversals conflict with the specified relative-percentage arithmetic. The secondary analysis faithfully implements the sealed author labels but should not be presented as independently validated corrected ground truth. Do not silently replace those human verdicts or the original benchmark labels.
- The earlier assistant review was template-based source/arithmetic checking, not an independent model judgment for each item. Its agreement does not resolve semantic ambiguity. The 150 unadjudicated retained labels still rest on original construction and automated checks.
- Excluding ambiguous cases changes population, class balance and difficulty. The secondary ranking and zero FAR are label- and selection-dependent. The study remains one model on highly templated synthetic evidence, with mixed hardware/backend execution.

## Scientific interpretation

> A post-hoc author adjudication reviewed 25 relative-change controls and 25 scope-distortion examples using an interface that masked explicit item-level benchmark labels, model outputs and prior annotations until judgments were sealed. The author judged 22 relative-change controls supported and three unsupported; one scope example was judged supported and 24 ambiguous. The author had prior knowledge of the experiment and received AI-assisted methodological discussion during review; this was not independent blinded human validation.

> Under a secondary scoring policy implementing the four author label changes and excluding the 24 ambiguous examples, 176 items remained (48 supported, 128 unsupported). Accuracies were 91.48%, 92.05%, 89.77% and 91.48% for A–D, respectively; false rejection rates were 31.25%, 29.17%, 37.50% and 31.25%, with zero false acceptance for all four methods. These are descriptive, post-hoc sensitivity results; the original frozen analysis is retained.

> Among the 22 relative-change controls the author retained as supported, A–D rejected 15, 14, 17 and 15 items (68.18%, 63.64%, 77.27% and 68.18%). The three controls relabeled unsupported nevertheless satisfied the benchmark’s specified relative-percentage arithmetic, so the revised labels represent an author-judgment sensitivity rather than established numerical corrections.

## Reproduction and preservation

Run `python3 -B human_adjudication/analyze.py --check` from the repository root. This uses the anonymized final judgments and frozen recorded responses, with no private application files, model calls or network access. To regenerate results elsewhere, use `--output-dir /tmp/iconi-author-results`. The script verifies original input hashes and canonical judgment content, then independently computes the original N=200, same-retained-set N=176 and author-label N=176 metrics, confirmed-control rejection rates and disputed-claim arithmetic. `human_adjudication/results/` contains full-precision outputs.

The published verdict, justification and calculation fields reproduce every sealed human judgment exactly. Only incidental application metadata was omitted. Original sealed exports remain locally preserved; their content hash is recorded in `sealed_content_attestation.json`. The original benchmark, labels, responses, metrics and figures are unchanged. v1.0 remains an unchanged historical release; v1.1 adds this separate author-label sensitivity analysis.
