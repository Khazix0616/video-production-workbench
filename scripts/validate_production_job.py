"""Validate editorial timing and declared source/asset gates before rendering."""
import hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
def validate(job):
 job=pathlib.Path(job).resolve();assert job.is_relative_to(ROOT),'Job outside workspace'
 cfg=json.loads((job/'job.json').read_text('utf8'));gate=json.loads((job/'source/source-gate.json').read_text('utf8'));graph=json.loads((job/'timeline/SCENE_GRAPH.json').read_text('utf8'));matrix=json.loads((job/'timeline/SCENE_TRANSITION_MATRIX.json').read_text('utf8'))
 validate_config(cfg)
 assert graph['nodes']==cfg['scenes'],'Scene graph differs from authored job'
 for a,b in zip(cfg['boundaries'],matrix['boundaries']):
  for field in ['id','family','start_frame','commit_frame','end_frame','narrative_purpose','visual_anchor']:assert a[field]==b[field],f'Boundary matrix mismatch: {field}'
 assert len(matrix['boundaries'])==len(cfg['boundaries'])
 assert not gate.get('selected_sources') or (gate.get('curated_read_status')=='PASS' and gate.get('license_status')=='PASS'),'Selected source gate not closed'
 assets=json.loads((job/'assets/manifest.json').read_text('utf8'))
 for asset in assets['assets']:
  path=(job/'assets'/asset['path']).resolve();assert path.is_relative_to(job/'assets') and path.is_file(),'Missing/escaping asset'
  assert hashlib.sha256(path.read_bytes()).hexdigest()==asset['sha256'],'Asset changed after registration'
 return {'status':'PASS','job':cfg['id'],'scenes':len(cfg['scenes']),'boundaries':len(cfg['boundaries']),'scope':'Timing, editorial purpose, scene/matrix coherence and declared source/asset gates; visual/native code review is separate'}
def validate_config(cfg):
 assert cfg['engine'] in {'remotion','openfilm'}
 assert cfg['fps']>0 and cfg['durationInFrames']>0
 end=0;ids=set()
 for scene in cfg['scenes']:
  assert scene['id'] not in ids and scene['from']==end and scene['durationInFrames']>0,'Scene gap/overlap/duplicate ID'
  ids.add(scene['id']);end+=scene['durationInFrames']
 assert end==cfg['durationInFrames'],'Scene duration mismatch'
 assert len(cfg['boundaries'])==len(cfg['scenes'])-1,'Every scene boundary needs editorial treatment'
 for i,b in enumerate(cfg['boundaries']):
  assert b['from_scene']==cfg['scenes'][i]['id'] and b['to_scene']==cfg['scenes'][i+1]['id']
  assert b['commit_frame']==cfg['scenes'][i+1]['from'],'Commit differs from scene handoff'
  assert 0<=b['start_frame']<b['commit_frame']<b['end_frame']<end
  assert len(b.get('narrative_purpose','').strip())>=20 and len(b.get('visual_anchor','').strip())>=5,'Missing editorial purpose/anchor'
  assert b['family'] in {'rail-cover','iris-cover','split-shutter','hard-cut','diagonal-cover'},'No implemented target adapter for requested family'
