import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from openpyxl import load_workbook

from . import matrix
from .autopilot import resolve, run
from .import_game import import_game
from .selector import rank
from .videoqa import sequence
from .excerpt import cue
from engine import START


class Pilot(unittest.TestCase):
    def test_export(self):
        with TemporaryDirectory() as tmp, patch.object(matrix, "OUT", Path(tmp)):
            path = Path(tmp) / "draft.xlsx"
            matrix.export(path)
            w = load_workbook(path)
            base = load_workbook(matrix.BASE)
            self.assertEqual(len(w.sheetnames), 21)
            self.assertEqual(w.sheetnames[:4], base.sheetnames)
            self.assertTrue(all(k.startswith("DRAFT ") for k in w.sheetnames[4:]))
            for k in base.sheetnames:
                self.assertEqual(list(base[k].values), list(w[k].values))
            self.assertEqual(w["DRAFT Shorts"].max_row, 61)
            self.assertEqual(w["DRAFT Shorts"]["F5"].value, "5000000 nodes")
            self.assertEqual(w["DRAFT Phim dài"].max_row, 101)
            ws = w["DRAFT Phim dài"]
            ws["B3"], ws["C3"], ws["D3"], ws["F3"], ws["H3"] = (
                "Đối đầu",
                "NEW",
                "READY",
                "40+15",
                "Chờ xem",
            )
            w["DRAFT Duyệt tay"]["B2"] = "Đã xem"
            w.save(path)
            matrix.export(path)
            self.assertEqual(resolve("PV02", path), ("Đối đầu", "NEW", "standard"))
            w = load_workbook(path)
            self.assertEqual(w["DRAFT Phim dài"]["H3"].value, "Chờ xem")
            self.assertEqual(w["DRAFT Duyệt tay"]["B2"].value, "Đã xem")
            with self.assertRaises(ValueError):
                matrix.export(matrix.BASE)
            for k in ["S02", "PV03", "PV101", "../S01"]:
                with self.assertRaises(ValueError):
                    resolve(k, path)
            w["DRAFT Phim dài"]["C3"] = "../outside"
            w["DRAFT Shorts"]["D2"] = "READY"
            w.save(path)
            with self.assertRaises(ValueError):
                resolve("PV02", path)
            with self.assertRaises(ValueError):
                run("S01", path, Path(tmp))
            w["DRAFT Phim dài"]["A4"] = "PV02"
            w.save(path)
            with self.assertRaises(ValueError):
                matrix.export(path)
            with self.assertRaises(ValueError):
                resolve("PV02", path)

    def test_reject_unknown_seal(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "seal.json").write_text("{}")
            with self.assertRaises(ValueError):
                import_game(p, "masters", p)
            self.assertFalse((p / "masters").exists())

    def test_unique(self):
        with (
            patch("klib.selector.audit", side_effect=[{}, {}, ValueError("bad")]),
            patch(
                "klib.selector.evaluate",
                side_effect=lambda x: dict(duplicate_key="same", score=51, excluded=""),
            ),
        ):
            r = rank(["one", "dup", "bad"])
            self.assertEqual(r["selected"], "one")
            self.assertEqual([g["excluded"] for g in r["games"]], ["", "duplicate", "invalid"])

    def test_timeline(self):
        c = cue(START, "h2e2", 1, "Khai cuộc", "", "", "main")
        c.update(from_frame=0, to_frame=45, hit_frame=16, voice_samples=0, voice_start=0)
        g = dict(players=["A", "B"], result="*", start=START, rows=[c.copy()])
        plan = dict(players=g["players"], result="*", scenes=[c], frames=45)
        self.assertEqual(sequence(plan, g)["main"], 1)
        for edit in [
            dict(hit_frame=15),
            dict(after=START),
            dict(voice_samples=999999),
            dict(kind="variation"),
            dict(check=True),
            dict(capture="R"),
        ]:
            with self.assertRaises(ValueError):
                sequence(dict(plan, scenes=[dict(c, **edit)]), g)
