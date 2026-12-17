import tempfile, unittest
from pathlib import Path
from engine import up
from .uci import UCI, parse, wire, key, CACHE


class Protocol(unittest.TestCase):
    def test_official(self):
        s = "info depth 18 seldepth 22 multipv 1 score cp 5 upperbound nodes 451234 time 1700 nps 265431 pv h3e3"
        best, pv = parse([s, "bestmove b3e3 ponder h10g8"])
        self.assertEqual(best, "b2e2")
        self.assertEqual(pv[0]["line"], ["h2e2"])
        self.assertEqual(pv[0]["bound"], "upperbound")
        with self.assertRaises(ValueError):
            parse([s, "bestmove (none)"])

    def test_coordinates(self):
        for i in range(10):
            m = f"a{i}i{9 - i}"
            self.assertEqual(m, wire(up(m)))
        for wrong in ("a0b1", "i11i1", "i9j10", "i9i10q"):
            with self.assertRaises(ValueError):
                wire(wrong)

    def test_missing_option(self):
        CACHE.mkdir(exist_ok=True, parents=True)
        with tempfile.TemporaryDirectory(dir=CACHE) as temp:
            exe = Path(temp) / "stub"
            exe.write_text("#!/bin/sh\nread cmd\necho id name test\necho uciok\nread cmd\n")
            exe.chmod(0o700)
            with self.assertRaisesRegex(RuntimeError, "MultiPV"):
                UCI(Path(temp) / "incomplete", nnue=False, binary=exe)

    def test_hang(self):
        with tempfile.TemporaryDirectory() as temp:
            obj = object.__new__(UCI)
            obj.out = (Path(temp) / "log").open("wb")
            obj.buf = b""
            import subprocess

            obj.p = subprocess.Popen(["cat"], stdin=-1, stdout=-1)
            try:
                with self.assertRaises(TimeoutError):
                    obj.read("bestmove ", 0.04)
            finally:
                obj.p.terminate()
                obj.p.wait()
                obj.close()

    def test_cache_input(self):
        args = dict(
            engine="a",
            network="b",
            threads=1,
            fen="position",
            history=["a3a4"],
            budget="nodes 500000",
        )
        for k in args:
            self.assertNotEqual(key(args), key(dict(args, **{k: None})))

    @unittest.skipUnless((CACHE / "fs5").exists(), "Chưa cài Fairy")
    def test_classical(self):
        with tempfile.TemporaryDirectory(dir=CACHE) as temp:
            with UCI(Path(temp) / "classical", nnue=False) as u:
                r = u.search([], nodes=500000, cache=True)
                self.assertIsNone(r["spec"]["engine"]["network"])
                self.assertEqual(r, u.search([], nodes=500000, cache=True))
                uncached = u.search([], nodes=500000)
                self.assertIsNone(uncached["spec"]["engine"]["network"])
                self.assertIn(
                    "classical evaluation", (Path(temp) / "classical").read_text().lower()
                )

    def test_pikafish_protocol(self):
        info = "info depth 13 seldepth 20 multipv 1 score cp -11 nodes 909909 nps 600000 time 1516 pv b0c2 e9e8"
        m, p = parse([info, "bestmove a0a1"], True)
        self.assertEqual((m, p[0]["line"]), ("a0a1", ["b0c2", "e9e8"]))
        with self.assertRaises(ValueError):
            parse([info, "bestmove h10g8"], True)
