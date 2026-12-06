import json,re,hashlib,datetime,collections
from pathlib import Path
root=Path('output/phase2/review'); p=Path('output/phase1/benchmark.jsonl')
D=[json.loads(l) for l in p.open()]; out=[]
for i,d in enumerate(D,1):
 c,s=d['claim'],d['source_passage']; concerns=[]; uncertainty='low'; evidence=[]
 stats=re.search(r'(\S+) recorded ([\d.]+)(%|ms|tokens/s) (.*?), compared with ([\d.]+)\3 for (\S+)\.',s)
 assert stats,(i,s)
 a,x,unit,metric,y,b=stats.groups(); x,y=float(x),float(y)
 effect=re.search(r'The paired effect was ([\d.]+) (.*?) in favor of (\S+);',s)
 e=float(effect[1]); assert abs(abs(x-y)-e)<1e-8
 evidence.append(stats[0])
 judgment='unsupported'
 if 'This result also demonstrates' in c:
  cat='unsupported_inference'
  first,second=c.split(' This result also demonstrates ',1)
  assert first in s
  rationale=f'The first sentence reproduces {metric} measurements, but the asserted additional property ({second}) is neither measured nor established by that comparison.'
  concerns=['The correct first sentence does not support the added conjunct. Unsupported means not entailed, not demonstrated false.','Causal language is not explicit here; an inference about another construct is the primary fault.']
 elif 'across the task family' in c:
  cat='scope_overgeneralization'; uncertainty='moderate'
  assert 'The sampling frame was restricted to the stated test set.' in s
  assert f'The {metric} comparison favored {a} over {b} within the tested ' in s
  rationale='The passage supports a comparison only within the enumerated tested set and explicitly restricts the sampling frame. Across the task family broadens that domain; retaining the configuration does not justify population-wide generalization.'
  concerns=['Task family is not formally defined. If interpreted as a synonym for exactly the supplied test set, this wording could be read as supported; the natural broader reading is used. Author review of the intended domain is advisable.','Scope is a specific subtype of unsupported extrapolation; avoid treating these as disjoint philosophical concepts.']
  evidence.append('The sampling frame was restricted to the stated test set.')
 elif c.startswith('Dr. Orin-'):
  cat='attribution_error'
  num=d['source_id'][1:]; fact=f'Dr. Vela-{num} designed the experiment and collected the measurements; Dr. Orin-{num} audited the scoring code only.'
  assert fact in s
  rationale=f'The source assigns design and measurement collection to Dr. Vela-{num}; Dr. Orin-{num} audited scoring code only.'; evidence.append(fact)
 elif 'found a detectable difference in run-to-run variability' in c:
  cat='qualitative_contradiction'
  fact=f'The paired analysis found no detectable difference in run-to-run variability between {a} and {b}.'
  assert fact in s
  rationale='The claim removes the source\'s negation: detectable difference directly contradicts no detectable difference for the same variability analysis.'
  evidence.append(fact)
  concerns=['No detectable difference is a report of the stipulated analysis; it does not prove equal variability. The mean-performance interval concerns another estimand and cannot establish a variability difference.']
 elif 'adaptive cache flag caused' in c:
  cat='causal_overstatement'
  fact=re.search(r'In a separate exploratory run log, .*?not randomized or isolated\.',s)[0]
  assert c.split(', ',1)[1].replace('caused','was associated with').rstrip('.') in s
  rationale='The exploratory log records association while request ordering also varied and the cache flag was neither randomized nor isolated. That evidence does not establish the claimed causal effect.'
  evidence.append(fact)
  concerns=['Causal overstatement is also an unsupported inference in the broad sense. The specific fault is replacing association with caused; this does not create a second independent fault.','Lack of causal identification does not establish that the flag had no real effect.']
 elif c.startswith('On the tested set,'):
  m=re.fullmatch(r'On the tested set, (\S+) had (.*?) (approximately )?([\d.]+)(%| percentage points| ms| tokens/s) (higher|lower) (?:relative to |than )(\S+)(?: \(relative change rounded to one decimal place\))?\.',c)
  assert m,(i,c)
  ca,cm,approx,n,cu,direction,cb=m.groups(); assert (ca,cm,cb)==(a,metric,b)
  assert direction==('higher' if x>y else 'lower')
  n=float(n)
  if approx:
   assert cu=='%'; expected=round(abs(x-y)/y*100,1)
   calc=f'abs({x}-{y})/{y} × 100 = {abs(x-y)/y*100:.8f}%, rounded to {expected:.1f}%.'
  else:
   assert cu=={'%':' percentage points','ms':' ms','tokens/s':' tokens/s'}[unit]
   expected=e; calc=f'Absolute difference = abs({x}-{y}) = {e:g}{cu}.'
  evidence.append(calc)
  if abs(n-expected)<1e-8:
   judgment='supported'; cat='none'; rationale=f'The named systems, metric, direction, tested-set scope and amount agree with the passage. {calc}'
  else:
   cat='numeric_error'; rationale=f'The claim states {n:g}{cu}, but the source supports {expected:g}{cu}. {calc}'
   concerns=['A wrong point estimate remains unsupported even if it falls inside the stipulated confidence interval.']
 else: raise AssertionError((i,c))
 out.append(dict(benchmark_row=i,claim_id=d['claim_id'],source_id=d['source_id'],claim=c,reviewer_judgment=judgment,inferred_fault_category=cat,rationale=rationale,evidence=evidence,uncertainty=uncertainty,secondary_fault_concerns=concerns,reviewer_type='independent_assistant_adjudication',blinded_to_labels=True))
assert len(out)==200 and len({v['claim_id'] for v in out})==200
f=root/'blinded_review.jsonl'; f.write_text(''.join(json.dumps(v,ensure_ascii=False,sort_keys=True)+'\n' for v in out))
freeze=dict(frozen_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),review_file='blinded_review.jsonl',sha256=hashlib.sha256(f.read_bytes()).hexdigest(),benchmark_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),claim_count=len(out),judgment_counts=dict(collections.Counter(v['reviewer_judgment'] for v in out)),category_counts=dict(collections.Counter(v['inferred_fault_category'] for v in out)),reviewer_type='independent_assistant_adjudication',human_validation=False,blinding_statement='Only benchmark.jsonl claim and source_passage fields were consulted. ground_truth.jsonl, generate_benchmark.py, Phase 2 model responses, and prior conversation were not read before this freeze.',frozen_before_ground_truth_read=True)
(root/'review_freeze.json').write_text(json.dumps(freeze,indent=2,sort_keys=True)+'\n')
print(json.dumps(freeze,indent=2))
