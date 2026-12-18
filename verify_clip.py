"""Verify original clip identity and inspect the complete decoded timeline."""
from adapter import *
import fractions,statistics
def verify(core,assets,query,ffprobe):
 item=bind(core,assets,query)
 if not item['file'].endswith('.mp4'):raise ValueError('Choose a dynamic light field or a combined clip')
 data=json.loads(run(ffprobe,'-v','error','-show_entries','stream=index,codec_type,width,height,r_frame_rate,color_space,color_primaries,color_transfer,color_range,pix_fmt,codec_name:frame=best_effort_timestamp_time','-of','json',item['file']))
 if len(data['streams'])!=1:raise ValueError('Expected a silent video component')
 stream=data['streams'][0];pts=[float(f['best_effort_timestamp_time']) for f in data['frames']]
 if stream['codec_name']!='h264' or stream['color_space']!='bt709' or (stream['width'],stream['height'])!=(1920,1080) or fractions.Fraction(stream['r_frame_rate'])!=60:raise ValueError('Unexpected output format')
 if (stream.get('color_primaries'),stream.get('color_transfer'),stream.get('color_range'),stream.get('pix_fmt'))!=('bt709','bt709','tv','yuv420p'):raise ValueError('Unexpected color pipeline')
 if len(pts)!=240 or max(abs(t-i/60) for i,t in enumerate(pts))>0.000001:raise ValueError('Unexpected presentation timeline')
 return dict(example=item['example'],sha256=item['hash'],commit=item['core'],frames=len(pts),first_pts=pts[0],last_pts=pts[-1],stream=stream,playback='requires target playback review')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('assets',type=Path);p.add_argument('query');p.add_argument('--ffprobe',default='ffprobe')
 a=p.parse_args();print(json.dumps(verify(a.core,a.assets,a.query,a.ffprobe),indent=2))
