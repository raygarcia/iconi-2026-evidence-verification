#!/usr/bin/env python3
"""Execute only the frozen 2800-request Phase 2 protocol; reuse Phase 2A runtime.
This runner reads public benchmark tasks and protocol, never ground truth.
"""
import base64,concurrent.futures,hashlib,importlib.util,json,os,queue,shlex,subprocess,sys,threading,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[1];A=R.parent/'phase2a';P=R.parent/'phase1'
sys.path.insert(0,str(A/'scripts'))
import readiness as h
from audit_responses import parse_response
h.ROOT=R

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,data):
 p=R/name;tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n');tmp.replace(p)
def valid(o):return isinstance(o,dict) and set(o)=={'supported','reason'} and type(o['supported']) is bool and isinstance(o['reason'],str)
def invoke(w,t,protocol):
 options={**protocol['options'],'num_gpu':w['num_gpu']}
 payload={'model':protocol['model'],'messages':t['messages'],'stream':False,'think':protocol['think'],'format':protocol['schema'],'keep_alive':-1,'options':options}
 row={k:t[k] for k in ['request_id','claim_id','source_id','architecture','probe','wave','messages_sha256']}
 row.update(worker_id=w['worker_id'],gpu_uuid=w['uuid'],host=w['host'],started_unix=time.time(),attempt=1)
 clock=time.perf_counter()
 try:
  result=h.api(w['port'],'chat',payload,timeout=180)
  row.update(raw_response=result,http_completed=True,prompt_tokens=result.get('prompt_eval_count',0),output_tokens=result.get('eval_count',0),load_s=result.get('load_duration',0)/1e9,prompt_eval_s=result.get('prompt_eval_duration',0)/1e9,output_eval_s=result.get('eval_duration',0)/1e9,done_reason=result.get('done_reason'))
  content=result.get('message',{}).get('content','')
  try:o=json.loads(content);strict=valid(o)
  except Exception:o=None;strict=False
  row.update(strict_json_valid=strict,strict_parsed=o if strict else None)
  try:
   parsed,recovered=parse_response(content);effective=valid(parsed)
   row.update(effective_json_valid=effective,encoding_recovered=bool(recovered and effective),effective_parsed=parsed if effective else None)
  except Exception as e:row.update(effective_json_valid=False,encoding_recovered=False,effective_parsed=None,parse_error=str(e))
 except Exception as e:row.update(http_completed=False,error=str(e),strict_json_valid=False,effective_json_valid=False,encoding_recovered=False)
 row.update(finished_unix=time.time(),latency_s=time.perf_counter()-clock)
 return row

