"""Tiếng trận cho nước ăn quân của phim dài (chủ kênh nghe duyệt 22/12/2026, giảm còn 60% âm lượng bản nghe thử).

Tổng hợp nguyên bản ở 48 kHz, không mẫu thu ngoài: ngựa hí, voi rống, lính hò, xe lăn, đá nổ dội, trống và gió.
Điểm chạm luôn ở khung 16 (hit_frame). Nước không ăn quân và nhánh biến không dùng lớp này."""
import numpy as np
from scipy.signal import fftconvolve, lfilter, sawtooth

from v6 import sfx
from v6.sfx import SR, bp, lp

from . import foley
from .sound_cp08 import BLOCK, hoof_run, long_move_bus, material_hit, movable, pan_add, taper, unit, voice_duck

HIT = 16 * BLOCK
SPAN = 5 * SR        # đúng độ dài cảnh đánh ở ô 3D bên trái
VOLUME = 0.6         # chủ kênh: "giảm âm lượng đi 40%" so với bản nghe thử
SAMPLE_GAIN = 1.4    # mức của bản nghe thử
MASTER = 0.9         # klib.master nâng cả phim khoảng 1 dB, trừ trước để ra đúng 60%
UNDER_VOICE = 0.62   # khi MC đang nói: nhường thêm khoảng 4 dB, vẫn còn nghe tiếng trận


def resonate(x, hz, width):
    r = np.exp(-np.pi * width / SR)
    return lfilter([1 - r], [1, -2 * r * np.cos(2 * np.pi * hz / SR), r * r], x)


def whinny(seed):
    """Ngựa hí: vút lên, rung dần rồi xuống, kết bằng tiếng khịt mũi."""
    r = np.random.default_rng(seed)
    d = 1.55
    n = int(d * SR)
    t = np.arange(n) / SR
    f = np.interp(t, [0, .10, .30, .60, 1.0, 1.35, d], [480, 980, 1180, 1010, 760, 520, 380]) * r.uniform(.94, 1.06)
    depth = np.interp(t, [0, .25, .6, d], [.01, .05, .13, .16])
    shake = 2 * np.pi * np.cumsum(np.interp(t, [0, .5, d], [13, 11, 8])) / SR
    f = f * (1 + depth * np.sin(shake) + .012 * unit(lp(r.normal(size=n), 40)))
    phase = 2 * np.pi * np.cumsum(f) / SR
    x = np.tanh(1.3 * sum(np.sin(phase * h + .3 * h) / h ** .75 for h in range(1, 9)))
    x += .35 * np.sin(2 * np.pi * np.cumsum(f * 1.47) / SR) + .5 * unit(bp(r.normal(size=n), 700, 5200))
    x = .15 * x + unit(resonate(x, 1250, 260)) + .7 * unit(resonate(x, 2600, 420)) + .35 * unit(resonate(x, 3900, 600))
    level = np.interp(t, [0, .05, .25, .7, 1.2, d], [0, .6, 1, .85, .45, 0])
    level = level * (1 - .42 * np.clip(depth * 6, 0, 1) * (.5 + .5 * np.cos(shake)))
    out = np.zeros(n + int(.45 * SR))
    out[:n] = unit(x * level)
    m = int(.5 * SR)
    u = np.arange(m) / SR
    snort = unit(bp(r.normal(size=m), 160, 1700) * (.55 + .45 * np.sin(2 * np.pi * 27 * u)))
    out[-m:] += .38 * snort * np.exp(-u * 7) * np.minimum(1, u * 60)
    return unit(out)


def war_cry(seed, men=46, seconds=1.25):
    """Đám đông lính hò: nhiều giọng nam lệch nhau, âm "a" và "ơ", trải hai bên tai."""
    r = np.random.default_rng(seed)
    out = np.zeros((int((seconds + .35) * SR), 2))
    for _ in range(men):
        length = r.uniform(.6, 1) * seconds
        m = int(length * SR)
        t = np.arange(m) / SR
        f = r.uniform(125, 235) * np.interp(t / length, [0, .18, .6, 1], [.82, 1.22, 1.12, .78])
        f = f * (1 + .018 * np.sin(2 * np.pi * r.uniform(4, 7) * t + r.uniform(0, 6)) + .02 * unit(lp(r.normal(size=m), 25)))
        throat = sawtooth(2 * np.pi * np.cumsum(f) / SR) + .35 * r.normal(size=m)
        k = r.uniform(.9, 1.13)
        mouth = ((760, 110), (1220, 150), (2650, 260)) if r.random() < .65 else ((560, 110), (1050, 150), (2500, 260))
        v = sum(unit(resonate(throat, hz * k, width)) * w for (hz, width), w in zip(mouth, (1, .75, .4)))
        v = lp(v * np.interp(t / length, [0, .08, .55, 1], [0, 1, .8, 0]), r.uniform(2600, 6000))
        pan_add(out, unit(v), int(r.uniform(0, .22) * SR), r.uniform(.4, 1), r.uniform(-.9, .9))
    return out / np.max(np.abs(out))


