#!/usr/bin/env python3
"""Independent deterministic checks, not independent human semantic review.
Run without --freeze to audit; --freeze creates an immutable-content manifest
only after all checks pass. No verification model or experiments are invoked.
"""
import argparse
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

FILES = ['sources.jsonl','benchmark.jsonl','ground_truth.jsonl','dataset_summary.csv',
         'generate_benchmark.py','validate_benchmark.py','DATASET_CARD.md']
CLASSES = ['numerical_distortion','causal_distortion','scope_distortion',
           'attribution_error','contradiction','unsupported_inference']

def require(condition, message):
    if not condition:
        raise ValueError(message)

def rounded(value):
    return str(value.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))

def read(path):
    return [json.loads(line) for line in path.read_text().splitlines()]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-dir', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--freeze', action='store_true')
    args = parser.parse_args()
    d = args.data_dir
    sources, items, truth = [read(d / f) for f in FILES[:3]]
    require((len(sources),len(items),len(truth)) == (50,200,200), 'Wrong totals')
    sm = {s['source_id']:s for s in sources}
    tm = {t['claim_id']:t for t in truth}
    require(len(sm)==50 and len(tm)==200 and len({i['claim_id'] for i in items})==200, 'Duplicate identifiers')
    require(set(tm)=={i['claim_id'] for i in items}, 'Ground truth join mismatch')
    require(Counter(t['status'] for t in truth)=={'supported':50,'unsupported':150}, 'Status balance')
    require(Counter(t['injected_fault_class'] for t in truth)=={None:50,**dict.fromkeys(CLASSES,25)}, 'Class balance')
    require(len({s['subject_area'] for s in sources})==5, 'Subject count')
    for subject in {s['subject_area'] for s in sources}:
        st = [t for t in truth if t['subject_area']==subject]
        require(sum(s['subject_area']==subject for s in sources)==10, 'Subject source balance')
        require(Counter(t['injected_fault_class'] for t in st)=={None:10,**dict.fromkeys(CLASSES,5)}, 'Subject class balance')
    for sid in sm:
        st = [t for t in truth if t['source_id']==sid]
        require(len(st)==4 and sum(t['status']=='supported' for t in st)==1, f'{sid}: item count')
        require(len({t['injected_fault_class'] for t in st})==4, f'{sid}: repeated fault')
    checks = Counter()
    for item in items:
        require(set(item)=={'claim_id','source_id','source_passage','claim'}, 'Evaluation schema leaks metadata')
        t = tm[item['claim_id']]
        s = sm[item['source_id']]
        c, claim, fault = t['construction_contract'], item['claim'], t['injected_fault_class']
        context = item['claim_id']
        require(item['source_passage']==s['passage'] and t['source_id']==s['source_id'], context+': source mismatch')
        require(t['subject_area']==s['subject_area'] and t['modified_statement']==claim, context+': truth mismatch')
        require(s['synthetic'] is True and 'FICTIONAL SYNTHETIC' in s['passage'], context+': missing disclosure')
        require(t['original_supporting_statement'] in s['passage'], context+': anchor not verbatim')
        require((fault is None)==(t['status']=='supported'), context+': status mismatch')
        require(t['validation_status']=='machine_checked_author_review_required' and t['review_flags']==['independent_semantic_review_pending'], context+': review status')
        a,b=Decimal(c['model_value']),Decimal(c['comparator_value'])
        delta=abs(a-b)
        require(delta==Decimal(c['absolute_difference']), context+': difference error')
        require((a>b)==(c['direction']=='higher'), context+': direction error')
        require(rounded(delta/b*100)==c['relative_change_percent_rounded'], context+': ratio error')
        require(Decimal(c['ci_low'])<delta<Decimal(c['ci_high']), context+': interval ordering')
        if c['unit']=='%':
            require(0<=a<=100 and 0<=b<=100, context+': invalid rate')
        unit='percentage points' if c['unit']=='%' else c['unit']
        # Independently read the point estimates from source prose.
        pattern = re.escape(c['model'])+r' recorded ([\d.]+)'+re.escape(c['unit'])+' '+re.escape(c['metric'])+r', compared with ([\d.]+)'+re.escape(c['unit'])+' for '+re.escape(c['comparator'])
        match=re.search(pattern,s['passage'])
        require(match is not None and (Decimal(match[1]),Decimal(match[2]))==(a,b),context+': source numbers')
        interval=re.search(r'interval was \[([\d.]+), ([\d.]+)\]',s['passage'])
        require(interval is not None and (Decimal(interval[1]),Decimal(interval[2]))==(Decimal(c['ci_low']),Decimal(c['ci_high'])),context+': source interval')
        if fault is None:
            expected = (f"On the tested set, {c['model']} had {c['metric']} {rounded(delta)} {unit} {c['direction']} than {c['comparator']}." if c['supported_transform']=='absolute' else
                        f"On the tested set, {c['model']} had {c['metric']} approximately {rounded(delta/b*100)}% {c['direction']} relative to {c['comparator']} (relative change rounded to one decimal place).")
            require(claim==expected,context+': supported transformation')
        elif fault=='numerical_distortion':
            expected=f"On the tested set, {c['model']} had {c['metric']} {rounded(delta+Decimal('0.7'))} {unit} {c['direction']} than {c['comparator']}."
            require(claim==expected,context+': numerical corruption')
        elif fault=='causal_distortion':
            require(claim==f"In the exploratory run log, enabling the adaptive cache flag caused {c['direction']} {c['metric']}.",context+': causal contract')
            require('not randomized or isolated' in t['original_supporting_statement'],context+': causal qualifier')
        elif fault=='scope_distortion':
            require(claim==t['original_supporting_statement'].replace('within the tested '+c['sample'],'across the task family under the stated configuration'),context+': scope edit')
        elif fault=='attribution_error':
            require(claim==f"{c['auditor']} designed the experiment and collected the measurements." and c['auditor']!=c['lead'],context+': attribution edit')
        elif fault=='contradiction':
            require(claim==t['original_supporting_statement'].replace('no detectable difference','a detectable difference'),context+': polarity edit')
        elif fault=='unsupported_inference':
            require(claim==t['original_supporting_statement']+f" This result also demonstrates that {c['model']} has {c['novel_property']} than {c['comparator']}.",context+': inference edit')
            require(c['novel_property'] not in s['passage'],context+': inferred property in source')
        checks[fault or 'supported']+=1
    # Reproduce in a fresh directory and compare exact bytes, including the CSV.
    with tempfile.TemporaryDirectory(prefix='iconi-repro-') as tmp:
        subprocess.run([sys.executable,str(d/'generate_benchmark.py'),'--output-dir',tmp],check=True,capture_output=True)
        for name in FILES[:4]:
            require((Path(tmp)/name).read_bytes()==(d/name).read_bytes(), 'Reproducibility mismatch: '+name)
    hashes={name:hashlib.sha256((d/name).read_bytes()).hexdigest() for name in FILES}
    manifest_path=d/'freeze_manifest.json'
    manifest={'dataset_version':'iconi-synthetic-phase1-v1','shuffle_seed':20261205,
              'algorithm':'SHA-256','sha256':hashes,'counts':dict(checks),
              'machine_validation':'passed','semantic_validation':'independent_author_review_pending',
              'author_review_pending':200,'verification_experiments_executed':False}
    if manifest_path.exists():
        frozen=json.loads(manifest_path.read_text())
        require(frozen['sha256']==hashes,'Frozen hash mismatch; do not execute experiments')
    elif args.freeze:
        manifest_path.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'sources':50,'items':200,'classes':dict(checks),'machine_errors':0,
          'author_review_pending':200,'frozen':manifest_path.exists(),'reproducibility':'byte-identical'},indent=2))

if __name__=='__main__':
    main()
