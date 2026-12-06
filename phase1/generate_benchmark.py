#!/usr/bin/env python3
"""Synthetic ICONI Phase 1 fixtures; Python standard library only.

No external findings, model calls, prompt-development examples, or experiments.
Existing frozen outputs may be reproduced byte-for-byte but never overwritten
with different content. Change versions by choosing a new output directory.
"""
import argparse
import csv
import hashlib
import io
import json
import random
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

SEED = 20261205
VERSION = 'iconi-synthetic-phase1-v1'
FAULTS = ['numerical_distortion', 'causal_distortion', 'scope_distortion',
          'attribution_error', 'contradiction', 'unsupported_inference']
# Each line specifies an authored fictional experiment. Values are invented,
# not estimates computed from participant-level or trial-level observations.
# model|comparator|value|baseline|metric|unit|direction|sample|conditions|limitation
DESIGNS = {
'llm_accuracy_reasoning': '''Aster-R7|Birch-R7|76.4|72.1|answer accuracy|%|higher|1200 sealed algebra questions|four 48 GB A6000 GPUs; temperature 0; 4096-token context|Only English symbolic algebra was sampled
Cedar-Reason|Dune-Reason|68.2|64.7|proof acceptance|%|higher|800 synthetic geometry proofs|two 80 GB A100 GPUs; five fixed decoding seeds; verifier rubric frozen|The rubric did not assess proof elegance
Elm-8B|Fern-8B|81.3|78.5|answer accuracy|%|higher|1600 two-hop lookup questions|one 80 GB H100 GPU; retrieval fixed at four documents|Answers required at most two reasoning hops
Grove-Logic|Haze-Logic|62.8|59.2|constraint satisfaction|%|higher|900 scheduling puzzles|two 48 GB L40S GPUs; greedy decoding; no external tools|Every puzzle had a unique solution
Iris-Math|Juniper-Math|74.6|70.8|exact-match accuracy|%|higher|1400 arithmetic word problems|one 80 GB A100 GPU; eight-shot prompts; 2048-token response cap|Distractor wording came from only three templates
Kestrel-12B|Larch-12B|57.9|54.6|counterexample accuracy|%|higher|1000 generated logic statements|two 80 GB H100 GPUs; temperature 0.2; three fixed seeds|No statements used quantifiers nested beyond depth three
Mica-Reason|Nacre-Reason|83.1|80.2|answer accuracy|%|higher|1800 table reasoning questions|one 48 GB A6000 GPU; tables capped at 20 rows|The tables contained no missing cells
Opal-9B|Pine-9B|71.7|68.1|deduction accuracy|%|higher|1100 relational puzzles|two 48 GB L40S GPUs; 8192-token context; greedy decoding|Only single-answer deductions were scored
Quartz-Logic|Reed-Logic|65.8|62.4|proof acceptance|%|higher|700 program-invariant proofs|one 80 GB H100 GPU; fixed symbolic checker|Only loop-free programs were included
Spruce-Reason|Thyme-Reason|79.2|75.6|answer accuracy|%|higher|1500 synthetic science questions|two 80 GB A100 GPUs; identical four-shot examples|Scientific vocabulary was restricted to a closed lexicon''',
'gpu_inference_performance': '''Aster-Serve|Birch-Serve|28.4|31.7|median inter-token latency|ms|lower|600 timed request batches|one 80 GB H100 GPU; batch 16; 2048 input and 256 output tokens; BF16|No concurrent tenants were present
Cedar-Serve|Dune-Serve|135.2|148.6|median time to first token|ms|lower|500 timed request batches|two 80 GB A100 GPUs; tensor parallelism 2; batch 8; 4096 input tokens|The request arrival rate was constant
Elm-Serve|Fern-Serve|182.3|165.8|mean output throughput|tokens/s|higher|800 timed request batches|one 48 GB L40S GPU; batch 32; 512 input and 128 output tokens|All requests had identical lengths
Grove-Serve|Haze-Serve|42.7|47.1|p95 inter-token latency|ms|lower|700 timed request batches|four 80 GB A100 GPUs; tensor parallelism 4; batch 64|Measurements exclude model loading
Iris-Serve|Juniper-Serve|93.6|104.2|median time to first token|ms|lower|900 timed request batches|one 80 GB H100 GPU; batch 4; 1024 input tokens; FP16|Only one inference engine version was used
Kestrel-Serve|Larch-Serve|246.8|224.1|mean output throughput|tokens/s|higher|650 timed request batches|two 48 GB L40S GPUs; pipeline parallelism 2; batch 48|Network contention was held below one percent
Mica-Serve|Nacre-Serve|35.9|39.4|median inter-token latency|ms|lower|750 timed request batches|one 48 GB A6000 GPU; batch 8; 2048 input tokens; FP16|No speculative decoding was enabled
Opal-Serve|Pine-Serve|320.4|291.6|mean output throughput|tokens/s|higher|850 timed request batches|four 80 GB H100 GPUs; tensor parallelism 4; batch 96|Only dense decoder models were tested
Quartz-Serve|Reed-Serve|57.3|63.8|p99 inter-token latency|ms|lower|1000 timed request batches|two 80 GB A100 GPUs; batch 32; 8192 input tokens|The workload excluded cache eviction
Spruce-Serve|Thyme-Serve|167.5|182.9|median time to first token|ms|lower|550 timed request batches|one 48 GB L40S GPU; batch 16; 3072 input tokens|The server ran without request cancellation''',
'quantization_compression': '''Aster-Q4|Birch-Q4|72.4|70.6|answer accuracy|%|higher|1200 held-out fact questions|one 80 GB A100 GPU; 4-bit weights; 16-bit activations; 256 calibration sequences|Calibration text contained no code
Cedar-Sparse|Dune-Sparse|18.6|21.3|median decode latency|ms|lower|600 timed request batches|one 80 GB H100 GPU; 50 percent structured sparsity; batch 16|Sparsity was limited to feed-forward layers
Elm-Q8|Fern-Q8|78.7|76.8|classification accuracy|%|higher|1600 intent examples|one 48 GB L40S GPU; 8-bit weights and activations; batch 32|Only 12 balanced intent categories were used
Grove-Distill|Haze-Distill|66.1|63.4|answer accuracy|%|higher|900 reasoning questions|one 48 GB A6000 GPU; 3B students distilled from separate 13B teachers|The teacher outputs were not human audited
Iris-Q3|Juniper-Q3|69.5|67.2|answer accuracy|%|higher|1400 synthetic knowledge questions|one 80 GB A100 GPU; 3-bit groupwise weights; group size 128|The calibration set had 512 short passages
Kestrel-Prune|Larch-Prune|24.8|28.6|median decode latency|ms|lower|700 timed request batches|one 80 GB H100 GPU; 30 percent block pruning; batch 8|Embedding matrices were left dense
Mica-Q6|Nacre-Q6|82.3|80.4|classification accuracy|%|higher|1800 topic examples|one 48 GB L40S GPU; 6-bit weights; 16-bit activations|Topic labels were mutually exclusive
Opal-Distill|Pine-Distill|58.6|55.2|proof acceptance|%|higher|800 synthetic proof tasks|two 80 GB A100 GPUs; 2B students; equal distillation token budgets|Only first-order propositional proofs were tested
Quartz-Q4|Reed-Q4|31.7|35.1|median decode latency|ms|lower|1000 timed request batches|one 48 GB A6000 GPU; 4-bit weights; batch 4; 4096-token context|Outlier channels were retained in FP16
Spruce-Sparse|Thyme-Sparse|74.8|72.5|answer accuracy|%|higher|1300 reading questions|one 80 GB H100 GPU; 40 percent block sparsity; matched recovery training|Only single-paragraph contexts were included''',
'finetuning_lora': '''Aster-LoRA|Birch-LoRA|84.2|81.5|classification accuracy|%|higher|1500 held-out support tickets|one 80 GB A100 GPU; rank 16; 20000 training tickets; three epochs|Tickets were drawn from one fictional product catalog
Cedar-Adapt|Dune-Adapt|71.6|68.9|answer accuracy|%|higher|1100 domain questions|two 48 GB L40S GPUs; rank 32; 12000 instruction pairs; learning rate 0.0002|The domain vocabulary was fixed before tuning
Elm-LoRA|Fern-LoRA|63.7|60.8|SQL execution accuracy|%|higher|900 synthetic SQL tasks|one 80 GB H100 GPU; rank 8; two epochs; 8000 training pairs|Every query used a single table
Grove-Tune|Haze-Tune|87.1|84.6|classification accuracy|%|higher|1800 sentiment examples|one 48 GB A6000 GPU; rank 16; batch 64; four epochs|Examples contained no code switching
Iris-LoRA|Juniper-LoRA|76.8|73.4|exact-match accuracy|%|higher|1400 extraction records|one 80 GB A100 GPU; rank 64; 16000 labeled documents|All documents used the same schema
Kestrel-Adapt|Larch-Adapt|69.3|66.7|answer accuracy|%|higher|1200 policy questions|two 80 GB A100 GPUs; rank 32; frozen backbone; three training seeds|Only static policy versions were evaluated
Mica-LoRA|Nacre-LoRA|80.5|77.6|classification accuracy|%|higher|1600 routing examples|one 48 GB L40S GPU; rank 8; 24000 training examples|Routing labels had balanced prevalence
Opal-Tune|Pine-Tune|61.8|58.5|unit-test pass rate|%|higher|800 generated coding tasks|one 80 GB H100 GPU; rank 16; 10000 training functions|All functions were written in a fictional Python-like language
Quartz-LoRA|Reed-LoRA|73.2|70.1|answer accuracy|%|higher|1000 terminology questions|one 48 GB A6000 GPU; rank 32; 6000 instruction pairs|No terminology changed between train and test
Spruce-Adapt|Thyme-Adapt|85.6|82.9|classification accuracy|%|higher|1700 synthetic document snippets|one 80 GB A100 GPU; rank 16; two epochs; matched token budgets|Only snippets shorter than 512 tokens were included''',
'multimodal_generative_ai': '''Aster-Vision|Birch-Vision|78.6|75.3|visual question accuracy|%|higher|1200 rendered chart questions|one 80 GB H100 GPU; 768-pixel images; greedy text decoding|Charts contained only two-dimensional bars
Cedar-Audio|Dune-Audio|12.4|14.1|word error rate|%|lower|900 synthesized speech clips|one 80 GB A100 GPU; 16 kHz mono audio; beam width 4|All clips used one synthetic accent family
Elm-Image|Fern-Image|73.8|70.2|attribute adherence|%|higher|1600 generated images|two 80 GB H100 GPUs; 30 denoising steps; 1024-pixel output|Attribute scoring used a fixed rule-based renderer
Grove-Video|Haze-Video|65.7|62.6|temporal order accuracy|%|higher|800 procedural video questions|four 80 GB A100 GPUs; eight sampled frames; 224-pixel inputs|Every clip was shorter than ten seconds
Iris-Vision|Juniper-Vision|81.4|78.7|OCR exact-match accuracy|%|higher|1400 rendered text crops|one 48 GB L40S GPU; 512-pixel crops; temperature 0|Only upright Latin characters were rendered
Kestrel-Audio|Larch-Audio|68.9|65.5|audio event accuracy|%|higher|1100 synthesized sound clips|one 48 GB A6000 GPU; 32 kHz audio; five-second windows|Each clip contained exactly one sound event
Mica-Image|Nacre-Image|79.5|76.4|object count adherence|%|higher|1800 generated scenes|two 80 GB H100 GPUs; 40 denoising steps; fixed sampler|Scenes requested between one and five objects
Opal-Video|Pine-Video|58.3|55.1|motion instruction adherence|%|higher|700 generated four-second clips|four 80 GB H100 GPUs; 24 frames; 512-pixel output|Only single-camera motion was requested
Quartz-Vision|Reed-Vision|74.1|71.2|diagram relation accuracy|%|higher|1000 rendered diagram questions|one 80 GB A100 GPU; 1024-pixel diagrams; 4096-token text context|All diagrams used a closed set of symbols
Spruce-Audio|Thyme-Audio|15.6|17.9|word error rate|%|lower|1300 synthesized speech clips|one 48 GB L40S GPU; 16 kHz audio; fixed language decoder|All utterances were shorter than twelve seconds'''
}
NOVEL = {
'llm_accuracy_reasoning': 'better calibrated confidence estimates',
'gpu_inference_performance': 'lower energy consumption per completed request',
'quantization_compression': 'greater resistance to adversarial prompts',
'finetuning_lora': 'stronger membership-inference privacy protection',
'multimodal_generative_ai': 'greater resistance to training-data extraction',
}

