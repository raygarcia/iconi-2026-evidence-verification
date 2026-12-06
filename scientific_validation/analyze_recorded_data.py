#!/usr/bin/env python3
"""Recompute scientific validation from recorded data; no inference or network calls."""
import collections, hashlib, importlib.util, json, re
from pathlib import Path
R=Path(__file__).resolve().parents[1]; O=R/'scientific_validation'
def lines(p):return [json.loads(l) for l in (R/p).read_text().splitlines() if l.strip()]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def out(name,obj): (O/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def jsonl(name,rows):(O/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows))
def table(headers,rows):
 def e(x):return str(x).replace('|','\\|').replace('\n',' ')
 return '| '+' | '.join(map(e,headers))+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+''.join('| '+' | '.join(map(e,r))+' |\n' for r in rows)
def pct(v):return f'{100*v:.2f}'
# Hash every original study artifact before reading it; no existing scientific file is written.
protected={str(p.relative_to(R)):digest(p) for d in ['phase1','phase2','phase2a','provenance'] for p in (R/d).rglob('*') if p.is_file() and '__pycache__' not in p.parts}
B={x['claim_id']:x for x in lines('phase1/benchmark.jsonl')};G={x['claim_id']:x for x in lines('phase1/ground_truth.jsonl')}
rs=lines('phase2/responses.jsonl');workers={x['worker_id']:x for x in json.loads((R/'phase2/worker_configuration.json').read_text())}
flags={x['claim_id']:x for x in lines('phase2/review/ambiguity_flags.jsonl')};protocol=json.loads((R/'phase2/scientific_protocol.json').read_text())
assert len(B)==len(G)==200 and len(rs)==2800 and len({x['request_id'] for x in rs})==2800
assert len(flags)==25 and sum(g['status']=='supported' for g in G.values())==50
by=collections.defaultdict(list)
for x in rs:by[x['claim_id'],x['architecture']].append(x)
for cid in B:
 for a in 'ABCD':
  by[cid,a].sort(key=lambda x:x['probe'])
  assert len(by[cid,a])==(1 if a in 'AB' else 6)
  assert all(x['effective_json_valid'] and type(x['effective_parsed']['supported']) is bool for x in by[cid,a])
truth={cid:g['status']=='supported' for cid,g in G.items()}
primary={a:{cid:all(x['effective_parsed']['supported'] for x in by[cid,a]) for cid in G} for a in 'ABCD'}
def metrics(dec,ids=None):
 ids=list(G) if ids is None else list(ids)
 sp=[cid for cid in ids if truth[cid]];un=[cid for cid in ids if not truth[cid]]
 fr=sum(not dec[cid] for cid in sp);fa=sum(dec[cid] for cid in un);correct=len(ids)-fr-fa
 return dict(n=len(ids),supported_n=len(sp),unsupported_n=len(un),correct=correct,accuracy=correct/len(ids),balanced_accuracy=((1-fr/len(sp))+(1-fa/len(un)))/2,FAR=fa/len(un),FRR=fr/len(sp),false_acceptances=fa,false_rejections=fr)
# Lossless false-rejection analysis. C outputs are dimension passes, not equivalent general judgments.
rejected=[]
for cid,g in sorted(G.items(),key=lambda t:t[1]['source_id']):
 if not truth[cid] or not any(not primary[a][cid] for a in 'ABCD'):continue
 record={k:B[cid][k] for k in ['claim_id','source_id','source_passage','claim']};record.update(expected_label='supported',subject_area=g['subject_area'],architectures={})
 for a in 'ABCD':
  calls=[]
  for x in by[cid,a]:
   calls.append(dict(request_id=x['request_id'],probe=x['probe'],probe_name=(protocol['fault_specialist_order'][x['probe']] if a=='C' else 'general_verification'),pass_supported=x['effective_parsed']['supported'],reason=x['effective_parsed']['reason']))
  record['architectures'][a]={'primary_decision':'supported' if primary[a][cid] else 'unsupported','calls':calls}
 rejected.append(record)
assert len(rejected)==20
jsonl('supported_false_rejections.jsonl',rejected)
thresholds=[]
for a in 'CD':
 for k in range(1,7):
  dec={cid:sum(x['effective_parsed']['supported'] for x in by[cid,a])>=k for cid in G}
  thresholds.append(dict(architecture=a,k_support_passes_to_accept=k,equivalent_rejection_votes_to_reject=7-k,analysis='post_hoc_exploratory',**metrics(dec)))
  if k==6:assert dec==primary[a]
