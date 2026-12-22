import json
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from openpyxl import load_workbook
from . import OUT, matrix, arts
from .autopilot import resolve, run, auto_story
from .duel import verify_facts, validate
from .vo import STYLES, script, raw, ROLES
from .score import DURATIONS
from .narrator import direct, validate as validate_story
from .story import HOME
from .videoqa import sequence


class Styles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = arts.replay("first")

    def test_motifs_witnessed(self):
        with TemporaryDirectory() as t:
            target = Path(t) / "chieu.csv"
            arts.export(target)
            self.assertEqual(target.read_bytes(), (HOME / "evidence/CP14/chieu.csv").read_bytes())

    def test_gun_dependencies(self):
        r = self.rows
        verify_facts(dict(rows=r))
        self.assertEqual(arts.match(r, 41), "Mượn Tượng Xuyên Cung")
        self.assertEqual(arts.match(r, 44), "Nhất Xa Dẫn Song Lôi")
        self.assertNotEqual(arts.match(r[:45], 44), "Nhất Xa Dẫn Song Lôi")
        self.assertNotIn("shared", arts.features(r, 41))
        self.assertIn("second", arts.features(r, 42))
        self.assertIsNone(arts.match(r, 0))
        self.assertNotEqual(arts.match(r, 41, ["Mượn Tượng Xuyên Cung"]), "Mượn Tượng Xuyên Cung")
        bad = deepcopy(r)
        bad[44]["check"] = False
        with self.assertRaises(ValueError):
            verify_facts(dict(rows=bad))

    def test_voice_and_slots(self):
        self.assertEqual(len({raw(s, "story", "cùng câu") for s in STYLES}), 3)
        for k in STYLES:
            scenes = script(k)
            self.assertEqual(len(set(c["text"] for c in scenes)), 20)
            self.assertEqual(
                [
                    sum(t for c, t in zip(scenes, DURATIONS, strict=True) if c["role"] == role)
                    for role in ROLES
                ],
                [1440, 720, 240],
            )
            self.assertNotRegex(scenes[0]["text"], "thắng|hòa|thua")
            self.assertEqual(
                [n for n in arts.library() if any(n in c["text"] for c in scenes)],
                ["Mượn Tượng Xuyên Cung", "Nhất Xa Dẫn Song Lôi"],
            )

    def test_matrix(self):
        with TemporaryDirectory() as t, patch.object(matrix, "OUT", Path(t)):
            src = HOME / "evidence/MASTER_MATRIX.xlsx"
            p = Path(t) / "new.xlsx"
            matrix.upgrade(src, p)
            for title in ("DRAFT Shorts", "DRAFT Phim dài"):
                ws = load_workbook(p)[title]
                self.assertEqual([c.value for c in ws[1][8:]], list(matrix.MC_COLUMNS))
                self.assertTrue(all(not r[8] and not r[9] for r in list(ws.values)[1:]))
            with self.assertRaises(ValueError):
                matrix.upgrade(src, p)
            wb = load_workbook(p)
            row = wb["DRAFT Phim dài"]
            row["B3"], row["C3"], row["D3"] = "Bàn mới", "NEW", "READY"
            initial = len(row.data_validations.dataValidation)
            for k, approval in [
                ("A", "CHỜ"),
                ("C", "DUYỆT A"),
                ("B", None),
                (None, "DUYỆT A"),
                ("X", "DUYỆT X"),
            ]:
                row["I3"], row["J3"] = k, approval
                wb.save(p)
                with patch("klib.autopilot.trial") as start:
                    with self.assertRaisesRegex(ValueError, "Chờ duyệt"):
                        run("PV02", p, Path(t))
                    start.assert_not_called()
            row["I3"], row["J3"] = "C", "DUYỆT C"
            wb.save(p)
            matrix.export(p)
            self.assertEqual(resolve("PV02", p, with_style=True)[-1], "C")
            self.assertEqual(
                len(load_workbook(p)["DRAFT Phim dài"].data_validations.dataValidation), initial
            )
            row["I1"] = "Ghi chú riêng"
            wb.save(p)
            with self.assertRaises(ValueError):
                matrix.export(p)

    def test_direct_short(self):
        g = dict(rows=self.rows, players=["Xích Long", "Huyền Cơ"], result="1/2-1/2")
        for k in STYLES:
            p = auto_story(g, "rapid/first", "Đối đầu", True, OUT / "unused", k)
            named = [c["art"] for c in p["scenes"] if c.get("art")]
            self.assertEqual(len(named), 1)
            self.assertEqual(len([c for c in p["scenes"] if c["move"]]), 8)
            for c in p["scenes"]:
                c["preset"] = STYLES[k][1]
            validate_story(p, g)
            p["scenes"][2]["art"] = "Sai tên"
            with self.assertRaises(ValueError):
                validate_story(p, g)

    @unittest.skipUnless((OUT / "duyet/A.timeline.json").exists(), "Cần gói kiểm CP14")
    def test_proof_and_cut(self):
        from .story import game_for

        g = game_for("rapid/first")
        p = json.loads((OUT / "duyet/A.timeline.json").read_text())
        self.assertEqual(sequence(p, g), dict(main=8, variation=4, returns=2))
        for n, change in [
            (0, dict(text="Đã thắng.")),
            (4, dict(move="h0h3")),
            (6, dict(comparison=[])),
            (7, dict(art="Đòn sai")),
            (15, dict(preset="Giọng lạ")),
        ]:
            other = deepcopy(p)
            other["scenes"][n].update(change)
            with self.assertRaises(ValueError):
                validate(other, g)
        p["format"] = "long"
        with self.assertRaisesRegex(ValueError, "Thiếu đầu"):
            direct(p, g, "A", "first-deep")
        p["format"] = "short"
        direct(p, g, "A", "first-deep")
        self.assertEqual(
            [c["comparison"] for c in p["scenes"] if c["kind"] == "return"],
            [[["i4e4", 5], ["h3e3", 662]], [["e5e7", 12], ["h0h3", 7]]],
        )
        p["scenes"][next(i for i, c in enumerate(p["scenes"]) if c["kind"] == "variation")][
            "proof"
        ] = "bad"
        with self.assertRaises(ValueError):
            direct(p, g, "B", "first-deep")
