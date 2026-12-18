"""Phối khí ngũ cung và chuyển động theo nhịp MC, hoàn toàn tổng hợp trên CPU."""

import math
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
from .vo import direction, raw, STYLES
from .audit import require
from .studio import RATE, BLOCK, HIT, FPS

# Giai điệu viết cho từng bản. Dấu nghỉ dùng -1, bậc tính theo ngũ cung.
THEMES = {
    "A": (
        293.66,
        [
            0,
            2,
            4,
            5,
            4,
            -1,
            2,
            1,
            0,
            2,
            1,
            -1,
            0,
            -1,
            3,
            2,
            5,
            7,
            5,
            4,
            2,
            -1,
            3,
            4,
            1,
            2,
            1,
            0,
            2,
            -1,
            -1,
            -1,
        ],
    ),
    "B": (
        220,
        [
            0,
            0,
            3,
            -1,
            2,
            4,
            5,
            4,
            3,
            -1,
            3,
            5,
            6,
            5,
            4,
            -1,
            0,
            2,
            0,
            2,
            4,
            5,
            7,
            -1,
            5,
            -1,
            3,
            4,
            2,
            1,
            0,
            -1,
        ],
    ),
    "C": (
        246.94,
        [
            0,
            -1,
            4,
            5,
            7,
            -1,
            6,
            -1,
            4,
            2,
            -1,
            3,
            4,
            -1,
            -1,
            -1,
            0,
            1,
            2,
            -1,
            4,
            5,
            4,
            3,
            1,
            -1,
            2,
            -1,
            0,
            -1,
            -1,
            -1,
        ],
    ),
}
# 2.400 khung hình. Cả ba bản hạ quân cùng lúc.
DURATIONS = (
    120,
    119,
    105,
    120,
    122,
    127,
    134,
    116,
    120,
    124,
    120,
    110,
    110,
    126,
    116,
    124,
    126,
    116,
    114,
    131,
)


