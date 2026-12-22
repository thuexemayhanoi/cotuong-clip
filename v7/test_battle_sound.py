"""Tiếng trận của nước ăn quân: đủ loại quân, đúng mốc chạm, nhường lời, không rò sang nước khác."""
import numpy as np
import pytest

from klib.test_left3d import timeline
from . import battle_sound as b
from . import sound_cp08 as s


def captures():
    got = {}
    for code in ("LD01", "LD02", "LD03"):
        for c in timeline(code)["scenes"]:
            if b.is_battle(c):
                got.setdefault(s.movable(c), c)
    return got


ALL = captures()


def test_real_games_cover_the_army():
    assert set("nbprc") <= set(ALL)


@pytest.mark.parametrize("kind", sorted(ALL))
def test_bus_is_clean_stereo_repeatable_and_fades(kind):
    c, n = ALL[kind], 7 * s.SR
    x = b.battle_bus(c, n, 900)
    assert x.shape == (n, 2) and np.isfinite(x).all() and np.array_equal(x, b.battle_bus(c, n, 900))
    assert .25 < np.max(np.abs(x)) < .85 and not np.array_equal(x[:, 0], x[:, 1])
    assert not np.any(x[b.SPAN:])                                       # hết trận là im
    short = b.battle_bus(c, 60 * s.BLOCK, 900)
    assert np.max(np.abs(short[-48:])) < .01                            # cảnh ngắn không bị cắt cụt
    old = s.long_move_bus(c, n, 900)
    level = lambda y: np.sqrt(np.mean(y[:2 * s.SR] ** 2))
    assert level(x) > 1.8 * level(old)                                  # đầy hơn lớp CP08 cũ


@pytest.mark.parametrize("kind", sorted(ALL))
def test_hit_lands_on_the_board_frame(kind):
    """Có xung lực mới ngay tại khung 16 (trống và va chạm), lệch không quá 1 khung."""
    x = b.battle_bus(ALL[kind], b.SPAN, 900)
    low = s.lp(x.sum(1), 140)
    e = np.sqrt(np.convolve(low ** 2, np.ones(480) / 480, mode="same"))
    before, after = e[b.HIT - 2 * s.BLOCK:b.HIT - s.BLOCK].max(), e[b.HIT:b.HIT + 2 * s.BLOCK].max()
    assert after > 1.15 * before


def test_only_real_captures_use_it():
    c = ALL["p"]
    n = 3 * s.SR
    quiet = np.zeros(n)
    assert not np.any(b.battle_bus({**c, "kind": "variation"}, n, 0))
    assert not np.any(s.match_effects({**c, "kind": "variation"}, n, 0, quiet))
    plain = {**c, "capture": None}
    assert np.array_equal(s.match_effects(plain, n, 0, quiet), s.long_move_bus(plain, n, 0))
    assert np.allclose(s.match_effects(c, n, 0, quiet), b.battle_bus(c, n, 0))


def test_voice_keeps_priority():
    n = 3 * s.SR
    voice = np.zeros(n)
    voice[s.SR // 5:2 * s.SR] = .2
    d = b.room_for_voice(voice)
    assert d[-1] == pytest.approx(1) and d[s.SR] == pytest.approx(b.UNDER_VOICE, abs=.01)
