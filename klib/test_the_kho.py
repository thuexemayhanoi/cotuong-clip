"""Loạt "Thế cờ khó": chứng minh lại chiếu bí bằng vét cạn các nước chiếu (độc lập với máy cờ), kiểm lời, lịch và giới hạn YouTube."""
import json
from datetime import datetime, timedelta
from functools import lru_cache
from pathlib import Path

import pytest

import engine
from klib import nhap_mon

HERE = Path(__file__).parent / "scripts/the_kho"
FACT = json.loads((HERE / "du_kien.json").read_text())
BAI = json.loads((HERE / "bai.json").read_text())


def gives_check(f):
    return bool(engine.ff.gives_check(engine.V, f, []))


@lru_cache(None)
def mates(f, n):
    """Đỏ đi tại f, chỉ dùng nước chiếu, bí được trong tối đa n nước dù Đen đỡ thế nào?"""
    return any(answers(g, n) for g in (engine.step(f, m) for m in engine.legal(f)) if gives_check(g))


def answers(g, n):
    L = engine.legal(g)
    return not L or (n > 1 and all(mates(engine.step(g, m), n - 1) for m in L))


@pytest.mark.parametrize("f", FACT, ids=lambda f: f["id"])
def test_solution_is_forced_mate(f):
    s = f["giai"]
    assert len(s) == 2 * f["mate"] - 1
    x, quiet = f["fen"], False
    for i, m in enumerate(s):
        assert m["fen"] == x
        x = engine.step(x, m["m"])
        assert m["dap"] == len(engine.legal(x)) and m["chieu"] == gives_check(x)
        quiet |= i % 2 == 0 and not m["chieu"]
    assert not engine.legal(x) and gives_check(x)
    if not quiet:                              # thế có nước lặng chỉ dựa vào chứng minh của Fairy-Stockfish
        assert answers(engine.step(f["fen"], s[0]["m"]), f["mate"])


def test_thirty_days_and_youtube_limits():
    at = [datetime.fromisoformat(e["seo"]["publish_at"]) for e in BAI]
    assert len(at) == 30 and all(b - a == timedelta(days=1) for a, b in zip(at, at[1:])) and (at[0].hour, at[0].minute) == (18, 15)
    assert len({e["seo"]["title"] for e in BAI}) == 30 == len({f["fen"].split()[0] for f in FACT})
    old = {x["fen"].split()[0] for x in json.loads((HERE.parent / "the_co/60.json").read_text())}
    assert not old & {f["fen"].split()[0] for f in FACT}
    for e in BAI:
        s = e["seo"]
        assert len(s["title"]) <= 100 and len(",".join(s["tags"])) <= 480 and not set("<>") & set(s["description"])
        assert "ĐĂNG KÝ" in s["description"] and "ăng ký" in e["nhip"][-1]["loi"]


def test_shared_builder_still_checks_the_beginner_series():
    assert all(nhap_mon.check(e) for e in json.loads((HERE.parent / "nhap_mon/bai.json").read_text()))
