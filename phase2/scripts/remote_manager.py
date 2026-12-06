"""Temporary isolated Ollama processes; newline JSON control over SSH stdin."""
import csv,io,json,os,signal,socket,subprocess,tempfile,time,urllib.request,threading,uuid
from pathlib import Path
root=Path(tempfile.mkdtemp(prefix='iconi-phase2a-'))
workers={}
jobs={}
def sample():
 def cmd(a):return subprocess.run(a,text=True,capture_output=True,timeout=8).stdout
 return {'time':time.time(),'hostname':socket.gethostname(),'gpu_csv':cmd(['nvidia-smi','--query-gpu=index,uuid,memory.total,memory.used,utilization.gpu,utilization.memory','--format=csv,nounits']), 'meminfo':Path('/proc/meminfo').read_text(),'cpu_stat':Path('/proc/stat').read_text().splitlines()[0], 'loadavg':os.getloadavg()}
def request(port,path):
 try:
  with urllib.request.urlopen(f'http://127.0.0.1:{port}'+path,timeout=3) as r:return json.load(r)
 except Exception as e:return {'error':str(e)}
def stop(w):
 try:os.killpg(w['pid'],signal.SIGTERM)
 except ProcessLookupError:pass
try:
 for line in __import__('sys').stdin:
  try:
   q=json.loads(line); action=q['action']
   if action=='start':
    gpu_uuid=q['uuid'];port=q['port'];env=os.environ.copy()
    env.update(CUDA_VISIBLE_DEVICES=gpu_uuid,OLLAMA_HOST=f'127.0.0.1:{port}',OLLAMA_MODELS='/usr/share/ollama/.ollama/models',OLLAMA_NUM_PARALLEL='1',OLLAMA_MAX_LOADED_MODELS='1',OLLAMA_CONTEXT_LENGTH='4096',OLLAMA_KEEP_ALIVE='10m',OLLAMA_NO_CLOUD='1',OLLAMA_NOPRUNE='1',OLLAMA_GPU_OVERHEAD='1073741824',LLAMA_ARG_FIT_TARGET='1536',OLLAMA_LOAD_TIMEOUT='5m',OLLAMA_DEBUG='1',OLLAMA_VULKAN='false',OLLAMA_FLASH_ATTENTION='false',OLLAMA_KV_CACHE_TYPE='f16')
    log=root/f'{port}.log';f=log.open('w');p=subprocess.Popen(['/usr/local/bin/ollama','serve'],env=env,stdout=f,stderr=f,start_new_session=True);f.close()
    workers[str(port)]={'pid':p.pid,'port':port,'uuid':gpu_uuid,'log':str(log)}
    for _ in range(60):
     if 'error' not in request(port,'/api/version'):break
     if p.poll() is not None:raise RuntimeError(log.read_text()[-3000:])
     time.sleep(.2)
    result=workers[str(port)]|{'version':request(port,'/api/version')}
   elif action=='http_start':
    job_id=uuid.uuid4().hex;jobs[job_id]=None
    def do_http(jid,port,path,payload):
     try:
      req=urllib.request.Request(f'http://127.0.0.1:{port}/api/{path}', None if payload is None else json.dumps(payload).encode(),{'Content-Type':'application/json'})
      with urllib.request.urlopen(req,timeout=180) as response: jobs[jid]={'result':json.load(response)}
     except Exception as e:jobs[jid]={'error':str(e)}
    threading.Thread(target=do_http,args=(job_id,q['port'],q['path'],q.get('payload')),daemon=True).start()
    result={'job_id':job_id}
   elif action=='http_poll':
    value=jobs.get(q['job_id']);result={'done':value is not None,'value':value}
    if value is not None:del jobs[q['job_id']]
   elif action=='snapshot':result=sample()
   elif action=='logs':result={port:Path(w['log']).read_text(errors='replace') for port,w in workers.items()}
   elif action=='ps':result={port:request(int(port),'/api/ps') for port in workers}
   elif action=='stop':
    for w in workers.values():stop(w)
    result={'stopped':list(workers),'root':str(root)}
   else:raise ValueError('Unknown action')
   print(json.dumps({'ok':True,'result':result}),flush=True)
  except Exception as e:print(json.dumps({'ok':False,'error':str(e)}),flush=True)
finally:
 for w in workers.values():stop(w)