def main():
 frozen=json.loads((R/'scientific_freeze.json').read_text())
 for name,digest in frozen['sha256'].items():assert sha(R/name)==digest,name
 for name,digest in frozen['phase1_sha256'].items():assert sha(P/name)==digest,name
 protocol=json.loads((R/'scientific_protocol.json').read_text());tasks=[json.loads(x) for x in (R/'scientific_tasks.jsonl').read_text().splitlines()]
 assert len(tasks)==2800
 workers=json.loads((A/'worker_configuration.json').read_text())
 for w in workers:
  for key in ['server','actual_offload_log','mmap_disabled_for_compatibility']:w.pop(key,None)
 assert len(workers)==13
 prior=[];path=R/'responses.jsonl'
 if path.exists():
  raw=path.read_bytes();lines=raw.splitlines(keepends=True);offset=0
  for i,line in enumerate(lines):
   try:prior.append(json.loads(line));offset+=len(line)
   except json.JSONDecodeError:
    if i!=len(lines)-1:raise
    with path.open('r+b') as f:f.truncate(offset)
    dump('logs/truncated_checkpoint_recovery.json',{'removed_final_bytes':len(raw)-offset})
 ids={x['request_id'] for x in prior};assert len(ids)==len(prior)
 pending=[t for t in tasks if t['request_id'] not in ids]
 if not pending:print('All 2800 scientific requests already checkpointed; no resubmission.');return
 q=queue.Queue();[q.put(t) for t in pending]
 remotes={};monitors={};stop=threading.Event();lock=threading.Lock();count=len(prior);failure=None
 run={'protocol_sha256':sha(R/'scientific_protocol.json'),'task_manifest_sha256':sha(R/'scientific_tasks.jsonl'),'runner_sha256':sha(Path(__file__)),'remote_manager_sha256':sha(R/'scripts/remote_manager.py'),'controller_started_unix':time.time(),'checkpoint_prior':len(prior),'new_requests_planned':len(pending),'worker_count':13,'automatic_scientific_retries':0}
 dump('execution_manifest.json',run)
 try:
  for host in h.HOSTS:
   remotes[host]=h.Remote(host,[])
   for w in workers:
    if w['host']==host:h.REMOTE_MAP[w['port']]=remotes[host]
   code=base64.b64encode((R/'scripts/power_monitor.py').read_bytes()).decode()
   cmd='python3 -u -c '+shlex.quote("import base64;exec(base64.b64decode('"+code+"'))")
   out=(R/f'logs/{host}_resources.jsonl').open('a');err=(R/f'logs/{host}_resource_stderr.log').open('a')
   monitors[host]=subprocess.Popen(h.SSH+['gpu@'+h.HOSTS[host],cmd],stdin=subprocess.PIPE,stdout=out,stderr=err,text=True)
  for w in workers:
   w['server']=remotes[w['host']].rpc(action='start',uuid=w['uuid'],port=w['port'])
   print('WORKER_STARTED',w['worker_id'],flush=True)
  dump('worker_configuration.json',workers)
  pre={host:r.rpc(action='snapshot') for host,r in remotes.items()};dump('logs/pre_load_snapshot.json',pre)
  def load(w):
   start=time.time();response=h.api(w['port'],'generate',{'model':protocol['model'],'keep_alive':-1,'options':{**protocol['options'],'num_gpu':w['num_gpu']}},timeout=180)
   return {'worker_id':w['worker_id'],'elapsed_s':time.time()-start,'response':response,'verification_request':False}
  t=time.perf_counter()
  with concurrent.futures.ThreadPoolExecutor(max_workers=13) as executor:loads=list(executor.map(load,workers))
  dump('logs/model_loading.json',{'wall_s':time.perf_counter()-t,'workers':loads})
  dump('logs/loaded_residency.json',{host:r.rpc(action='ps') for host,r in remotes.items()})
  run['scientific_started_unix']=time.time();dump('execution_manifest.json',run)
  print('SCIENTIFIC_START',len(pending),'requests',flush=True)
  states={w['worker_id']:'available' for w in workers}
  def status():
   while not stop.is_set():
    with lock:state={'completed':count,'planned':2800,'pending_queue':q.qsize(),'workers':dict(states),'timestamp':time.time(),'scientific_started_unix':run['scientific_started_unix']}
    dump('status.json',state);stop.wait(5)
  status_thread=threading.Thread(target=status,daemon=True);status_thread.start()
  def consume(w):
   nonlocal count
   while not stop.is_set():
    try:task=q.get_nowait()
    except queue.Empty:return
    states[w['worker_id']]='busy'
    row=invoke(w,task,protocol)
    with lock:
     with path.open('a') as f:f.write(json.dumps(row)+'\n');f.flush();os.fsync(f.fileno())
     count+=1
     if count%25==0:print('PROGRESS',count,'of 2800',flush=True)
    states[w['worker_id']]='available';q.task_done()
  threads=[threading.Thread(target=consume,args=(w,)) for w in workers]
  for t in threads:t.start()
  for t in threads:t.join()
  run['scientific_finished_unix']=time.time();run['completed']=count;run['new_requests_completed']=count-len(prior)
  assert count==2800 and q.empty()
  print('SCIENTIFIC_COMPLETE',count,flush=True)
 except BaseException as e:
  failure=e;run['failure']=str(e);run['traceback']=traceback.format_exc();print(run['traceback'],flush=True)
 finally:
  stop.set()
  for host,r in remotes.items():
   try:
    dump(f'logs/{host}_final_residency.json',r.rpc(action='ps'))
    dump(f'logs/{host}_backend_logs.json',r.rpc(action='logs'))
    dump(f'logs/{host}_stop_receipt.json',r.rpc(action='stop'))
   except Exception as e:dump(f'logs/{host}_cleanup_error.json',{'error':str(e)})
   try:r.p.stdin.close();r.p.wait(timeout=20)
   except Exception:pass
  for p in monitors.values():
   try:p.stdin.write('STOP\n');p.stdin.flush();p.stdin.close();p.wait(timeout=15)
   except Exception:p.terminate()
  run['controller_finished_unix']=time.time();dump('execution_manifest.json',run)
  for name,digest in frozen['phase1_sha256'].items():assert sha(P/name)==digest,name
  dump('logs/phase1_integrity_after.json',{'all_original_hashes_match':True})
 if failure:raise failure
if __name__=='__main__':main()
