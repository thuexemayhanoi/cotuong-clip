"""ICCS 0..9 outside, Fairy-Stockfish 1..10 inside."""
import re, subprocess, json, hashlib, argparse, time
from functools import lru_cache
from pathlib import Path
import pyffish as ff
V='xiangqi'
START=ff.start_fen(V)
def up(m):return m[0]+str(int(m[1])+1)+m[2]+str(int(m[3])+1)
def down(m):return re.sub(r'\d+',lambda t:str(int(t[0])-1),m)
# Chỉ lưu kết quả thuần của pyffish trên FEN đầy đủ. Không cache quyết
# định trọng tài, lịch sử lặp/đuổi hoặc đánh giá tìm kiếm trong ván.
@lru_cache(maxsize=2048)
def _moves(variant, fen):
 return tuple(down(m) for m in ff.legal_moves(variant,fen,[]))

def legal(fen):
 return list(_moves(V,fen))

def board(fen):
 b={}
 for y,line in enumerate(fen.split()[0].split('/')):
  x=0
  for c in line:
   if c.isdigit():x+=int(c)
   else:b[chr(x+97)+str(9-y)]=c;x+=1
 return b
@lru_cache(maxsize=2048)
def _transition(variant,fen,move):
 return ff.get_fen(variant,fen,[move])

def step(fen,m):
 if m not in legal(fen): raise ValueError(f'Illegal {m} in {fen}')
 return _transition(V,fen,up(m))
def load(path):
 s=Path(path).read_text().strip()
 tags=dict(re.findall(r'\[(\w+)\s+"([^"]*)"\]',s))
 if s.count('/')>=9 and not s.startswith('[') and '/' in s.split()[0]:
  tags['FEN'],_,s=s.partition('\n')
 fen=tags.get('FEN',START)
 if ff.validate_fen(fen,V)!=1:raise ValueError('Invalid FEN')
 s=re.sub(r'\[.*?\]|\{[^}]*\}|;[^\n]*|\d+\.+|1-0|0-1|1/2-1/2|\*',' ',s).lower()
 s=re.sub(r'[\s\-+#?!]','',s)
 if not re.fullmatch('(?:[a-i][0-9][a-i][0-9])*',s):raise ValueError('Use ICCS mainline')
 moves=re.findall('....',s)
 fens=[fen]
 for m in moves:fens.append(step(fens[-1],m))
 return tags,moves,fens
class UCI:
 def __init__(self,pika):
  self.pika=pika
  exe=Path('cache/pika/Pikafish-Linux-x86-64-universal' if pika else 'cache/fairy').resolve()
  self.proc=subprocess.Popen([str(exe)],cwd=exe.parent,stdin=-1,stdout=-1,text=True)
  self.send('uci');self.until('uciok')
  if not pika:self.send('setoption name UCI_Variant value xiangqi')
  self.send('setoption name MultiPV value 3')
  self.send('setoption name Threads value 1')
  self.send('isready');self.until('readyok')
 def send(self,s):print(s,file=self.proc.stdin,flush=True)
 def until(self,key):
  lines=[]
  for l in self.proc.stdout:
   if l.startswith(key):return lines
   lines.append(l)
  raise RuntimeError(lines[-4:])
 def eval(self,fen,n):
  k=hashlib.sha256(f'{self.pika}/{n}/{fen}/v1'.encode()).hexdigest()
  p=Path('cache/'+k+'.json')
  if p.exists():return json.loads(p.read_text())
  if not legal(fen):return []
  self.send('ucinewgame');self.send('position fen '+fen);self.send('go nodes '+str(n))
  pv={}
  for line in self.until('bestmove'):
   if ' pv ' not in line or ' score ' not in line:continue
   a=line.split()
   i=a.index('score');typ,val=a[i+1],int(a[i+2])
   pv[int(a[a.index('multipv')+1])]=dict(depth=int(a[2]),type=typ,value=val,line=[m if self.pika else down(m) for m in a[a.index('pv')+1:][:10]])
  for item in pv.values():
   pos=fen
   for m in item['line']:pos=step(pos,m)
  res=[pv[i] for i in sorted(pv)]
  if not res:raise ValueError('No engine result')
  p.write_text(json.dumps(res))
  return res
 def close(self):self.send('quit');self.proc.wait(timeout=10)
def score(p):
 return p['value'] if p['type']=='cp' else (1 if p['value']>0 else -1)*(30000-abs(p['value']))
def analyze(path,pika,n,dst):
 t=time.monotonic();tags,moves,fens=load(path);engine=UCI(pika);rows=[]
 try:
  for i,f in enumerate(fens):
   pv=engine.eval(f,n);m=moves[i-1] if i else ''
   sign=1 if f.split()[1]=='w' else -1
   val=(score(pv[0]) if pv else -30000)*sign
   flags=[];cap=None;drop=None
   if i:
    pre=fens[i-1];cap=board(pre).get(m[2:])
    before=rows[-1]['pv'];drop=max(0,sign*(val-rows[-1]['red']))
    if cap:flags.append('capture')
    if ff.gives_check(V,pre,[up(m)]):flags.append('check')
    if not pv:flags.append('mate' if 'check' in flags else 'stalemate')
    if drop>=120:flags.append('mistake?')
    if len(before)>1 and before[0]['line'][0]==m and score(before[0])-score(before[1])>90:flags.append('only strong move?')
    if board(pre)[m[:2]].lower() in 'rcn' and any(x[2:]==m[2:] for x in legal(f)):
     flags.append('sacrifice?')
     if i<len(moves) and moves[i][2:]==m[2:]:flags.append('trap?')
   rows.append(dict(ply=i,fen=f,move=m,captured=cap,red=val,loss=drop,flags=flags,pv=pv))
   print(i,m,val,','.join(flags),' '.join(pv[0]['line'][:5]) if pv else '',flush=True)
 finally:engine.close()
 Path(dst).write_text(json.dumps(dict(meta=tags,engine='Pikafish 2026-09-06' if pika else 'Fairy-Stockfish 14',nodes=n,seconds=time.monotonic()-t,positions=rows),ensure_ascii=False,indent=2))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('game',nargs='?',default='data/game.pgn');a.add_argument('--pika',action='store_true');a.add_argument('--nodes',type=int,default=250000);a.add_argument('--out',default='out/analysis.json')
 c=a.parse_args();analyze(c.game,c.pika,c.nodes,c.out)
