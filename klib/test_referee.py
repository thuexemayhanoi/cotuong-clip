"""Thế tự soạn theo từng điều WXF 2018. Không chép kỳ phổ ngoài."""

import unittest
from engine import V, ff, step, up
from .match import elapsed
from .referee import root, chase, repetition, finish
from .uci import CLOCKS


class Rules(unittest.TestCase):
    def test_clock_6(self):
        self.assertEqual(
            CLOCKS, {"rapid": (600, 5), "standard": (2400, 15), "classical": (3600, 30)}
        )
        self.assertEqual(elapsed(600000, 0.0832, 5000), 604916)
        for t in [1, 1.01]:
            with self.assertRaises(TimeoutError):
                elapsed(1000, t, 5000)

    def test_19_14_15(self):
        # Xe đen e7 có thể bắt lại ở d7 trừ khi bị ghim vào tướng.
        real = "4k4/9/3pr4/9/9/9/9/9/3R5/5K3 w - - 0 1"
        fake = real.replace("/5K3", "/4RK3")
        self.assertIn("e7d7", root(real, "d1d7"))
        self.assertEqual(root(fake, "d1d7"), [])
        self.assertEqual(chase("r", "p", False, crossed=False), "allowed")
        self.assertEqual(chase("r", "n", True), "allowed")
        self.assertEqual(chase("r", "n", False), "change")

    def test_exceptions_20(self):
        for p in "nc":
            self.assertEqual(chase(p, "r", True), "change")
        for p in "pk":
            self.assertEqual(chase(p, "r", False), "allowed")
        self.assertEqual(chase("r", "r", True), "allowed")
        self.assertEqual(chase("r", "r", True, pinned=True), "change")
        self.assertEqual(chase("n", "n", True, blocked=True), "change")

    def test_19_8_20_1(self):
        f = "4k3R/9/9/9/9/9/9/9/9/5K3 b - - 0 1"
        rows = []
        for m in ["e9e8", "i9i8", "e8e9", "i8i9"] * 2:
            r = dict(
                before=f, side=f.split()[1], check=ff.gives_check(V, f, [up(m)]), after=step(f, m)
            )
            rows.append(r)
            f = r["after"]
        self.assertIsNone(repetition(rows[:-1]))
        result, msg = repetition(rows)
        self.assertEqual(result, "*")
        self.assertIn("đổi nước w", msg)

    def test_chase_same_cannon(self):
        from .rules import explain

        f = "4k4/9/9/9/1c7/9/9/9/9/R4K3 w - - 0 1"
        rows = []
        for m in ["a0b0", "b5a5", "b0a0", "a5b5"] * 2:
            r = dict(
                ply=len(rows) + 1,
                before=f,
                side=f.split()[1],
                check=ff.gives_check(V, f, [up(m)]),
                move=m,
                after=step(f, m),
                capture=None,
            )
            rows.append(r)
            f = r["after"]
        self.assertIsNone(repetition(rows[:-1]))
        self.assertEqual(explain(rows)["chase_targets"], {"w": ["cb5"]})
        self.assertEqual(finish(f, rows), ("*", "WXF 20.3–7 cần xét đuổi w"))

    def test_quiet_repetition_is_draw(self):
        # Sĩ Đen và Tượng Đỏ đi qua đi lại, không chiếu, không dọa quân nào
        f = "4k4/4a4/9/9/9/9/9/9/9/2B1K4 w - - 0 1"
        rows = []
        for m in ["c0a2", "e8d9", "a2c0", "d9e8"] * 3:
            r = dict(ply=len(rows) + 1, before=f, side=f.split()[1], check=False, move=m, after=step(f, m), capture=None)
            rows.append(r)
            f = r["after"]
        self.assertEqual(repetition(rows)[0], "1/2-1/2")

    def test_no_moves_3_1(self):
        f = "4k4/3R5/9/9/9/9/9/9/9/5K3 b - - 0 1"
        self.assertFalse(ff.gives_check(V, f, []))
        self.assertEqual(finish(f, [])[0], "1-0")

    def test_natural_8(self):
        from engine import START

        a = [
            dict(
                before=str(i) + " w",
                after=str(i + 1) + " b",
                capture=None,
                check=i < 22,
                side="wb"[i % 2],
            )
            for i in range(102)
        ]
        self.assertFalse(finish(START, a[:100]))
        self.assertEqual(finish(START, a)[0], "1/2-1/2")
        a[-10]["capture"] = "C"
        self.assertFalse(finish(START, a))
