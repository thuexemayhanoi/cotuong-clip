"""Phối khí ngũ cung và chuyển động theo nhịp MC, hoàn toàn tổng hợp trên CPU."""

import math
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, resample_poly, sosfilt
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


def battle_orchestra(track, c, tone, frame, voice_start, voice_stop):
    """Trống da hai bè, tù và và tiếng vọng ngắn. Gõ theo mốc bàn, tránh lấn lời."""
    if not c.get("text"):
        return
    accent = c["role"] == "climax"
    story = c["role"] == "story" or opening_call(c)
    if not (story or accent or c["check"] or c["capture"]):
        return
    rng = np.random.default_rng(frame + 702)
    n = len(track)
    t = np.arange(n) / RATE
    root = THEMES[tone][0] * 0.5
    lead = HIT * BLOCK if c["move"] else voice_start
    # Trống điểm ở lúc hạ quân, sau đó dồn nhịp. Tù và chỉ cất ở điểm nhấn.
    beats = [0, 0.48, 0.74, 1.44, 1.68, 1.92, 2.88, 3.36] if accent else [0, 0.32, 1.92]
    bus = np.zeros(n)
    for i, beat in enumerate(beats):
        a = lead + round(beat * RATE)
        if a >= n:
            break
        u = t[:min(n - a, RATE)]
        angle = 2 * np.pi * ((71 if i % 2 else 89) * u + 1.5 * (-np.expm1(-30 * u)))
        head = np.sin(angle) + 0.5*np.sin(1.57*angle) + 0.32*np.sin(2.14*angle) + 0.22*np.sin(3.25*angle)
        skin = rng.standard_normal(len(u)) * np.exp(-70 * u)
        hit = (head * np.exp(-6.7 * u) + 0.26 * skin) * (-np.expm1(-900 * u))
        bus[a:a + len(u)] += hit * (0.14 if i == 0 else 0.085)
    if story or accent:
        phase = 2 * np.pi * (root * t - 0.23 * (-np.expm1(-11 * t)) + 0.016 * np.sin(29 * t))
        horn = sum(np.sin(k * phase) / k for k in range(1, 7)) + 0.45 * np.sin(1.5 * phase)
        # Đáp lại lời hô bằng quãng năm, lui dần dưới câu giảng.
        reply = np.maximum(0, t - 0.84)
        horn *= (-np.expm1(-9 * t)) * np.exp(-0.84 * t)
        if accent:
            chord = sum(np.sin(k * 3 * np.pi * root * reply) / k for k in range(1, 6))
            horn += 0.80 * chord * (-np.expm1(-6 * reply)) * np.exp(-1.7 * reply)
        bus += horn * 0.078
    duck = np.interp(np.arange(n), [0, voice_start, voice_stop, n], [1, 0.48, 0.48, 1])
    bus *= duck * (1.85 if accent else 1.0 if story else 0.55)
    bus *= np.minimum(1, (n - np.arange(n)) / (0.18 * RATE))
    track += bus


def opening_call(c):
    first, mark, _ = c["text"].partition("!")
    return bool(mark and not any(p in first for p in ".,?…") and 1 <= len(first.split()) <= 5)