out('exploratory_k_of_6.json',thresholds)
# Independently verify actual recovery behavior against the archived parser and permissive decoding of original bytes.
spec=importlib.util.spec_from_file_location('archived_audit',R/'phase2a/scripts/audit_responses.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
parse_rows=[];recovery_details=[]
for a in 'ABCD':
 rr=[x for x in rs if x['architecture']==a]; fail=0;chars=collections.Counter()
 for x in rr:
  content=x['raw_response']['message']['content']
  try:
   strict=json.loads(content);ok=isinstance(strict,dict) and set(strict)=={'supported','reason'} and type(strict['supported']) is bool and isinstance(strict['reason'],str)
  except json.JSONDecodeError:ok=False
  assert ok==x['strict_json_valid']
  parsed,recovered=module.parse_response(content);assert parsed==x['effective_parsed'] and recovered==x['encoding_recovered']
  if recovered:
   fail+=1
   assert json.loads(content,strict=False)==parsed
   # Independent exact transform: escape only literal controls while inside a string.
   inside=False;escape=False;new=[];positions=[]
   for i,ch in enumerate(content):
    if inside and ord(ch)<32:
     assert not escape;new.append('\\u%04x'%ord(ch));positions.append(i);chars[f'U+{ord(ch):04X}']+=1
    else:
     new.append(ch)
     if escape:escape=False
     elif inside and ch=='\\':escape=True
     elif ch=='"':inside=not inside
   assert positions and json.loads(''.join(new))==parsed
   boolean=re.findall(r'"supported"\s*:\s*(true|false)',content)
   assert len(boolean)==1 and (boolean[0]=='true')==parsed['supported']
   recovery_details.append(dict(request_id=x['request_id'],architecture=a,escaped_literal_control_count=len(positions),boolean_literal_preserved=True,permissive_decoding_equals_effective=True))
 parse_rows.append(dict(architecture=a,calls=len(rr),strict_failures=fail,strict_valid=len(rr)-fail,encoding_recovered=fail,effective_valid=len(rr),escaped_controls=dict(chars)))
assert sum(x['strict_failures'] for x in parse_rows)==125
out('parsing_by_architecture.json',parse_rows);jsonl('recovery_audit.jsonl',recovery_details)
assign=collections.Counter((x['architecture'],x['worker_id']) for x in rs)
wr=[]
for (a,wid),n in sorted(assign.items()):
 w=workers[wid];wr.append(dict(architecture=a,worker_id=wid,gpu_alias=w['uuid'],gpu_type=w['gpu_name'],backend_version=w['backend_version'],calls=n))
assert sum(x['calls'] for x in wr)==2800
out('worker_assignments.json',wr)
groups=collections.Counter()
for x in wr:groups[x['architecture'],x['gpu_type'],x['backend_version']]+=x['calls']
# Recorded-data comparison with a deterministic always-reject baseline.
comparison=[]
for a in 'ABCD':
 m=metrics(primary[a]);no_scope=metrics(primary[a],[cid for cid in G if cid not in flags]);rr=[x for x in rs if x['architecture']==a]
 comparison.append(dict(method={'A':'A Conventional','B':'B Structured','C':'C Fault specialists','D':'D Repeated control'}[a],**m,accuracy_excluding_scope=no_scope['accuracy'],excluding_scope_n=no_scope['n'],tokens_per_item=sum(x['prompt_tokens']+x['output_tokens'] for x in rr)/200))
comparison.append(dict(method='Always reject',**metrics({cid:False for cid in G}),accuracy_excluding_scope=125/175,excluding_scope_n=175,tokens_per_item=0))
out('results_with_baseline.json',comparison)
# Reconcile all primary accuracy/balanced values with original unrounded output.
import csv
for row in csv.DictReader((R/'phase2/metrics/aggregate_metrics.csv').open()):
 m=metrics(primary[row['architecture']]);assert m['correct']==int(row['correct'])
 for k in ['accuracy','balanced_accuracy']:assert abs(m[k]-float(row[k]))<1e-14
unchanged=all(digest(R/p)==h for p,h in protected.items());assert unchanged
out('input_integrity.json',{'all_existing_study_artifacts_unchanged':unchanged,'artifact_count':len(protected),'sha256':protected})
summary={'supported_rejection_union':len(rejected),'supported_rejections_by_architecture':{a:metrics(primary[a])['false_rejections'] for a in 'ABCD'},'scope_examples':25,'threshold_results':thresholds,'parsing':parse_rows,'original_study_artifacts_unchanged':len(protected),'new_inference_calls':0}
out('analysis_summary.json',summary)
print(json.dumps(summary,indent=2))
