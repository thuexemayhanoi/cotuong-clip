"""Ký hiệu nước trên bảng chữ phải trùng lời bình, kể cả khi hai quân cùng cột."""
from .longform import notation
from .studio import note


def test_two_elephants_same_file_use_front_back():
    fen = "2b1k4/9/9/9/2b6/9/9/9/9/4K4 b"
    assert note(fen, "c5e7") == notation(fen, "c5e7") == "Tượng trước thoái 5"


def test_single_piece_keeps_file_number():
    fen = "4k4/9/9/9/2b6/9/9/9/9/4K4 b"
    assert note(fen, "c5e7") == notation(fen, "c5e7") == "Tượng 3 thoái 5"


def test_cover_can_pin_the_ply_named_by_its_words(monkeypatch, tmp_path):
    from PIL import Image

    from . import seopack
    drawn = []
    monkeypatch.setattr(seopack, "character", lambda *a: Image.new("RGB", (450, 498)))
    monkeypatch.setattr(seopack, "table", lambda c: drawn.append(c["ply"]) or (lambda f: Image.new("RGB", (440, 488))))
    rows = [dict(ply=k, kind="main", move="a0a1", check=k == 1) for k in (1, 2)]
    plan = {"players": ["A", "B"], "history": {"year": 1980}}
    assert seopack.thumbnail(plan, {"scenes": rows}, "X", tmp_path / "a.jpg") == 1
    assert seopack.thumbnail(plan, {"scenes": rows}, "X", tmp_path / "b.jpg", 2) == 2
    assert drawn == [1, 2]
