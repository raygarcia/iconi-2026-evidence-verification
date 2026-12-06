#!/usr/bin/env python3
"""Analyze frozen Phase 2 observations without any model calls.
Ground truth is read here only, never by the inference runner.
"""
import argparse,csv,hashlib,itertools,json,math,time
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import binomtest
R=Path(__file__).resolve().parents[1];P=R.parent/'phase1';ARCHS=list('ABCD');CLASSES=['supported','numerical_distortion','causal_distortion','scope_distortion','attribution_error','contradiction','unsupported_inference']
def dump(name,obj):
 p=R/name;p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n');tmp.replace(p)
def csvout(name,rows):
 if not rows:return
 p=R/name;p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix('.csv.tmp');fields=list(dict.fromkeys(k for r in rows for k in r))
 with tmp.open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
 tmp.replace(p)
def readlines(path):
 if not path.exists():return []
 result=[]
 for line in path.read_text().splitlines():
  try:result.append(json.loads(line))
  except json.JSONDecodeError:continue
 return result

def wilson(k,n):
 if not n:return [None,None]
 z=1.95996398454;p=k/n;den=1+z*z/n;mid=(p+z*z/(2*n))/den;half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
 return [max(0,mid-half),min(1,mid+half)]
def score(items,pred,truth):
 tp=tn=fp=fn=abst=0
 for cid in items:
  p=pred[cid];supported=truth[cid]['status']=='supported'
  if p is None:abst+=1
  elif supported and p:tn+=1
  elif supported and not p:fp+=1
  elif not supported and not p:tp+=1
  else:fn+=1
 n=len(items);ns=sum(truth[c]['status']=='supported' for c in items);nu=n-ns
 precision=tp/(tp+fp) if tp+fp else 0;recall=tp/nu if nu else 0;spec=tn/ns if ns else 0
 return {'n':n,'correct':tp+tn,'accuracy':(tp+tn)/n if n else None,'balanced_accuracy':(recall+spec)/2 if ns and nu else None,'unsupported_precision':precision,'unsupported_recall':recall,'unsupported_f1':2*precision*recall/(precision+recall) if precision+recall else 0,'supported_acceptance':spec,'coverage':(n-abst)/n if n else None,'abstentions':abst,'true_unsupported':tp,'false_unsupported':fp,'false_supported':fn,'true_supported':tn,'supported_n':ns,'unsupported_n':nu}

def aggregate(rows,tasks):
 indexed={r['request_id']:r for r in rows};expected=defaultdict(list)
 for t in tasks:expected[(t['claim_id'],t['architecture'])].append(t['request_id'])
 out={a:{} for a in ARCHS};strict={a:{} for a in ARCHS};complete=set()
 for (cid,a),ids in expected.items():
  if not all(i in indexed for i in ids):continue
  rr=[indexed[i] for i in ids]
  out[a][cid]=all(r['effective_parsed']['supported'] for r in rr) if all(r.get('effective_json_valid') for r in rr) else None
  strict[a][cid]=all(r['strict_parsed']['supported'] for r in rr) if all(r.get('strict_json_valid') for r in rr) else None
  complete.add((cid,a))
 return out,strict,complete

