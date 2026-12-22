"""Cấu hình loạt cho chuỗi công cụ ldt / ldseo / ldqa. Chỉ chọn theo mã tập, không chạy máy, không gọi mạng.

- LDxx: loạt "Lâm Dịch Tiên – Vô Địch Trung Pháo", giữ nguyên mọi hành vi cũ.
- TH21–TH38: phần Hồ Vinh Hoa – Vương Gia Lương của loạt "Tam Hùng Kỳ Đài", mỗi ván một nguồn kỳ phổ.
  TH01–TH20 đã làm bằng chuỗi cũ (klib/seopack.py), không đi qua đây.
"""

import json
import re
from dataclasses import dataclass
from pathlib import Path

from .audit import require

RECORDS = Path(__file__).resolve().parent / "records"
CHANNEL = "Kỳ Đài Phong Vân"
FIRST, LAST = 21, 38


@dataclass(frozen=True)
class Series:
    key: str
    brand: str
    system: str       # tệp hướng dẫn hệ thống trong klib/scripts/ldt
    model: str        # model viết lời
    seo: str          # tệp biên tập SEO trong klib/scripts/ldt
    package: str      # thư mục gói trong out/v5
    shorts: bool      # có làm Shorts kèm tập không
    codes: tuple      # thứ tự tập, dùng đánh số gói
    channel: str = CHANNEL
    effort: str = "high"

    def number(self, code):
        """Số thứ tự trong loạt, tính từ 1."""
        return self.codes.index(code) + 1

    def package_name(self, code):
        return f"{self.number(code):02}_{code}"


LD = Series("LD", "Lâm Dịch Tiên – Vô Địch Trung Pháo", "system.txt", "claude-opus-5-5", "seo.json", "goi_ldt", True,
            tuple(f"LD{i:02}" for i in range(1, 11)))
TH = Series("TH", "Tam Hùng Kỳ Đài", "system_hv.txt", "claude-opus-5-6", "seo_hv.json", "goi_hv", False,
            tuple(f"TH{i}" for i in range(FIRST, LAST + 1)))


def series(code):
    """Loạt của một mã tập. Mã lạ, kể cả TH01–TH20, thì dừng."""
    if re.fullmatch(r"LD\d\d", code):
        return LD
    require(code in TH.codes, ("Mã tập không thuộc chuỗi ldt (LDxx hoặc TH21–TH38)", code))
    return TH


def next_code(code):
    """Mã tập kế trong nhóm TH21–TH38; tập cuối và loạt LD thì None."""
    if code not in TH.codes or code == TH.codes[-1]:
        return None
    return TH.codes[TH.codes.index(code) + 1]


def plain(event):
    """Tên giải đọc lên được: bỏ phần ghi chú trong ngoặc."""
    return re.sub(r"\s*\([^)]*\)", "", event).strip()


def teaser(code):
    """Sự thật được phép nói về ván kế: năm, giải, ai cầm Đỏ, ai cầm Đen. KHÔNG có kết quả. Không có tập kế thì None."""
    nxt = next_code(code)
    if not nxt:
        return None
    r = json.loads((RECORDS / f"{nxt}.json").read_text())
    event = plain(r["event"])
    when = "" if str(r["year"]) in event else f"năm {r['year']}, "
    return f"{when}{event}; {r['red']['name']} cầm Đỏ, {r['black']['name']} cầm Đen"