def pitch(base, n):
    return base * 2 ** (n // 5 + [0, 2, 5, 7, 9][n % 5] / 12)


def bed(style, start, count, accent, rng):
    root, theme = THEMES[style]
    span = 60 / STYLES[style][2] / 2
    offset = start * BLOCK
    t0 = np.arange(offset, offset + count) / RATE
    sine = lambda x: np.sin(2 * np.pi * x)
    out = np.zeros(count)
    if style != "A":
        floor = root / 4
        out += (
            0.018
            * (sine(floor * t0) + 0.4 * sine(floor * 1.5 * t0))
            * (0.72 + 0.28 * sine(t0 / (span * 8)))
        )
    for beat in range(
        max(0, int(offset / RATE / span) - 14), 1 + int((offset + count) / RATE / span)
    ):
        delta = round(beat * span * RATE) - offset
        a, b = max(0, delta), min(count, delta + round(RATE * span * 12))
        if a >= b:
            continue
        t = np.arange(a - delta, b - delta) / RATE
        clip = out[a:b]
        n = theme[beat % len(theme)]
        if n >= 0:
            freq = pitch(root, n)
            # Dây gảy, họa âm tắt nhanh hơn dây chính.
            pick = (
                sine(freq * t + 0.033 * (1 - np.exp(-55 * t)))
                + 0.45 * sine(2.002 * freq * t) * np.exp(-3 * t)
                + 0.21 * sine(3.01 * freq * t) * np.exp(-8 * t)
            )
            clip += (
                0.039 * pick * (-np.expm1(-370 * t)) * np.exp(-(4.8 if style == "B" else 3.4) * t)
            )
            if style == "A" and beat % 4 == 0:
                reed = sine(0.5 * freq * t + 0.08 * sine(4.3 * t))
                clip += 0.025 * reed * (-np.expm1(-12 * t)) * np.exp(-1.7 * t)
            if style == "C" and beat % 2 == 0:
                clip += (
                    0.029
                    * (sine(freq * 0.5 * t + 0.035 * sine(5 * t)) + 0.48 * sine(freq * 0.502 * t))
                    * (-np.expm1(-8 * t))
                    * np.exp(-1.22 * t)
                )
                clip += 0.012 * sine(2.011 * freq * t) * np.exp(-2.7 * t) * (-np.expm1(-90 * t))
        if beat % (8 if style == "A" else 4) == 0 or (style == "B" and beat % 8 in (3, 6, 7)):
            freq = 56 if style == "C" else 78
            clip += (
                0.092
                * sine(freq * t + 1.7 * (1 - np.exp(-39 * t)))
                * np.exp(-9 * t)
                * (-np.expm1(-700 * t))
            )
    return out * (1.3 if accent else 1)


def fx(track, c, style, rng):
    accent = c["role"] == "climax"
    center = HIT * BLOCK if c["move"] else 5 * BLOCK
    t = np.arange(len(track) - center) / RATE
    s = track[center:]
    if c["move"]:
        # Gõ gỗ ở chính khung hạ quân và tiếng kim khí khi bắt quân.
        k = 246 if c["capture"] else 387
        s += (
            0.22
            * (
                np.sin(2 * np.pi * k * t)
                + 0.43 * np.sin(2 * np.pi * 2.67 * k * t)
                + 0.28 * rng.normal(size=len(t))
            )
            * np.exp(-36 * t)
        )
        if c["capture"]:
            length = min(center, round(0.29 * RATE))
            air = sosfilt(
                butter(2, [480, 3400], fs=RATE, btype="bandpass", output="sos"),
                rng.normal(size=length),
            )
            track[center - length : center] += (
                air * np.sin(np.linspace(0, np.pi, length)) ** 2 * (0.11 if style == "B" else 0.064)
            )
            for freq in (765, 1239, 2043):
                s += 0.029 * np.sin(2 * np.pi * freq * t) * np.exp(-6 * t)
    if c["check"] or accent:
        for shift in [0, 0.23, 0.44] if style == "B" else [0, 0.34] if style == "C" else [0]:
            u = np.maximum(t - shift, 0)
            s += 0.17 * np.sin(2 * np.pi * (57 * u + 1.8 * (1 - np.exp(-33 * u)))) * np.exp(-7 * u)
        if style == "C":
            for freq in (118, 177, 241, 354, 468.5):
                s += 0.035 * np.sin(2 * np.pi * freq * t) * np.exp(-1.9 * t) * (-np.expm1(-75 * t))
    if c["kind"] == "return" or accent:
        for k, f in enumerate([392, 523.25, 587.33, 784]):
            u = np.maximum(t - 0.065 * k, 0)
            s += 0.04 * np.sin(2 * np.pi * f * u) * np.exp(-5 * u)


def battle_voice(c, speed):
    """Nhịp chiến quốc theo tình huống. Giữ cao độ của preset và lời đã duyệt."""
    if c["role"] == "climax":
        return 0.96
    if c["kind"] == "return" or c["text"].rstrip().endswith("?"):
        return 0.95
    if c["check"] or c["capture"]:
        return 1.075 if c["role"] == "story" else 1.025
    return 1.035 if c["role"] == "story" else speed


def narration(c, style, lead, battle=False):
    text = c["text"]
    if not text:
        return np.zeros(0)
    role = c["role"]
    path = raw(style, role, text)
    hz, a = wavfile.read(path)
    require(hz == RATE and a.ndim == 1 and a.dtype == np.int16, "WAV MC")
    preset, speed, temp = direction(style, role)
    speed *= 1.018 if c["capture"] else (0.977 if text.endswith("?") else 1)
    if battle:
        speed = battle_voice(c, speed)
    speed = max(speed, len(a) / ((c.get("slot", 9999) - lead - 4) * BLOCK))
    require(0.90 <= speed <= 1.13, "Biên tập lại câu quá dài")
    # atempo giữ cao độ và thanh điệu. Không cắt đuôi từ.
    color = ""
    if battle:
        # Nhấn độ rõ của phụ âm, nén nhẹ đỉnh câu, giữ thanh điệu tiếng Việt.
        color = (",equalizer=f=2600:t=q:w=1.1:g=1.8,"
                 "acompressor=threshold=0.16:ratio=1.8:attack=12:release=110")
    pcm = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(path),
            "-af",
            f"highpass=f=75,atempo={speed:.5f}{color}",
            "-f",
            "f32le",
            "-",
        ]
    )
    data = np.frombuffer(pcm, dtype="<f4").astype(float)
    rms = np.sqrt(np.mean(data**2))
    require(rms > 0.001 and np.isfinite(data).all(), "Lời không có tín hiệu")
    c.update(preset=preset, tempo=round(speed, 5), temperature=temp)
    return data * min((0.157 if role == "climax" else 0.132) / rms, 1.12 / np.max(np.abs(data)))


