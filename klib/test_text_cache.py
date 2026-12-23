"""Nhớ nét chữ (klib/text_cache.py) phải cho ra ảnh giống từng điểm ảnh, kể cả chữ có viền và lệch nửa điểm."""
from PIL import Image, ImageDraw

from film import font
from klib import text_cache


def paint():
    im = Image.new("RGB", (900, 220), "#123456")
    d = ImageDraw.Draw(im)
    for k in range(3):
        d.text((20.5 + k, 30), "MÁY CHẤM · SAU NƯỚC VỪA ĐI", font=font(22, 0), fill="#ffdb92")
        d.text((450, 110 + k), "Đỏ +127", font=font(24, 1), fill="#fff6db", anchor="mm", stroke_width=1,
               stroke_fill="#061422")
        d.text((20, 170), "車馬炮", font=font(49, 2), fill="#ad1c10")
        d.multiline_text((600, 20), "Hai dòng\nphụ đề", font=font(30, 0), fill="white", align="center")
    return im.tobytes()


def test_same_pixels_with_and_without_cache():
    text_cache.uninstall()
    plain = paint()
    text_cache.install()
    try:
        before = dict(text_cache.stats)
        cached = paint()
        assert cached == plain
        assert text_cache.stats["hits"] > before["hits"]  # lần vẽ lại thật sự lấy từ bộ nhớ
        assert paint() == plain
    finally:
        text_cache.install()  # trạng thái mặc định khi đã nạp klib.studio


def test_rgba_mode_is_never_reused():
    text_cache.install()
    f = font(20, 0)
    a = f.getmask2("Tốt Đỏ", mode="RGBA")
    b = f.getmask2("Tốt Đỏ", mode="RGBA")
    assert a[0] is not b[0]  # Pillow tô kênh alpha thẳng vào mặt nạ RGBA


def test_cache_is_bounded():
    text_cache.install()
    for k in range(text_cache.LIMIT + 50):
        font(12, 0).getmask2(f"dòng {k}", mode="L")
    assert len(text_cache._cache) <= text_cache.LIMIT
