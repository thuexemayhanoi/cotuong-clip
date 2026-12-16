from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from engine import START
from .store import put,ingest,export,library,check,backup,restore

class TestStore(unittest.TestCase):
    def test_duplicates_and_transposition(self):
        with library(':memory:') as d:
            gid=put(d,'local','h0g2 h9g7 b0c2')
            self.assertEqual(gid,put(d,'fairy',['H0-G2','h9g7','b0c2']))
            put(d,'local','b0c2 h9g7 h0g2')
            for sql,n in [('games',2),('game_sources',3),('imports',3)]:
                self.assertEqual(d.execute('select count(*) from '+sql).fetchone()[0],n)
            self.assertEqual(d.execute('select count(distinct position) from plies where id=3').fetchone()[0],1)
            check(d)

    def test_reject(self):
        with library(':memory:') as db:
            with self.assertRaises(PermissionError):put(db,'pilot',[])
            with self.assertRaises(ValueError):put(db,'local',[],start='9/9 b')
            with self.assertRaises(ValueError):put(db,'local',['h0g2','e9a0'])
            self.assertEqual(db.execute('select count(*) from games').fetchone()[0],0)

    def test_round_trip(self):
        with TemporaryDirectory(dir='cache/v5') as temp:
            p=Path(temp)
            with library(p/'one') as db:
                for suffix in ['pgn','json','csv','fen','iccs']:
                    gid=put(db,'local','h2e2' if suffix!='fen' else '')
                    file=p/('sample.'+suffix)
                    export(db,gid,file)
                    self.assertEqual([gid],ingest(db,file,'local'))
                backup(db,p/'backup')
            restore(p/'backup',p/'restored')
            with library(p/'restored') as db:
                check(db)
                self.assertEqual(db.execute('select count(*) from games').fetchone()[0],2)
            with self.assertRaises(PermissionError):
                with library(p/'restored',review=True):pass
