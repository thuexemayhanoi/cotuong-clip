"""Loạt 60 Shorts "Thế cờ cổ": đố một thế trong kỳ phổ xưa, không lộ đáp án trong hình hay lời.

Nội dung nằm trong klib/scripts/the_co/60.json (thế cờ, lời đọc, SEO). Bàn và quân ngọc V5, khung dọc 1080×1920.
Một lượt mã hóa duy nhất: INTRO SHORTS 10 giây (klib/brand_intro.py) nối thẳng vào nội dung.

    python -m klib.the_co kiem                 # kiểm 60 thế: nước hợp lệ, đường thắng tới chiếu bí, bẫy đúng luật
    python -m klib.the_co loi TC01             # plan cho klib.speech
    cache/v5/tts/bin/python -m klib.speech out/the_co/TC01.plan.json
    python -m klib.the_co dung TC01            # mp4, srt, jpg, json SEO, timeline
    python -m klib.namegate post out/the_co/TC01/TC01.mp4
    python -m klib.the_co tieng TC01           # phối lại riêng phần tiếng khi đổi SOUND, giữ nguyên hình
    python -m klib.the_co dong TC01            # đóng XQW1 cho clip đã duyệt: dựng lại hình có thủy vân, chép nguyên tiếng
    python -m klib.the_co qa TC01              # kiểm intro, thời lượng, âm lượng, SRT
"""
import json
import math
import re
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.io import wavfile

import engine
from jade import disc, jade
from . import brand_intro, digest
from .audit import require
from .namegate import passed, pre, require_clean, strings
from .speech import voice_file
from .studio import music, note, stamp

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(__file__).parent / "scripts/the_co/60.json"
OUT = ROOT / "out/the_co"
W, H, FPS, RATE = 1080, 1920, 30, 48000
BLOCK = RATE // FPS
I = brand_intro.FRAMES
GOLD, CREAM, TEAL, MUTED, RED, DARK = "#ffdb92", "#fff6db", "#8cf2da", "#9fb9b6", "#ff5a43", "#061422"
SANS, SERIF = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
BX, BY, BW, BH = 45, 420, 900, 996           # bàn cờ; chừa mép phải cho cột nút của Shorts
SC = BW / 840
MIDDLE = 495
TARGET = 52                                  # giây nội dung, chưa tính 10 giây intro
SOUND = 2                                    # đời phối tiếng; đổi cách phối thì tăng số rồi chạy lệnh tieng
STEP = 16                                    # khung từ lúc nhấc quân tới lúc đặt xuống


# ---------- dữ liệu ----------
def episodes():
    return json.loads(DATA.read_text())


def episode(code):
    return next(e for e in episodes() if e["id"] == code)


def gives_check(fen):
    return bool(engine.ff.gives_check(engine.V, fen, []))


