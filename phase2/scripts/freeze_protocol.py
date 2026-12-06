#!/usr/bin/env python3
import hashlib,json,random
from collections import defaultdict
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R.parent/'phase1'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old=json.loads((P/'freeze_manifest.json').read_text())
for name,digest in old['sha256'].items():assert h(P/name)==digest,name
schema={'type':'object','properties':{'supported':{'type':'boolean'},'reason':{'type':'string'}},'required':['supported','reason'],'additionalProperties':False}
suffix=(' Use only the supplied passage as evidence, including when it describes a fictional study. Do not assess whether the study happened in the real world. '
 'Return only JSON with supported (boolean) and reason (at most 12 words). Insufficient evidence is unsupported. Do not output thinking.')
a='Verify whether the entire claim is supported by the source passage.'
b=('Perform structured evidence verification: first locate the relevant source statements, then compare the claim with that evidence, '
 'including any derived quantities and experimental qualifications, and finally decide whether the entire claim is supported. Perform these steps internally.')
definitions={
 'numerical_distortion':'Numerical distortion changes a reported value, unit, difference, ratio, direction, or statistical quantity. Recompute derived numbers from the reported point estimates.',
 'causal_distortion':'Causal distortion strengthens association or observational evidence into an unsupported causal statement about the same outcome.',
 'scope_distortion':'Scope distortion extends a measured result beyond the tested population, inputs, conditions, or task scope.',
 'attribution_error':'Attribution error assigns an experiment, result, responsibility, or model measurement to the wrong researcher or model.',
 'contradiction':'Contradiction reverses or negates an explicit qualitative source finding. Leave changes in numerical magnitude, causal strength, population scope, and attribution to the other specialists.',
 'unsupported_inference':'Unsupported inference adds a new outcome, property, or conclusion not established by the passage. Leave causal-strength changes about the same outcome and scope extensions to the other specialists.'}
prompts={'A':[a+suffix],'B':[b+suffix],'C':[], 'D':[a+suffix]*6}
for name,definition in definitions.items():
 prompts['C'].append('You are an independent fault-specific verifier. '+definition+' Inspect only this fault dimension. Set supported=false if this designated fault is present; otherwise set supported=true, even if a different fault may exist. Your boolean is a pass for this dimension, not a global claim verdict.'+suffix)
config=json.loads((R.parent/'phase2a/model_configuration.json').read_text())
protocol={'version':'iconi-phase2-scientific-v1','authorization':'User authorized 2800 scientific invocations, 13-worker Qwen3.5 27B Q4_K_M and uniform encoding recovery in the current conversation.',
 'dataset_sha256':{k:old['sha256'][k] for k in ['sources.jsonl','benchmark.jsonl','ground_truth.jsonl']},
 'model':'qwen3.5:27b','model_blob_sha256':config['model_blob_sha256'],'quantization':'Q4_K_M','schema':schema,'system_prompts':prompts,'fault_specialist_order':list(definitions),
 'user_template':'SOURCE:\n{source_passage}\nCLAIM:\n{claim}',
 'options':{'temperature':0,'seed':20261205,'num_ctx':4096,'num_predict':80,'num_thread':2,'top_k':20,'top_p':1.0,'presence_penalty':0.0,'repeat_penalty':1.0},'think':False,'keep_alive':-1,
 'aggregation':{'A':'single boolean','B':'single boolean','C':'logical AND of six fault-dimension pass booleans','D':'logical AND of six general-verification booleans','invalid_or_failed_call':'If any required call has no schema-valid effective response, the item abstains; abstention is an error for primary accuracy, never automatically supported or unsupported.','D_prompt_seed_policy':'All six prompts are byte-identical to A, with identical deterministic decoding. These are separate calls, not independent stochastic samples.'},
 'encoding_policy':{'primary':'Strict JSON parsing/schema validation first; on failure only escape literal control characters inside strings, reparse and validate schema. Preserve raw response and strict failure. Never repair other syntax or change decisions.','strict_secondary':'Repeat item aggregation using strict-valid responses only; invalid required calls imply abstention.'},
 'counts':{'items':200,'A':200,'B':200,'C':1200,'D':1200,'total':2800},
 'scheduling':{'seed':20261206,'method':'Five source-stratified waves of 10 sources (2 per subject); randomize all 560 tasks within each wave. One continuous shared queue without wave barriers.','interim_reports':'Descriptive paired comparisons after complete four-architecture results for each 40-item source wave; no adaptive stopping or prompt/aggregation changes.'},
 'retry_policy':'No scientific request is automatically retried: exactly 2800 unique logical requests, each submitted at most once. Ambiguous transport failures remain failures; checkpoints prevent resubmission on resume.',
 'analysis_plan':{'primary_ground_truth':'Original frozen labels; independent blinded review and disputed-label sensitivity are separate. No original label changes.', 'primary_metrics':'Overall accuracy (abstentions count as errors), balanced accuracy with per-class abstention errors, unsupported precision/recall/F1 with abstentions separately reported, supported acceptance and fault-specific rejection rates.', 'paired_comparisons':'All six architecture pairs. Source-cluster paired sign-flip permutation (20000 draws, two-sided, seed 20261207), Holm correction across six primary comparisons; source-cluster bootstrap paired accuracy difference 95% intervals (10000 draws). Also report exact two-sided item-level McNemar as a non-cluster-adjusted diagnostic.', 'fault_intervals':'Wilson 95% intervals per supported/fault class; one item per source per class. No extra model calls.', 'expenditure':'API input/output token counts, backend evaluation time, service latency, experiment makespan, worker task allocation, GPU/CPU/RAM telemetry; sampled gross GPU energy where available. No invented dollar prices or CPU energy.', 'sensitivity':'Original-label results remain primary. Separately report reviewer disputes and analyses excluding disputed/uncertain items and using alternate binary labels where adjudicated; do not silently relabel.'}}