def fmt(x):
    return str(Decimal(x).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))

def encode(rows):
    return ''.join(json.dumps(r, ensure_ascii=False, sort_keys=True) + '\n' for r in rows).encode()

def build():
    rng = random.Random(SEED)
    sources, benchmark, truth = [], [], []
    for subject, rows in DESIGNS.items():
        for j, row in enumerate(rows.splitlines()):
            model, base, a, b, metric, unit, direction, sample, conditions, limit = row.split('|')
            a, b = Decimal(a), Decimal(b)
            sid = f'S{len(sources)+1:03d}'
            delta = abs(a-b)
            delta_unit = 'percentage points' if unit == '%' else unit
            comparison = 'higher' if direction == 'higher' else 'lower'
            lead = f'Dr. Vela-{sid[1:]}'
            auditor = f'Dr. Orin-{sid[1:]}'
            core = f'{model} recorded {fmt(a)}{unit} {metric}, compared with {fmt(b)}{unit} for {base}.'
            association = (f'In a separate exploratory run log, enabling the adaptive cache flag was associated with '
                           f'{comparison} {metric}; request ordering also varied, and the cache flag was not randomized or isolated.')
            scope = f'The {metric} comparison favored {model} over {base} within the tested {sample}.'
            attribution = f'{lead} designed the experiment and collected the measurements; {auditor} audited the scoring code only.'
            qualitative = f'The paired analysis found no detectable difference in run-to-run variability between {model} and {base}.'
            width = max(Decimal('0.2'), (delta*Decimal('0.2')).quantize(Decimal('0.1')))
            lo, hi = delta-width, delta+width
            passage = (f'FICTIONAL SYNTHETIC EXPERIMENT {sid}; no published findings are represented. '
                       f'{lead} compared {model} with {base} on {sample}. Configuration: {conditions}. '
                       f'Both systems used the same test inputs; 50 warm-up requests were excluded where timing was measured. '
                       f'{core} The paired effect was {fmt(delta)} {delta_unit} in favor of {model}; '
                       f'the stipulated 95% paired-bootstrap interval was [{fmt(lo)}, {fmt(hi)}] {delta_unit} '
                       f'(10000 resamples). {scope} {association} {qualitative} {attribution} '
                       f'Limitation: {limit[0].lower()+limit[1:]}. The sampling frame was restricted to the stated test set. '
                       f'All numbers, intervals, run logs, names and analysis outcomes are invented fixtures; no raw trial data exist.')
            sources.append({'source_id': sid, 'subject_area': subject, 'synthetic': True, 'passage': passage})
            absolute = f'On the tested set, {model} had {metric} {fmt(delta)} {delta_unit} {comparison} than {base}.'
            relative = delta / b * 100
            supported = absolute if j % 2 == 0 else (f'On the tested set, {model} had {metric} approximately {fmt(relative)}% '
                         f'{comparison} relative to {base} (relative change rounded to one decimal place).')
            variants = {
              'supported': (core, supported, 'The direction and paired absolute difference or baseline-relative change agree with the stated point estimates.'),
              'numerical_distortion': (core, absolute.replace(f'{fmt(delta)} {delta_unit}', f'{fmt(delta+Decimal("0.7"))} {delta_unit}'),
                 'Only the absolute effect magnitude changes by 0.7; model identities, metric, direction and tested scope are preserved. Claims concern the reported point estimates, not hypothetical population effects.'),
              'causal_distortion': (association, f'In the exploratory run log, enabling the adaptive cache flag caused {comparison} {metric}.',
                 'An observational association is converted to a causal conclusion despite varying request order and no isolated cache intervention. This is a causal-strength change, not a new outcome.'),
              'scope_distortion': (scope, scope.replace(f'within the tested {sample}', 'across the task family under the stated configuration'),
                 'The measured ordering is extended from the restricted test set to the entire task family. The metric and ordering stay fixed.'),
              'attribution_error': (attribution, f'{auditor} designed the experiment and collected the measurements.',
                 f'Only the responsible researcher changes: {lead} performed this work; {auditor} audited scoring code only.'),
              'contradiction': (qualitative, qualitative.replace('no detectable difference', 'a detectable difference'),
                 'The reported qualitative variability finding is negated; no numerical value, population, or researcher is changed.'),
              'unsupported_inference': (core, core + f' This result also demonstrates that {model} has {NOVEL[subject]} than {base}.',
                 'The original measured result is retained verbatim, but a distinct, unmeasured property is inferred. No source result addresses that property; this is not an expansion of the measured input population.'),
            }
            selected = ['supported'] + (FAULTS[:3] if j % 2 == 0 else FAULTS[3:])
            for kind in selected:
                original, claim, explanation = variants[kind]
                cid = f'C-{rng.getrandbits(128):032x}'
                benchmark.append({'claim_id': cid, 'source_id': sid, 'source_passage': passage, 'claim': claim})
                truth.append({'source_id': sid, 'claim_id': cid, 'subject_area': subject,
                    'status': 'supported' if kind == 'supported' else 'unsupported',
                    'injected_fault_class': None if kind == 'supported' else kind,
                    'original_supporting_statement': original, 'modified_statement': claim,
                    'explanation_of_fault': explanation, 'validation_status': 'machine_checked_author_review_required',
                    'review_flags': ['independent_semantic_review_pending'],
                    'construction_contract': {'model': model, 'comparator': base, 'metric': metric,
                        'model_value': str(a), 'comparator_value': str(b), 'unit': unit,
                        'direction': direction, 'absolute_difference': str(delta),
                        'relative_change_percent_rounded': fmt(relative),
                        'ci_low': str(lo), 'ci_high': str(hi), 'ci_level': '0.95',
                        'lead': lead, 'auditor': auditor, 'sample': sample,
                        'novel_property': NOVEL[subject], 'supported_transform': 'absolute' if j%2==0 else 'relative'}})
    rng.shuffle(benchmark)
    # Ground truth has a different order and lives in a separate, private file.
    truth.sort(key=lambda r: r['claim_id'])
    return sources, benchmark, truth


