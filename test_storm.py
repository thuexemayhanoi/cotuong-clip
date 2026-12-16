"""Acceptance checks for the second cut, after export."""
from storm import *
import wave
def validate():
 d=json.load(open('out/NhatTot.json'))
 assert [int(tag) for tag,a,b,m in d['events'] if m and ':' not in tag]==list(range(1,153))
 end=288
 branches=set()
 for tag,a,b,m in d['events']:
  assert end==a and b>a
  end=b
  if ':' in tag:
   k,moves=tag.split(':');branches.add(k)
   f=R[int(k)]['fen']
   for move in moves.split(','):f=step(f,move)
   assert f==position(tag)['fen']
 assert not legal(R[-1]['fen']) and not legal(position('148:f2e1,c3c0,e1d0,c0d0')['fen'])
 assert len(branches)==8
 prev=0
 for tag,s,a,b in d['subs']:
  assert prev<=a<b<=end and s.strip() and b-a>=18
  prev=b
 assert end==wave.open('cache/storm.wav').getnframes()//800
 print(end,len(d['subs']),len(branches),flush=True)
 path='out/Van02.mp4'
 v,a=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_streams',path]))['streams']
 assert int(v['nb_frames'])==end and v['avg_frame_rate']=='30/1'
 assert (v['width'],v['height'])==(1920,1080) and abs(float(a['duration'])-end/30)<.08
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',path,'-f','null','-'],check=True)
 print('PASS',flush=True)
if __name__=='__main__':validate()