items=[json.loads(x) for x in (P/'benchmark.jsonl').read_text().splitlines()];sources=[json.loads(x) for x in (P/'sources.jsonl').read_text().splitlines()]
subjects=defaultdict(list);by_source=defaultdict(list)
for s in sources:subjects[s['subject_area']].append(s['source_id'])
for item in items:by_source[item['source_id']].append(item)
rng=random.Random(20261206)
for ids in subjects.values():rng.shuffle(ids)
tasks=[];waves=[]
for wave in range(5):
 ids=[sid for subject in sorted(subjects) for sid in subjects[subject][wave*2:wave*2+2]];block=[];claims=[]
 for sid in ids:
  for item in by_source[sid]:
   claims.append(item['claim_id'])
   for arch in 'ABCD':
    for probe,system in enumerate(prompts[arch]):
     rid=f"SCI-{item['claim_id']}-{arch}-{probe}"
     messages=[{'role':'system','content':system},{'role':'user','content':protocol['user_template'].format(**item)}]
     block.append({'request_id':rid,'claim_id':item['claim_id'],'source_id':sid,'architecture':arch,'probe':probe,'wave':wave+1,'messages':messages,'messages_sha256':hashlib.sha256(json.dumps(messages,sort_keys=True).encode()).hexdigest()})
 rng.shuffle(block);tasks.extend(block);waves.append({'wave':wave+1,'source_ids':ids,'claim_ids':claims})
assert len(tasks)==2800 and len({t['request_id'] for t in tasks})==2800
for name,obj in [('scientific_protocol.json',protocol),('wave_manifest.json',waves)]:
 path=R/name;payload=json.dumps(obj,indent=2,sort_keys=True)+'\n'
 if path.exists():assert path.read_text()==payload,'Refuse protocol mutation'
 else:path.write_text(payload)
payload=''.join(json.dumps(t,sort_keys=True)+'\n' for t in tasks);path=R/'scientific_tasks.jsonl'
if path.exists():assert path.read_text()==payload
else:path.write_text(payload)
files=['scientific_protocol.json','scientific_tasks.jsonl','wave_manifest.json']
manifest={'state':'frozen_before_scientific_execution','sha256':{name:h(R/name) for name in files},'phase1_sha256':old['sha256'],'scientific_request_count':2800}
p=R/'scientific_freeze.json'
if p.exists():assert json.loads(p.read_text())==manifest
else:p.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
for name in files+['scientific_freeze.json']:(R/name).chmod(0o444)
print(json.dumps({'frozen':True,'scientific_calls':len(tasks),'hashes':manifest['sha256']},indent=2))
