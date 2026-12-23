"""Intro Shorts dọc (v7/brand/doc.py): đúng khổ 1080×1920, chữ trong vùng an toàn, nhạc chép nguyên từ intro video dài."""
import re
from pathlib import Path

import numpy as np

from v7.brand import doc as D
from v7.brand import film as F

JS = Path(__file__).resolve().parents[1] / "v6/web/battle/js/intro.js"


def test_end_card_is_portrait_and_keeps_board_and_title_in_safe_zone():
    for n in (F.CUT2D, 285, F.FRAMES - 1):
        im = D.table(n)
        assert im.shape == (1920, 1080, 3) and im.dtype == np.uint8
    assert D.BOARD_TOP >= 300 and D.BOARD_TOP + D.Z * F.jade.height <= 1400
    assert D.BOARD_W <= 900                                   # chừa mép phải cho cột nút của Shorts
    assert D.BASE <= 1536                                     # dòng tên kênh nằm trên vùng chữ của Shorts
    for at, cx, cy, (color, alpha) in D.title():
        h, w = alpha.shape[:2]
        assert 0 <= cx - w / 2 and cx + w / 2 <= D.W, "tên kênh tràn ngang"


def test_label_fits_and_three_words_land_on_the_same_beats_as_landscape():
    color, a = D.label()
    assert color.shape[1] == D.W and a.max() > .9
    assert [t for t, *_ in D.title()[:3]] == [t for t, *_ in F.title()[:3]]


def test_portrait_lens_covers_every_shot_and_landscape_ignores_it():
    src = JS.read_text(encoding="utf-8")
    cuts = re.search(r"export const CUT = \[([^\]]*)\]", src).group(1).split(",")
    table = src[src.index("export const DOC = ["):src.index("];", src.index("export const DOC = ["))]
    assert table.count("fov:") == len(cuts) - 1               # một ống kính cho mỗi cảnh 3D
    assert "doc: doc || (H > W ? DOC : null)" in src          # bản ngang: không truyền doc thì không đổi ống kính


def test_music_is_copied_not_reencoded():
    src = Path(D.__file__).read_text(encoding="utf-8")
    assert '"-map", "1:a"' in src and '"-c:a", "copy"' in src and "digest(INTRO) == SHA256" in src
