#!/usr/bin/env python3
"""Portable recorded-data analysis. Standard library only; no inference/network/private state."""
import argparse,collections,copy,csv,hashlib,json,random,re
from decimal import Decimal,ROUND_HALF_UP
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parent

def load(p):return json.loads(p.read_text())
def lines(p):return [json.loads(s) for s in p.read_text().splitlines() if s.strip()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
 att=load(H/'sealed_content_attestation.json');j=lines(H/'judgments.jsonl');assert len(j)==50==len({x['claim_id'] for x in j})
 assert [x['presentation_position'] for x in j]==list(range(1,51))
 canon=[{k:x[k] for k in ['claim_id','verdict','justification','calculation']} for x in j]
 assert hashlib.sha256(json.dumps(canon,sort_keys=True,ensure_ascii=False).encode()).hexdigest()==att['canonical_judgment_content_sha256']
 assert all(sha(R/p)==h for p,h in att['original_frozen_input_sha256'].items())
 assert all(sha(R/p)==h for p,h in load(H/'preserved_experiment_hashes.json')['files'].items())
 g0=lines(R/'phase1/ground_truth.jsonl');g={x['claim_id']:x for x in g0};b={x['claim_id']:x for x in lines(R/'phase1/benchmark.jsonl')}
 selection=[x['claim_id'] for x in g0 if (x['status']=='supported' and x['construction_contract']['supported_transform']=='relative') or x['injected_fault_class']=='scope_distortion'];random.Random(att['seed']).shuffle(selection)
 assert selection==[x['claim_id'] for x in j]
 counts=collections.defaultdict(collections.Counter)
 for x in j:
  cid=x['claim_id'];assert x['source_id']==g[cid]['source_id'] and x['original_benchmark_label']==g[cid]['status']
  group='relative_change_supported_control' if g[cid]['status']=='supported' else 'scope_distortion';assert x['review_group']==group
  assert x['adjudicator']=='author_1' and x['verdict'] in ['supported','unsupported','ambiguous'] and x['justification'].strip() and isinstance(x['calculation'],str);counts[group][x['verdict']]+=1
 assert counts['relative_change_supported_control']=={'supported':22,'unsupported':3} and counts['scope_distortion']=={'supported':1,'ambiguous':24}
 raw=lines(R/'phase2/responses.jsonl');assert len(raw)==2800==len({x['request_id'] for x in raw});by=collections.defaultdict(list)
 for x in raw:by[x['claim_id'],x['architecture']].append(x)
 dec={a:{} for a in 'ABCD'}
 for cid in g:
  for a in 'ABCD':
   rr=by[cid,a];assert len(rr)==(1 if a in 'AB' else 6) and all(x['effective_json_valid'] for x in rr);dec[a][cid]=all(x['effective_parsed']['supported'] for x in rr)
 assert sum(all(dec[a][x['claim_id']] for a in 'ABCD') for x in j if x['review_group']=='relative_change_supported_control')==5
 orig={cid:x['status']=='supported' for cid,x in g.items()};secondary=copy.deepcopy(orig);excluded={x['claim_id'] for x in j if x['verdict']=='ambiguous'};retained=[cid for cid in g if cid not in excluded]
 changed=[x for x in j if x['verdict'] not in ['ambiguous',x['original_benchmark_label']]]
 for x in changed:secondary[x['claim_id']]=x['verdict']=='supported'
 assert len(changed)==4 and len(excluded)==24
 def metrics(a,ids,labels):
  c=collections.Counter((labels[c],dec[a][c]) for c in ids);ts,fr,tu,fa=c[True,True],c[True,False],c[False,False],c[False,True];sn=ts+fr;un=tu+fa
  return {'architecture':a,'n':len(ids),'supported_n':sn,'unsupported_n':un,'correct':ts+tu,'accuracy':(ts+tu)/len(ids),'balanced_accuracy':(ts/sn+tu/un)/2,'FAR':fa/un,'FRR':fr/sn,'supported_accepted':ts,'supported_rejected':fr,'unsupported_rejected':tu,'unsupported_accepted':fa}
 results={'frozen_original_n200':[metrics(a,list(g),orig) for a in 'ABCD'],'scope_exclusion_n175':[metrics(a,[cid for cid in g if g[cid]['injected_fault_class']!='scope_distortion'],orig) for a in 'ABCD'],'same_retained_n176_original_labels':[metrics(a,retained,orig) for a in 'ABCD'],'secondary_n176_author_labels':[metrics(a,retained,secondary) for a in 'ABCD']}
 assert all(x['n']==176 and x['supported_n']==48 and x['unsupported_n']==128 for x in results['secondary_n176_author_labels'])
 for x in csv.DictReader((R/'phase2/metrics/aggregate_metrics.csv').open()):
  m=next(r for r in results['frozen_original_n200'] if r['architecture']==x['architecture'])
  assert m['correct']==int(x['correct']) and abs(m['accuracy']-float(x['accuracy']))<1e-14 and abs(m['balanced_accuracy']-float(x['balanced_accuracy']))<1e-14
 confirmed=[x for x in j if x['review_group']=='relative_change_supported_control' and x['verdict']=='supported'];rates=[]
 for a in 'ABCD':
  reject=[x['claim_id'] for x in confirmed if not dec[a][x['claim_id']]];rates.append({'architecture':a,'n':22,'rejected':len(reject),'accepted':22-len(reject),'rejection_rate':len(reject)/22,'rejected_claim_ids':reject})
 arithmetic=[]
 for x in changed:
  if x['review_group']!='relative_change_supported_control':continue
  cid=x['claim_id'];v=re.search(r'recorded ([\d.]+)% .*?, compared with ([\d.]+)% for',b[cid]['source_passage']);a,base=map(Decimal,v.groups());relative=(a-base)/base*100;stated=Decimal(re.search(r'approximately ([\d.]+)% higher relative',b[cid]['claim'])[1]);rounded=relative.quantize(Decimal('.1'),rounding=ROUND_HALF_UP);assert stated==rounded
  arithmetic.append({'claim_id':cid,'source_id':x['source_id'],'claim':b[cid]['claim'],'author_verdict':x['verdict'],'justification':x['justification'],'model_value_percent':str(a),'baseline_percent':str(base),'absolute_difference_percentage_points':str(a-base),'relative_change_percent':str(relative),'rounded_relative_change_percent':str(rounded),'stated_relative_change_percent':str(stated),'matches_specified_relative_arithmetic':True,'human_verdict_unchanged':True})
 # Independent cross-check using the original item-level prediction archive.
 predictions=list(csv.DictReader((R/'phase2/metrics/item_predictions.csv').open()))
 for a in 'ABCD':
  observed={x['claim_id']:x['effective_supported']=='True' for x in predictions if x['architecture']==a};assert observed==dec[a]
 output={'performance.json':results,'verdict_counts.json':{k:{v:c[v] for v in ['supported','unsupported','ambiguous']} for k,c in counts.items()},'confirmed_supported_rejections.json':rates,'disputed_relative_arithmetic.json':arithmetic,'label_changes.json':changed,'ambiguous_exclusions.json':[x for x in j if x['verdict']=='ambiguous'],'validation.json':{'checks_passed':True,'human_judgments':50,'canonical_judgments_verified':True,'original_experiment_inputs_unchanged':True,'raw_response_and_prediction_archive_agree':True,'secondary_n':176,'secondary_supported':48,'secondary_unsupported':128,'new_inference_calls':0,'interpretation':'Author-label sensitivity; not independently validated corrected ground truth.'}}
 return output

def main():
 p=argparse.ArgumentParser(description=__doc__);m=p.add_mutually_exclusive_group();m.add_argument('--check',action='store_true',help='Compare recomputed outputs with released JSON (default; no writes)');m.add_argument('--output-dir',type=Path,help='Regenerate derived results in a separate directory');a=p.parse_args();out=run()
 if a.output_dir:
  destination=a.output_dir.expanduser().resolve()
  if destination==R or R in destination.parents:p.error('Use an output directory outside the repository.')
  destination.mkdir(parents=True,exist_ok=True)
  for name,value in out.items():(destination/name).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')
  print('Reproduced seven derived JSON files; no model or network calls.')
 else:
  for name,value in out.items():assert load(H/'results'/name)==value,name+' differs'
  print('PASS: 50 judgments, original input hashes, primary/sensitivity metrics and mathematical checks verified; no writes or inference.')
if __name__=='__main__':main()
