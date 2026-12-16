from engine import *
import arena
from storm import position,R
from mc3 import cues
arena.D.mkdir(exist_ok=True)
print(arena.game(1))
f=load('data/pilot.pgn')[2];print('same',f==load('out/cup/2.pgn')[2])
assert len(f)==153 and not legal(f[-1]) and len(set(tuple(p.split()[:2]) for p in f))==153
u=UCI(True);extra={}
for tag,s in cues():
 if ':' in tag and tag not in extra:extra[tag]=u.eval(position(tag)['fen'],45000)
u.close()
Path('out/branches.json').write_text(json.dumps(extra))
