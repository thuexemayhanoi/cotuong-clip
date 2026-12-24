"""Loạt Shorts "Thế cờ cổ": dữ liệu đúng luật, không trùng, không lộ đáp án trong lời, hình hay SEO công khai."""
import json
import unittest

import engine
from klib import the_co as T
from klib.namegate import scan, strings
from klib.studio import note


class TheCo(unittest.TestCase):
    def setUp(self):
        self.E = T.episodes()

    def test_dung_luat_va_khong_trung(self):
        self.assertEqual([e["id"] for e in self.E], [f"TC{i:02d}" for i in range(1, 61)])
        self.assertEqual(len({e["fen"].split()[0] for e in self.E}), 60)
        self.assertEqual(len({e["seo"]["title"] for e in self.E}), 60)
        old = json.loads((T.ROOT / ".agents/skills/xiangqi-puzzle-shorts/references/shiqingyaqu-009.json").read_text())
        for e in self.E:
            self.assertTrue(T.check(e))
            self.assertNotEqual(e["fen"].split()[0], old["fen"].split()[0])
            self.assertEqual(e["nuoc_hop_le"], len(engine.legal(e["fen"])))

    def test_khong_lo_dap_an(self):
        for e in self.E:
            first = note(e["fen"], e["loi_giai"][0])
            shown = [t for _, t in e["loi"]] + e["tieu_de_hinh"] + e["kho_chu"] + [e["goi_chu"], e["bay_chu"], e["seo"]["title"], e["seo"]["description"]]
            self.assertFalse([t for t in shown if first.lower() in t.lower()], (e["id"], first))
            self.assertIn(first, e["seo"]["pinned_comment"])

    def test_seo(self):
        for e in self.E:
            s = e["seo"]
            self.assertLessEqual(len(s["title"]), 100)
            self.assertLessEqual(len(",".join(s["tags"])), 480)
            self.assertLessEqual(len(s["description"]), 5000)
            self.assertIn("#Shorts", s["description"])
            self.assertEqual(scan(list(strings(e)), "the_co"), [])

    def test_the_hoa_khong_noi_thang(self):
        for e in self.E:
            if e["dich"] == "hoa":
                self.assertIn("HÒA", e["muc_tieu"])
                self.assertIn("phổ cổ ghi hòa", dict(map(tuple, e["loi"]))["de"])
                self.assertIsNone(e["chieu_bi"])

    def test_phu_de_toi_da_hai_dong(self):
        for e in self.E:
            for _, t in e["loi"]:
                for c in T.chunks(t):
                    self.assertLessEqual(len(T.wrap(c, 46, 830)), 2, c)

    def test_dong_dau_nhanh_giai_ma_dung(self):
        """Bản OpenCV phải cho cùng dấu XQW1 với bộ nhúng gốc trên hình thật của loạt."""
        import numpy as np
        from PIL import Image
        from klib import copyright_guard as cg
        raw = cg.packet("Kiểm thử", "0" * 10, 7)
        im = T.backdrop().copy()
        T.stones(im, engine.board(self.E[0]["fen"]))
        fast, slow = T.QuickMark(raw).apply(im), np.asarray(cg.Watermark(raw, T.W, T.H).apply(Image.fromarray(im)))
        self.assertEqual(cg.decode_scores(cg.scores(Image.fromarray(fast))), cg.parse(raw))
        self.assertLess(np.abs(fast.astype(int) - slow).mean(), .3)


if __name__ == "__main__":
    unittest.main()