def mix(plan, path):
    style = plan["style"]
    sample = plan["format"] == "sample"
    battle = plan.get("delivery") == "chien_quoc"
    if battle:
        require(style == "M" and not sample, "Nhịp chiến quốc cần bản phối M không khóa thời gian mẫu")
    rng = np.random.default_rng(118)
    frame = 0
    chunks = []
    durations = []
    previous = None
    for i, c in enumerate(plan["scenes"]):
        # Tập phối M: giọng theo vai trò câu, nhạc và hiệu ứng theo diễn biến (c["theme"]).
        tone = c["theme"] if style == "M" else style
        accent = c["role"] == "climax"
        lead = (9 if tone == "C" else 6) if accent else (6 if c["move"] else 4)
        if sample:
            c["slot"] = DURATIONS[i]
        if battle and c["text"] and "slot" not in c:
            if accent:
                lead = HIT + 2 if c["move"] else 12
            elif c["kind"] == "return":
                lead = 10
        voice = narration(c, style, lead, battle)
        tail = 12 if c["text"].endswith("?") or accent else 6
        if battle and c["text"] and "slot" not in c:
            if accent or c["text"].endswith("?"):
                tail = 16
            elif c["capture"]:
                tail = 5
        duration = c.get(
            "slot",
            max(
                141 if plan["format"] == "short" else 38,
                lead + math.ceil(len(voice) / BLOCK) + tail,
            ),
        )
        if c.get("pace_min") and "slot" not in c:
            # Lượt quá ngắn so với nhịp tối thiểu: đệm nhạc cuối lượt, tối đa 2,5 giây (không kéo dài bằng cảnh chờ).
            spent = sum(durations[c["pace_from"]:i]) + duration
            if spent < c["pace_min"]:
                duration += min(c["pace_min"] - spent, 75)
        durations.append(duration)
        total = duration * BLOCK
        start = lead * BLOCK
        stop = start + len(voice)
        require(stop <= total, "Thoại tràn cảnh")
        music = bed(tone, frame, total, accent, rng)
        if previous not in (None, tone):
            # Đổi chủ đề nhạc: vào mềm 0,4 giây để không gãy sóng ở biên cảnh.
            ramp = min(total, round(0.4 * RATE))
            music[:ramp] *= np.linspace(0, 1, ramp)
        previous = tone
        if len(voice):
            # Chuyển mức mềm trước và sau giọng, giữ nhạc bên dưới lời.
            gain = np.interp(np.arange(total), [0, start, stop, total], [1, 0.285, 0.285, 1])
            music *= gain
        fx(music, c, tone, rng)
        music[start:stop] += voice
        if i == 0:
            music[: BLOCK * 3] *= np.linspace(0, 1, BLOCK * 3)
        if i == len(plan["scenes"]) - 1:
            fade = min(total - stop, RATE)
            if fade:
                music[-fade:] *= np.linspace(1, 0, fade)
        c.update(
            from_frame=frame,
            to_frame=frame + duration,
            voice_start=frame * BLOCK + start,
            voice_samples=len(voice),
            hit_frame=frame + HIT if c["move"] else None,
        )
        frame += duration
        chunks.append(np.int16(30000 * np.tanh(music)))
    plan["frames"] = frame
    if style == "M":
        from .mix import shares, SHARE

        plan["mix"] = shares(plan)
        for k, (a, b) in SHARE.items():
            require(a <= plan["mix"][k] <= b, ("Tỷ lệ phối", k, plan["mix"][k]))
    low, high = {"sample": (60, 90), "long": (900, 1800 if plan.get("history") else 1200), "short": (40, 60)}[plan["format"]]
    require(low * FPS <= frame <= high * FPS, ("Thời lượng", frame / FPS))
    wavfile.write(path, RATE, np.concatenate(chunks))