def summarize_subset(cids,preds,truth):return [{ 'architecture':a,**score(cids,preds[a],truth)} for a in ARCHS]
def paired_final(cids,preds,truth):
 sources=sorted({truth[c]['source_id'] for c in cids});correct=np.array([[float(preds[a][c] is not None and preds[a][c]==(truth[c]['status']=='supported')) for a in ARCHS] for c in cids])
 groups=np.array([[correct[[i for i,c in enumerate(cids) if truth[c]['source_id']==sid],j].mean() for j in range(4)] for sid in sources])
 rng=np.random.default_rng(20261207);idx=rng.integers(0,len(sources),size=(10000,len(sources)));boot=groups[idx].mean(axis=1)
 signs=rng.integers(0,2,size=(20000,len(sources)),dtype=np.int8)*2-1
 overview=[]
 for j,a in enumerate(ARCHS):overview.append({'architecture':a,'accuracy_cluster_ci_low':float(np.quantile(boot[:,j],.025)),'accuracy_cluster_ci_high':float(np.quantile(boot[:,j],.975))})
 pairs=[]
 for i,j in itertools.combinations(range(4),2):
  d=groups[:,j]-groups[:,i];observed=float(d.mean());stat=abs(float(d.sum()));null=np.abs(signs@d)
  p=float((np.count_nonzero(null>=stat-1e-12)+1)/(len(null)+1));delta=boot[:,j]-boot[:,i]
  wins=int(np.sum((correct[:,j]==1)&(correct[:,i]==0)));losses=int(np.sum((correct[:,j]==0)&(correct[:,i]==1)))
  mcnemar=float(binomtest(min(wins,losses),wins+losses,.5).pvalue) if wins+losses else 1.
  pairs.append({'architecture_left':ARCHS[i],'architecture_right':ARCHS[j],'n_claims':len(cids),'n_source_clusters':len(sources),'difference_right_minus_left':observed,'cluster_bootstrap_ci_low':float(np.quantile(delta,.025)),'cluster_bootstrap_ci_high':float(np.quantile(delta,.975)),'cluster_sign_flip_p':p,'right_only_correct':wins,'left_only_correct':losses,'mcnemar_exact_p_unclustered':mcnemar})
 order=sorted(range(len(pairs)),key=lambda i:pairs[i]['cluster_sign_flip_p']);running=0
 for rank,i in enumerate(order):running=max(running,min(1,pairs[i]['cluster_sign_flip_p']*(len(pairs)-rank)));pairs[i]['holm_adjusted_cluster_p']=running
 return overview,pairs

