"""Màu, biển chiêu và nhịp sáng trên hai cánh. Không che quân hoặc phụ đề."""

import math
from PIL import ImageDraw
from film import label, font, cream, gold
from .vo import STYLES, MIX

INK = {"A": ("#123b38", "#b9ffdf"), "B": ("#662018", "#ffca8a"), "C": ("#362750", "#e3c6ff")}


def header(plan, draw, c=None):
    k = plan["style"]
    # Tập phối: biển màu theo mã của câu đang đọc; giọng MC chung cho cả tập, không in tên lên hình.
    tone = (c or {}).get("tone", "A") if k == "M" else k
    dark, light = INK[tone]
    title = (MIX if k == "M" else STYLES[k])[0]
    draw.rounded_rectangle((22, 20, 94, 73), 8, fill=dark, outline=light, width=2)
    label(draw, 58, 45, tone, 33, light, 1)
    label(draw, 307, 45, title, 32, cream, 1)
    h = plan.get("history")
    brand = plan["brand"].upper() if h else "KỲ ĐÀI PHONG VÂN"
    label(draw, 1652, 28, brand, min(30, int(470 * 30 / font(30, 1).getlength(brand))), gold, 1)  # vừa cột phải
    kind = f"KỲ PHỔ THẬT {h.get('year') or (h.get('era') or '').upper()}".strip() if h else "AI  ĐẤU  AI"
    label(draw, 1652, 68, kind, 23, light)  # không in tên MC lên hình


def flourish(im, plan, c, h):
    k = c.get("theme", "A") if plan["style"] == "M" else plan["style"]
    dark, light = INK[k]
    d = ImageDraw.Draw(im)
    side = int(c["before"].split()[1] == "b")
    x = (268, 1652)[side]
    ax = 1652 if plan.get("engine_panel") else x  # cột trái là 3D: thẻ Tuyệt kỹ luôn ở cột phải
    if c.get("art"):
        w = min(244, 76 + 18 * h)
        d.polygon(
            [
                (ax - w, 577),
                (ax - w + 22, 525),
                (ax + w - 22, 525),
                (ax + w, 577),
                (ax + w - 22, 640),
                (ax - w + 22, 640),
            ],
            fill=dark,
            outline=light,
            width=3,
        )
        if h >= 10:
            title = c["art"]
            size = min(40, int(420 * 40 / font(40, 1).getlength(title)))
            label(d, ax, 555, "T U Y Ệ T    K Ỹ", 21, gold)
            label(d, ax, 600, title, size, cream, 1)
    if c["kind"] == "pause":
        # Đếm ngược cho khán giả tự tìm nước, đặt dưới chân dung bên sắp đi.
        left = max(1, math.ceil((c["to_frame"] - c["from_frame"] - h) / 30))
        if not plan.get("engine_panel"):
            d.rounded_rectangle((x - 236, 520, x + 236, 650), 14, fill=dark, outline=gold, width=3)
            label(d, x, 545, "DỪNG LẠI SUY NGHĨ", 24, gold, 1)
            label(d, x - 150, 600, str(left), 58, cream, 1)
            label(d, x + 60, 590, "Quý vị sẽ đi", 26, cream)
            label(d, x + 60, 622, f"nước nào cho {'Đỏ' if side == 0 else 'Đen'}?", 26, cream)
        else:
            # Dải phụ đề trống trong cảnh dừng: câu đố và đếm ngược cỡ lớn (thẻ nhỏ cũ trùng ý và che cột bên).
            d.rectangle((0, 939, 1919, 1079), fill="#0b1d2a")
            label(d, 330, 1008, "DỪNG LẠI SUY NGHĨ", 46, gold, 1)
            d.ellipse((630, 950, 750, 1070), fill=gold, outline=cream, width=3)
            label(d, 690, 1008, str(left), 82, dark, 1)
            label(d, 1290, 1008, f"Quý vị sẽ đi nước nào cho {'Đỏ' if side == 0 else 'Đen'}?", 48, cream, 1)
        return
    if plan.get("engine_panel"):
        return  # tia kiếm chạy quanh chân dung; bố cục V6 không còn chân dung (trái 3D, phải bảng máy)
    if not c["move"] or c["kind"] != "main" or not (c["check"] or c["capture"]):
        return
    if 11 <= h <= 32:
        # Tia kiếm chạy dọc viền hai chân dung, dừng ngoài lưới 90 ô.
        u = (h - 11) / 21
        for i in range(24):
            v = 2 * math.pi * i / 24 + 0.5 * u
            y = 335 + int((180 + 88 * u) * math.sin(v))
            xx = x + int((183 + 51 * u) * math.cos(v))
            d.line(
                (xx, y, xx + int(10 * math.cos(v)), y + int(13 * math.sin(v))),
                fill=gold if i % 3 else light,
                width=3 if h < 22 else 1,
            )
        j = round(120 + 465 * u)
        d.line((x - 235, j - 30, x - 235, j + 56), fill=light, width=4)
        d.line((x + 235, 655 - j + 110, x + 235, 655 - j + 45), fill=light, width=4)