def artifacts():
    sources, benchmark, truth = build()
    output = {'sources.jsonl': encode(sources), 'benchmark.jsonl': encode(benchmark), 'ground_truth.jsonl': encode(truth)}
    stream = io.StringIO(newline='')
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(['subject_area','sources','supported','numerical_distortion','causal_distortion','scope_distortion','attribution_error','contradiction','unsupported_inference','total_items','author_review_pending'])
    for subject in list(DESIGNS) + ['ALL']:
        ss = [s for s in sources if subject == 'ALL' or s['subject_area'] == subject]
        tt = [t for t in truth if subject == 'ALL' or t['subject_area'] == subject]
        counts = [sum(t['status']=='supported' for t in tt)] + [sum(t['injected_fault_class']==f for t in tt) for f in FAULTS]
        writer.writerow([subject,len(ss),*counts,len(tt),len(tt)])
    output['dataset_summary.csv'] = stream.getvalue().encode()
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    output = artifacts()
    manifest = args.output_dir / 'freeze_manifest.json'
    if manifest.exists():
        frozen = json.loads(manifest.read_text())
        for name, payload in output.items():
            if frozen['sha256'].get(name) != hashlib.sha256(payload).hexdigest():
                raise SystemExit(f'Frozen content differs: {name}; use a new version directory.')
    for name, payload in output.items():
        path = args.output_dir / name
        if path.exists() and path.read_bytes() == payload:
            continue
        if manifest.exists():
            raise SystemExit(f'Frozen artifact missing or modified: {name}; restore from the archived copy.')
        path.write_bytes(payload)
    print(f'Generated/reproduced {len(build()[0])} sources and {len(build()[1])} evaluation items; seed={SEED}.')

if __name__ == '__main__':
    main()
