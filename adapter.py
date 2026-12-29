"""Resolve an approved asset only against the locked core checkout."""
import argparse,json,subprocess,hashlib,sys,os
from pathlib import Path
def run(*args):
 return subprocess.check_output(args,encoding='utf8').strip()
def sha(f):
 with f.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def bind(core,assets,query):
 lock=json.loads(Path(__file__).with_name('core.lock.json').read_text('utf8'))
 if run('git','-C',str(core),'rev-parse','HEAD')!=lock['commit']:raise ValueError('wrong core checkout')
 for file,h in lock['code'].items():
  if not (core/file).resolve().is_relative_to(core.resolve()) or sha(core/file)!=h:raise ValueError('core drift')
 cli=[sys.executable,'-I','-B','-c',"import runpy,sys;from pathlib import Path;p=Path(sys.argv.pop(1)).resolve();sys.path.insert(0,str(p.parent));runpy.run_path(str(p),run_name='__main__')",str(core/'preview_cli.py')]
 if not any(t in query.lower() for t in ('s12','s13','s15','2022','2023','2025')):
  if any(t in query for t in ('方向光','环境光场','环境照明')) and any(t in query for t in ('静态','不做动画','不需要动画')):
   # Keep the original Chinese lighting brief. Reject other unrecognized constraints.
   import re
   q=re.sub(r'[，、,。\s]','',query)
   if re.fullmatch(r'(?:黑色基底|黑底)?暖金色?(?:方向光|环境光场|环境照明)(?:静态|不做动画|不需要动画)',q):
    query='s13-static-gold'
   else:query='S13 静态光场 '+query
  elif '黑金' in query and not any(t in query for t in ('布面','织物')):raise ValueError('Specify material, lighting or spatial design')
 item=json.loads(run(*cli,'route',query))
 run(*cli,'verify',item['pack'],'--target',str(assets))
 source=assets/item['pack']/item['files'][0]
 return dict(example=item['id'],file=str(source.resolve()),hash=sha(source),core=lock['commit'],width=item['dimensions'][0],height=item['dimensions'][1])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('assets',type=Path);p.add_argument('query')
 a=p.parse_args();print(json.dumps(bind(a.core,a.assets,a.query)))
