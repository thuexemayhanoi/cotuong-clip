"""Mở đầu video dài. ĐÂY LÀ NƠI DUY NHẤT đặt số đo; tài liệu, đề bài và cổng QA đều lấy từ đây.

Chủ kênh duyệt ngày 22/12/2026. Ba phần nối nhau, không chồng lên nhau:
1. INTRO KÊNH  10 giây, tệp cố định `assets/brand/mo-man-10s.mp4`, nhạc hiệu của kênh.
2. GIÔNG        3 giây, trời đen phủ kín bàn cờ, hai tia sét rạch ngang, tiếng sấm. MC chưa nói, chưa có phụ đề.
3. GIỚI THIỆU VÁN tối đa 30 giây, trời đã quang, MC tóm tắt trận đấu. Hết phần này là nước đầu tiên của ván.

Cả ba nằm trong Master Timeline nên phụ đề, chương, mốc chạm quân, ô 3D và cổng QA tự dời theo; không ghép tay sau khi dựng.

Shorts (chủ kênh duyệt ngày 23/12/2026): mọi Short dựng mới mở bằng INTRO SHORTS 10 giây, tệp cố định
`assets/brand/mo-man-short-10s.mp4` (khung dọc 1080×1920, cùng nhạc hiệu từng bit, cùng cảnh 3D và bàn cờ). Không có
giông, không có giới thiệu ván. In bảng chuẩn: `python -m klib.brand_intro shorts`.
In bảng chuẩn: `python -m klib.brand_intro`. Đổi intro thì thay tệp và SHA-256 bên dưới (cần chủ kênh duyệt)."""
import json
import re
import subprocess
import sys
import tempfile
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
SHORT_FILE = FILE.with_name("mo-man-short-10s.mp4")
SHORT_SHA256 = "3fed781b6775fde1bea898b1b74f7235eccf435afd6e5f9a0a6651b38dc34870"
SHORT_SIZE = (1080, 1920)


def applies(plan):
    """Mọi phim dài có hai đối thủ. Shorts và đoạn mẫu không có intro."""
    return plan.get("format") == "long" and len(plan.get("players", [])) == 2


def applies_short(plan):
    """Mọi Short (khổ dọc) dựng mới."""
    return plan.get("format") == "short"


def leads(plan):
    """Phim có intro ở đầu Master Timeline: phim dài hai đối thủ hoặc Short."""
    return applies(plan) or applies_short(plan)


def offset(plan):
    """Số khung intro nằm trước cảnh đầu. Timeline cũ không có khóa này nên giữ nguyên bằng 0."""
    return (plan.get("brand_intro") or {}).get("frames", 0)


@lru_cache(None)
def source():
    require(FILE.is_file() and digest(FILE) == SHA256, "Thiếu hoặc sai tệp intro thương hiệu")
    return FILE


@lru_cache(None)
def short_source():
    require(SHORT_FILE.is_file() and digest(SHORT_FILE) == SHORT_SHA256, "Thiếu hoặc sai tệp intro Shorts")
    return SHORT_FILE


def record(plan=None):
    if plan is not None and applies_short(plan):
        short_source()
        return dict(frames=FRAMES, sha256=SHORT_SHA256, storm_frames=0, format="short")
    source()
    return dict(frames=FRAMES, sha256=SHA256, storm_frames=STORM_FRAMES)


def overhead(plan):
    """Khung intro (và giông của phim dài), không tính vào thời lượng của phần ván: 15–30 phút phim dài, 40–60 giây Short."""
    return offset(plan) + (plan.get("brand_intro") or {}).get("storm_frames", STORM_FRAMES) if offset(plan) else 0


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


def short_table():
    """Bảng chuẩn mở đầu Shorts. `klib/test_brand_short.py` bắt buộc AGENTS.md chép đúng nguyên văn."""
    return "\n".join([
        "| Thứ tự | Phần | Giây | Khung (30 fps) | Người xem thấy và nghe | MC nói? |",
        "|---|---|---|---|---|---|",
        f"| 1 | INTRO SHORTS | 0–{FRAMES / FPS:g} | 0–{FRAMES - 1} | Tệp cố định `assets/brand/mo-man-short-10s.mp4`, khổ dọc: trận 3D, nhạc hiệu, bàn cờ, tên kênh | Không |",
        f"| 2 | NỘI DUNG SHORT | từ giây {FRAMES / FPS:g} | từ khung {FRAMES} | Cảnh đầu của Short; phụ đề, mốc chạm quân và giây trong JSON dời thêm {FRAMES / FPS:g} giây | Có |"])