def rolling(seconds, seed):
    """Xe lăn: gỗ lọc cọc, trục kẽo kẹt, sỏi lạo xạo."""
    r = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    x = .9 * unit(lp(r.normal(size=n), 170, 3)) + .28 * unit(bp(r.normal(size=n), 900, 4200))
    for k in np.arange(0, seconds - .2, .085):
        i = int((k + r.uniform(0, .025)) * SR)
        y = material_hit('wheel', int(seed + k * 999))[:int(.12 * SR)]
        y = y * np.exp(-np.arange(len(y)) / SR * 26)
        x[i:i + len(y)] += y[:n - i] * r.uniform(.3, .75)
    swing = np.sin(2 * np.pi * 2.6 * t)
    creak = np.sin(2 * np.pi * np.cumsum(520 + 130 * swing) / SR) * np.clip(swing, 0, 1) ** 3
    return unit(x + .16 * unit(bp(np.tanh(4 * creak) + .3 * r.normal(size=n) * np.abs(creak), 400, 2600))) * taper(n, 60)


def _stereo(bus, x, at, gain):
    m = min(len(x), len(bus) - at)
    if m > 0:
        bus[at:at + m] += gain * x[:m]


def is_battle(c):
    return bool(c.get('move') and c.get('kind') == 'main' and c.get('capture'))


def battle_bus(c, total, frame):
    """Bus stereo của một nước ăn quân. Dài tối đa 5 giây, tắt mềm ở cuối cảnh."""
    bus = np.zeros((total, 2))
    if not is_battle(c):
        return bus
    t = movable(c)
    s = 6301 + frame * 13
    n = min(total, SPAN)
    base = long_move_bus(c, SPAN, frame) * 1.55
    for ch in (0, 1):
        wind = sfx.distant_army(SPAN / SR + .02, s + ch) [:SPAN] + sfx.wind_flags(SPAN / SR + .02, s + 5 + ch)[:SPAN]
        base[:, ch] += .10 * wind * np.interp(np.arange(SPAN), [0, .08 * SR, 3.4 * SR, SPAN - 1], [0, 1, 1, 0])
    hall = np.zeros((SPAN, 2))
    if t == 'n':
        pan_add(hall, hoof_run(s + 1, 'gallop'), 0, .34, (-.6, .2))
        pan_add(hall, whinny(s), int(.62 * SR), .30, (.05, .3))
        pan_add(hall, sfx.sword_clash(s), HIT, .16, .3)
    elif t == 'b':
        pan_add(hall, unit(foley.trumpet(s)), int(.05 * SR), .36, (-.35, .2))
        for k in (2, 9, 16):
            pan_add(hall, unit(foley.earth(s + k, True)), k * BLOCK, .34 if k == 16 else .24, -.2)
    elif t == 'r':
        pan_add(hall, rolling(1.0, s), 0, .40, (-.6, .3))
        pan_add(hall, hoof_run(s + 1, 'gallop'), 0, .26, (-.5, .3))
        pan_add(hall, whinny(s + 3), int(1.05 * SR), .17, .35)
        pan_add(hall, unit(foley.earth(s, True)), HIT, .34, .3)
    elif t == 'c':
        pan_add(hall, unit(sfx.trebuchet_launch(s)), round(HIT * .2), .34, -.5)
        pan_add(hall, unit(sfx.impact_boom(s)), HIT, .62, .35)
        _stereo(hall, war_cry(s + 7, 26, 1.0), HIT + int(.35 * SR), .22)
    else:                                  # Tốt, Sĩ, Tướng: bộ binh xung phong
        _stereo(hall, war_cry(s), 0, .42)
        pan_add(hall, sfx.sword_clash(s), HIT, .17, .25)
        pan_add(hall, material_hit('shield', s + 9), HIT + 9 * BLOCK, .24, .35)
        pan_add(hall, sfx.sword_clash(s + 4), HIT + 10 * BLOCK, .11, .1)
    pan_add(hall, unit(sfx.war_drum(s)), HIT, .26, 0)
    r = np.random.default_rng(s)           # vọng thung lũng ngắn
    u = np.arange(int(.9 * SR)) / SR
    for ch in (0, 1):
        room = bp(r.normal(size=len(u)), 150, 2600) * np.exp(-5 * u) * np.clip((u - .04) * 25, 0, 1)
        echo = fftconvolve(hall[:, ch], room / np.linalg.norm(room))[:SPAN]
        hall[:, ch] += echo * .22 * np.linalg.norm(hall[:, ch]) / max(1e-9, np.linalg.norm(echo))
    bus[:n] = (base + hall)[:n] * SAMPLE_GAIN * VOLUME * MASTER
    fade = min(n, int(.18 * SR))
    if total <= SPAN:                      # cảnh ngắn hơn trận đánh: không cắt cụt tiếng
        bus[n - fade:n] *= np.linspace(1, 0, fade)[:, None]
    return bus


def room_for_voice(vocal):
    """1 khi MC nghỉ, UNDER_VOICE khi MC nói; cùng đường bao với lớp CP08."""
    d = voice_duck(vocal)
    return UNDER_VOICE + (1 - UNDER_VOICE) * np.clip((d - .27) / .73, 0, 1)
