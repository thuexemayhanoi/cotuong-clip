"""Kiểm nước đi và tạo plan TTS cho ba bài khai cuộc."""
import json
from pathlib import Path
from engine import START, step, board, legal, ff, V, up
from klib.namegate import pre, require_clean
ROOT=Path('out/opening')
SRC=Path(__file__).with_name('plans.json')
def prepare():
    ROOT.mkdir(parents=True,exist_ok=True)
    for p in json.loads(SRC.read_text()):
        f=START; hist=[f]; scenes=[]
        for action,tag,marks,text in p['scenes']:
            before=f; m=None
            if action.startswith('@'):
                f=hist[int(action[1:])]
            elif len(action)==4:
                m=action
                assert m in legal(before), (p['id'],m,before)
                f=step(before,m); hist.append(f)
            scenes.append(dict(before=before,after=f,move=m,kind='variation' if m else ('return' if action.startswith('@') else 'pause'),marks=marks.split(),text=text,label=tag,capture=board(before).get(m[2:]) if m else None,check=bool(m and ff.gives_check(V,before,[up(m)]))))
        p['scenes']=scenes; p['episode']=p['id']
        path=ROOT/(p['id']+'.plan.json'); path.write_text(json.dumps(p,ensure_ascii=False,indent=2))
        print(p['id'],pre(path),sum(bool(c['move']) for c in scenes),sum(len(c['text'].split()) for c in scenes))
if __name__=='__main__':prepare()
