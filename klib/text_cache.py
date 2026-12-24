"""Nhớ nét chữ đã vẽ để không vẽ lại ở mỗi khung hình.

Bảng máy chấm, nhãn và phụ đề vẽ lại đúng một dòng chữ hàng trăm lần trong một đoạn phim (đo trên TH21:
96% số lần gọi FreeType là vẽ lại chữ cũ). Cùng phông, cùng chữ, cùng tham số thì FreeType trả về đúng một
mặt nạ, nên dùng lại mặt nạ đó cho ra hình giống từng điểm ảnh (kiểm thử: klib/test_text_cache.py).

Không dùng lại ở chế độ RGBA (phông có màu nhúng): Pillow tô thẳng kênh alpha vào chính mặt nạ đó.
"""
from collections import OrderedDict

from PIL import ImageFont

LIMIT = 1024  # mỗi tiến trình dựng; một đoạn 12 giây dùng khoảng 120 dòng chữ khác nhau
_orig = ImageFont.FreeTypeFont.getmask2
_cache = OrderedDict()
stats = dict(hits=0, misses=0)


def _getmask2(self, text, mode="", direction=None, features=None, language=None, stroke_width=0,
              anchor=None, ink=0, start=None, *args, **kwargs):
    call = (text, mode, direction, features, language, stroke_width, anchor, ink, start, *args)
    if mode == "RGBA" or args:
        return _orig(self, *call, **kwargs)
    try:
        # Khóa giữ chính đối tượng phông (không dùng id) nên phông không bị thu hồi rồi trùng địa chỉ.
        key = (self, text, mode, direction, tuple(features) if features is not None else None, language,
               stroke_width, anchor, ink, tuple(start) if start is not None else None, tuple(sorted(kwargs.items())))
        hash(key)
    except TypeError:
        return _orig(self, *call, **kwargs)
    found = _cache.get(key)
    if found is not None:
        _cache.move_to_end(key)
        stats["hits"] += 1
        return found
    stats["misses"] += 1
    found = _cache[key] = _orig(self, *call, **kwargs)
    if len(_cache) > LIMIT:
        _cache.popitem(last=False)
    return found


def install():
    ImageFont.FreeTypeFont.getmask2 = _getmask2


def uninstall():
    ImageFont.FreeTypeFont.getmask2 = _orig
    _cache.clear()
