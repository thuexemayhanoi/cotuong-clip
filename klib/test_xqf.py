from .xqf import decode, approved_import
from .store import library
from engine import START
import unittest


def sample():
    a = bytearray(1024)
    a[:3] = b"XQ\x0a"
    red = [0, 10, 20, 30, 40, 50, 60, 70, 80, 12, 72, 3, 23, 43, 63, 83]
    a[16:48] = bytes(red + [n + 9 - 2 * (n % 10) for n in red])

    def node(x, y, f):
        return bytes([x + 24, y + 32, f, 0, 0, 0, 0, 0])

    return a + bytes(8) + node(12, 42, 16) + node(19, 27, 1) + node(79, 67, 0)


class Format(unittest.TestCase):
    def test_lines(self):
        self.assertEqual(decode(sample()), (START, [["b2e2", "b9c7"], ["b2e2", "h9g7"]]))

    def test_malformed(self):
        for x in [
            sample()[:-1],
            sample() + b"0",
            b"XQ\x0c" + sample()[3:],
            sample()[:-8] + bytes(8),
        ]:
            with self.assertRaises(ValueError):
                decode(x)

    def test_rights(self):
        with library(":memory:") as db:
            with self.assertRaises(PermissionError):
                approved_import(db, "never", "B001", "")
