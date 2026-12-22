"""Kiểm bộ dựng tập dài cho ván mới (klib.longform)."""

import unittest
from engine import START, step
from . import OUT
from . import longform as L


class Words(unittest.TestCase):
    def test_numbers_read_aloud(self):
        cases = {0: "không", 5: "năm", 10: "mười", 15: "mười lăm", 21: "hai mươi mốt", 34: "ba mươi bốn",
                 105: "một trăm linh năm", 156: "một trăm năm mươi sáu", 1200000: "một triệu hai trăm nghìn"}
        for n, text in cases.items():
            self.assertEqual(L.spoken_number(n), text)
        self.assertEqual(L.spoken("Hiệp 7, Pháo 2 bình 5."), "Hiệp bảy, Pháo hai bình năm.")

    def test_bracket_numbers_are_not_spoken(self):
        self.assertEqual(L.numbers("máy chấm [+35] cho Đỏ, hiệp 4"), {"4": 1})


class Notation(unittest.TestCase):
    def test_opening_moves(self):
        fen, got = START, []
        for m in ["h2e2", "h9g7", "h0g2", "b9c7", "i0h0", "i9h9", "c3c4"]:
            got.append(L.notation(fen, m))
            fen = step(fen, m)
        self.assertEqual(got, ["Pháo 2 bình 5", "Mã 8 tiến 7", "Mã 2 tiến 3", "Mã 2 tiến 3",
                               "Xe 1 bình 2", "Xe 9 bình 8", "Tốt 7 tiến 1"])

    def test_claims_reject_wrong_move(self):
        base = {0: "", 1: "hiệp 1; Đỏ; Pháo 2 bình 5"}
        rows = [dict(before=START, after=step(START, "h2e2"))]
        L.claims("Đỏ mở Pháo 2 bình 5 ở hiệp 1.", 1, base, rows, 0)
        with self.assertRaises(ValueError):
            L.claims("Đỏ mở Pháo 8 bình 5.", 1, base, rows, 0)
        with self.assertRaises(ValueError):
            L.claims("Đỏ còn 3 xe.", 1, base, rows, 0)


class Estimate(unittest.TestCase):
    def test_more_words_take_longer(self):
        short = [(0, "A", "một hai ba bốn năm sáu bảy.")]
        long = [(0, "A", " ".join(["từ"] * 30) + ".")]
        self.assertLess(L.estimate(10, short, []), L.estimate(10, long, []))


@unittest.skipUnless((OUT / "c01b" / "seal.json").exists() and (OUT / "c01b-deep").exists(), "Cần ván c01b và gói đo sâu")
class Episodes(unittest.TestCase):
    def test_c01_script_checks(self):
        got = L.check("C01")
        self.assertEqual(got["plies"], 156)
        self.assertLessEqual(got["seconds"], L.SECONDS[1])


if __name__ == "__main__":
    unittest.main()
