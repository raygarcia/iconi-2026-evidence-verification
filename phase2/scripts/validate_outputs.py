#!/usr/bin/env python3
"""Independent final count/hash/aggregation audit; never runs inference."""
import csv,hashlib,json
from collections import Counter,defaultdict
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R.parent/'phase1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lines(p):return [json.loads(x) for x in p.read_text().splitlines()]
def main():
 frozen=json.loads((R/'scientific_freeze.json').read_text());execution=json.loads((R/'execution_manifest.json').read_text())
 for name,value in frozen['sha256'].items():assert sha(R/name)==value,name
 for name,value in frozen['phase1_sha256'].items():assert sha(P/name)==value,name
 assert sha(R/'scripts/run_experiment.py')==execution['runner_sha256']
 assert sha(R/'scripts/remote_manager.py')==execution['remote_manager_sha256']
 tasks=lines(R/'scientific_tasks.jsonl');rows=lines(R/'responses.jsonl');tm={t['request_id']:t for t in tasks}
 assert len(rows)==2800==len({r['request_id'] for r in rows})
 assert {r['request_id'] for r in rows}==set(tm)
 assert Counter(r['architecture'] for r in rows)=={'A':200,'B':200,'C':1200,'D':1200}
 workers={w['worker_id']:w for w in json.loads((R/'worker_configuration.json').read_text())}
 assert len(workers)==13
 assert all(w['server']['version']['version']=={'rig2':'0.30.10','rig3':'0.34.4'}[w['host']] for w in workers.values())
 for r in rows:
  t=tm[r['request_id']]
  assert r['attempt']==1
  assert r['messages_sha256']==hashlib.sha256(json.dumps(t['messages'],sort_keys=True).encode()).hexdigest()
  assert all(r[k]==t[k] for k in ['claim_id','source_id','architecture','probe','wave'])
  assert workers[r['worker_id']]['uuid']==r['gpu_uuid']
  if r.get('http_completed'):assert r['raw_response'].get('model')=='qwen3.5:27b'
  if r['strict_json_valid']:assert r['effective_json_valid'] and not r['encoding_recovered'] and r['strict_parsed']==r['effective_parsed']
  if r['encoding_recovered']:assert not r['strict_json_valid'] and r['effective_json_valid']
  assert r['finished_unix']>=r['started_unix']>=execution['scientific_started_unix']
 truth={t['claim_id']:t for t in lines(P/'ground_truth.jsonl')};groups=defaultdict(list)
 for cid in truth:
  same=[t for t in tasks if t['claim_id']==cid]
  reference=next(t['messages_sha256'] for t in same if t['architecture']=='A')
  assert all(t['messages_sha256']==reference for t in same if t['architecture']=='D')
 for host in ['rig2','rig3']:
  post=(R/f'logs/{host}_post_execution_verification.txt').read_text()
  assert post.startswith('d4b8b4f4c350f5d322dc8235175eeae02d32c6f3fd70bdb9ea481e3abb7d7fc4')
  assert 'llama-server' not in post
 for r in rows:groups[(r['claim_id'],r['architecture'])].append(r)
 expected_correct=Counter();predictions={}
 for (cid,arch),rr in groups.items():
  assert len(rr)==(1 if arch in 'AB' else 6)
  decision=None if not all(x['effective_json_valid'] for x in rr) else not any(x['effective_parsed']['supported'] is False for x in rr)
  predictions[(cid,arch)]=decision
  if decision is not None and decision==(truth[cid]['status']=='supported'):expected_correct[arch]+=1
 for m in csv.DictReader((R/'metrics/aggregate_metrics.csv').open()):assert int(m['correct'])==expected_correct[m['architecture']] and int(m['n'])==200
 for m in csv.DictReader((R/'metrics/item_predictions.csv').open()):
  d={'True':True,'False':False,'':None}[m['effective_supported']];assert d==predictions[(m['claim_id'],m['architecture'])]
 for m in csv.DictReader((R/'metrics/paired_comparisons.csv').open()):
  a,b=m['architecture_left'],m['architecture_right'];delta=(expected_correct[b]-expected_correct[a])/200
  assert abs(float(m['difference_right_minus_left'])-delta)<1e-12
  assert int(m['right_only_correct'])-int(m['left_only_correct'])==expected_correct[b]-expected_correct[a]
  assert 0<=float(m['holm_adjusted_cluster_p'])<=1
 freeze=json.loads((R/'review/review_freeze.json').read_text());assert sha(R/'review'/freeze['review_file'])==freeze['sha256']
 flags=lines(R/'review/ambiguity_flags.jsonl');assert len(flags)==25 and all(truth[x['claim_id']]['injected_fault_class']=='scope_distortion' for x in flags)
 assert all(len(list((R/'figures').glob('*.'+ext)))==5 for ext in ['pdf','svg','png'])
 report={'scientific_calls':2800,'unique_claims':len(truth),'source_count':50,'architecture_calls':dict(Counter(r['architecture'] for r in rows)),'duplicate_accounting':0,'automatic_retries':0,'original_phase1_hashes_unchanged':True,'frozen_prompts_and_schedule_unchanged':True,'runner_unchanged_since_launch':True,'independent_reaggregation_matches':True,'blind_review_hash_verified':True,'semantic_review_is_human':False,'scope_ambiguities_preserved_separately':25,'strict_json_valid':sum(r['strict_json_valid'] for r in rows),'encoding_recovered':sum(r['encoding_recovered'] for r in rows),'effective_json_valid':sum(r['effective_json_valid'] for r in rows),'request_failures':sum(not r['http_completed'] for r in rows),'validation_exceptions':0}
 (R/'VALIDATION_REPORT.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
