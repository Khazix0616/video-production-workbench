"""Render, technical QA and delivery receipt through the selected real engine."""
import argparse,datetime,json,pathlib,subprocess,sys,shutil
from validate_production_job import validate
ROOT=pathlib.Path(__file__).resolve().parents[1];NODE=shutil.which('node')
def main():
 p=argparse.ArgumentParser();p.add_argument('job');p.add_argument('--action',choices=['render','qa'],default='render');p.add_argument('--timeout',type=int,default=1200);a=p.parse_args();job=pathlib.Path(a.job).resolve();assert job.is_relative_to(ROOT) and (job/'job.json').is_file()
 cfg=json.loads((job/'job.json').read_text(encoding="utf8"));stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S');run=ROOT/'reports/unattended'/f'{cfg["id"]}-{stamp}'
 contract=validate(job);(job/'qa/contract-validation.json').write_text(json.dumps(contract,indent=2))
 if a.action=='render':
  if not NODE:raise FileNotFoundError('Node.js not installed')
  if cfg['engine']=='remotion' and not (ROOT/'environment/remotion/node_modules/@remotion/renderer/dist/index.js').is_file():
   raise FileNotFoundError('Restore environment/remotion with its package-lock.json before rendering')
  assert not (job/'renders/final.mp4').exists(),'No overwrites; use a new job revision'
  command=[NODE,str(ROOT/'scripts/render_production_job.mjs'),str(job),'render'] if cfg['engine']=='remotion' else [NODE,str(ROOT/'scripts/run-openfilm.mjs'),'render','--fps',str(cfg['fps']),'--workers','1','--out',str(job/'renders/final.mp4')]
  cwd=ROOT if cfg['engine']=='remotion' else job/'openfilm'
  subprocess.run([sys.executable,'-X','utf8',str(ROOT/'scripts/run_bounded.py'),'--output',str(run),'--timeout',str(a.timeout),'--cwd',str(cwd),'--',*command],check=True)
 subprocess.run([sys.executable,'-X','utf8',str(ROOT/'scripts/qa_production_job.py'),str(job)],check=True)
 qa=json.loads((job/'qa/technical-qa.json').read_text(encoding="utf8"));record={'job':cfg['id'],'engine':cfg['engine'],'technical_status':qa['status'],'visual_status':'PENDING_HUMAN_OR_AGENT_VISUAL_REVIEW','media':'renders/final.mp4','sha256':qa['sha256'],'frames':qa['actual_frames'],'fps':qa['actual_fps'],'resolution':qa['resolution'],'public_release':False,'source_fidelity':'N/A original neutral test','created_at':datetime.datetime.now(datetime.timezone.utc).isoformat()};(job/'delivery/record.json').write_text(json.dumps(record,indent=2));print(json.dumps(record))
if __name__=='__main__':main()