def pictures(plan=None):
    """300 khung RGB theo đúng thứ tự: 1920×1080 của phim dài, hoặc 1080×1920 khi plan là Short."""
    short = plan is not None and (applies_short(plan) or (plan.get("brand_intro") or {}).get("format") == "short")
    path, size = (short_source(), SHORT_SIZE) if short else (source(), SIZE)
    count = 0
    with av.open(str(path)) as src:
        for frame in src.decode(video=0):
            require((frame.width, frame.height) == size and count < FRAMES, "Quy cách intro")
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
    music = samples() if np.ndim(body) == 2 else samples().astype(np.int32).mean(1).astype(np.int16)  # Short phối mono
    gain = 10 ** ((level - loudness(music)) / 20) if level > -60 else .5
    return np.int16(np.clip(music * min(gain, 1.2), -32000, 32000))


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


def gate_short(plan):
    """Cổng mở đầu bắt buộc của Short dựng qua Master Timeline."""
    require(applies_short(plan), "Cổng intro Shorts chỉ dành cho Short")
    require(plan.get("brand_intro") == record(plan), "Short thiếu intro Shorts 10 giây hoặc timeline theo chuẩn cũ: phối lại tiếng và timeline")
    require(plan["scenes"][0]["from_frame"] == FRAMES, ("Cảnh đầu phải vào ngay sau intro Shorts", plan["scenes"][0]["from_frame"]))
    return dict(intro_seconds=FRAMES / FPS, intro_sha256=SHORT_SHA256, content_from=FRAMES)


def shift_srt(text, seconds=FRAMES / FPS):
    """Dời mọi mốc SRT thêm `seconds` giây (phụ đề của Short sau khi nối intro)."""
    def move(m):
        h, mi, se, ms = map(int, m.groups())
        t = round(((h * 60 + mi) * 60 + se) * 1000 + ms + seconds * 1000)
        return f"{t // 3600000:02d}:{t // 60000 % 60:02d}:{t // 1000 % 60:02d},{t % 1000:03d}"
    return re.sub(r"(\d\d):(\d\d):(\d\d),(\d\d\d)", move, text)


def _pcm(path, channels):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-map", "0:a:0", "-ac", str(channels),
                                   "-ar", str(RATE), "-f", "s16le", "-"])
    return np.frombuffer(raw, "<i2").reshape(-1, channels)


def prepend_short(src, dest, watermark=None):
    """Nối INTRO SHORTS trước một Short đã dựng (cho các luồng không dựng qua Master Timeline).

    Gọi trước bước thủy vân XQW1 toàn tệp, master và cổng tên MC, để ba bước đó phủ cả intro. Luồng tự nhúng thủy vân
    vào từng khung thì truyền `watermark` (đối tượng Watermark của chính Short) để intro cũng mang thủy vân.
    Nhạc hiệu chỉnh bằng mức của phần nội dung như phim dài, không to vọt khi master."""
    src, dest = Path(src), Path(dest)
    require(src.resolve() != dest.resolve() and not dest.exists(), ("Không ghi đè", dest.name))
    info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(src)]))["streams"]
    v = next(x for x in info if x["codec_type"] == "video")
    a = next((x for x in info if x["codec_type"] == "audio"), None)
    require((v["width"], v["height"]) == SHORT_SIZE and v["avg_frame_rate"] == "30/1" and a is not None, "Short phải 1080×1920, 30 khung/giây, có tiếng")
    ch = min(2, int(a["channels"]))
    body = _pcm(src, ch)
    music = samples() if ch == 2 else samples().astype(np.int32).mean(1, keepdims=True).astype(np.int16)
    level = loudness(body)
    gain = 10 ** ((level - loudness(music)) / 20) if level > -60 else .5
    music = np.int16(np.clip(music * min(gain, 1.2), -32000, 32000))
    tmp = dest.with_name(dest.stem + ".tam.mp4")
    with tempfile.TemporaryDirectory() as d:
        wav = Path(d) / "tieng.wav"
        from scipy.io import wavfile
        wavfile.write(wav, RATE, np.concatenate([music, body]))
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % SHORT_SIZE, "-r", str(FPS),
                              "-i", "-", "-i", str(wav), "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                              "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-colorspace", "bt709", "-color_primaries", "bt709",
                              "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
        n = 0
        try:
            for pixels in pictures(dict(format="short")):
                if watermark is not None:
                    from PIL import Image
                    pixels = np.asarray(watermark.apply(Image.fromarray(pixels)))
                p.stdin.write(np.ascontiguousarray(pixels).tobytes())
                n += 1
            with av.open(str(src)) as box:
                for fr in box.decode(video=0):
                    p.stdin.write(fr.reformat(format="rgb24", src_colorspace="ITU709").to_ndarray().tobytes())
                    n += 1
        finally:
            p.stdin.close()
        require(p.wait() == 0, "Lỗi mã hóa khi nối intro Shorts")
    tmp.replace(dest)
    return dict(intro_frames=FRAMES, frames=n, intro_sha256=SHORT_SHA256, music_gain_db=round(20 * np.log10(min(gain, 1.2)), 2))


