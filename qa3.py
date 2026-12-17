from v3 import *
from master import scan
p='out/NhatTot-V3.mp4'
v,a=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_streams',p]))['streams']
assert v['color_space']=='bt709' and v['codec_name']=='h264' and int(v['nb_frames'])==T['events'][-1][2] and v['avg_frame_rate']=='30/1'
assert abs(float(v['duration'])-float(a['duration']))<.08 and a['sample_rate']=='48000' and a['codec_name']=='aac'
assert [int(t) for t,l,r,m in T['events'] if ':' not in t and m]==list(range(1,153))
assert load('data/pilot.pgn')[2]==load('out/cup/2.pgn')[2]
assert not legal(R[-1]['fen']) and 'mate' in R[-1]['flags']
for j,(k,x,y,m) in enumerate(T['events']):
 if ':' in k:
  position(k)
  if ':' not in T['events'][j+1][0]:assert T['events'][j+1][0]==k.split(':')[0] and not T['events'][j+1][3]
s=T['subs'];assert all(b[2]>=a[3] for a,b in zip(s,s[1:]))
summary=dict(frames=v['nb_frames'],duration=v['duration'],subs=len(s),speech=sum(y-x for _,_,x,y in s)/30,gap=max(b[2]-a[3] for a,b in zip(s,s[1:]))/30,levels=scan(p))
print(summary,flush=True);Path('out/qa3.json').write_text(json.dumps(summary,indent=2))
assert float(summary['levels']['input_tp'])<=-1
