from engine import *
from concurrent.futures import ProcessPoolExecutor
import os
D=Path('out/cup')
def game(k):
 cfg=json.load(open('arena.json'))
 names=cfg['players'][::1 if k%2==0 else -1]
 bots=[]
 for name in names:
  c=cfg[name];u=UCI(c['pika']);bots.append(u)
  for key,value in [('Threads',c['threads']),('MultiPV',1),('Skill Level',c['skill'])]:u.send(f'setoption name {key} value {value}')
 ms=[];rows=[];f=START;seen=set();repeat=0;result='*'
 for i in range(300):
  key=tuple(f.split()[:2]);repeat+=int(key in seen);seen.add(key)
  hist=list(map(up,ms))
  end,r=ff.is_optional_game_end(V,START,hist)
  if not legal(f):end,r=True,-1
  if end:
   result='1/2-1/2' if not r else '1-0' if (r<0)==bool(i%2) else '0-1';break
  j=i%2;u=bots[j];c=cfg[names[j]]
  u.send('position startpos moves '+' '.join(ms if u.pika else hist))
  t=time.monotonic();u.send('go '+c['limit'])
  lines=u.until('bestmove');dt=time.monotonic()-t
  a=next(x.split() for x in reversed(lines) if ' pv ' in x)
  move=a[a.index('pv')+1];m=move if u.pika else down(move)
  if i==0:m=cfg['openings'][k//2]
  ix=a.index('score')
  rows.append(dict(before=f,after=step(f,m),nodes=int(a[a.index('nodes')+1]),pv=a[a.index('pv')+1:] if u.pika else [down(x) for x in a[a.index('pv')+1:]],move=m,book=i==0,seconds=dt,depth=int(a[2]),score=a[ix+1:ix+3],capture=board(f).get(m[2:]),check=ff.gives_check(V,f,[up(m)])))
  f=step(f,m);ms.append(m)
 for u in bots:u.close()
 base=D/str(k+1)
 base.with_suffix('.pgn').write_text(f'[Event "AI vs AI"]\n[Red "{names[0]}"]\n[Black "{names[1]}"]\n[Result "{result}"]\n'+' '.join(ms)+' '+result)
 base.with_suffix('.json').write_text(json.dumps(rows))
 return dict(id=k+1,red=names[0],black=names[1],result=result,plies=len(ms),repeat=repeat,checks=sum(x['check'] for x in rows),captures=sum(bool(x['capture']) for x in rows))
if __name__=='__main__':
 D.mkdir(parents=True,exist_ok=True)
 with ProcessPoolExecutor(4) as pool:
  scores=list(pool.map(game,range(2*len(json.load(open('arena.json'))['openings']))))
 print(scores);(D/'table.json').write_text(json.dumps(scores))
