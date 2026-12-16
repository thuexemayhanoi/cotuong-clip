from voice import *
d=json.load(open('out/pikafish.json'));r=d['positions']
for start,path in [(33,'e7f7 g1g7'),(33,'i6g7 f7e5 g7h9 g1g7'),(33,'f5g7 f7e5 g7f5 g1g7'),(27,'i7i3 g5f7 e9e8 h4h8 e8e7 h2h7')]:
 f=r[start]['fen']
 for m in path.split():
  cap=board(f).get(m[2:]);check=ff.gives_check(V,f,[up(m)]);f=step(f,m)
  r.append(dict(move=m,fen=f,captured=cap,flags=(['check'] if check else [])+([] if legal(f) else ['mate']),red=0))
 print(len(r)-1,r[-1]['flags'],flush=True)
Path('out/study.json').write_text(json.dumps(d))
a=[(int(i),s) for i,s in (l.split('|') for l in Path('data/script.txt').read_text().splitlines())]
speech(a,'DanhTran',target=938)
