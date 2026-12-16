import sys,wave,json,subprocess
from pathlib import Path
from engine import *
def qa(key):
 p='out/'+key
 d=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',p+'.mp4']))
 v,a=d['streams']
 assert (v['width'],v['height'])==((1080,1920) if key=='Shorts' else (1920,1080))
 assert v['avg_frame_rate']=='30/1' and abs(float(v['duration'])-float(a['duration']))<.1
 tl=json.load(open(p+'.json'));last=0
 for _,s,x,y in tl:assert last<=x<y<=int(v['nb_frames']) and s;last=y
 assert int(v['nb_frames'])-last<15
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',p+'.mp4','-f','null','-'],check=True)
 print(key,v['nb_frames'],a['duration'],len(tl),'PASS')
if __name__=='__main__':
 for p in Path('out/cup').glob('*.pgn'):
  tags,m,f=load(p);assert len(m)==len(json.load(open(p.with_suffix('.json'))))
  assert not legal(f[-1]) or ff.is_optional_game_end(V,START,list(map(up,m)))[0]
 for k in sys.argv[1:]:qa(k)
