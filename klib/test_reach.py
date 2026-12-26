"""Ô đi được và ô sai luật tô trên bàn phải khớp luật mặt Tướng, không phụ thuộc tới lượt ai."""
from klib.longform import legs, reach


def test_rook_between_kings_is_pinned_to_the_file():
    ok, bad = reach("2b2ab2/2C1k4/5a3/4R4/9/9/5n3/5A3/9/4KA3 b - - 0 1", "e6")
    assert ok == ["e1", "e2", "e3", "e4", "e5", "e7"] and "d6" in bad and "f6" in bad


def test_knight_between_kings_has_no_move():
    assert reach("9/2P1k4/3ana3/9/6p2/9/9/2CA4B/9/4KA3 w - - 0 1", "e7") == ([], ["d5", "f5"])


def test_elephant_eye():
    assert reach("6PP1/4k4/4b4/1P7/9/9/9/9/9/3K5 b - - 0 1", "e7") == (["c5", "c9", "g5", "g9"], [])


def test_turned_board_puts_black_at_the_bottom():
    from klib.studio import turned

    assert [turned(dict(flip=True))(q) for q in ("e9", "a0", "h7e7"[:2])] == ["e0", "i9", "b2"]
    assert turned({})("h7e7") == "h7"


def test_blocked_knight_legs():
    fen = "3k2b2/4a4/4Na3/9/P2n2b2/2R6/9/1r7/9/4KA3 w - - 0 1"
    assert legs(fen, "e7") == ["e8", "f7"] and reach(fen, "e7")[0] == ["c6", "c8", "d5", "f5"]
    assert legs("6PP1/4k4/4b4/1P7/9/9/9/9/9/3K5 b - - 0 1", "e7") == []
