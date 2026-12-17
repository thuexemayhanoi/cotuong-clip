from pathlib import Path
import unittest
from engine import START, load, legal, up, V, ff
from .knowledge import init_profiles, hints, rollback, change
from .store import library
from .selector import rank
from .rules import explain
from .story import screen
from .tablebase import probe


class Strategy(unittest.TestCase):
    def test_profiles_book(self):
        with library(":memory:") as db:
            init_profiles(db)
            self.assertEqual(
                db.execute("SELECT COUNT(DISTINCT name) FROM profiles").fetchone()[0], 16
            )
            db.execute("INSERT INTO openings VALUES(1,'Test')")
            fake = dict(move="h2e2", bestmove="h2e2", before=START, token="test")
            first = change(db, 1, [fake])
            change(db, 1, [dict(fake, move="b2e2", bestmove="b2e2")])
            self.assertEqual(hints(db, START, [], "Xích Long")[0]["move"], "b2e2")
            self.assertEqual(rollback(db, 1), first)
            self.assertEqual(hints(db, START, [], "Xích Long")[0]["move"], "h2e2")
            with self.assertRaises(ValueError):
                change(db, 1, [dict(fake, bestmove="b2e2")])
            with self.assertRaises(ValueError):
                rollback(db, 1)

    def test_cycle_advice(self):
        tags, moves, states = load(Path(__file__).parent / "evidence/control.pgn")
        rows = [
            dict(
                ply=i + 1,
                move=m,
                before=f,
                after=n,
                side=f.split()[1],
                check=ff.gives_check(V, f, [up(m)]),
            )
            for i, (f, m, n) in enumerate(zip(states, moves, states[1:]))
        ]
        r = explain(rows)
        self.assertEqual(r["visits"], [175, 179, 183, 187])
        self.assertIn("20.2", r["advice"]["w"])
        self.assertTrue(r["review"])

    def test_rapid(self):
        tags, moves, f = load(Path(__file__).parent / "evidence/first.pgn")
        self.assertEqual(len(moves), 276)
        for ply in [68, 74, 78, 88]:
            self.assertEqual(legal(f[ply]), ["f3f0"])
        for ply in [45, 46]:
            self.assertEqual(screen(f[ply - 1], moves[ply - 1]), "e6")
        self.assertEqual(len({f[i].split()[0] for i in [68, 74, 78, 88]}), 3)

    def test_no_false_proof(self):
        self.assertIsNone(probe(dict(wins={}), START))
        self.assertIsNone(probe(dict(wins={}), START, ["h2e2"]))
        self.assertIsNone(rank(["no-such-folder"])["selected"])