def verify_short(path):
    """Kiểm một Short đã giao: 10 giây đầu đúng INTRO SHORTS đã duyệt (hình và nhạc hiệu), có nội dung phía sau."""
    marks = {f: x for f, x in enumerate(pictures(dict(format="short"))) if f % 45 == 0 or f == FRAMES - 1}
    errors, shift, count = [], [], 0
    with av.open(str(path)) as box:
        st = box.streams.video[0]
        cc = st.codec_context
        require((cc.width, cc.height) == SHORT_SIZE, "Short phải 1080×1920")
        # Thiếu thẻ BT.709 thì điện thoại và YouTube tự đoán ma trận màu: đỏ ngả cam, xanh nhạt đi.
        require(_tags(path) == dict(color_space="bt709", color_primaries="bt709", color_transfer="bt709"),
                ("Short phải gắn thẻ màu BT.709", _tags(path)))
        for fr in box.decode(video=0):
            if count in marks:
                got = fr.reformat(format="rgb24", src_colorspace="ITU709").to_ndarray()
                ref = marks.pop(count)
                errors.append(verify_picture(count, got, ref))
                shift.append((got.astype(float) - ref).reshape(-1, 3).mean(0))
            count += 1
    require(not marks and count > FRAMES + FPS, ("Short thiếu intro hoặc thiếu nội dung", count))
    # Lệch đều cả ba kênh (thủy vân, nén) thì không đổi sắc; lệch giữa các kênh là đổi màu.
    tint = np.mean(shift, 0)
    require(float(np.ptp(tint)) < 1.5, ("Màu intro bị ngả", [round(float(x), 2) for x in tint]))
    got = _pcm(path, 1)[:FRAMES * BLOCK, 0].astype(float)
    ref = samples().astype(float).mean(1)[:len(got)]
    # Bước master lấy mẫu lại ở 192 kHz nên tiếng có thể trễ vài mẫu: so tương quan trong khoảng lệch ±100 ms.
    n, span = len(got), RATE // 10
    x = np.fft.irfft(np.fft.rfft(got, 2 * n) * np.conj(np.fft.rfft(ref, 2 * n)))
    near = np.r_[x[:span], x[-span:]]
    k = int(np.argmax(near))
    lag = k if k < span else k - 2 * span
    corr = float(near[k] / (np.linalg.norm(got) * np.linalg.norm(ref) + 1e-9))
    require(corr > .99 and abs(lag) <= RATE // 20, ("Sai nhạc hiệu ở intro Shorts", round(corr, 4), lag))
    return dict(intro_seconds=FRAMES / FPS, intro_sha256=SHORT_SHA256, picture_error=round(max(errors), 2),
                pictures_checked=len(errors), color="bt709", tint=round(float(np.ptp(tint)), 2),
                music_correlation=round(corr, 4), music_lag_ms=round(1000 * lag / RATE, 1), frames=count)


def _tags(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=color_space,color_primaries,color_transfer", "-of", "json", str(path)])
    return {k: v for k, v in json.loads(out)["streams"][0].items() if k.startswith("color")}


def verify_picture(count, pixels, reference):
    """So một khung intro trong bản đã mã hóa với tệp gốc (thu nhỏ 1/8, bỏ qua thủy vân ẩn)."""
    small = [np.asarray(x, float)[::8, ::8] for x in (pixels, reference)]
    error = float(np.abs(small[0] - small[1]).mean())
    require(error < 9, ("Hình intro khác bản đã duyệt", count, round(error, 2)))
    return error


if __name__ == "__main__":
    if sys.argv[1:2] == ["shorts"]:
        print(short_table())
    elif sys.argv[1:2] == ["noi"]:        # python -m klib.brand_intro noi <short.mp4> <ra.mp4>: nối intro cho luồng làm tay
        print(json.dumps(prepend_short(sys.argv[2], sys.argv[3]), ensure_ascii=False))
    elif sys.argv[1:2] == ["kiem"]:       # python -m klib.brand_intro kiem <short.mp4>
        print(json.dumps(verify_short(sys.argv[2]), ensure_ascii=False))
    else:
        print(table())
