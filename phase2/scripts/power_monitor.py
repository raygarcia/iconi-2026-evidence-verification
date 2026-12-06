"""Read-only resource/power sampling; stop on stdin EOF or any input line."""
import json,os,socket,subprocess,sys,threading,time
from pathlib import Path
stop=threading.Event()
def wait_stop():sys.stdin.readline();stop.set()
threading.Thread(target=wait_stop,daemon=True).start()
while not stop.is_set():
 start=time.time()
 p=subprocess.run(['nvidia-smi','--query-gpu=index,uuid,name,power.draw,utilization.gpu,memory.used,memory.total','--format=csv,nounits'],text=True,capture_output=True,timeout=8)
 print(json.dumps({'timestamp':start,'host':socket.gethostname(),'gpu_csv':p.stdout,'gpu_error':p.stderr,'cpu_stat':Path('/proc/stat').read_text().splitlines()[0],'meminfo':Path('/proc/meminfo').read_text(),'loadavg':os.getloadavg()}),flush=True)
 stop.wait(max(0,2-(time.time()-start)))