def resources(rows,execution):
 start=execution['scientific_started_unix'];end=execution.get('scientific_finished_unix',max(r['finished_unix'] for r in rows));energy=defaultdict(float);busy=defaultdict(float);coverage=defaultdict(float);trace=[]
 host_summary=[];gpu_summary=[]
 intervals=defaultdict(list)
 for r in rows:intervals[r['gpu_uuid']].append((r['started_unix'],r['finished_unix'],r['architecture']))
 for host in ['rig2','rig3']:
  samples=readlines(R/f'logs/{host}_resources.jsonl');series=defaultdict(list)
  active=[x for x in samples if start<=x['timestamp']<=end]
  def mem(x):return {k:int(v.split()[0])*1024 for k,v in (line.split(':',1) for line in x['meminfo'].splitlines() if ':' in line)}
  mm=[mem(x) for x in active];allmm=[mem(x) for x in samples];cpu=[];weights=[]
  for left,right in zip(active,active[1:]):
   a=list(map(int,left['cpu_stat'].split()[1:9]));b=list(map(int,right['cpu_stat'].split()[1:9]));delta=[y-x for x,y in zip(a,b)];total=sum(delta)
   if total>0:cpu.append(100*(total-delta[3]-delta[4])/total);weights.append(right['timestamp']-left['timestamp'])
  host_summary.append({'host':host,'scientific_samples':len(active),'mean_cpu_busy_percent_all_logical_cpus':float(np.average(cpu,weights=weights)) if cpu else None,'max_cpu_busy_percent':max(cpu) if cpu else None,'scientific_peak_nonavailable_ram_gib':max((m['MemTotal']-m['MemAvailable'])/2**30 for m in mm),'all_run_peak_nonavailable_ram_gib':max((m['MemTotal']-m['MemAvailable'])/2**30 for m in allmm),'scientific_min_available_ram_gib':min(m['MemAvailable']/2**30 for m in mm),'scientific_peak_swap_used_gib':max((m['SwapTotal']-m['SwapFree'])/2**30 for m in mm),'measurement':'Whole-host telemetry; includes background processes. Nonavailable RAM is MemTotal minus MemAvailable, not summed process RSS.'})
  for s in samples:
   for raw in csv.DictReader(s['gpu_csv'].splitlines()):
    g={k.strip():v.strip() for k,v in raw.items()}
    try:w=float(g['power.draw [W]']);u=float(g['utilization.gpu [%]']);v=float(g['memory.used [MiB]'])
    except (ValueError,KeyError):continue
    series[g['uuid']].append((s['timestamp'],w,u,v))
  for gpu,ss in series.items():
   ss.sort()
   within=[x for x in ss if start<=x[0]<=end]
   if within:gpu_summary.append({'host':host,'gpu_uuid':gpu,'samples':len(within),'mean_power_w':float(np.mean([x[1] for x in within])),'max_power_w':max(x[1] for x in within),'mean_gpu_utilization_percent':float(np.mean([x[2] for x in within])),'max_gpu_utilization_percent':max(x[2] for x in within),'peak_memory_mib':max(x[3] for x in within)})
   for before,after in zip(ss,ss[1:]):
    a=max(before[0],start);b=min(after[0],end)
    if b<=a:continue
    dt=b-a;watts=(before[1]+after[1])/2;energy['ALL']+=watts*dt;busy['ALL']+=(before[2]+after[2])/200*dt;coverage[gpu]+=dt
    for left,right,arch in intervals[gpu]:
     overlap=max(0,min(b,right)-max(a,left))
     if overlap:energy[arch]+=watts*overlap;busy[arch]+=(before[2]+after[2])/200*overlap
   trace.extend({'host':host,'gpu_uuid':gpu,'timestamp':t,'power_w':w,'utilization_percent':u,'memory_mib':v} for t,w,u,v in ss if start<=t<=end)
 csvout('metrics/gpu_resource_trace.csv',trace);csvout('metrics/host_resource_summary.csv',host_summary);csvout('metrics/gpu_resource_summary.csv',gpu_summary)
 totals={'scientific_makespan_s':end-start,'allocated_gpu_hours':13*(end-start)/3600,'sampled_gross_gpu_energy_kwh':energy['ALL']/3600000,'sampled_gpu_busy_equivalent_hours':busy['ALL']/3600,'gpu_coverage_seconds':dict(coverage),'energy_method':'Trapezoidal sampled gross power; architecture allocation by each GPU request time overlap. Includes idle baseline during service; unassigned load/idle overhead kept separate. CPU energy not measured.','host_resource_summary':host_summary,'gpu_energy_unassigned_kwh':max(0,energy['ALL']-sum(energy[a] for a in ARCHS))/3600000}
 expenditures=[]
 for arch in ARCHS:
  rr=[r for r in rows if r['architecture']==arch];lat=np.array([r['latency_s'] for r in rr])
  expenditures.append({'architecture':arch,'logical_calls':len(rr),'http_completed':sum(r.get('http_completed',False) for r in rr),'strict_json_valid':sum(r.get('strict_json_valid',False) for r in rr),'encoding_recovered':sum(r.get('encoding_recovered',False) for r in rr),'effective_json_valid':sum(r.get('effective_json_valid',False) for r in rr),'input_tokens':sum(r.get('prompt_tokens',0) for r in rr),'output_tokens':sum(r.get('output_tokens',0) for r in rr),'worker_occupied_s':float(lat.sum()),'mean_service_latency_s':float(lat.mean()),'median_service_latency_s':float(np.median(lat)),'p95_service_latency_s':float(np.quantile(lat,.95)),'backend_prompt_eval_s':sum(r.get('prompt_eval_s',0) for r in rr),'backend_output_eval_s':sum(r.get('output_eval_s',0) for r in rr),'backend_load_s':sum(r.get('load_s',0) for r in rr),'sampled_gross_gpu_energy_kwh_allocated':energy[arch]/3600000,'gpu_busy_equivalent_hours_allocated':busy[arch]/3600})
 csvout('metrics/computational_expenditure.csv',expenditures);dump('metrics/resource_totals.json',totals)
 worker_counts=Counter((r['worker_id'],r['architecture']) for r in rows);csvout('metrics/worker_architecture_counts.csv',[{'worker_id':w,'architecture':a,'calls':n} for (w,a),n in sorted(worker_counts.items())])
 return expenditures,totals

