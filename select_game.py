from arena import *
table=json.load(open(D/'table.json'))
for g in table:
 rows=json.load(open(D/(str(g['id'])+'.json')))
 g['offers']=sum(a['move'][2:]==b['move'][2:] and not a['capture'] for a,b in zip(rows,rows[1:]))
 g['counter']=sum(bool(a['capture']) and b['check'] for a,b in zip(rows,rows[1:]))
 g['rank']=g['checks']*3+g['captures']+g['offers']+g['counter']*2+int(g['captures']>=20)*5 if not g['repeat'] and g['result']!='*' else -1
best=max(table,key=lambda x:x['rank'])
print(best,flush=True)
(D/'ranking.json').write_text(json.dumps(table,ensure_ascii=False,indent=2))
assert best['rank']>10
analyze(D/(str(best['id'])+'.pgn'),True,45000,'out/AI.json')
