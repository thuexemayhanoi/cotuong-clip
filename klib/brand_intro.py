"""Mở đầu video dài. ĐÂY LÀ NƠI DUY NHẤT đặt số đo; tài liệu, đề bài và cổng QA đều lấy từ đây.

Chủ kênh duyệt ngày 22/12/2026. Ba phần nối nhau, không chồng lên nhau:
1. INTRO KÊNH  10 giây, tệp cố định `assets/brand/mo-man-10s.mp4`, nhạc hiệu của kênh.
2. GIÔNG        3 giây, trời đen phủ kín bàn cờ, hai tia sét rạch ngang, tiếng sấm. MC chưa nói, chưa có phụ đề.
3. GIỚI THIỆU VÁN tối đa 30 giây, trời đã quang, MC tóm tắt trận đấu. Hết phần này là nước đầu tiên của ván.

Cả ba nằm trong Master Timeline nên phụ đề, chương, mốc chạm quân, ô 3D và cổng QA tự dời theo; không ghép tay sau khi dựng.
In bảng chuẩn: `python -m klib.brand_intro`. Đổi intro thì thay tệp và SHA-256 bên dưới (cần chủ kênh duyệt)."""
import subprocess
from functools import lru_cache
from pathlib import Path

import av
import numpy as np

from . import digest
from .audit import require

FILE = Path(__file__).resolve().parents[1] / "assets/brand/mo-man-10s.mp4"
SHA256 = "b149f5aa751385e4cacc662e659a2c57c86bb256e7c07251881d39ce5d61f16f"
FPS, RATE, FRAMES = 30, 48000, 300
BLOCK = RATE // FPS
SIZE = (1920, 1080)
STORM_FRAMES = 90                            # giông: khung 300–389 của timeline
STRIKES = (15, 46)                           # hai tia sét, tính từ đầu giông
SUMMARY_SECONDS = 30                         # giới thiệu ván: từ hết giông tới lúc nước đầu bắt đầu
SUMMARY_FRAMES = SUMMARY_SECONDS * FPS
SUMMARY_WORDS = 100                          # kịch bản lượt 0, 5–6 câu
FIRST_MOVE_FRAMES = FRAMES + STORM_FRAMES + SUMMARY_FRAMES


def applies(plan):
    """Mọi phim dài có hai đối thủ. Shorts và đoạn mẫu không có intro."""
    return plan.get("format") == "long" and len(plan.get("players", [])) == 2


def offset(plan):
    """Số khung intro nằm trước cảnh đầu. Timeline cũ không có khóa này nên giữ nguyên bằng 0."""
    return (plan.get("brand_intro") or {}).get("frames", 0)


@lru_cache(None)
def source():
    require(FILE.is_file() and digest(FILE) == SHA256, "Thiếu hoặc sai tệp intro thương hiệu")
    return FILE


def record():
    source()
    return dict(frames=FRAMES, sha256=SHA256, storm_frames=STORM_FRAMES)


def overhead(plan):
    """Khung intro và giông, không tính vào thời lượng 15–30 phút của phần ván."""
    return FRAMES + STORM_FRAMES if offset(plan) else 0


def table():
    """Bảng chuẩn dạng Markdown. `klib/test_brand_intro.py` bắt buộc AGENTS.md và QA-MO-DAU.md chép đúng nguyên văn."""
    sec = lambda f: f"{f / FPS:g}"
    a, b, c = FRAMES, FRAMES + STORM_FRAMES, FIRST_MOVE_FRAMES
    return "\n".join([
        "| Thứ tự | Phần | Giây | Khung (30 fps) | Người xem thấy và nghe | MC nói? |",
        "|---|---|---|---|---|---|",
        f"| 1 | INTRO KÊNH | 0–{sec(a)} | 0–{a - 1} | Tệp cố định `assets/brand/mo-man-10s.mp4`: trận 3D, nhạc hiệu, tên kênh | Không |",
        f"| 2 | GIÔNG | {sec(a)}–{sec(b)} | {a}–{b - 1} | Trời đen phủ kín bàn cờ, {len(STRIKES)} tia sét rạch ngang bàn, tiếng sấm | Không, chưa có phụ đề |",
        f"| 3 | GIỚI THIỆU VÁN | {sec(b)} tới chậm nhất {sec(c)} | {b} tới chậm nhất {c - 1} | Trời quang, MC tóm tắt trận đấu, tối đa {SUMMARY_SECONDS} giây | Có |",
        f"| 4 | NƯỚC ĐẦU TIÊN | chậm nhất giây {sec(c)} | chậm nhất khung {c} | Ván cờ bắt đầu | Có |"])


