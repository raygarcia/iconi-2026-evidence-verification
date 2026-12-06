#!/usr/bin/env python3
"""Apply a separate post-review author correction; never alter sealed judgments or primary artifacts."""
import argparse,collections,copy,hashlib,json
from pathlib import Path
from analyze import run,load,lines,H,R,sha

def calculate():
 historical=run();correction=load(H/'post_review_author_correction.json');j=lines(H/'judgments.jsonl')
 assert sha(H/'judgments.jsonl')==correction['sealed_judgments_sha256']
 assert all(sha(R/p)==h for p,h in correction['historical_sealed_results_sha256'].items())
 for name,data in historical.items():assert load(H/'results'/name)==data
 ground={x['claim_id']:x for x in lines(R/'phase1/ground_truth.jsonl')};pred=collections.defaultdict(list)
 for row in lines(R/'phase2/responses.jsonl'):pred[row['claim_id'],row['architecture']].append(row['effective_parsed']['supported'])
 decision={a:{cid:all(pred[cid,a]) for cid in ground} for a in 'ABCD'}
 original={cid:x['status']=='supported' for cid,x in ground.items()};sealed=copy.deepcopy(original);corrected=copy.deepcopy(original);exclude={x['claim_id'] for x in j if x['verdict']=='ambiguous'}
 for x in j:
  if x['verdict']!='ambiguous':sealed[x['claim_id']]=corrected[x['claim_id']]=x['verdict']=='supported'
 byid={x['claim_id']:x for x in j};assert len(correction['corrections'])==3
 for x in correction['corrections']:
  assert byid[x['claim_id']]['verdict']==x['sealed_verdict']=='unsupported'
  assert byid[x['claim_id']]['source_id']==x['source_id'] and x['post_review_author_label']=='supported'
  assert x['original_benchmark_label']==ground[x['claim_id']]['status']=='supported'
  corrected[x['claim_id']]=True
 retained=[cid for cid in ground if cid not in exclude]
 assert len(retained)==176 and sum(corrected[c] for c in retained)==51
 assert sum(corrected[c]!=original[c] for c in retained)==1
 def metric(a,labels):
  c=collections.Counter((labels[cid],decision[a][cid]) for cid in retained);ts,fr,tu,fa=c[True,True],c[True,False],c[False,False],c[False,True];sn=ts+fr;un=tu+fa
  return {'architecture':a,'n':176,'supported_n':sn,'unsupported_n':un,'correct':ts+tu,'accuracy':(ts+tu)/176,'balanced_accuracy':(ts/sn+tu/un)/2,'FAR':fa/un,'FRR':fr/sn,'supported_accepted':ts,'supported_rejected':fr,'unsupported_rejected':tu,'unsupported_accepted':fa}
 performance={'frozen_primary_n200':historical['performance.json']['frozen_original_n200'],'scope_exclusion_n175':historical['performance.json']['scope_exclusion_n175'],'same_retained_n176_original_labels':[metric(a,original) for a in 'ABCD'],'historical_sealed_author_labels_n176':[metric(a,sealed) for a in 'ABCD'],'post_review_corrected_author_labels_n176':[metric(a,corrected) for a in 'ABCD']}
 assert performance['historical_sealed_author_labels_n176']==historical['performance.json']['secondary_n176_author_labels']
 relative=[x for x in j if x['review_group']=='relative_change_supported_control'];assert len(relative)==25 and all(corrected[x['claim_id']] for x in relative)
 rejections=[{'architecture':a,'post_review_confirmed_supported_relative_controls':25,'rejected':sum(not decision[a][x['claim_id']] for x in relative),'accepted':sum(decision[a][x['claim_id']] for x in relative),'rejection_rate':sum(not decision[a][x['claim_id']] for x in relative)/25} for a in 'ABCD']
 mapped=[{'claim_id':x['claim_id'],'source_id':x['source_id'],'sealed_verdict':x['verdict'],'post_review_label':'ambiguous_excluded' if x['claim_id'] in exclude else 'supported' if corrected[x['claim_id']] else 'unsupported','post_review_correction_applied':any(y['claim_id']==x['claim_id'] for y in correction['corrections'])} for x in j]
 return {'performance.json':performance,'label_mapping.json':mapped,'relative_control_rejections.json':rejections,'validation.json':{'passed':True,'sealed_judgments_unchanged':True,'historical_results_unchanged':True,'primary_artifact_hashes_verified':True,'new_inference_calls':0,'retained_n':176,'supported_n':51,'unsupported_n':125,'ambiguous_excluded':24,'post_review_corrections':3,'net_changes_from_original_labels':1,'interpretation':'Post-hoc author-label sensitivity after a separately recorded correction; not independent ground-truth validation.','fatigue_or_human_arithmetic_performance_analyzed':False}}

def main():
 p=argparse.ArgumentParser(description=__doc__);group=p.add_mutually_exclusive_group();group.add_argument('--check',action='store_true');group.add_argument('--output-dir',type=Path);a=p.parse_args();result=calculate()
 if a.output_dir:
  dest=a.output_dir.expanduser().resolve()
  if dest==R or R in dest.parents:p.error('Write regenerated outputs outside the repository.')
  dest.mkdir(parents=True,exist_ok=True)
  for n,x in result.items():(dest/n).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
  print('Reproduced four correction-analysis files; no inference or input edits.')
 else:
  for n,x in result.items():assert load(H/'post_review_results'/n)==x,n
  print('PASS: corrected N=176 (51 supported/125 unsupported); sealed judgments, historical results and primary artifacts unchanged.')
if __name__=='__main__':main()