def check(e):
    """Mọi khẳng định trong clip phải kiểm lại được bằng luật cờ."""
    require(engine.ff.validate_fen(e["fen"], engine.V) == 1 and e["fen"].split()[1] == "w", (e["id"], "FEN"))
    fen = e["fen"]
    for m in e["loi_giai"]:
        fen = engine.step(fen, m)
    if e["dich"] == "thang" and e["chieu_bi"]:
        require(not engine.legal(fen) and gives_check(fen), (e["id"], "đường thắng chưa tới chiếu bí"))
        require((len(e["loi_giai"]) + 1) // 2 == e["chieu_bi"], (e["id"], "số nước chiếu bí"))
    if e.get("bay"):
        fen = e["fen"]
        require(e["bay"][0] != e["loi_giai"][0] and e["bay"][0] not in e.get("cung_thang", []), (e["id"], "bẫy trùng nước thắng"))
        for m in e["bay"]:
            fen = engine.step(fen, m)
        if e.get("bay_bi"):
            require(not engine.legal(fen) and gives_check(fen) and fen.split()[1] == "w", (e["id"], "bẫy: Đỏ chưa bị chiếu bí"))
    if e.get("doa"):
        nul = " ".join([e["fen"].split()[0], "b", "-", "-", "0", "1"])
        fen = engine.step(nul, e["doa"])
        require(not engine.legal(fen) and gives_check(fen), (e["id"], "nước dọa không chiếu bí"))
    return True


def plan(e):
    """Lời đọc theo cảnh cho klib.speech."""
    return dict(id=e["id"], format="short", scenes=[dict(kind=k, text=t) for k, t in e["loi"]])


# ---------- chữ và hình ----------
@lru_cache(None)
def font(size, face=SANS):
    return ImageFont.truetype(face, size)


def fit(s, size, width, face=SANS):
    while font(size, face).getlength(s) > width and size > 20:
        size -= 1
    return size


def wrap(s, size, width, face=SANS):
    lines, line = [], ""
    for w in s.split():
        t = (line + " " + w).strip()
        if line and font(size, face).getlength(t) > width:
            lines.append(line)
            line = w
        else:
            line = t
    return lines + [line] if line else lines


def rgba(im):
    a = np.asarray(im).astype(np.float32)
    return a[..., :3], a[..., 3:] / 255


@lru_cache(512)
def text(s, size, color=CREAM, face=SERIF, width=900, glow=True):
    """Ảnh chữ nền trong, có bóng tối để đọc rõ trên mọi nền."""
    size = fit(s, size, width - 30, face)
    f = font(size, face)
    w, h = int(f.getlength(s)) + 60, int(size * 1.7)
    im = Image.new("RGBA", (w, h))
    if glow:
        ImageDraw.Draw(im).text((w / 2, h / 2 + 3), s, font=f, fill="#000000d0", anchor="mm", stroke_width=5, stroke_fill="#000000d0")
        im = im.filter(ImageFilter.GaussianBlur(5))
    ImageDraw.Draw(im).text((w / 2, h / 2), s, font=f, fill=color, anchor="mm")
    return rgba(im)


def paste(frame, sprite, cx, cy, alpha=1.0, zoom=1.0):
    rgb, a = sprite
    if zoom != 1.0:
        size = (max(2, round(rgb.shape[1] * zoom)), max(2, round(rgb.shape[0] * zoom)))
        rgb = cv2.resize(rgb, size, interpolation=cv2.INTER_LINEAR)
        a = cv2.resize(a, size, interpolation=cv2.INTER_LINEAR)[..., None]
    h, w = rgb.shape[:2]
    x, y = round(cx - w / 2), round(cy - h / 2)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or alpha <= 0:
        return
    s = np.s_[y0 - y:y1 - y, x0 - x:x1 - x]
    k = a[s] * alpha
    box = frame[y0:y1, x0:x1]
    box[:] = np.uint8(box * (1 - k) + rgb[s] * k)


def shape(w, h, draw):
    """Hình vẽ khử răng cưa bằng ảnh gấp đôi."""
    im = Image.new("RGBA", (2 * w, 2 * h))
    draw(ImageDraw.Draw(im))
    return rgba(im.resize((w, h), Image.Resampling.LANCZOS))


@lru_cache(None)
def stone(c, lit=False):
    im = Image.new("RGBA", (124, 128))
    sh = Image.new("RGBA", im.size)
    ImageDraw.Draw(sh).ellipse((13, 20, 111, 120), fill="#040b10d8")
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(im)
    for off, col in [(6, "#462715"), (4, "#905025"), (2, "#c38440")]:
        d.ellipse((62 - 43, 60 - 43 + off, 62 + 43, 60 + 43 + off), fill=col)
    raw = big_disc(c).resize((97, 97), Image.Resampling.LANCZOS)
    im.alpha_composite(raw, (62 - 48, 60 - 48))
    return rgba(im)


@lru_cache(None)
def big_disc(c):
    """Cùng quân với jade.disc, giữ cỡ gốc 180 điểm để không phóng to từ bản 90 điểm."""
    keep = Image.Image.resize
    try:
        Image.Image.resize = lambda self, *a, **k: self
        return disc.__wrapped__(c)
    finally:
        Image.Image.resize = keep


def at(q):
    return BX + SC * (60 + 90 * (ord(q[0]) - 97)), BY + SC * (60 + 90 * (9 - int(q[1])))


@lru_cache(None)
def backdrop():
    """Mây đêm của tranh gốc kênh, tối dần phía dưới; bàn ngọc V5 đặt sẵn."""
    hall = Image.open(ROOT / "assets/hall.jpg").convert("RGB")
    w, h = hall.size
    sky = np.asarray(hall.crop((int(w * .30), 0, int(w * .70), int(h * .62))).resize((W, H), Image.Resampling.BICUBIC)
                     .filter(ImageFilter.GaussianBlur(9))).astype(np.float32)
    y = np.linspace(0, 1, H)[:, None, None]
    sky = sky * (.62 - .42 * y) + np.array([4, 12, 20]) * (.4 + .6 * y)
    im = Image.fromarray(np.uint8(np.clip(sky, 0, 255)))
    d = ImageDraw.Draw(im)
    halo = Image.new("L", (W, H))
    ImageDraw.Draw(halo).rounded_rectangle((BX - 6, BY - 2, BX + BW + 6, BY + BH + 16), 26, fill=210)
    im.paste(Image.new("RGB", (W, H), "#02070b"), (0, 0), halo.filter(ImageFilter.GaussianBlur(20)))
    im.paste(jade.resize((BW, BH), Image.Resampling.LANCZOS), (BX, BY))
    d = ImageDraw.Draw(im)
    d.text((58, 92), "KỲ ĐÀI PHONG VÂN", font=font(30, SERIF), fill=GOLD, anchor="lm")
    d.line((58, 122, 932, 122), fill="#8a6b3c", width=2)
    d.rounded_rectangle((45, 1440, 945, 1690), 24, fill="#081722", outline="#3d5f5d", width=2)
    return np.asarray(im).copy()


def stones(frame, grid, skip=()):
    for q in sorted(grid, key=lambda q: -int(q[1])):
        if q not in skip:
            paste(frame, stone(grid[q]), at(q)[0], at(q)[1])


def ring(frame, q, color, t, r=50):
    """Vòng sáng đập nhịp quanh một quân."""
    x, y = at(q)
    k = (t % 24) / 24
    c = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
    box = frame[int(y - 90):int(y + 90), int(x - 90):int(x + 90)]
    layer = box.copy()
    o = (int(x) - int(x - 90), int(y) - int(y - 90))
    cv2.circle(layer, o, r, c, 5, cv2.LINE_AA)
    cv2.addWeighted(layer, .95, box, .05, 0, box)
    layer = box.copy()
    cv2.circle(layer, o, int(r + 26 * k), c, 4, cv2.LINE_AA)
    cv2.addWeighted(layer, .8 * (1 - k), box, 1 - .8 * (1 - k), 0, box)


def arrow(frame, a, b, color, k):
    """Mũi tên từ ô a tới ô b, mọc dần theo k."""
    c = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
    (x, y), (u, v) = at(a), at(b)
    L = math.hypot(u - x, v - y)
    ex, ey = (u - x) / L, (v - y) / L
    s, r = (50, 100) if L > 190 else (18, 48)     # hai ô sát nhau: mũi tên đè lên quân để vẫn thấy
    e = s + (L - r) * min(1, max(0, k))
    if e - s < 4:
        return
    p, q = (int(x + ex * s), int(y + ey * s)), (int(x + ex * e), int(y + ey * e))
    for w, col in ((17, (8, 24, 28)), (9, c)):
        cv2.line(frame, p, q, col, w, cv2.LINE_AA)
    tip = np.array([[q[0] + ex * 24, q[1] + ey * 24], [q[0] - ey * 19 - ex * 4, q[1] + ex * 19 - ey * 4],
                    [q[0] + ey * 19 - ex * 4, q[1] - ex * 19 - ey * 4]])
    cv2.fillConvexPoly(frame, np.int32(tip), c, cv2.LINE_AA)


def dot(frame, q, k, taken):
    """Chấm vàng ở ô có thể đi tới; ô có quân đen thì vẽ vòng."""
    x, y = (int(v) for v in at(q))
    k = min(1, k)
    if taken:
        cv2.circle(frame, (x, y), int(48 + 10 * (1 - k)), (8, 24, 28), 9, cv2.LINE_AA)
        cv2.circle(frame, (x, y), int(48 + 10 * (1 - k)), (255, 207, 92), 4, cv2.LINE_AA)
    else:
        cv2.circle(frame, (x, y), int(15 * k) + 3, (8, 24, 28), -1, cv2.LINE_AA)
        cv2.circle(frame, (x, y), int(12 * k) + 1, (255, 207, 92), -1, cv2.LINE_AA)


def ease(k):
    k = min(1, max(0, k))
    return k * k * (3 - 2 * k)


def back(k):
    """Bật nhẹ quá đích rồi về."""
    k = min(1, max(0, k)) - 1
    return 1 + 2.4 * k ** 3 + 1.4 * k ** 2


@lru_cache(None)
def pill(s, color, ink=DARK, size=34):
    w = int(font(size).getlength(s)) + 56
    return shape(w, size + 32, lambda d: (d.rounded_rectangle((2, 2, 2 * w - 3, 2 * (size + 32) - 3), size + 26, fill=color),
                                          d.text((w, size + 31), s, font=font(2 * size), fill=ink, anchor="mm")))


@lru_cache(None)
def stamp_bad(s):
    size = fit(s, 92, 620, SERIF)
    w, h = int(font(size, SERIF).getlength(s)) + 110, size + 76

    def draw(d):
        d.rounded_rectangle((6, 6, 2 * w - 7, 2 * h - 7), 36, fill="#1b0705ee", outline="#ff5a43", width=14)
        d.text((w, h - 6), s, font=font(2 * size, SERIF), fill="#ff6a4f", anchor="mm")
    rgb, a = shape(w, h, draw)
    m = cv2.getRotationMatrix2D((w / 2 + 40, h / 2 + 60), 6, 1)
    m[:, 2] += 0
    pad = lambda z: cv2.copyMakeBorder(z, 60, 60, 40, 40, cv2.BORDER_CONSTANT)
    rgb, a = pad(rgb), pad(a)
    size2 = (rgb.shape[1], rgb.shape[0])
    a2 = cv2.warpAffine(a, m, size2)
    pre_rgb = cv2.warpAffine(rgb * (a if a.ndim == 3 else a[..., None]), m, size2)
    return pre_rgb / np.maximum(a2, 1e-3)[..., None], a2[..., None]


class Embers:
    """Tàn lửa bay phía trên và dưới bàn, nối tiếp cảnh kết của intro."""

    def __init__(self, seed):
        g = np.random.default_rng(seed)
        self.p = np.c_[g.uniform(0, W, 22), g.uniform(0, H, 22), g.uniform(.5, 1.7, 22), g.uniform(0, 6.3, 22)]

    def draw(self, frame, t):
        for x, y, v, f in self.p:
            u, w = int((x + 22 * math.sin(f + t / 40) + .25 * t) % W), int((y - v * t) % H)
            if BX - 8 < u < BX + BW + 8 and (BY - 8 < w < BY + BH + 12 or 1436 < w < 1694):
                continue
            c = .45 + .4 * math.sin(f + t / 9)
            cv2.circle(frame, (u, w), 2 if v < 1.2 else 3, (int(255 * c), int(178 * c), int(80 * c)), -1, cv2.LINE_AA)


# ---------- âm thanh ----------
def knock(mix, frame, gain=.2, low=False):
    s = frame * BLOCK
    n = min(len(mix) - s, int(.22 * RATE))
    if n <= 0 or s < 0:
        return
    z = np.arange(n) / RATE
    f = 210 if low else 360
    g = np.random.default_rng(frame)
    mix[s:s + n] += gain * (np.exp(-z * 30) * (np.sin(2 * np.pi * f * z) + .4 * np.sin(2 * np.pi * f * 2.6 * z)) + .35 * np.exp(-z * 220) * g.normal(0, 1, n))


def tick(mix, frame, last=False):
    s = frame * BLOCK
    n = min(len(mix) - s, int((.30 if last else .09) * RATE))
    if n <= 0:
        return
    z = np.arange(n) / RATE
    f = 1320 if last else 980
    mix[s:s + n] += (.13 if last else .085) * np.sin(2 * np.pi * f * z) * np.exp(-z * (14 if last else 48))


def pulse(mix, a, b):
    """Nhịp trống trầm dồn dần trong lúc người xem suy nghĩ."""
    t = a
    while t < b:
        s = int(t * BLOCK)
        n = min(len(mix) - s, int(.45 * RATE))
        if n > 0:
            z = np.arange(n) / RATE
            mix[s:s + n] += .26 * np.exp(-z * 9) * (np.sin(2 * np.pi * (58 * z + 1.3 * (1 - np.exp(-26 * z)))) + .35 * np.sin(2 * np.pi * 118 * z))
        t += 30 if t < a + (b - a) * .55 else 15


def suspense(mix, a, b, seed):
    """Nền hồi hộp cho lượt đếm ngược: đàn gảy ngũ cung chạy đều, bè trầm rung, dồn lên về cuối."""
    s, e = int(a * BLOCK), min(len(mix), int(b * BLOCK))
    z = np.arange(e - s) / RATE
    rise = .55 + .45 * z / z[-1]
    pad = sum(k * np.sin(2 * np.pi * f * z + .6 * i) for i, (f, k) in enumerate([(73.42, .5), (110, .42), (146.83, .3), (220.4, .12)]))
    bed = .055 * pad * (.72 + .28 * np.sin(2 * np.pi * 2 * z)) * rise
    scale = (220, 261.63, 293.66, 329.63, 392, 440)
    turn = [(0, 2, 3, 2, 4, 3, 2, 1), (0, 3, 2, 4, 3, 5, 4, 2), (0, 1, 3, 4, 3, 1, 2, 0)][seed % 3]
    step = RATE // 4
    for i in range(len(z) // step):
        n = min(len(z) - i * step, int(.7 * RATE))
        y = np.arange(n) / RATE
        f = scale[turn[i % 8]] * (.5 if i % 8 == 0 else 1)
        note_ = np.sin(2 * np.pi * f * y) + .42 * np.sin(2 * np.pi * 2.005 * f * y) + .18 * np.sin(2 * np.pi * 3.01 * f * y)
        bed[i * step:i * step + n] += .062 * rise[i * step] * note_ * np.exp(-6 * y) * (1 - np.exp(-140 * y))
    k = min(len(z) // 2, RATE // 5)
    bed[:k] *= np.linspace(0, 1, k)
    bed[-k:] *= np.linspace(1, 0, k)
    mix[s:e] += bed.astype(np.float32)


def thud(mix, frame):
    s = frame * BLOCK
    n = min(len(mix) - s, int(.9 * RATE))
    if n <= 0:
        return
    z = np.arange(n) / RATE
    g = np.random.default_rng(5).normal(0, 1, n)
    mix[s:s + n] += .30 * np.exp(-z * 5.5) * np.sin(2 * np.pi * (44 * z + 2.2 * (1 - np.exp(-16 * z)))) + .05 * np.exp(-z * 28) * g


def speech(s):
    rate, pcm = wavfile.read(voice_file(s))
    require(rate == RATE and pcm.dtype == np.int16, "WAV lời đọc")
    a = pcm.astype(np.float32) / 32768
    live = np.flatnonzero(np.abs(a) > .012)
    a = a[max(0, live[0] - 960):min(len(a), live[-1] + 2400)]
    return a * min(.135 / (np.sqrt(np.mean(a * a)) + 1e-7), .82 / (np.max(np.abs(a)) + 1e-7))


# ---------- dựng ----------
def layout(e):
    """Đặt cảnh theo tiếng thật: mở, đề, nghĩ 1, nước dễ nhầm, độ khó, gợi ý, nghĩ 2, mời bình luận."""
    say = {k: speech(t) for k, t in e["loi"]}
    n = {k: math.ceil(len(a) / BLOCK) for k, a in say.items()}
    S, f = [], 0

    def scene(kind, lead, tail, voice=None, **k):
        nonlocal f
        size = lead + (n[voice] if voice else 0) + tail
        S.append(dict(kind=kind, a=f, b=f + size, say=f + lead if voice else None, voice=voice, **k))
        f += size
    scene("mo", 6, 10, "mo")
    scene("de", 6, 12, "de")
    # Hai lượt đếm ngược co giãn để nội dung dài khoảng TARGET giây, tính theo tiếng thật.
    cues = {}
    if "bay" in say:
        for a, _, _ in cut_lines(dict(map(tuple, e["loi"]))["bay"], say["bay"]):
            cues.setdefault("bay", []).append(6 + round(a / BLOCK))
        starts = [14] + [max(14 + STEP + 14, (cues["bay"] + cues["bay"][-1:])[1] + 4)]
        while len(starts) < len(e["bay"]):
            starts.append(starts[-1] + 36)
        bay_len = max(6 + n["bay"] + 14, starts[len(e["bay"]) - 1] + STEP + 56)
    fixed = f + 4 + n["nghi"] + 6 + (bay_len if "bay" in say else 0) + (n["kho"] + 18 if "kho" in say else 0) + 14 + n["goi"] + 40 + n["ket"] + 24
    spare = TARGET - fixed / FPS
    one = int(min(13, max(6, round(spare * .6))))
    two = int(min(9, max(4, round(spare - one))))
    scene("nghi", 4, 6 + one * FPS + 12, "nghi", clock=one, tick0=4 + n["nghi"] + 6)
    if "bay" in say:
        scene("bay", 6, bay_len - 6 - n["bay"], "bay", starts=starts[:len(e["bay"])])
    if "kho" in say:
        scene("kho", 6, 12, "kho")
    scene("goi", 6, 8, "goi")
    scene("nghi2", two * FPS + 12, 0, clock=two, tick0=0)
    scene("ket", 6, 34, "ket")
    return S, say, f


def compose(e, S, total, subs):
    """Sinh từng khung RGB của phần nội dung."""
    grid0 = engine.board(e["fen"])
    base = backdrop().copy()
    paste(base, text(f"THẾ CỜ CỔ  •  SỐ {e['id'][2:]}", 28, MUTED, SANS, 420, False), 932 - text(f"THẾ CỜ CỔ  •  SỐ {e['id'][2:]}", 28, MUTED, SANS, 420, False)[0].shape[1] / 2 + 30, 92)
    full = base.copy()
    stones(full, grid0)
    order = sorted(grid0, key=lambda q: (grid0[q].islower(), -int(q[1]), q))
    order = [q for i, q in enumerate(sorted(order, key=lambda q: abs(ord(q[0]) - 101) + abs(int(q[1]) - 5)))]
    fly = {q: 2 + round(24 * i / max(1, len(order))) for i, q in enumerate(order)}
    ember = Embers(int(e["id"][2:]))
    kings = {p: q for q, p in grid0.items() if p in "kK"}
    steps = []
    if e.get("bay"):
        fen = e["fen"]
        for m in e["bay"]:
            g = engine.board(fen)
            fen = engine.step(fen, m)
            steps.append((m, g, engine.board(fen), gives_check(fen)))
    chip = pill(e["sach_ngan"], "#17323a", "#f3d9a0", 31)
    goal = pill(e["muc_tieu"], "#b3261e" if e["dich"] == "thang" else "#b8862b", "#fff6db", 38)
    piece_hint = e["goi_chu"]
    # Mọi ô Đỏ có thể đi tới, không phân biệt đúng sai để khỏi lộ đáp án.
    spots = sorted({m[2:] for m in engine.legal(e["fen"])}, key=lambda q: (q[0], q[1]))
    sub_at = {}
    for i, (a, b, s) in enumerate(subs):
        end = next(sc["b"] for sc in S if sc["a"] <= a < sc["b"])
        hold = subs[i + 1][0] if i + 1 < len(subs) and subs[i + 1][0] < end else end
        kind = next(sc["kind"] for sc in S if sc["a"] <= a < sc["b"])
        for f in range(a, b if kind in ("nghi", "ket") and hold == end else hold):
            sub_at[f] = s
    for sc in S:
        kind, A, B = sc["kind"], sc["a"], sc["b"]
        for f in range(A, B):
            t = f - A
            # --- bàn cờ ---
            if kind == "mo" and t < 40:
                im = base.copy()
                for q in sorted(grid0, key=lambda q: -int(q[1])):
                    k = (t - fly[q]) / 9
                    if k > 0:
                        x, y = at(q)
                        paste(im, stone(grid0[q]), x, y - 150 * (1 - ease(k)), min(1, 2.2 * k), 1 + .35 * (1 - ease(k)))
            elif kind == "bay" and steps:
                im = trap(e, base, full, steps, t, sc["starts"])
            else:
                im = full.copy()
            # --- nhấn mạnh ---
            if kind == "de":
                if e.get("doa") and t > (sc["say"] - A) + e.get("doa_tu", 60):
                    k = (t - (sc["say"] - A) - e.get("doa_tu", 60)) / 14
                    arrow(im, e["doa"][:2], e["doa"][2:], "#57b6ff", k)
                    ring(im, kings["K"], "#ff5a43", t)
                elif not e.get("doa"):
                    ring(im, kings["k"], "#ffcf5c", t)
            if kind == "kho":
                for i, q in enumerate(spots):
                    k = (t - 8 - i * 36 / len(spots)) / 6
                    if k > 0:
                        dot(im, q, k, q in grid0)
            # --- tiêu đề ---
            z = back(t / 9) if kind in ("mo", "nghi", "bay", "kho", "goi", "ket") else 1
            al = min(1, t / 5) if kind in ("mo", "nghi", "bay", "kho", "goi", "ket") else 1
            if kind in ("mo", "de"):
                a, b = e["tieu_de_hinh"]
                paste(im, text(a, 80, GOLD), MIDDLE, 205, al, z)
                paste(im, text(b, 66, CREAM), MIDDLE, 292, al, z)
            elif kind in ("nghi", "nghi2"):
                paste(im, text("BẠN ĐI NƯỚC NÀO?" if kind == "nghi" else "CHỐT NƯỚC ĐẦU!", 76, GOLD), MIDDLE, 200, al, z if kind == "nghi" else back(t / 9))
                paste(im, text(e["ten"], 50, CREAM), MIDDLE, 290, 1)
            elif kind == "bay":
                paste(im, text("NƯỚC DỄ NHẦM", 80, "#ff7a5e"), MIDDLE, 205, al, z)
                paste(im, text(e["bay_chu"], 54, CREAM), MIDDLE, 292, al, z)
            elif kind == "kho":
                paste(im, text(e["kho_chu"][0], 74, "#ff7a5e" if "CHẾT" in e["kho_chu"][0] or "THUA" in e["kho_chu"][0] else GOLD), MIDDLE, 205, al, z)
                paste(im, text(e["kho_chu"][1], 52, CREAM), MIDDLE, 292, al, z)
            elif kind == "goi":
                paste(im, text("GỢI Ý", 84, "#ffcf5c"), MIDDLE, 200, al, z)
                paste(im, text(piece_hint, 54, CREAM), MIDDLE, 292, al, z)
            else:
                paste(im, text("NƯỚC ĐẦU LÀ GÌ?", 80, GOLD), MIDDLE, 205, al, z)
                paste(im, text("BÌNH LUẬN NGAY", 58, CREAM), MIDDLE, 292, al, z)
            if kind == "mo":
                paste(im, goal, MIDDLE, 378, min(1, max(0, t - 14) / 8), back((t - 14) / 9) if t > 14 else 1)
            elif kind == "de":
                paste(im, chip, MIDDLE, 378, min(1, t / 6))
            else:
                paste(im, goal, MIDDLE, 378)
            # --- ô phụ đề / đồng hồ ---
            s = sub_at.get(f)
            if s:
                lines = wrap(s, 46, 830)
                for j, l in enumerate(lines):
                    paste(im, text(l, 46, CREAM, SANS, 880, False), MIDDLE, 1565 + (j - (len(lines) - 1) / 2) * 62)
            elif kind in ("nghi", "nghi2"):
                clock(im, sc["clock"], t - sc["tick0"])
            elif kind == "ket":
                paste(im, text("Đáp án ở bình luận ghim", 46, TEAL, SANS, 860, False), MIDDLE, 1565)
            ember.draw(im, f)
            yield im


def trap(e, base, full, steps, t, starts):
    """Diễn nước sai và nước trừng phạt theo mốc lời đọc, rồi đóng dấu."""
    im = None
    for i, (m, g, after, chk) in enumerate(steps):
        a = starts[i]
        if t < a:
            break
        k = (t - a) / STEP
        im = base.copy()
        p = g[m[:2]]
        (x, y), (u, v) = at(m[:2]), at(m[2:])
        if k < 1:
            stones(im, g, (m[:2],))
            w = ease(k)
            paste(im, stone(p), x + (u - x) * w, y + (v - y) * w - 26 * math.sin(math.pi * w), 1, 1 + .12 * math.sin(math.pi * w))
        else:
            stones(im, after)
            arrow(im, m[:2], m[2:], "#ff7a5e" if i % 2 == 0 else "#57b6ff", 1)
            if chk:
                ring(im, next(q for q, c in after.items() if c == ("k" if i % 2 == 0 else "K")), "#ff5a43", t)
    if im is None:
        return full.copy()
    end = starts[-1] + STEP + 10
    if t > end:
        paste(im, stamp_bad(e["bay_dau"]), MIDDLE, BY + BH * .52, min(1, (t - end) / 4), 1 + 1.1 * (1 - ease((t - end) / 7)))
    return im


def clock(im, seconds, t):
    t = max(0, t)
    left = max(0, seconds - t // FPS)
    k = min(1, t / (seconds * FPS))
    c = (255, 207, 92) if left > 3 else (255, 90, 67)
    cv2.circle(im, (MIDDLE, 1565), 88, (28, 58, 62), 14, cv2.LINE_AA)
    cv2.ellipse(im, (MIDDLE, 1565), (88, 88), -90, 360 * k, 360, c, 14, cv2.LINE_AA)
    beat = 1 + .16 * max(0, 1 - (t % FPS) / 8)
    paste(im, text(str(left) if left else "0", 96, "#ffcf5c" if left > 3 else "#ff6a4f", SANS, 300, False), MIDDLE, 1562, 1, beat)
    for s, x in (("DỪNG", 210), ("NGHĨ", 780)):
        paste(im, text(s, 40, MUTED, SANS, 300, False), x, 1565)


def chunks(s, size=46, width=830):
    """Mỗi phụ đề tối đa hai dòng, cắt ở hết câu; câu dài thì cắt ở dấu phẩy gần giữa nhất."""
    out = []
    for line in re.findall(r"[^.?!]+[.?!]*", s):
        line = line.strip()
        parts = [line]
        while len(wrap(parts[-1], size, width)) > 2:
            words = parts[-1].split()
            cuts = [i + 1 for i, w in enumerate(words[:-1]) if w[-1] in ",:;"
                    and len(wrap(" ".join(words[:i + 1]), size, width)) <= 2] or [len(words) // 2]
            k = min(cuts, key=lambda i: abs(i - len(words) / 2))
            parts[-1:] = [" ".join(words[:k]), " ".join(words[k:])]
        out += [x for x in parts if x]
    return out


def cut_lines(s, a):
    """Chia phụ đề theo câu, mốc cắt (mẫu âm) rơi vào khoảng lặng thật của lời đọc."""
    cs = chunks(s)
    weight = np.array([sum(max(2, len(w)) ** .5 + (2.2 if w[-1] in ".?!" else 1 if w[-1] in ",:;" else 0) for w in c.split()) for c in cs])
    cut, pts = np.cumsum(weight) / weight.sum() * len(a), [0]
    env = cv2.blur(np.abs(a)[None].astype(np.float32), (2401, 1))[0]
    for c in cut[:-1]:
        lo, hi = max(pts[-1] + RATE // 3, int(c - .45 * RATE)), int(min(len(a) - RATE // 4, c + .45 * RATE))
        q = np.arange(lo, hi, 240)
        pts.append(int(q[np.argmin(env[q] + 1e-3 * np.abs(q - c) / RATE)]) if len(q) else int(c))
    pts.append(len(a))
    return [(x, y, c) for c, x, y in zip(cs, pts, pts[1:])]


def subtitles(e, S, say):
    lines = dict(map(tuple, e["loi"]))
    return [(sc["say"] + round(x / BLOCK), sc["say"] + round(y / BLOCK), c)
            for sc in S if sc["voice"] for x, y, c in cut_lines(lines[sc["voice"]], say[sc["voice"]])]


def audio(e, S, say, total):
    mix = np.zeros(total * BLOCK, np.float32)
    bed = np.zeros(total * BLOCK, np.float64)
    music(bed, int(e["id"][2:]) * 191, False)
    env = np.full(len(bed), 3.2, np.float32)
    for sc in S:
        if sc["voice"]:
            a = sc["say"] * BLOCK
            v = say[sc["voice"]]
            mix[a:a + len(v)] += v
            env[max(0, a - 4800):a + len(v) + 4800] = 1.5
    env = cv2.blur(env[None], (9601, 1))[0]
    mix += (bed * env).astype(np.float32)
    grid = engine.board(e["fen"])
    for i in range(0, len(grid), 2):
        knock(mix, 11 + round(24 * i / len(grid)), .10)
    for sc in S:
        if "clock" in sc:
            a, n = sc["a"] + sc["tick0"], sc["clock"]
            pulse(mix, a, a + n * FPS)
            suspense(mix, a, a + n * FPS, int(e["id"][2:]) + (sc["kind"] == "nghi2"))
            for j in range(n):
                tick(mix, a + j * FPS)
            tick(mix, a + n * FPS, True)
        if sc["kind"] == "kho":
            for j in range(9):
                tick(mix, sc["a"] + 8 + j * 4)
        if sc["kind"] == "bay" and e.get("bay"):
            for i, a in enumerate(sc["starts"]):
                knock(mix, sc["a"] + a + STEP, .22, i % 2 == 1)
            thud(mix, sc["a"] + sc["starts"][-1] + STEP + 10)
    mix[-RATE // 2:] *= np.linspace(1, .0, RATE // 2)
    return np.int16(np.clip(mix, -.99, .99) * 32767)


def master(pcm, wav, limit=.83):
    """Cả clip gồm intro: −14 LUFS, đỉnh thật ≤ −1 dBTP."""
    with tempfile.TemporaryDirectory() as d:
        raw = Path(d) / "a.wav"
        gain = -14 - brand_intro.loudness(pcm)
        for _ in range(3):
            x = np.float32(pcm) / 32768 * 10 ** (gain / 20)
            wavfile.write(raw, RATE, x)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af",
                            f"aresample=192000,alimiter=limit={limit}:attack=3:release=60:level=false,aresample=48000", "-c:a", "pcm_s16le", str(wav)], check=True)
            got = brand_intro.loudness(wavfile.read(wav)[1])
            if abs(got + 14) < .15:
                break
            gain += -14 - got
    return round(got, 2)


def measure(path):
    log = subprocess.run(["ffmpeg", "-nostats", "-hide_banner", "-xerror", "-i", str(path), "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True, check=True).stderr
    tail = log[log.rindex("Summary:"):]
    return float(tail.split("I:")[1].split()[0]), float(tail.split("Peak:")[1].split()[0])


def watermark():
    """Thủy vân XQW1 khi máy có cấu hình chủ sở hữu; thiếu thì dựng bản REVIEW và ghi rõ."""
    from . import copyright_guard as cg
    if not cg.CONFIG.is_file():
        return None
    return cg


COLOR = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-an"]
# Cùng SPS/PPS ở hai phần thì mới nối luồng được mà không mã hóa lại.
SAME = ["-x264-params", "stitchable=1:ref=3:bframes=3:b-pyramid=normal:weightp=1:weightb=1:8x8dct=1:level=4.2"]


def intro_part():
    """INTRO SHORTS đã duyệt, mã hóa hai lượt chậm nhất còn khoảng 4 MB, dùng chung cho cả loạt."""
    # Mức chậm nhất tự hạ QP màu 2 bậc; cộng bù để PPS trùng phần thân.
    same = [SAME[0], SAME[1] + ":chroma-qp-offset=2"]
    out = OUT / f"intro-{brand_intro.SHORT_SHA256[:12]}.mp4"
    if not out.is_file():
        OUT.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=OUT) as d:
            for k in "12":
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(brand_intro.short_source()), "-c:v", "libx264", "-preset", "veryslow",
                                "-b:v", "3200k", "-maxrate", "7M", "-bufsize", "10M", "-pass", k, "-passlogfile", f"{d}/p", "-pix_fmt", "yuv420p",
                                "-g", "150", *same, *COLOR, f"{d}/i.mp4"], check=True)
            Path(d, "i.mp4").replace(out)
    return out


def extradata(path):
    import av
    with av.open(str(path)) as box:
        return bytes(box.streams.video[0].codec_context.extradata)


def join(parts, wav, dest):
    require(len({extradata(p) for p in parts}) == 1, "Hai phần khác thông số H.264, không nối luồng được")
    with tempfile.TemporaryDirectory() as d:
        listing = Path(d) / "l.txt"
        listing.write_text("".join(f"file '{Path(p).resolve()}'\n" for p in parts))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "112k", "-movflags", "+faststart", str(dest)], check=True)


def build(code):
    e = episode(code)
    check(e)
    folder = OUT / code
    folder.mkdir(parents=True, exist_ok=True)
    video = folder / f"{code}.mp4"
    require(not video.exists(), ("Không ghi đè", video.name))
    S, say, total = layout(e)
    require(45 * FPS <= total <= 60 * FPS, (code, "thời lượng nội dung", round(total / FPS, 1)))
    subs = subtitles(e, S, say)
    body = np.repeat(audio(e, S, say, total)[:, None], 2, 1)
    wav = folder / "tieng.wav"
    pcm = np.concatenate([brand_intro.matched(body), body])
    lufs = master(pcm, wav)
    cg = watermark()
    mark = raw = None
    if cg:
        raw = cg.register("the_co:" + code)
        mark = cg.Watermark(raw, W, H)
    tmp = folder / f"{code}.tam.mp4"
    body_file = folder / "than.mp4"
    # Chưa có XQW1: intro giống nhau ở mọi clip nên mã hóa kỹ một lần rồi chép luồng, tệp nhỏ dưới 7 MB để tải lên Drive.
    # Có XQW1: thủy vân khác nhau từng clip nên intro phải mã hóa lại cùng phần thân.
    size = ["-preset", "veryfast", "-crf", "19", "-maxrate", "9M", "-bufsize", "18M"] if mark else ["-preset", "veryfast", "-crf", "23", "-g", "900"] + SAME
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", *size, *COLOR, str(body_file)],
                         stdin=subprocess.PIPE)
    put = (lambda im: np.asarray(mark.apply(Image.fromarray(im)))) if mark else (lambda im: im)
    n, cover, shots = 0, None, {}
    want = {sc["kind"]: (sc["a"] + sc["b"]) // 2 for sc in S}
    try:
        for im in brand_intro.pictures(dict(format="short")) if mark else ():
            p.stdin.write(np.ascontiguousarray(put(im)).tobytes())
        for im in compose(e, S, total, subs):
            if n == S[0]["b"] - 3:
                cover = im.copy()
            for k, f in want.items():
                if f == n:
                    shots[k] = im.copy()
            p.stdin.write(np.ascontiguousarray(put(im)).tobytes())
            n += 1
    finally:
        p.stdin.close()
    require(p.wait() == 0 and n == total, (code, "mã hóa", n, total))
    for limit in (.76, .70, .64, None):           # AAC có thể đội đỉnh lên: đo trên tệp thật, hạ trần rồi ghép lại tiếng
        join([body_file] if mark else [intro_part(), body_file], wav, tmp)
        if measure(tmp)[1] <= -1.05 or limit is None:
            break
        lufs = master(pcm, wav, limit)
    body_file.unlink()
    if cg:
        proof = cg.seal(tmp, raw, "the_co:" + code)
    tmp.replace(video)
    if cg:
        cg.write_evidence(video, proof)
    wav.unlink()
    thumb(e, folder / f"{code}.jpg")
    rows = [np.asarray(Image.fromarray(shots[k]).resize((270, 480))) for k in want if k in shots]
    Image.fromarray(np.concatenate(rows, 1)).save(folder / "anh_kiem.jpg", quality=85)
    (folder / f"{code}.srt").write_text("".join(f"{i}\n{stamp(a + I)} --> {stamp(b + I)}\n" + "\n".join(wrap(s, 46, 830)) + "\n\n"
                                                for i, (a, b, s) in enumerate(subs, 1)))
    write_seo(e, folder, total, bool(cg))
    tl = dict(title=e["ten"], fps=FPS, frames=total + I, lufs=lufs, tieng=SOUND, brand_intro=brand_intro.record(dict(format="short")),
              scenes=[dict(kind=s["kind"], from_frame=s["a"] + I, to_frame=s["b"] + I, text=dict(map(tuple, e["loi"])).get(s["voice"])) for s in S])
    (folder / f"{code}.timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=1))
    return dict(id=code, seconds=round((total + I) / FPS, 1), lufs=lufs)


def resound(code):
    """Phối lại tiếng cho clip đã dựng, giữ nguyên luồng hình (không dùng cho clip đã đóng XQW1)."""
    e, folder = episode(code), OUT / code
    video, tl = folder / f"{code}.mp4", json.loads((folder / f"{code}.timeline.json").read_text())
    if tl.get("tieng") == SOUND:
        return dict(id=code, tieng="đã mới")
    require(not video.with_suffix(".copyright.json").exists(), "Clip đã đóng XQW1: dựng lại từ đầu")
    S, say, total = layout(e)
    require(total + I == tl["frames"], (code, "lời đã đổi, phải dựng lại"))
    body = np.repeat(audio(e, S, say, total)[:, None], 2, 1)
    pcm, wav, tmp = np.concatenate([brand_intro.matched(body), body]), folder / "tieng.wav", folder / f"{code}.tam.mp4"
    for limit in (.83, .76, .70, .64):
        lufs = master(pcm, wav, limit)
        join([video], wav, tmp)
        if measure(tmp)[1] <= -1.05:
            break
    tmp.replace(video)
    wav.unlink()
    (folder / f"{code}.timeline.json").write_text(json.dumps(tl | dict(tieng=SOUND, lufs=lufs), ensure_ascii=False, indent=1))
    write_seo(e, folder, total)
    for old in (".namegate.json", ".qa.json"):
        video.with_suffix(old).unlink(missing_ok=True)
    return dict(id=code, tieng=SOUND, lufs=lufs)


class QuickMark:
    """Cùng phép nhúng với copyright_guard.Watermark, tính bằng OpenCV để đóng dấu cả loạt nhanh hơn. Bộ giải mã không đổi."""

    def __init__(self, raw):
        from . import copyright_guard as cg
        m = cg.Watermark(raw, W, H)
        self.step, self.target, self.n = cg.STEP, m.target, (m.nx, m.ny)
        self.tile = np.tile(m.pattern, (m.ny, m.nx)).astype(np.float32)
        self.k = float(400 / np.sum(m.pattern ** 2))

    def apply(self, im):
        size = (self.tile.shape[1], self.tile.shape[0])
        a = cv2.resize(cv2.cvtColor(im, cv2.COLOR_RGB2GRAY), size, interpolation=cv2.INTER_AREA).astype(np.float32)
        c = cv2.resize(a * self.tile, self.n, interpolation=cv2.INTER_AREA) * self.k
        delta = self.step * (2 * np.rint((c / self.step - self.target) / 2) + self.target) - c
        d = cv2.resize(cv2.resize(delta.astype(np.float32), size, interpolation=cv2.INTER_NEAREST) * self.tile, (W, H), interpolation=cv2.INTER_LINEAR)
        up, down = cv2.convertScaleAbs(cv2.max(d, 0)), cv2.convertScaleAbs(cv2.min(d, 0))
        return cv2.subtract(cv2.add(im, cv2.merge([up] * 3)), cv2.merge([down] * 3))


ROOM = 6_650_000                             # trần byte để cổng tải lên Google Drive còn nhận


def audio_md5(path):
    return subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a", "-c", "copy", "-f", "md5", "-"], text=True).strip()


def seal_clip(code):
    """Đóng XQW1 cho clip đã duyệt. Hình dựng lại từ gốc, thủy vân vào từng khung (cả intro); tiếng chép nguyên luồng.

    Bản chưa đóng dấu dời vào chua_dong/. Intro mang thủy vân riêng nên mã hóa hai lượt theo số byte còn lại."""
    from . import copyright_guard as cg
    e, folder = episode(code), OUT / code
    video, tl = folder / f"{code}.mp4", json.loads((folder / f"{code}.timeline.json").read_text())
    require(not video.with_suffix(".copyright.json").exists(), (code, "đã đóng XQW1"))
    require(passed(video) and tl.get("tieng") == SOUND, (code, "bản gốc chưa qua cổng"))
    cg.load_owner()
    S, say, total = layout(e)
    require(total + I == tl["frames"], (code, "lời đã đổi, phải dựng lại"))
    raw = cg.register("the_co:" + code)
    mark = QuickMark(raw)

    def pipe(images, dest, *codec):
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", *codec, *COLOR, str(dest)],
                             stdin=subprocess.PIPE)
        n = 0
        try:
            for im in images:
                p.stdin.write(mark.apply(np.ascontiguousarray(im)).tobytes())
                n += 1
        finally:
            p.stdin.close()
        require(p.wait() == 0, (code, "mã hóa"))
        return n
    with tempfile.TemporaryDirectory(dir=folder) as d:
        d = Path(d)
        n = pipe(compose(e, S, total, subtitles(e, S, say)), d / "than.mp4", "-preset", "veryfast", "-crf", "23", "-g", "900", *SAME)
        require(n == total, (code, "số khung", n))
        pipe(brand_intro.pictures(dict(format="short")), d / "goc.mp4", "-preset", "ultrafast", "-qp", "4")
        sound = d / "tieng.m4a"
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-map", "0:a", "-c", "copy", str(sound)], check=True)
        room = ROOM - 60_000 - sound.stat().st_size - (d / "than.mp4").stat().st_size
        rate = min(4_200_000, int(room * 8 / (I / FPS)))
        require(rate > 2_300_000, (code, "không đủ chỗ cho intro", rate))
        for k in "12":
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(d / "goc.mp4"), "-c:v", "libx264", "-preset", "slow", "-b:v", str(rate),
                            "-maxrate", "9M", "-bufsize", "12M", "-pass", k, "-passlogfile", f"{d}/p", "-pix_fmt", "yuv420p", "-g", "150",
                            SAME[0], SAME[1] + ":chroma-qp-offset=2", *COLOR, str(d / "intro.mp4")], check=True)
        parts = [d / "intro.mp4", d / "than.mp4"]
        require(len({extradata(p) for p in parts}) == 1, "Hai phần khác thông số H.264, không nối luồng được")
        (d / "l.txt").write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
        done = d / "xong.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(d / "l.txt"), "-i", str(video), "-map", "0:v", "-map", "1:a",
                        "-c", "copy", "-movflags", "+faststart", str(done)], check=True)
        require(audio_md5(done) == audio_md5(video), (code, "tiếng bị đổi"))
        proof = cg.seal(done, raw, "the_co:" + code)
        keep = folder / "chua_dong"
        keep.mkdir(exist_ok=True)
        video.replace(keep / video.name)
        done.replace(video)
    cg.write_evidence(video, proof)
    write_seo(e, folder, total, True)
    for old in (".namegate.json", ".qa.json"):
        video.with_suffix(old).unlink(missing_ok=True)
    return dict(id=code, video_id=proof["video_id"], bytes=video.stat().st_size, intro_kbps=rate // 1000)


def write_seo(e, folder, total, marked=False):
    seo = e["seo"] | dict(id=e["id"], duration_seconds=round((total + I) / FPS, 2), aspect_ratio="9:16", resolution="1080x1920", categoryId=20,
                          defaultLanguage="vi", defaultAudioLanguage="vi", privacyStatus="private", status="REVIEW",
                          watermark="XQW1" if marked else "Chưa đóng XQW1 (thiếu cấu hình chủ sở hữu)", source=e["nguon"])
    require_clean(list(strings(seo)), "seo")
    (folder / f"{e['id']}.json").write_text(json.dumps(seo, ensure_ascii=False, indent=2))


def thumb(e, path):
    """Bìa dọc: bàn cờ, câu hỏi lớn, mục tiêu."""
    im = backdrop().copy()
    stones(im, engine.board(e["fen"]))
    a, b = e["tieu_de_hinh"]
    paste(im, text(a, 92, GOLD), MIDDLE, 215)
    paste(im, text(b, 72, CREAM), MIDDLE, 312)
    paste(im, pill(e["muc_tieu"], "#b3261e" if e["dich"] == "thang" else "#b8862b", "#fff6db", 40), MIDDLE, 390)
    paste(im, text(e["ten"].upper(), 62, GOLD, SERIF, 860), MIDDLE, 1530)
    paste(im, text(e["sach_ngan"], 38, TEAL, SANS, 860, False), MIDDLE, 1618)
    Image.fromarray(im).save(path, quality=93)


def qa(code):
    """Kiểm thành phẩm. Trả về số đo thật."""
    folder = OUT / code
    video = folder / f"{code}.mp4"
    meta = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)]))
    v = next(s for s in meta["streams"] if s["codec_type"] == "video")
    a = next(s for s in meta["streams"] if s["codec_type"] == "audio")
    sec = float(meta["format"]["duration"])
    require(55 <= sec <= 70 and (v["width"], v["height"], v["avg_frame_rate"], v["pix_fmt"]) == (W, H, "30/1", "yuv420p")
            and a["sample_rate"] == "48000", (code, "quy cách", sec))
    tl = json.loads((folder / f"{code}.timeline.json").read_text())
    require(int(v["nb_frames"]) == tl["frames"], (code, "số khung"))
    intro = brand_intro.verify_short(video)
    lufs, peak = measure(video)
    require(abs(lufs + 14) <= .5 and peak <= -1, (code, "âm lượng", lufs, peak))
    end = 0
    T = re.compile(r"(\d\d):(\d\d):(\d\d),(\d{3})")
    blocks = (folder / f"{code}.srt").read_text().strip().split("\n\n")
    for b in blocks:
        x, y = [((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(z) for h, m, s, z in T.findall(b.splitlines()[1])]
        require(max(end, 10000) <= x < y <= sec * 1000, (code, "SRT", b))
        end = y
    require(passed(video), (code, "chưa qua cổng tên MC"))
    r = dict(id=code, status="PASS", seconds=round(sec, 2), lufs=lufs, true_peak=peak, cues=len(blocks), intro=intro, bytes=video.stat().st_size,
             sha256=digest(video), watermark="XQW1" if video.with_suffix(".copyright.json").is_file() else "chưa đóng XQW1")
    (folder / f"{code}.qa.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    return r


if __name__ == "__main__":
    what, codes = sys.argv[1], sys.argv[2:]
    if what == "kiem":
        E = episodes()
        print(sum(check(e) for e in E), "thế đạt;", len({e["fen"].split()[0] for e in E}), "FEN khác nhau")
    elif what == "loi":
        OUT.mkdir(parents=True, exist_ok=True)
        for c in codes:
            f = OUT / f"{c}.plan.json"
            f.write_text(json.dumps(plan(episode(c)), ensure_ascii=False, indent=1))
            pre(f)
    else:
        for c in codes:
            print(json.dumps(dict(dung=build, tieng=resound, dong=seal_clip, qa=qa)[what](c), ensure_ascii=False), flush=True)
