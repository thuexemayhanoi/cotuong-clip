"""Ký hiệu nước trên bảng chữ phải trùng lời bình, kể cả khi hai quân cùng cột."""
from .longform import notation
from .studio import note


def test_two_elephants_same_file_use_front_back():
    fen = "2b1k4/9/9/9/2b6/9/9/9/9/4K4 b"
    assert note(fen, "c5e7") == notation(fen, "c5e7") == "Tượng trước thoái 5"


def test_single_piece_keeps_file_number():
    fen = "4k4/9/9/9/2b6/9/9/9/9/4K4 b"
    assert note(fen, "c5e7") == notation(fen, "c5e7") == "Tượng 3 thoái 5"
