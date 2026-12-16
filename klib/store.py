"""18 bảng DRAFT và 3 bảng phụ. Hai cơ sở dữ liệu tách theo phạm vi quyền."""
from pathlib import Path
from contextlib import contextmanager
import csv,json,re,sqlite3
from engine import START,V,ff,up,step,load
from . import OUT
from .sources import SRC
from .uci import key

DDL="""
CREATE TABLE sources(id TEXT PRIMARY KEY,title TEXT,url TEXT,status TEXT CHECK(status IN ('USE','BLOCKED','REVIEW')),scope TEXT);
CREATE TABLE games(id TEXT PRIMARY KEY,start TEXT,moves TEXT,meta TEXT,kind TEXT);
CREATE TABLE positions(id TEXT PRIMARY KEY,layout TEXT,side TEXT,UNIQUE(layout,side));
CREATE TABLE plies(game TEXT REFERENCES games,id INTEGER,position TEXT REFERENCES positions,fen TEXT,move TEXT,PRIMARY KEY(game,id));
CREATE TABLE openings(id INTEGER PRIMARY KEY,name TEXT);
CREATE TABLE tactics(id INTEGER PRIMARY KEY,fen TEXT,label TEXT,proof TEXT,source TEXT REFERENCES sources);
CREATE TABLE endings(id INTEGER PRIMARY KEY,fen TEXT,label TEXT,proof TEXT,source TEXT REFERENCES sources);
CREATE TABLE mates(id INTEGER PRIMARY KEY,fen TEXT,label TEXT,proof TEXT,source TEXT REFERENCES sources);
CREATE TABLE searches(id TEXT PRIMARY KEY,game TEXT REFERENCES games,ply INTEGER,bestmove TEXT,detail TEXT);
CREATE TABLE variations(search TEXT REFERENCES searches,rank INTEGER,line TEXT,PRIMARY KEY(search,rank));
CREATE TABLE profiles(id TEXT PRIMARY KEY,name TEXT,config TEXT);
CREATE TABLE repertoires(profile TEXT REFERENCES profiles,opening INTEGER REFERENCES openings,weight REAL,PRIMARY KEY(profile,opening));
CREATE TABLE matches(game TEXT REFERENCES games,red TEXT REFERENCES profiles,black TEXT REFERENCES profiles,result TEXT,seal TEXT PRIMARY KEY);
CREATE TABLE rulings(seal TEXT REFERENCES matches,reason TEXT,rankable INTEGER);
CREATE TABLE learning(id INTEGER PRIMARY KEY,seal TEXT REFERENCES matches,profile TEXT REFERENCES profiles,insight TEXT);
CREATE TABLE commentary(game TEXT REFERENCES games,ply INTEGER,script TEXT,source TEXT REFERENCES sources);
CREATE TABLE benchmarks(id INTEGER PRIMARY KEY,mode TEXT,metrics TEXT);
CREATE TABLE qa(id INTEGER PRIMARY KEY,stage TEXT,outcome TEXT);
CREATE TABLE game_sources(game TEXT REFERENCES games,source TEXT REFERENCES sources,PRIMARY KEY(game,source));
CREATE TABLE book_versions(id INTEGER PRIMARY KEY,opening INTEGER REFERENCES openings,parent INTEGER REFERENCES book_versions,moves TEXT,proof TEXT,active INTEGER DEFAULT 1);
CREATE UNIQUE INDEX current_line ON book_versions(opening) WHERE active=1;
CREATE TABLE imports(id INTEGER PRIMARY KEY,game TEXT REFERENCES games,source TEXT REFERENCES sources,created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TRIGGER immutable_game BEFORE UPDATE ON games BEGIN SELECT RAISE(ABORT,'immutable'); END;
CREATE TRIGGER sealed BEFORE UPDATE ON matches BEGIN SELECT RAISE(ABORT,'immutable'); END;
"""
def migrate(db):
    db.execute('PRAGMA foreign_keys=ON')
    v=db.execute('pragma user_version').fetchone()[0]
    if v==0:db.executescript('BEGIN;'+DDL+'PRAGMA user_version=1;COMMIT;')
    elif v!=1:raise ValueError('Phiên bản khác')

@contextmanager
def library(path=None,review=False):
    target=path if path else OUT/('review.sqlite' if review else 'knowledge.sqlite')
    db=sqlite3.connect(target)
    try:
        migrate(db)
        db.execute('CREATE TABLE IF NOT EXISTS _scope (label TEXT PRIMARY KEY)')
        scope='review' if review else 'USE'
        record=db.execute('SELECT label FROM _scope').fetchone()
        if record and record[0]!=scope:raise PermissionError('Không được đổi mục đích kho')
        db.execute('INSERT OR IGNORE INTO _scope VALUES(?)',(scope,))
        db.executemany('INSERT OR IGNORE INTO sources VALUES (?,?,?,?,?)',[s for s in SRC if review or s[3]=='USE'])
        db.commit()
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:db.close()

