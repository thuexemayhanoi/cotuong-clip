"""Các lời hô phải dành khoảng nghỉ cho phần phân tích."""
from .score import battle_voice
from .vo import direction


def test_pace_depends_on_role_and_play():
    line = dict(text="Pháo đỏ tiến.", role="analysis", capture=None, check=False, kind="main")
    speed = direction("M", "analysis")[1]
    assert battle_voice(line, speed) == speed
    assert battle_voice(dict(line, capture="p"), speed) > speed
    assert battle_voice(dict(line, check=True), speed) > speed
    assert battle_voice(dict(line, text="Đi thế nào?"), speed) < speed
    assert battle_voice(dict(line, kind="return"), speed) < speed
    assert battle_voice(dict(line, role="climax", capture="p"), speed) < speed
