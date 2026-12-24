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
    for at, cx, cy, (color, alpha), sup in D.title():
        h, w = (x / sup for x in alpha.shape[:2])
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


def test_end_card_faces_are_whole_and_sharp():
    """Chủ kênh 23/12: hai nhân vật ở khung kết từng bị mờ và cắt đầu. Nay cắt thẳng từ tranh gốc, không làm mờ."""
    import cv2
    b = D.backdrop()
    for x0, y0, x1, y1 in ((130, 180, 300, 420), (780, 180, 960, 420)):     # mặt người trẻ, mặt lão nhân
        g = cv2.cvtColor(b[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
        assert cv2.Laplacian(g, cv2.CV_64F).var() > 100, "mặt nhân vật bị mờ"
        assert y1 < D.BOARD_TOP, "bàn cờ che mặt nhân vật"
    assert b[:40].mean() > 12                                     # đỉnh đầu còn trong khung, không bị cắt thành viền đen


def test_end_title_is_bright_gold_and_rendered_sharp():
    color, alpha, _ = D.gold("PHONG", 90)
    a = alpha[..., 0]
    assert color.shape[0] == alpha.shape[0] and a.max() > .99
    lum = color[..., 2] * .3 + color[..., 1] * .59 + color[..., 0] * .11
    top = color[(a > .99) & (lum > np.percentile(lum[a > .99], 80))].mean(0)    # phần sáng nhất của mặt chữ
    b, g, r = top
    assert r > 240 and g > 200 and b < r - 40, ("chữ phải vàng kim sáng", top)
    assert all(sup == 2 for *_, sup in D.title()[:3])               # chữ dựng gấp đôi rồi thu nhỏ: không phóng to ảnh chữ