def analyze(final=False):
 tasks=readlines(R/'scientific_tasks.jsonl');rows=readlines(R/'responses.jsonl');truth={t['claim_id']:t for t in readlines(P/'ground_truth.jsonl')};items=readlines(P/'benchmark.jsonl')
 assert len({r['request_id'] for r in rows})==len(rows),'Duplicate accounting'
 expected={t['request_id'] for t in tasks};assert all(r['request_id'] in expected for r in rows)
 preds,strict,complete=aggregate(rows,tasks);waves=json.loads((R/'wave_manifest.json').read_text());nwave=0;cids=[]
 for wave in waves:
  if all((c,a) in complete for c in wave['claim_ids'] for a in ARCHS):nwave+=1;cids.extend(wave['claim_ids'])
  else:break
 if not final:
  if not nwave:return {'completed_calls':len(rows),'complete_waves':0}
  summary=summarize_subset(cids,preds,truth);paired=[]
  for a,b in itertools.combinations(ARCHS,2):
   ca=[preds[a][c] is not None and preds[a][c]==(truth[c]['status']=='supported') for c in cids];cb=[preds[b][c] is not None and preds[b][c]==(truth[c]['status']=='supported') for c in cids]
   paired.append({'left':a,'right':b,'n':len(cids),'right_only_correct':sum(y and not x for x,y in zip(ca,cb)),'left_only_correct':sum(x and not y for x,y in zip(ca,cb)),'accuracy_difference_right_minus_left':(sum(cb)-sum(ca))/len(cids)})
  report={'complete_waves':nwave,'n_claims':len(cids),'n_source_clusters':len(cids)//4,'completed_calls_total':len(rows),'descriptive_only_no_adaptive_stopping':True,'metrics':summary,'paired_comparisons':paired}
  archive=R/f'metrics/interim_{len(cids):03d}.json'
  if archive.exists():report=json.loads(archive.read_text())
  else:dump(f'metrics/interim_{len(cids):03d}.json',report)
  dump('metrics/latest_interim.json',report);return report
 assert len(rows)==2800 and len(complete)==800 and nwave==5,'Experiment incomplete'
 cids=[item['claim_id'] for item in items];overview=summarize_subset(cids,preds,truth);cis,pairs=paired_final(cids,preds,truth)
 for m,ci in zip(overview,cis):m.update(ci)
 csvout('metrics/aggregate_metrics.csv',overview);csvout('metrics/strict_parsing_metrics.csv',summarize_subset(cids,strict,truth));csvout('metrics/paired_comparisons.csv',pairs)
 fault=[]
 for arch in ARCHS:
  for label in CLASSES:
   selected=[c for c in cids if (truth[c]['injected_fault_class'] or 'supported')==label];m=score(selected,preds[arch],truth);lo,hi=wilson(m['correct'],len(selected));fault.append({'architecture':arch,'fault_class':label,'n':len(selected),'correct':m['correct'],'accuracy_or_rejection_rate':m['accuracy'],'wilson_ci_low':lo,'wilson_ci_high':hi,'abstentions':m['abstentions']})
 csvout('metrics/fault_specific_metrics.csv',fault)
 disputed=set()
 for name in ['disputed_labels.jsonl','ambiguity_flags.jsonl']:
  disputed.update(r['claim_id'] for r in readlines(R/'review'/name))
 selected=[c for c in cids if c not in disputed]
 csvout('metrics/sensitivity_excluding_review_flags.csv',summarize_subset(selected,preds,truth));dump('metrics/review_sensitivity.json',{'original_primary_n':200,'excluded_flagged_claim_ids':sorted(disputed),'sensitivity_n':len(selected),'original_labels_unchanged':True,'alternate_binary_labels':'No alternate binary labels applied; see blinded review disputes separately.'})
 prediction_rows=[]
 for c in cids:
  for arch in ARCHS:prediction_rows.append({'claim_id':c,'source_id':truth[c]['source_id'],'subject_area':truth[c]['subject_area'],'fault_class':truth[c]['injected_fault_class'] or 'supported','true_supported':truth[c]['status']=='supported','architecture':arch,'effective_supported':preds[arch][c],'strict_supported':strict[arch][c],'correct':preds[arch][c] is not None and preds[arch][c]==(truth[c]['status']=='supported'),'review_flagged':c in disputed})
 csvout('metrics/item_predictions.csv',prediction_rows)
 diagnostics=[];dvariants=[];byclaim=defaultdict(list)
 for r in rows:byclaim[r['claim_id']].append(r)
 for c in cids:
  dd=[r for r in byclaim[c] if r['architecture']=='D'];values=[r['effective_parsed']['supported'] for r in dd if r.get('effective_json_valid')]
  aa=next(r for r in byclaim[c] if r['architecture']=='A');aval=aa.get('effective_parsed',{}).get('supported') if aa.get('effective_json_valid') else None
  dvariants.append({'claim_id':c,'D_valid_calls':len(values),'D_distinct_decisions':len(set(values)),'D_within_item_disagreement':len(set(values))>1,'D_vs_A_any_disagreement':aval is not None and any(v!=aval for v in values),'workers':'|'.join(r['worker_id'] for r in dd)})
 for probe,label in enumerate(CLASSES[1:]):
  for trueclass in CLASSES:
   rr=[r for r in rows if r['architecture']=='C' and r['probe']==probe and (truth[r['claim_id']]['injected_fault_class'] or 'supported')==trueclass];reject=sum(r.get('effective_json_valid') and r['effective_parsed']['supported'] is False for r in rr)
   diagnostics.append({'specialist':label,'injected_class':trueclass,'n':len(rr),'rejects':reject,'rejection_rate':reject/len(rr)})
 csvout('metrics/specialist_fault_matrix.csv',diagnostics);csvout('metrics/repeated_control_consistency.csv',dvariants)
 exp=json.loads((R/'execution_manifest.json').read_text());expenditures,totals=resources(rows,exp)
 syntax_failures=0;schema_only_failures=0
 for r in rows:
  if not r.get('http_completed'):continue
  try:json.loads(r['raw_response'].get('message',{}).get('content',''))
  except json.JSONDecodeError:syntax_failures+=1
  else:schema_only_failures+=int(not r.get('strict_json_valid'))
 report={'strict_syntax_failures':syntax_failures,'strict_schema_only_failures':schema_only_failures,'length_stopped_responses':sum(r.get('done_reason')=='length' for r in rows),'completed':True,'scientific_calls':len(rows),'unique_claims':200,'sources':50,'strict_valid_calls':sum(r.get('strict_json_valid',False) for r in rows),'encoding_recovered_calls':sum(r.get('encoding_recovered',False) for r in rows),'effective_valid_calls':sum(r.get('effective_json_valid',False) for r in rows),'http_completed':sum(r.get('http_completed',False) for r in rows),'aggregate_metrics':overview,'paired_comparisons':pairs,'resource_totals':totals,'review_flagged_claims':len(disputed),'D_within_item_disagreements':sum(r['D_within_item_disagreement'] for r in dvariants),'D_vs_A_any_disagreements':sum(r['D_vs_A_any_disagreement'] for r in dvariants)}
 dump('metrics/final_results.json',report);return report

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--final',action='store_true');parser.add_argument('--watch',action='store_true');args=parser.parse_args();last=0
 while True:
  report=analyze(args.final)
  if args.final:print(json.dumps(report,indent=2));break
  if report.get('complete_waves',0)>last:
   last=report['complete_waves'];print(json.dumps(report),flush=True)
  if not args.watch or last==5:break
  time.sleep(15)
if __name__=='__main__':main()
