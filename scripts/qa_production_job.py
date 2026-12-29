"""Actual full decode, boundary continuity and visual contact evidence for a generated job."""
import argparse,json,pathlib,hashlib,subprocess,os
import cv2,numpy as np
from PIL import Image,ImageDraw
ROOT=pathlib.Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('job');p.add_argument('--media',default='renders/final.mp4');a=p.parse_args();job=pathlib.Path(a.job).resolve();assert job.is_relative_to(ROOT)
 cfg=json.loads((job/'job.json').read_text(encoding="utf8"));media=(job/a.media).resolve();assert media.is_relative_to(job) and media.is_file()
 probe=subprocess.run([os.environ.get('FFPROBE') or str(ROOT/'environment/remotion/node_modules/@remotion/compositor-win32-x64-msvc/ffprobe.exe'),'-v','error','-show_streams','-show_format','-of','json',str(media)],capture_output=True,text=True,timeout=30,check=True);metadata=json.loads(probe.stdout);(job/'qa/ffprobe.json').write_text(probe.stdout)
 stream=next(s for s in metadata['streams'] if s['codec_type']=='video');numerator,denominator=map(int,stream['avg_frame_rate'].split('/'))
 assert abs(numerator/denominator-cfg['fps'])<1e-9,'Frame rate mismatch'
 assert abs(float(metadata['format']['duration'])-cfg['duration_seconds'])<=1/cfg['fps'],'Duration mismatch'
 cap=cv2.VideoCapture(str(media));rows=[];previous=None;thumbs={};boundary_frames={};wanted={0,cfg['durationInFrames']-1,*[s['from']+s['durationInFrames']//2 for s in cfg['scenes']]};checkframes={v for b in cfg['boundaries'] for v in range(max(0,b['start_frame']),min(cfg['durationInFrames'],b['end_frame']+1))}
 count=0
 while True:
  ok,frame=cap.read()
  if not ok:break
  assert frame.shape[:2]==(cfg['height'],cfg['width'])
  small=cv2.resize(frame,(320,180),interpolation=cv2.INTER_AREA).astype(float);luma=small.mean(axis=2);mae=0.0 if previous is None else float(np.abs(small-previous).mean());previous=small
  rows.append({'frame':count,'mean':float(luma.mean()),'std':float(luma.std()),'black_fraction':float((luma<6).mean()),'mae':mae})
  if count in wanted:thumbs[count]=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
  if count in checkframes:boundary_frames[count]=small
  count+=1
 cap.release();assert count==cfg['durationInFrames'],(count,cfg['durationInFrames'])
 assert all(x['black_fraction']<.98 for x in rows),'Unexpected almost-black frame'
 boundaries=[]
 for b in cfg['boundaries']:
  c=b['commit_frame'];sample=boundary_frames[c]
  colour_variation=float(sample.std(axis=(0,1)).max());side_delta=float(np.abs(boundary_frames[c-1]-boundary_frames[c+1]).mean())
  cover=b['family']!='hard-cut';passed=not cover or (colour_variation<2 and side_delta<1)
  boundaries.append({**b,'commit_spatial_std':colour_variation,'commit_minus_plus_one_mae':side_delta,'status':'PASS' if passed else 'FAIL','scope':'Full-cover boundaries must conceal the edit; intentional hard cut is separately declared'})
  local=list(range(b['start_frame'],b['end_frame']+1));cols=10;sheet=Image.new('RGB',(cols*160,((len(local)+cols-1)//cols)*108),'#142e32');d=ImageDraw.Draw(sheet)
  for slot,f in enumerate(local):
   img=Image.fromarray(cv2.cvtColor(boundary_frames[f].astype('uint8'),cv2.COLOR_BGR2RGB));img.thumbnail((160,90));x=slot%cols*160;y=slot//cols*108;sheet.paste(img,(x,y+16));d.text((x+3,y+2),str(f),fill='white')
  sheet.save(job/'qa'/f'{b["id"]}-all-frames.jpg',quality=93)
  assert passed,b['id']
 ordered=sorted(thumbs);sheet=Image.new('RGB',(1280,((len(ordered)+2)//3)*270),'#142e32');d=ImageDraw.Draw(sheet)
 for slot,f in enumerate(ordered):
  img=Image.fromarray(thumbs[f]);img.thumbnail((426,240));x=slot%3*426;y=slot//3*270;sheet.paste(img,(x,y+24));d.text((x+8,y+5),f'{cfg["id"]} | frame {f}',fill='white')
 sheet.save(job/'qa/contact.jpg',quality=94)
 result={'status':'PASS','scope':'All-frame decode and declared boundary coverage. Target visual review must be recorded separately. No source-fidelity claim for original material.','actual_frames':count,'actual_fps':metadata['streams'][0]['avg_frame_rate'],'actual_duration':metadata['format']['duration'],'resolution':[cfg['width'],cfg['height']],'sha256':hashlib.sha256(media.read_bytes()).hexdigest(),'maximum_step_mae':max(r['mae'] for r in rows),'boundaries':boundaries,'frames':rows}
 (job/'qa/technical-qa.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k not in ['frames','boundaries']}))
if __name__=='__main__':main()
