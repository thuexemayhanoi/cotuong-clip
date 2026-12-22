"""Kiểm chế độ kỳ phổ thật (klib.history): đủ nguồn từng nước, chặn gán ý nghĩ cho người thật."""

import copy
import unittest

from . import history as H
from . import longform as L


def fake(moves=None):
    moves = moves or H.record("TH01")["moves"][:24]
    joined = "".join(moves)
    return {
        "id": "TEST",
        "red": {"name": "A", "zh": "甲", "team": "X"},
        "black": {"name": "B", "zh": "乙", "team": "Y"},
        "event": "Giải thử", "event_zh": "测试", "year": 1960, "result": "0-1",
        "moves": list(moves),
        "sources": [
            {"site": "a.org", "url": "https://a.org/1", "note": "đủ", "moves": joined,
             "ends_at": len(moves), "result": "0-1"},
            {"site": "b.org", "url": "https://b.org/1", "note": "đủ", "moves": joined,
             "ends_at": len(moves), "result": "0-1"},
        ],
        "context": [],
    }


class Record(unittest.TestCase):
    def test_th01_record_is_verified(self):
        data = H.record("TH01")
        self.assertEqual(len(data["moves"]), 152)
        plies, ends, results = H.support(data)
        self.assertGreaterEqual(min(len(v) for v in plies.values()), 2)
        self.assertGreaterEqual(len(ends), 2)
        self.assertEqual(len(results), 3)

    def test_two_sources_pass(self):
        H.verify(fake())

    def test_one_source_per_ply_fails(self):
        data = fake()
        data["sources"][1]["moves"] = "".join(data["moves"][:10])
        with self.assertRaises(ValueError):
            H.verify(data)

    def test_same_site_twice_is_one_source(self):
        data = fake()
        data["sources"][1]["site"] = "a.org"
        with self.assertRaises(ValueError):
            H.verify(data)

    def test_transposed_source_does_not_support_swapped_plies(self):
        data = fake()
        m = data["moves"]
        theirs = m[:3] + [m[5], m[4], m[3]] + m[6:]
        data["sources"].append(dict(data["sources"][0], site="c.org", moves="".join(theirs)))
        plies, _, _ = H.support(data)
        self.assertNotIn("c.org", plies[4])
        self.assertIn("c.org", plies[5])

    def test_illegal_move_fails(self):
        data = fake()
        data["moves"][5] = "a0a9"
        with self.assertRaises(ValueError):
            H.verify(data)

    def test_result_needs_two_sources(self):
        data = fake()
        data["sources"][1]["result"] = "1-0"
        with self.assertRaises(ValueError):
            H.verify(data)

    def pair(self, one=True):
        """Ván thử giữa Hồ Vinh Hoa và Vương Gia Lương, chỉ một nguồn đủ nước."""
        data = fake()
        data["red"]["zh"], data["black"]["zh"] = "王嘉良", "胡荣华"
        if one:
            data["sources"] = data["sources"][:1]
        return data

    def test_one_source_is_enough_only_for_ho_and_vuong(self):
        H.verify(self.pair())
        for zh in ("杨官璘", "林奕仙"):
            data = self.pair()
            data["red"]["zh"] = zh
            with self.assertRaises(ValueError):
                H.verify(data)

    def test_one_source_must_still_cover_the_whole_game(self):
        for change in (dict(moves="".join(self.pair()["moves"][:10])), dict(ends_at=10), dict(result="1-0")):
            data = self.pair()
            data["sources"][0].update(change)
            with self.assertRaises(ValueError):
                H.verify(data)

    def test_single_source_is_told_to_the_viewer(self):
        self.assertTrue(H.public(self.pair())["single_source"])
        self.assertFalse(H.public(self.pair(one=False))["single_source"])
        h = dict(single_source=True)
        L.check_sources(["Kỳ phổ ván này chỉ theo một nguồn."], h)
        for t in ("Ván có thật năm 1980.", "Theo một nguồn, đã đối chiếu với 2 nguồn khác.", "Một nguồn, thêm nguồn độc lập."):
            with self.assertRaises(ValueError):
                L.check_sources([t], h)
        L.check_sources(["Kỳ phổ đối chiếu 2 nguồn độc lập."], dict(single_source=False))

    def test_no_game_is_made_twice(self):
        used = H.record("TH16")
        for moves in (used["moves"], used["moves"][:70], used["moves"][:90] + ["a0a1"]):
            self.assertEqual(H.twin(dict(used, id="TH21", moves=moves)), "TH16")
        for f in H.RECORDS.glob("*.json"):
            H.record(f.stem)

    def test_public_hides_source_moves(self):
        data = copy.deepcopy(fake())
        pub = H.public(data)
        self.assertTrue(all("moves" not in s for s in pub["sources"]))
        self.assertEqual(pub["support"]["min_per_ply"], 2)


class Inner(unittest.TestCase):
    def test_bans_thoughts_and_quotes(self):
        for t in ["Hồ Vinh Hoa thầm nghĩ đã thắng.", "Dương Quan Lân run tay đi Xe.",
                  "Ông nói rằng ván này khó.", "“Ta sẽ thắng”, cậu bé nói."]:
            self.assertTrue(L.INNER.search(t), t)

    def test_allows_move_drama(self):
        for t in ["Xe Đen lao xuống như kiếm rời vỏ, máy chấm Đen hơn hẳn.",
                  "Nước Tốt 7 tiến 1 bị máy đánh giá là sai lầm.",
                  "Kỳ phổ dài khoảng 76 hiệp, thế cờ không hề chủ động."]:
            self.assertFalse(L.INNER.search(t), t)


if __name__ == "__main__":
    unittest.main()
