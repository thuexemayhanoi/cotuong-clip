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


def test_drum_on_impact_no_bleed_or_random_changes():
    import numpy as np
    from .score import battle_orchestra, HIT, BLOCK, RATE

    cue = dict(role="analysis", move="b0b9", text="Đổi xe.", capture="r", check=False)
    first, second = np.zeros(RATE), np.zeros(RATE)
    for data in (first, second):
        battle_orchestra(data, cue, "B", 42, 2000, 44000)
    assert np.array_equal(first, second)
    assert not np.any(first[:HIT*BLOCK])
    assert np.abs(first[HIT*BLOCK:]).max() > 0.01
    silent = np.zeros(RATE)
    battle_orchestra(silent, dict(cue, text=""), "B", 42, 2000, 44000)
    assert not np.any(silent)


def test_short_command_keeps_the_following_analysis_at_the_same_sample():
    import numpy as np
    from .score import RATE, project_call

    line = dict(text="Nổi trống trận! Xe đỏ lao xuống.", role="climax")
    syllables = 0.1 * np.sin(np.arange(RATE * 2) * 2 * np.pi * 172 / RATE)
    joined = syllables.copy()
    project_call(joined, line)
    assert np.array_equal(joined, syllables)
    syllables[RATE//2:RATE] = 0
    unchanged = syllables.copy()
    project_call(unchanged, dict(line, text="Khoan hạ quân."))
    assert np.array_equal(unchanged, syllables)
    command = syllables.copy()
    project_call(command, line)
    assert not np.array_equal(command[:RATE//2], syllables[:RATE//2])
    assert np.array_equal(command[RATE:], syllables[RATE:])
    assert not np.any(command[RATE*3//4:RATE])