def project_call(voice, c):
    """Chỉ nâng cả cụm hô ngắn khi có khoảng nghỉ rõ. Giữ câu sau đúng mẫu gốc."""
    if not opening_call(c):
        return
    step = RATE // 100
    n = min(165, len(voice) // step)
    if n < 50:
        return
    energy = np.mean(voice[:n * step].reshape(n, step)**2, axis=1)
    quiet = energy < 0.009**2
    # Tìm nhịp ngắt ít nhất 140 ms sau câu hô, tránh cắt giữa chữ.
    gap = np.flatnonzero(np.convolve(quiet.astype(int), np.ones(14), "valid") == 14)
    gap = gap[gap >= 35]
    if not len(gap):
        return
    end = (gap[0] + 6) * step
    remaining = np.flatnonzero(~quiet[gap[0]:])
    resume = (gap[0] + remaining[0] if len(remaining) else n) * step
    accent = c["role"] == "climax"
    call = resample_poly(voice[:end], 90 if accent else 94, 100)
    # Giãn riêng khẩu lệnh trong khoảng nghỉ. Không kéo câu giảng theo.
    pcm = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(RATE), "-i", "-",
         "-af", "atempo=0.78" if accent else "atempo=0.86", "-f", "f32le", "-"],
        input=call.astype("<f4").tobytes())
    call = np.frombuffer(pcm, dtype="<f4").astype(float)
    fade = step * 2
    if len(call) < fade or len(call) + fade > resume:
        return
    call[-fade:] *= np.linspace(1, 0, fade)
    voice[:resume - fade] = 0
    voice[:len(call)] = call * np.linspace(1.06, 1.26 if accent else 1.18, len(call))
    voice[resume-fade:resume] *= np.linspace(0, 1, fade)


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
    from .storm_intro import match, eligible
    from v7.sound_cp08 import match_effects
    cinematic = match(plan)
    from . import brand_intro
    # Phim dài: INTRO KÊNH nằm trước cảnh đầu, GIÔNG ở đầu cảnh đầu rồi MC mới nói. Mọi mốc của Master Timeline dời theo.
    skip = brand_intro.FRAMES if brand_intro.leads(plan) else 0  # phim dài hai đối thủ và mọi Short có intro
    started = not brand_intro.applies(plan)  # chỉ phim dài có giông và giới thiệu ván cần đo
    if battle:
        require(style == "M" and not sample, "Nhịp chiến quốc cần bản phối M không khóa thời gian mẫu")
    rng = np.random.default_rng(118)
    frame = skip
    chunks = []
    durations = []
    previous = None
    for i, c in enumerate(plan["scenes"]):
        if not started and c["kind"] == "main" and c["move"]:
            started = True
            brand_intro.check_summary(frame - skip - brand_intro.STORM_FRAMES)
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
        storm = i == 0 and eligible(plan, c, 0)
        if storm:
            lead += brand_intro.STORM_FRAMES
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
        if storm:
            duration = max(duration, brand_intro.STORM_FRAMES)
        durations.append(duration)
        total = duration * BLOCK
        start = lead * BLOCK
        stop = start + len(voice)
        require(stop <= total, "Thoại tràn cảnh")
        music = bed(tone, frame - skip, total, accent, rng)
        if previous not in (None, tone):
            # Đổi chủ đề nhạc: vào mềm 0,4 giây để không gãy sóng ở biên cảnh.
            ramp = min(total, round(0.4 * RATE))
            music[:ramp] *= np.linspace(0, 1, ramp)
        previous = tone
        if storm:  # nhường chỗ cho sấm, nhạc dâng lại khi trời quang
            n = brand_intro.STORM_FRAMES * BLOCK
            music[:n] *= np.interp(np.arange(n), [0, n * .78, n], [.25, .25, 1])
        if len(voice):
            # Chuyển mức mềm trước và sau giọng, giữ nhạc bên dưới lời.
            gain = np.interp(np.arange(total), [0, start, stop, total], [1, 0.285, 0.285, 1])
            music *= gain
        if cinematic and c.get('move'):
            legacy_fx=np.zeros(total)
            fx(legacy_fx,c,tone,rng)
            music+=legacy_fx*.25
        else:
            fx(music,c,tone,rng)
        if battle:
            battle_orchestra(music, c, tone, frame - skip, start, stop)
            project_call(voice, c)
            if accent and len(voice):
                # Tiếng vọng tắt nhanh để dành chỗ cho câu sau.
                voice *= np.interp(np.arange(len(voice)) / RATE, [0, 0.8, 1.35], [1.22, 1.18, 1])
                for delay, level in ((0.073, 0.095), (0.119, 0.055)):
                    a = start + round(delay * RATE)
                    if a < total:
                        music[a:min(a + len(voice), total)] += level * voice[:total - a]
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
        if storm:
            c["caption_frame"] = frame + brand_intro.STORM_FRAMES
        frame += duration
        if cinematic:
            # Mới chỉ thêm bus hội chiến dưới lời thật; nguồn giọng và mốc cue giữ nguyên.
            vocal=np.zeros(total)
            vocal[start:stop]=voice
            effects=match_effects(c,total,frame-duration-skip,vocal,storm)
            stereo=music[:,None]+effects
            chunks.append(np.int16(30000*np.tanh(stereo)))
        else:
            chunks.append(np.int16(30000 * np.tanh(music)))
    plan["frames"] = frame
    if cinematic:
        plan["sound_profile"] = "CP08"
    if style == "M":
        from .mix import shares, SHARE

        plan["mix"] = shares(plan)
        for k, (a, b) in SHARE.items():
            require(a <= plan["mix"][k] <= b, ("Tỷ lệ phối", k, plan["mix"][k]))
    low, high = {"sample": (60, 90), "long": (900, 1800 if plan.get("history") else 1200), "short": (40, 60)}[plan["format"]]
    body = np.concatenate(chunks)
    if skip:
        plan["brand_intro"] = brand_intro.record(plan)
    own = frame - brand_intro.overhead(plan)
    require(low * FPS <= own <= high * FPS, ("Thời lượng", own / FPS))
    if skip:
        body = np.concatenate([brand_intro.matched(body), body])
    wavfile.write(path, RATE, body)
