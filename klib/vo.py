"""Chỉ đạo lời và nhịp MC. Các preset có sẵn của VieNeu, không nhận âm thanh mẫu."""

from pathlib import Path
import hashlib
from . import CACHE

SCRIPTS = Path(__file__).parent / "scripts" / "vo"
# Nhịp nhạc, tốc độ riêng của lời phân tích, kể chuyện và cao trào.
STYLES = {
    "A": ("Kiếm hiệp truyền thống", "Thiện Minh", 76, (1.01, 0.98, 1.04)),
    "B": ("Phim chưởng hùng hồn", "Hải Đăng", 116, (1.035, 1.065, 1.09)),
    "C": ("Phong Thần sử thi", "Thanh Bình", 84, (1.0, 0.95, 0.97)),
}
ROLES = ("analysis", "story", "climax")
# Tập dài phối 60/30/10 (mã M): một MC đọc cả ba chất giọng, tốc độ theo vai trò câu.
MC = "Hải Đăng"
MIX = ("Phong Vân hợp kích", MC, None, (1.0, 1.05, 0.96))
BEATS = "ssasa aacaa ssaaa caaas".replace(" ", "")
PARTS = [{"a": ROLES[0], "s": ROLES[1], "c": ROLES[2]}[x] for x in BEATS]


def direction(style, role):
    _, voice, _, speed = MIX if style == "M" else STYLES[style]
    i = ROLES.index(role)
    return voice, speed[i], (0.60, 0.69, 0.76)[i]


def raw(style, role, text):
    voice, _, temp = direction(style, role)
    token = hashlib.sha256(f"v3turbo-3.8.7|{voice}|{temp}|{text}".encode()).hexdigest()
    return CACHE / "speech" / (token + ".wav")


def script(style):
    lines = (SCRIPTS / (style + ".txt")).read_text().splitlines()
    return [dict(text=t, role=r) for t, r in zip(lines, PARTS, strict=True)]
