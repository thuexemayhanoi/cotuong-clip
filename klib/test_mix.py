"""Kiểm tập phối 60/30/10: một MC, tỷ lệ, sự thật theo lượt, tên chiêu và nhạc theo diễn biến."""

import unittest
from . import mix
from .vo import direction, raw, MC


def rows():
    return mix.load()


class TestMix(unittest.TestCase):
    def test_one_voice(self):
        for role, speed in zip(("analysis", "story", "climax"), (1.0, 1.05, 0.96)):
            voice, s, temp = direction("M", role)
            self.assertEqual((voice, s), (MC, speed))
            self.assertTrue(0.9 <= s * 0.977 and s * 1.018 <= 1.13)
        self.assertEqual(MC, "Hải Đăng")
        # Cùng câu, cùng vai trò thì dùng lại đúng tệp đã tổng hợp của bản thử B.
        self.assertEqual(raw("M", "story", "Thử"), raw("B", "story", "Thử"))

    def test_script(self):
        stats = mix.check()
        self.assertEqual(sum(stats["share"].values()).__round__(3), 1.0)
        self.assertGreaterEqual(len(stats["windows"]), 1)

    def test_theme(self):
        w = {(68, 91)}
        self.assertEqual([mix.theme(n, w) for n in (0, 19, 20, 70, 175, 176, 276)],
                         ["A", "A", "B", "C", "B", "A", "A"])

    def test_rejects(self):
        base = rows()
        n, tone, text = next(r for r in base if r[1] != "C" and not mix.in_window(r[0]))

        def swap(i, new):
            out = list(base)
            out[i] = new
            return out

        i = base.index((n, tone, text))
        bad = [
            swap(i, (n, "C", text)),
            swap(i, (n, tone, text + " Máy đã xét 999 nước.")),
            swap(i, (n, tone, text + " Long Bộ Hoàn Đao.")),  # chiêu có thật, sai lượt
            [r for r in base if r[0] != n],
        ]
        for b in bad:
            with self.assertRaises(ValueError):
                mix.check(b)

    def test_episode_dry(self):
        """Dựng plan M từ biên bản trong Git (không cần gói duyệt), deep giả; kiểm mã, nhạc, giọng."""
        from unittest import mock
        from engine import load as pgn, board, ff, V, up
        from . import story
        from .mix import HOME

        tags, moves, fens = pgn(HOME / "evidence" / "first.pgn")
        rows = [
            dict(ply=i + 1, side=fens[i].split()[1], move=m, before=fens[i], after=fens[i + 1],
                 capture=board(fens[i]).get(m[2:]), check=ff.gives_check(V, fens[i], [up(m)]))
            for i, m in enumerate(moves)
        ]
        g = dict(rows=rows, start=fens[0], players=[tags["Red"], tags["Black"]],
                 result=tags["Result"], engines=[])
        with mock.patch.object(story, "game_for", lambda name: g), \
                mock.patch.object(story, "deep", lambda g, n, line: dict(cache_key="dry", pv=[])):
            plan = story.episode("M")
            self.assertEqual(plan["style"], "M")
            voiced = [c for c in plan["scenes"] if c["text"]]
            self.assertEqual({c["tone"] for c in voiced}, {"A", "B", "C"})
            self.assertEqual(len([c for c in plan["scenes"] if c.get("art")]), 8)
            w = mix.climax_windows(mix.load())
            for c in plan["scenes"]:
                # Cảnh biến/trở về hiển thị lượt n-1 nhưng mang nhạc của nước n đang bàn.
                n = c["ply"] + (c["kind"] in ("variation", "return"))
                self.assertEqual(c["theme"], mix.theme(n, w))
            f = 0
            for c in plan["scenes"]:
                d = max(1, len(c["text"].split())) * 10
                c.update(from_frame=f, to_frame=f + d, preset=MC if c["text"] else None)
                f += d
            mix.validate(plan, g)
            voiced[0]["preset"] = "Thiện Minh"
            with self.assertRaises(ValueError):
                mix.validate(plan, g)

    def test_arts_on_exact_ply(self):
        table = mix.arts()
        self.assertEqual(mix.art_of(42, "Đó là Mượn Tượng Xuyên Cung!", table), "Mượn Tượng Xuyên Cung")
        with self.assertRaises(ValueError):
            mix.art_of(41, "Đó là Mượn Tượng Xuyên Cung!", table)


if __name__ == "__main__":
    unittest.main()
