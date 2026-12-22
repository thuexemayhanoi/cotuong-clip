"""Mở đầu video dài: intro thương hiệu 10 giây → giông 2 giây báo vào trận → giới thiệu ván tối đa 30 giây → nước đầu.

Chủ kênh duyệt ngày 22/12/2026. Intro là một phần của Master Timeline: cảnh đầu của ván bắt đầu ở khung 300, nên phụ đề,
chương, mốc chạm quân, ô 3D và các cổng QA tự dời theo, không ghép tay sau khi dựng.
Tệp gốc `assets/brand/mo-man-10s.mp4` dựng từ `v7/brand`; đổi intro thì thay tệp và SHA-256 bên dưới."""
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
GAME_INTRO_SECONDS = 30                      # giới thiệu ván, tính từ hết intro tới lúc nước đầu bắt đầu
GAME_INTRO_FRAMES = GAME_INTRO_SECONDS * FPS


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
    return dict(frames=FRAMES, sha256=SHA256)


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


def game_intro(plan):
    """Số khung từ hết intro tới lúc nước thật đầu tiên của ván bắt đầu."""
    scenes = plan["scenes"]
    first = next((c for c in scenes if c["kind"] == "main" and c.get("move")), None)
    require(first is not None, "Ván không có nước đi")
    return first["from_frame"] - offset(plan)


def check_start(n):
    """n khung đã qua kể từ hết intro khi nước thật đầu tiên bắt đầu."""
    require(n <= GAME_INTRO_FRAMES,
            ("Giới thiệu ván quá 30 giây: rút bớt câu ở lượt 0 hoặc dời sang lượt sau", round(n / FPS, 1), "giây"))
    return n


def gate(plan):
    """Cổng mở đầu bắt buộc của phim dài. Trả về số đo để ghi vào biên bản QA."""
    from v7.sound_cp08 import INTRO_FRAMES

    require(applies(plan), "Cổng mở đầu chỉ dành cho phim dài")
    require(plan.get("brand_intro") == record(), "Phim dài thiếu intro thương hiệu 10 giây")
    head = plan["scenes"][0]
    require(head["from_frame"] == FRAMES, ("Ván phải vào ngay sau intro", head["from_frame"]))
    require(plan.get("sound_profile") == "CP08" and head["kind"] == "main" and head["ply"] == 0 and not head.get("move")
            and head["to_frame"] - head["from_frame"] >= INTRO_FRAMES, "Thiếu giông 2 giây báo vào trận ngay sau intro")
    n = check_start(game_intro(plan))
    return dict(intro_seconds=FRAMES / FPS, intro_sha256=SHA256, thunder_frame=FRAMES, game_intro_seconds=round(n / FPS, 2),
                game_intro_max=GAME_INTRO_SECONDS, first_move_second=round((FRAMES + n) / FPS, 2))


def verify_picture(count, pixels, reference):
    """So một khung intro trong bản đã mã hóa với tệp gốc (thu nhỏ 1/8, bỏ qua thủy vân ẩn)."""
    small = [np.asarray(x, float)[::8, ::8] for x in (pixels, reference)]
    error = float(np.abs(small[0] - small[1]).mean())
    require(error < 9, ("Hình intro khác bản đã duyệt", count, round(error, 2)))
    return error
