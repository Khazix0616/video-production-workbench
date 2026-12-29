"""CREATE_NEW_PRODUCTION_JOB: isolated editable neutral jobs; presets are not acceptance claims."""
import argparse,datetime,hashlib,json,pathlib,re,shutil,sys
from resolve_central import resolve
ROOT=pathlib.Path(__file__).resolve().parents[1];TEMPLATE=ROOT/'production/templates/v1'
PRESETS={'1080p60':(1920,1080,60),'vertical1080p60':(1080,1920,60),'4k60':(3840,2160,60),'4k30':(3840,2160,30)}
TITLES=['Begin with\nform.','Give form\na rhythm.','Make motion\nlegible.','Leave room\nfor space.','Let structure\nbreathe.','Bring it\ntogether.']
BODY=['A point becomes a shared visual anchor.','One geometry, measured from every side.','A continuous path makes direction clear.','The same centre holds a wider field.','A repeated line becomes a living surface.','Six studies. One coherent visual language.']
FAMILIES=['rail-cover','iris-cover','split-shutter','hard-cut','diagonal-cover']
PURPOSE=['Carry a horizontal rule into a dimensional grid.','Use the shared centre to shift from grid to path.','Divide the field before expanding its spatial reading.','A deliberate editorial cut compares solid and woven structures on the same centre.','Resolve separate structures into one shared identity.']
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--id',required=True);p.add_argument('--engine',choices=['remotion','openfilm'],required=True);p.add_argument('--seconds',type=float,default=15);p.add_argument('--format',choices=list(PRESETS),default='1080p60');p.add_argument('--single-scene',action='store_true');p.add_argument('--neutral',action='store_true',required=True);p.add_argument('--production-template-job',action='store_true');p.add_argument('--image',help='Original cleared local PNG/JPEG from this workspace; never reference media');a=p.parse_args()
 if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{2,70}',a.id):p.error('ID must be a safe lowercase slug')
 if not 1<=a.seconds<=60:p.error('This bounded template supports 1–60 seconds')
 w,h,fps=PRESETS[a.format];total=round(a.seconds*fps);count=1 if a.single_scene else 6
 if total%count:p.error('Duration must divide into whole scene frames')
 jobdir=ROOT/('production/jobs' if a.production_template_job else 'tests/production-jobs')/a.id
 if jobdir.exists():p.error('Refusing to overwrite existing job')
 asset=None
 if a.image:
  asset=pathlib.Path(a.image).resolve()
  if not asset.is_relative_to(ROOT) or asset.is_relative_to(ROOT/'reference') or not asset.is_file() or asset.suffix.lower() not in {'.png','.jpg','.jpeg'}:p.error('Image must be a cleared workspace PNG/JPEG outside reference originals')
 jobdir.mkdir(parents=True)
 for d in ['source','timeline','assets','renders','qa','delivery','openfilm','remotion']:(jobdir/d).mkdir()
 scene_frames=total//count;scenes=[{'id':f'scene-{i+1:02d}','title':TITLES[i],'label':f'{i+1:02d} / '+['FORM','RHYTHM','DIRECTION','SPACE','STRUCTURE','RESOLVE'][i],'description':BODY[i],'variant':i,'from':i*scene_frames,'durationInFrames':scene_frames} for i in range(count)]
 radius=max(2,min(round(fps*.4),scene_frames//3))
 boundaries=[{'id':f'original-{FAMILIES[i]}-v1','from_scene':scenes[i]['id'],'to_scene':scenes[i+1]['id'],'family':FAMILIES[i],'source_mechanism':'Original target implementation; source atlas names are discovery candidates only','narrative_purpose':PURPOSE[i],'visual_anchor':'shared centre, palette and baseline','start_frame':(i+1)*scene_frames-radius,'commit_frame':(i+1)*scene_frames,'end_frame':(i+1)*scene_frames+radius,'engine':a.engine,'runtime':'absolute frame/fps','qa':'NOT_TESTED'} for i in range(count-1)]
 config={'schema_version':1,'id':a.id,'intent':'NEUTRAL_TECHNICAL_TEST_NOT_CLIENT_DELIVERY','engine':a.engine,'width':w,'height':h,'fps':fps,'durationInFrames':total,'duration_seconds':total/fps,'preset':a.format,'clock':'absolute frame/fps','seed':0,'audio':'none; no client script authorized','scenes':scenes,'boundaries':boundaries,'verification':'NOT_TESTED','asset_policy':'original geometry and system fonts; no source video, copied brand, licensed font binary or unresolved S13 code'};dump(jobdir/'job.json',config)
 dump(jobdir/'source/central-discovery.json',resolve(['S12','S13','S15']));dump(jobdir/'source/source-gate.json',{'selected_sources':[],'discovery_only':True,'curated_read_required_before_new_named_source_reuse':True,'license_status':'ORIGINAL_TARGET_CODE; system font binaries not bundled','prior_source_adapter_scope':'Existing 12s fixture preserved separately, not claimed as new template runtime'})
 dump(jobdir/'timeline/SCENE_GRAPH.json',{'nodes':scenes,'edges':boundaries});dump(jobdir/'timeline/SCENE_TRANSITION_MATRIX.json',{'fps':fps,'boundaries':boundaries,'reviewed_families':FAMILIES,'qa':'NOT_TESTED'})
 asset_name='original-image'+asset.suffix.lower() if asset else None
 if asset:
  shutil.copyfile(asset,jobdir/'assets'/asset_name);(jobdir/'openfilm/assets').mkdir();shutil.copyfile(asset,jobdir/'openfilm/assets'/asset_name)
 dump(jobdir/'assets/manifest.json',{'assets':[] if not asset else [{'path':asset_name,'source':str(asset),'sha256':hashlib.sha256(asset.read_bytes()).hexdigest(),'rights':'Caller-cleared target asset; no automatic third-party rights inference'}],'fonts':['Arial system-installed; not redistributed'],'source_media':[]})
 dump(jobdir/'delivery/record.json',{'status':'NOT_TESTED','job':a.id,'created_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'public_release':False})
 for f in ['Scene.tsx','motion.mjs']:shutil.copyfile(TEMPLATE/f,jobdir/'remotion'/f)
 def jsx(value):return '{'+json.dumps(value)+'}'
 nodes='\n'.join('    <Scene name="'+s['id']+'" from='+jsx(s['from'])+' durationInFrames='+jsx(s['durationInFrames'])+' premountFor='+jsx(fps)+' variant='+jsx(s['variant'])+' label='+jsx(s['label'])+' description='+jsx(s['description'])+(' image='+jsx(asset_name) if asset_name else '')+'>'+jsx(s['title'])+'</Scene>' for s in scenes)
 root="""import React from 'react';
import {AbsoluteFill,Composition,registerRoot,useCurrentFrame} from 'remotion';
import {Scene} from './Scene';import {transitionAt,transitionSvg} from './motion.mjs';
const timeline=TIMELINE;
export const Film=()=>{const frame=useCurrentFrame();return <AbsoluteFill style={{background:'#142e32'}}>NODES
<AbsoluteFill style={{pointerEvents:'none'}} dangerouslySetInnerHTML={{__html:transitionSvg(transitionAt(frame,timeline))}}/>
</AbsoluteFill>};
const Root=()=> <Composition id="ProductionJob" component={Film} width={WIDTH} height={HEIGHT} fps={FPS} durationInFrames={FRAMES}/>;
registerRoot(Root);
""".replace('TIMELINE',json.dumps({'boundaries':boundaries})).replace('NODES',nodes).replace('WIDTH',str(w)).replace('HEIGHT',str(h)).replace('FPS',str(fps)).replace('FRAMES',str(total))
 (jobdir/'remotion/Root.tsx').write_text(root,encoding='utf8')
 shutil.copyfile(TEMPLATE/'motion.mjs',jobdir/'openfilm/motion.mjs')
 import html
 iframe=[]
 for s in scenes:
  prefix='<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#142e32;color:#cce0d0;font-family:Arial}*{box-sizing:border-box}.border{position:absolute;inset:5.5%;border:1px solid #43605e}h1{margin:0;position:absolute;left:9%;top:31%;width:47%;font-weight:600;font-size:6.667vw;line-height:.96;letter-spacing:-.26vw;white-space:pre-line}.label{position:absolute;left:9%;top:11%;font-size:1.354vw;letter-spacing:.208vw}.body{position:absolute;left:9%;top:65%;width:44%;font-size:1.667vw;line-height:1.4;color:#ced7cf}.identity{position:absolute;left:9%;bottom:9%;font-size:1.25vw;letter-spacing:.104vw}.shape{position:absolute;width:43%;height:71%;right:7%;top:16%}@media (orientation:portrait){h1{top:23%;width:82%;font-size:9.537vw;letter-spacing:-.463vw}.label{font-size:2.407vw}.body{top:47%;width:82%;font-size:2.963vw}.shape{width:64%;height:33%;right:18%;top:55%}.identity{font-size:2.222vw}}</style></head><body><div class="border"></div>'
  content=f'<div class="label">{html.escape(s["label"])}</div><h1>{html.escape(s["title"])}</h1><div class="body">{html.escape(s["description"])}</div><div class="shape"></div><div class="identity">FIELD / MOTION STUDIES</div>'
  script=f'''<script type="module">import {{geometry,palette,ease}} from './motion.mjs';document.body.style.color=palette[{s['variant']}];window.film={{width:{w},height:{h},duration:{scene_frames/fps},frame(t){{const f=Math.round(t*{fps});document.querySelector('.shape').innerHTML=geometry({s['variant']},f,{fps});document.querySelector('h1').style.translate='0 '+((1-ease(f/({fps}*.7)))*{16*w/1920})+'px';}}}};</script></body></html>'''
  if asset:
   content=content.replace('<div class="shape"></div>',f'<div class="shape"><img src="assets/{asset_name}" style="width:100%;height:100%;object-fit:contain"></div>')
   script=script.replace("document.querySelector('.shape').innerHTML=geometry("+str(s['variant'])+",f,"+str(fps)+");",'')
   script=script.replace('frame(t){','ready:Promise.all([...document.images].map(i=>i.decode())),frame(t){')
  (jobdir/'openfilm'/f'{s["id"]}.html').write_text(prefix+content+script,encoding='utf8');iframe.append(f'<iframe id="{s["id"]}" src="{s["id"]}.html#t=0,{scene_frames/fps}" at="{s["from"]/fps}"></iframe>')
 overlay=f'''<!doctype html><html><body style="margin:0;background:transparent"><div id="cover" style="position:absolute;inset:0"></div><script type="module">import {{transitionAt,transitionSvg}} from './motion.mjs';const job={json.dumps(config)};window.film={{width:{w},height:{h},duration:{total/fps},frame(t){{document.querySelector('#cover').innerHTML=transitionSvg(transitionAt(Math.round(t*{fps}),job));}}}};</script></body></html>'''
 (jobdir/'openfilm/transition.html').write_text(overlay,encoding='utf8');(jobdir/'openfilm/film.html').write_text(f'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width={w},height={h}"></head><body><section><iframe id="transition-director" src="transition.html#t=0,{total/fps}" at="0"></iframe></section><section>'+''.join(iframe)+'</section></body></html>',encoding='utf8')
 dump(jobdir/'source/template-lock.json',{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in TEMPLATE.iterdir() if p.is_file()});print(str(jobdir))
if __name__=='__main__':main()
