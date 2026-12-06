"""Portable SSH/RPC adapter for the archived scientific runner.
Derived from the Phase 2A transport. No credentials or actual host addresses.
The frozen scientific runner and dataset remain unchanged; archived response GPU identifiers are anonymized.
"""
import base64,json,os,shlex,subprocess,threading,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
config_path=os.environ.get('ICONI_HOST_CONFIG')
HOST_CONFIG=json.loads(Path(config_path).expanduser().read_text()) if config_path else {}
HOSTS=HOST_CONFIG.get('hosts',{'rig2':'CONFIGURE_HOST_A','rig3':'CONFIGURE_HOST_B'})
SSH=['ssh','-a','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=15']
if HOST_CONFIG.get('identity_file'):
 SSH+=['-i',str(Path(HOST_CONFIG['identity_file']).expanduser()),'-o','IdentitiesOnly=yes']
REMOTE_MAP={}
class Remote:
 def __init__(self,host,ports):
  if not HOST_CONFIG:raise RuntimeError('Set ICONI_HOST_CONFIG to an untracked local host configuration before remote execution.')
  code=base64.b64encode((ROOT/'scripts/remote_manager.py').read_bytes()).decode()
  remote='python3 -u -c '+shlex.quote("import base64;exec(base64.b64decode('"+code+"'))")
  args=SSH.copy()
  # SSH forwarding is disabled by host policy; use controlled stdio RPC.
  args+=['gpu@'+HOSTS[host],remote]
  self.p=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=(ROOT/f'logs/{host}_ssh.log').open('w'),text=True,bufsize=1)
  self.lock=threading.Lock()
 def rpc(self,**kw):
  if kw.get('action')=='start' and str(kw.get('uuid','')).startswith('GPU-ANON-'):
   alias=kw['uuid']; actual=HOST_CONFIG.get('gpu_uuids',{}).get(alias)
   if not actual or actual.startswith('REPLACE_'):raise RuntimeError('Configure local gpu_uuids mapping for '+alias)
   kw['uuid']=actual
  with self.lock:
   self.p.stdin.write(json.dumps(kw)+'\n');self.p.stdin.flush()
   line=self.p.stdout.readline()
   if not line:raise RuntimeError('Remote connection closed')
   obj=json.loads(line)
   if not obj['ok']:raise RuntimeError(obj['error'])
   return obj['result']
def api(port,path,payload=None,timeout=180):
 remote=REMOTE_MAP[port]
 job=remote.rpc(action='http_start',port=port,path=path,payload=payload)['job_id']
 deadline=time.monotonic()+timeout+10
 while time.monotonic()<deadline:
  value=remote.rpc(action='http_poll',job_id=job)
  if value['done']:
   if 'error' in value['value']:raise RuntimeError(value['value']['error'])
   return value['value']['result']
  time.sleep(.15)
 raise TimeoutError('Remote API timeout')