def check(db):
    if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok' or db.execute('PRAGMA foreign_key_check').fetchall():
        raise ValueError('Lỗi toàn vẹn')

def backup(db,path):
    if Path(path).exists():raise FileExistsError(path)
    db.commit()
    dst=sqlite3.connect(path)
    try:
        db.backup(dst)
        check(dst)
    finally:dst.close()

def restore(src,dest):
    db=sqlite3.connect(Path(src).resolve().as_uri()+'?mode=ro',uri=True)
    try:check(db);backup(db,dest)
    finally:db.close()

def canonical(fen):
    parts=fen.split()
    if len(parts)!=6 or parts[1] not in ('w','b') or not re.fullmatch('[rnbakcpRNBAKCP1-9/]+',parts[0]) or ff.validate_fen(fen,V)!=1:
        raise ValueError('FEN không hợp lệ')
    return ff.get_fen(V,fen,[])

def normalize(moves):
    if isinstance(moves,str):moves=moves.split()
    out=[]
    for m in moves:
        m=m.lower().replace('-','')
        if not re.fullmatch('[a-i][0-9][a-i][0-9]',m):raise ValueError(m)
        out.append(m)
    return out

def put(db,source,moves,start=START,meta=None,kind='game'):
    allowed=db.execute('SELECT status FROM sources WHERE id=?',(source,)).fetchone()
    if not allowed or allowed[0]=='BLOCKED':raise PermissionError(source)
    if allowed[0]!='USE' and db.execute('SELECT label FROM _scope').fetchone()[0]!='review':
        raise PermissionError(source)
    start=canonical(start)
    moves=normalize(moves)
    gid=key([start,moves])
    fen=start
    if not db.in_transaction:db.execute('BEGIN')
    db.execute('SAVEPOINT put_game')
    try:
        new=db.execute('INSERT OR IGNORE INTO games VALUES(?,?,?,?,?)',(gid,start,' '.join(moves),json.dumps(meta or {},ensure_ascii=False),kind)).rowcount
        if new:
            for i,m in enumerate(['']+moves):
                if m:fen=step(fen,m)
                layout,side=fen.split()[:2]
                pos=key([layout,side])
                db.execute('INSERT OR IGNORE INTO positions VALUES(?,?,?)',(pos,layout,side))
                db.execute('INSERT INTO plies VALUES(?,?,?,?,?)',(gid,i,pos,fen,m))
        db.execute('INSERT OR IGNORE INTO game_sources VALUES(?,?)',(gid,source))
        db.execute('INSERT INTO imports(game,source) VALUES(?,?)',(gid,source))
    except BaseException:
        db.execute('ROLLBACK TO put_game')
        raise
    finally:db.execute('RELEASE put_game')
    return gid

def ingest(db,path,source):
    path=Path(path)
    ext=path.suffix.lower()
    if ext=='.pgn':
        tags,moves,fens=load(path)
        rows=[dict(start=fens[0],moves=moves,meta=tags)]
    elif ext=='.json':
        rows=json.loads(path.read_text())
        if isinstance(rows,dict):rows=[rows]
    elif ext=='.csv':
        with path.open() as f:rows=list(csv.DictReader(f))
    elif ext=='.fen':rows=[dict(start=path.read_text().strip(),moves=[])]
    elif ext=='.iccs':rows=[dict(moves=path.read_text())]
    else:raise ValueError('Chỉ nhận PGN ICCS FEN JSON CSV')
    ids=[]
    with db:
        for r in rows:
            meta=r.get('meta',{})
            if isinstance(meta,str):meta=json.loads(meta)
            ids.append(put(db,source,r['moves'],r.get('start',START),meta,r.get('kind','game')))
    return ids

def export(db,gid,path):
    path=Path(path)
    start,moves,meta,kind=db.execute('select start,moves,meta,kind from games where id=?',(gid,)).fetchone()
    row=dict(start=start,moves=moves,meta=meta,kind=kind)
    if path.suffix=='.csv':
        with path.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(row));w.writeheader();w.writerow(row)
    elif path.suffix=='.json':path.write_text(json.dumps(row,ensure_ascii=False))
    elif path.suffix=='.pgn':
        tags=dict(json.loads(meta),FEN=start)
        path.write_text(''.join(f'[{k} "{v}"]\n' for k,v in tags.items())+'\n'+moves+' '+tags.get('Result','*'))
    elif path.suffix=='.fen':path.write_text(start)
    elif path.suffix=='.iccs':path.write_text(moves)
    else:raise ValueError(path.suffix)
