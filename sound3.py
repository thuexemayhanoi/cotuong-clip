from jade import *
from mc3 import cues,wav
from scipy import signal
from scipy.io import wavfile
from collections import defaultdict
R=json.load(open('out/AI.json'))['positions']
assert [a['fen'] for a in R]==load('data/pilot.pgn')[2]
key='Van02-V3'
rate=24000
rng2=np.random.default_rng(711)
def timeline():
 voice=defaultdict(list)
 for tag,s in cues():voice[tag].append(s)
 clips=[];events=[];subs=[];cursor=0
 def cue(tag,animate=True):
  nonlocal cursor
  start=cursor
  idx=int(tag.split(':')[0])
  cursor+=15 if animate else 16
  for idxs,s in enumerate(voice[tag]):
   if tag=="0" and idxs==2:cursor=240
   sr,x=wavfile.read(wav(s));assert sr==48000
   x=signal.resample_poly(x.astype(np.float32)/32768,1,2)
   x=signal.sosfilt(signal.butter(2,65,'highpass',fs=rate,output='sos'),x)
   x=np.tanh(x*.116/max(np.std(x),.003))*.89
   clips.append((cursor*800,x))
   n=round(len(x)/800)
   words=s.split()
   chunks=[]
   while len(' '.join(words))>70:
    size=len(' '.join(words))
    target=size/math.ceil(size/70)
    stop=min((k for k in range(1,len(words)) if len(' '.join(words[:k]))<=70 and len(' '.join(words[k:]))>=23),key=lambda k:abs(len(' '.join(words[:k]))-target)-(10 if words[k-1][-1] in '.,?!' else 0))
    chunks.append(' '.join(words[:stop]));words=words[stop:]
   chunks.append(' '.join(words))
   mid=[0]
   if len(chunks)>1:
    for j in range(1,len(chunks)):
     a=round(n*sum(len(v) for v in chunks[:j])/sum(map(len,chunks)))
     mid.append(min(range(max(mid[-1]+18,a-7),min(n-17,a+8)),key=lambda f:np.mean(abs(x[f*800:f*800+720]))))
   mid.append(n)
   for l,txt in enumerate(chunks):subs.append([tag,txt,cursor+mid[l],cursor+mid[l+1]])
   cursor+=n+(12 if s.endswith('?') else 5)
  if not voice[tag]:cursor=start+(75 if idx in (150,151) else 30)
  if tag in ['64','148']:cursor+=90 if idx==64 else 143
  if tag=='152':cursor+=56
  if tag=='0':cursor=max(600,cursor)
  events.append([tag,start,cursor,animate])
 cue('0',False)
 for i in range(1,153):
  cue(str(i))
  branch=[k for k in list(voice) if k.startswith(str(i)+':')]
  if branch:
   for tag in branch:cue(tag)
   events.append([str(i),cursor,cursor+34,False]);cursor+=34
 print('Seconds',cursor/30,'Speech',sum(len(x) for _,x in clips)/rate,flush=True)
 assert 900<=cursor/30<=1200
 Path('out/'+key+'.json').write_text(json.dumps(dict(events=events,subs=subs),ensure_ascii=False))
 def stamp(f):return time.strftime('%H:%M:%S',time.gmtime(f//30))+',%03d'%round(f%30*1000/30)
 Path('out/'+key+'.srt').write_text(''.join(f'{j+1}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n' for j,(_,s,a,b) in enumerate(subs)))
 mix=np.zeros(cursor*800,np.float32)
 def add(t,x):
  a=int(t*rate);n=min(len(mix)-a,len(x))
  if n>0:mix[a:a+n]+=x[:n]
 duck=np.ones(cursor,np.float32)
 for a,x in clips:duck[a//800:a//800+len(x)//800+1]=.36
 for t in [.67,1.84]:
  z=np.arange(rate*6)/rate
  noise=rng2.normal(size=len(z))
  rumble=signal.sosfilt(signal.butter(3,130,fs=rate,output='sos'),noise)
  add(t,(rumble*1.38*np.exp(-z*.78)+noise*.093*np.exp(-z*16))*(.7+.3*np.cos(z*9)))
 def drum(t,vol):
  z=np.arange(rate)/rate
  add(t,vol*(np.sin(6.283*(65*z-11*z*z)+7*(1-np.exp(-40*z)))+.25*np.sin(808*z))*np.exp(-6*z))
 for j in range(int(cursor/30/1.36)):
  t=j*1.36
  z=np.arange(3*rate)/rate;f=[146.83,220,293.66,329.63,392,440,587.33][[0,2,3,4,1,0,2,1,0,1,4,3,2,5,4,2][j%16]]
  if j%7!=3:
   add(t,.012*(np.sin(6.283*f*z+0.04*np.sin(z*22))+.46*np.sin(12.57*f*z)+.28*np.sin(18.89*f*z))*np.exp(-1.45*z)*(1-np.exp(-65*z)))
  if j%4==0:drum(t,.035)
  if j%8==0:
   z=np.arange(rate*11)/rate;add(t,.009*(np.sin(461.3*z)+.7*np.sin(691.9*z))*np.sin(z*np.pi/11)**2)
 for tag,a,b,anim in events:
  if not anim:continue
  t=(a+14)/30;z=np.arange(9600)/rate;row=position(tag)
  freq=470 if row['captured'] else 710
  add(t,(.125*np.sin(6.283*freq*z)+.071*rng2.normal(size=len(z)))*np.exp(-40*z))
  if 'check' in row['flags']:drum(t,.22)
  if 'mate' in row['flags']:drum(t+.35,.24)
  if row['captured']:add(t,.08*rng2.normal(size=len(z))*np.exp(-18*z))
  if 'check' in row['flags']:
   for p in range(3):drum(t+.22+p*.24,.12)
  if 'mate' in row['flags']:
   for p,freq in enumerate([220,330,440,660,880]):
    zz=np.arange(2*rate)/rate;add(t+p*.21,.08*np.sin(6.283*freq*zz)*np.exp(-2*zz))
 wind=signal.sosfilt(signal.butter(2,480,fs=rate,output='sos'),rng2.normal(size=rate*18))
 add(0,.05*wind*np.linspace(1,0,len(wind)))
 mix*=np.repeat(np.convolve(duck,np.ones(9)/9,'same'),800)*1.65
 for a,x in clips:mix[a:a+len(x)]+=x
 mix[-48000:]*=np.linspace(1,0,48000)
 wavfile.write('cache/v3.wav',rate,np.int16(31500*np.tanh(mix*1.15)))
def position(tag):
 k,*branch=tag.split(':');row=R[int(k)]
 if not branch:return row
 f=row['fen']
 for m in branch[0].split(','):
  cap=board(f).get(m[2:]);chk=ff.gives_check(V,f,[up(m)]);f=step(f,m)
 return dict(move=m,captured=cap,fen=f,flags=(['check'] if chk else [])+(['mate'] if not legal(f) else []))
if __name__=='__main__':timeline()
