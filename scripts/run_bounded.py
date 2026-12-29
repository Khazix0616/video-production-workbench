"""Run one owned process with finite timeout and sampled memory/GPU evidence; never retry blindly."""
import argparse,ctypes,datetime,json,pathlib,subprocess,time,os
ROOT=pathlib.Path(__file__).resolve().parents[1]
class Mem(ctypes.Structure):
 _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong),('total',ctypes.c_ulonglong),('avail',ctypes.c_ulonglong),('page_total',ctypes.c_ulonglong),('page_avail',ctypes.c_ulonglong),('virtual_total',ctypes.c_ulonglong),('virtual_avail',ctypes.c_ulonglong),('extended_avail',ctypes.c_ulonglong)]
def sample():
 m=Mem();m.length=ctypes.sizeof(m);ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m));row={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'free_ram_bytes':m.avail,'memory_load_percent':m.load}
 try:
  p=subprocess.run(['nvidia-smi','--query-gpu=memory.used,memory.total,utilization.gpu','--format=csv,noheader,nounits'],capture_output=True,text=True,timeout=5)
  row['gpu']=p.stdout.strip()
 except Exception as e:row['gpu_error']=str(e)
 return row
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--timeout',type=int,default=900);p.add_argument('--cwd',default=str(ROOT));p.add_argument('command',nargs=argparse.REMAINDER);a=p.parse_args()
 command=a.command[1:] if a.command and a.command[0]=='--' else a.command
 if not command or not 1<=a.timeout<=7200:p.error('Need command and finite timeout1..7200')
 out=(ROOT/a.output).resolve()
 if not out.is_relative_to(ROOT):p.error('Output outside workspace')
 if out.exists():p.error('Refusing existing run directory')
 out.mkdir(parents=True);start=time.monotonic();samples=[sample()];reason=None;proc=None;cleanup=None
 with (out/'stdout.log').open('wb') as stdout,(out/'stderr.log').open('wb') as stderr:
  cwd=pathlib.Path(a.cwd).resolve();assert cwd.is_relative_to(ROOT),'Working directory must stay in workspace'
  proc=subprocess.Popen(command,cwd=cwd,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW)
  last=0
  while proc.poll() is None:
   elapsed=time.monotonic()-start
   if elapsed>a.timeout:reason='TIMEOUT';break
   if elapsed-last>=10:
    samples.append(sample());last=elapsed
    if len(samples)>=2 and all(x['free_ram_bytes']<450*1024**2 for x in samples[-2:]):reason='LOW_RAM_GUARD';break
   time.sleep(1)
  if reason:
   # The still-live owned parent identifies its child tree. Never sweep by name.
   if proc.poll() is None:
    stopped=subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True,text=True,encoding=f'cp{ctypes.windll.kernel32.GetOEMCP()}',errors='replace',timeout=15,creationflags=subprocess.CREATE_NO_WINDOW)
    cleanup={'method':'taskkill owned live parent PID and descendants only','parent_pid':proc.pid,'exit_code':stopped.returncode,'stdout':stopped.stdout,'stderr':stopped.stderr}
   if proc.poll() is None:proc.terminate()
   try:proc.wait(10)
   except subprocess.TimeoutExpired:proc.kill();proc.wait(5)
  code=proc.returncode
 samples.append(sample());result={'status':'PASS' if code==0 and not reason else 'FAIL','scope':'Process completion only; media/scene QA is separate','command':command,'pid':proc.pid,'exit_code':code,'failure_reason':reason,'cleanup':cleanup,'elapsed_seconds':time.monotonic()-start,'timeout_seconds':a.timeout,'retries':0,'samples':samples}
 (out/'execution.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k!='samples'},ensure_ascii=False))
 return 0 if result['status']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