def pictures():
    """300 khung RGB 1920×1080 theo đúng thứ tự."""
    count = 0
    with av.open(str(source())) as src:
        for frame in src.decode(video=0):
            require((frame.width, frame.height) == SIZE and count < FRAMES, "Quy cách intro")
            yield frame.reformat(format="rgb24", src_colorspace="ITU709").to_ndarray()
            count += 1
    require(count == FRAMES, ("Số khung intro", count))


@lru_cache(None)
def samples():
    """Nhạc hiệu stereo 48 kHz, đúng 480.000 mẫu."""
    pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-xerror", "-i", str(source()), "-map", "0:a:0", "-ac", "2",
                                   "-ar", str(RATE), "-f", "s16le", "-"])
    a = np.frombuffer(pcm, "<i2").reshape(-1, 2)
    need = FRAMES * BLOCK
    require(abs(len(a) - need) < 3000, ("Độ dài nhạc hiệu", len(a)))
    out = np.zeros((need, 2), np.int16)
    out[:min(need, len(a))] = a[:need]
    return out


def loudness(a):
    """LUFS tích hợp của mẫu int16, đo bằng ebur128 của FFmpeg."""
    a = np.asarray(a, "<i2")
    a = a[:, None] if a.ndim == 1 else a
    log = subprocess.run(["ffmpeg", "-nostats", "-hide_banner", "-f", "s16le", "-ar", str(RATE), "-ac", str(a.shape[1]), "-i", "-",
                          "-af", "ebur128", "-f", "null", "-"], input=a.tobytes(), capture_output=True, check=True).stderr.decode()
    return float(log[log.rindex("Summary:"):].split("I:")[1].split()[0])


def matched(body):
    """Nhạc hiệu chỉnh bằng mức của phần ván, để bước master nâng cả phim lên −14 LUFS mà intro không bị vỡ hay to vọt."""
    level = loudness(body)
    gain = 10 ** ((level - loudness(samples())) / 20) if level > -60 else .5
    return np.int16(np.clip(samples() * min(gain, 1.2), -32000, 32000))


def summary_frames(plan):
    """Số khung giới thiệu ván: từ hết giông tới lúc nước thật đầu tiên của ván bắt đầu."""
    first = next((c for c in plan["scenes"] if c["kind"] == "main" and c.get("move")), None)
    require(first is not None, "Ván không có nước đi")
    return first["from_frame"] - offset(plan) - STORM_FRAMES


def check_summary(n):
    require(n <= SUMMARY_FRAMES, (f"Giới thiệu ván quá {SUMMARY_SECONDS} giây: rút bớt câu ở lượt 0 hoặc dời sang lượt sau",
                                  round(n / FPS, 1), "giây"))
    return n


def gate(plan):
    """Cổng mở đầu bắt buộc của phim dài. Trả về số đo để ghi vào biên bản QA."""
    require(applies(plan), "Cổng mở đầu chỉ dành cho phim dài")
    require(plan.get("brand_intro") == record(), "Phim dài thiếu intro kênh 10 giây hoặc timeline theo chuẩn cũ: phối lại tiếng và timeline")
    head = plan["scenes"][0]
    clear = FRAMES + STORM_FRAMES
    require(head["from_frame"] == FRAMES, ("Giông phải vào ngay sau intro kênh", head["from_frame"]))
    require(plan.get("sound_profile") == "CP08" and head["kind"] == "main" and head["ply"] == 0 and not head.get("move")
            and head["to_frame"] >= clear, "Thiếu giông báo vào trận ngay sau intro kênh")
    require(head.get("caption_frame") == clear and head["voice_start"] >= clear * BLOCK, "MC hoặc phụ đề chen vào lúc đang giông")
    n = check_summary(summary_frames(plan))
    return dict(intro_seconds=FRAMES / FPS, intro_sha256=SHA256, storm_from=FRAMES, storm_to=clear, storm_seconds=STORM_FRAMES / FPS,
                summary_seconds=round(n / FPS, 2), summary_max=SUMMARY_SECONDS, first_move_second=round((clear + n) / FPS, 2))


def verify_picture(count, pixels, reference):
    """So một khung intro trong bản đã mã hóa với tệp gốc (thu nhỏ 1/8, bỏ qua thủy vân ẩn)."""
    small = [np.asarray(x, float)[::8, ::8] for x in (pixels, reference)]
    error = float(np.abs(small[0] - small[1]).mean())
    require(error < 9, ("Hình intro khác bản đã duyệt", count, round(error, 2)))
    return error


if __name__ == "__main__":
    print(table())
