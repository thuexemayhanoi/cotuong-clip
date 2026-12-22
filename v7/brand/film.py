"""Dựng mở màn 10 giây: 0–9 s trận 3D (khung do capture.mjs chụp), 9–10 s bàn 2D V5 và tên kênh; nhạc của theme.py.

Chạy: python -m v7.brand.film <thư mục khung> <ra.mp4>            (thêm --thu 272 279 299 để xem khung lẻ)"""
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.io import wavfile

from engine import board
from film import font, pos
from jade import drop, hall, jade
from v7.brand import theme

FPS, W, H, FRAMES, CUT2D, BAR = 30, 1920, 1080, 300, 270, 66
START = "rnbakabnr/9/1c5c1/p1p1p1p1p/9/9/P1P1P1P1P/1C5C1/9/RNBAKABNR w - - 0 1"
LEFT = (W - jade.width) // 2
BASE, SMALL, MID = 968, .87, 430        # hàng chữ tên kênh; bàn thu nhỏ và tâm dọc của bàn ở khung kết
LABEL = "KỲ ĐÀI PHONG VÂN"      # chủ kênh chọn tên kênh thay nhãn "MINH HỌA 3D" trong riêng đoạn mở màn
FLASH = (.92, .66, .42, .24, .12, .05)


def ease(u):
    return 1 - (1 - min(1, max(0, u))) ** 3


@lru_cache(None)
def vignette():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((x - W / 2) / (W / 2), (y - H / 2) / (H / 2))
    v = 1 - .42 * np.clip((r - .55) / .85, 0, 1) ** 1.6
    return cv2.merge([np.uint8(255 * v)] * 3)


@lru_cache(None)
def curve():
    """Tương phản nhẹ, bóng tối ngả lạnh, vùng sáng ngả ấm (thứ tự màu BGR)."""
    u = np.arange(256) / 255
    s = u + .10 * np.sin(2 * np.pi * (u - .5)) * (u * (1 - u) * 4) * .9
    out = [np.clip(s * (1 + a * (u - .5)) + b * (1 - u) ** 3, 0, 1) for a, b in ((-.10, .012), (0, .003), (.08, 0))]
    return np.uint8(np.stack(out, -1)[None] * 255)


@lru_cache(None)
def label():
    im, f, space = Image.new("RGB", (W, BAR), 0), font(32, 1), 7
    d, wide = ImageDraw.Draw(im), [font(32, 1).getlength(c) + 7 for c in LABEL]
    x, foot = (W - sum(wide) + space) / 2, BAR // 2 + 12
    for side in (-1, 1):
        cx = W / 2 + side * (sum(wide) / 2 + 70)
        d.line((cx - 44, BAR // 2, cx + 44, BAR // 2), fill="#8a6a35", width=2)
        d.regular_polygon((cx, BAR // 2, 7), 4, rotation=45, fill="#f4cf86")
    for c, k in zip(LABEL, wide):
        d.text((x, foot), c, font=f, fill="#f4cf86", anchor="ls")
        x += k
    return np.array(im)[:, :, ::-1]


def battle(folder, n):
    im = cv2.imread(str(Path(folder) / f"{n:04d}.jpg"))
    assert im is not None and im.shape[:2] == (H, W), n
    im = cv2.multiply(cv2.LUT(im, curve()), vignette(), scale=1 / 255)
    if n < 9:
        im = cv2.convertScaleAbs(im, alpha=(n + 1) / 10)
    im[:BAR] = 0
    im[-BAR:] = label()
    return im


@lru_cache(None)
def backdrop():
    im = cv2.GaussianBlur(np.array(hall)[:, :, ::-1], (0, 0), 5)
    return cv2.multiply(cv2.convertScaleAbs(im, alpha=.62), vignette(), scale=1 / 255)


@lru_cache(None)
def ground():
    """Nền có dải tối phía dưới để tên kênh nổi rõ."""
    v = np.interp(np.arange(H), [780, 900, H], [1, .42, .3])[:, None, None]
    return np.uint8(backdrop() * v)


def word(text, size):
    """Chữ vàng kim có viền sẫm, trả về (màu BGR, độ phủ, tâm ảnh cao hơn chân chữ bao nhiêu)."""
    f, pad = font(size, 1), 40
    x0, y0, x1, y1 = f.getbbox(text, stroke_width=6)
    w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    at = (pad - x0, pad - y0)
    face, edge = Image.new("L", (w, h)), Image.new("L", (w, h))
    ImageDraw.Draw(face).text(at, text, font=f, fill=255)
    ImageDraw.Draw(edge).text(at, text, font=f, fill=255, stroke_width=6)
    glow = edge.filter(ImageFilter.GaussianBlur(16))
    foot = at[1] + f.getmetrics()[0]
    v = ((np.arange(h) - foot) / (.72 * size) + 1)[:, None]      # 0 ở đỉnh chữ hoa, 1 ở chân chữ
    ramp = np.stack([np.interp(v, [-.05, .47, .53, 1], c) for c in ((168, 96, 60, 130), (236, 196, 152, 214), (255, 246, 214, 250))], -1)
    a = np.array(face)[..., None] / 255
    e = np.array(edge)[..., None] / 255
    color = ramp * a + np.array([12, 20, 44]) * (1 - a)
    return np.float32(color), np.float32(np.maximum(e, .75 * np.array(glow)[..., None] / 255)), foot - h / 2


def rule(w=330, h=60):
    """Nét vàng có hạt thoi ở giữa."""
    im = Image.new("L", (w * 4, h * 4))
    d = ImageDraw.Draw(im)
    x, y = w * 2, h * 2
    d.polygon([(40, y), (x - 90, y - 7), (x - 90, y + 7)], fill=255)
    d.polygon([(w * 4 - 40, y), (x + 90, y - 7), (x + 90, y + 7)], fill=255)
    d.polygon([(x - 44, y), (x, y - 44), (x + 44, y), (x, y + 44)], fill=255)
    a = np.float32(im.resize((w, h), Image.LANCZOS))[..., None] / 255
    return np.full((h, w, 3), (128, 206, 250), np.float32), a


@lru_cache(None)
def title():
    """(giây hiện, tâm x, tâm y, chữ): tên kênh liền một dòng dưới bàn cờ, đóng xuống đúng ba nốt hiệu."""
    size = 128
    f, words = font(size, 1), ("KỲ ĐÀI", "PHONG", "VÂN")
    gap = f.getlength(" ") + 8
    wide = [f.getlength(w) for w in words]
    x = (W - sum(wide) - gap * 2) / 2
    end, out = W - x, []
    for at, w, k in zip((9.25, 9.375, 9.5), words, wide):
        color, alpha, foot = word(w, size)
        out.append((at, x + k / 2, BASE + .36 * size - foot, (color, alpha)))
        x += k + gap
    for cx in ((W - end) / 2 + 6, (W + end) / 2 - 6):
        out.append((9.5, cx, BASE, rule(int(W - end) - 70)))
    return out


@lru_cache(None)
def corners():
    """Bỏ bốn góc vải xanh thừa ngoài viền vàng bo tròn của bàn."""
    w, h = jade.size
    m = Image.new("L", (w * 4, h * 4))
    ImageDraw.Draw(m).rounded_rectangle((6, 6, w * 4 - 7, h * 4 - 7), 64, fill=255)
    return np.float32(m.resize((w, h), Image.LANCZOS))[..., None] / 255


@lru_cache(None)
def embers():
    r = np.random.default_rng(68)
    x = np.concatenate([r.uniform(10, LEFT - 30, 45), r.uniform(W - LEFT + 30, W - 10, 45)])
    return np.stack([x, r.uniform(150, H + 420, 90), r.uniform(260, 520, 90), r.uniform(1.2, 3.4, 90), r.uniform(0, 6.3, 90)], 1)


def spark(im, t):
    """Tàn lửa bay lên hai bên bàn, giữ hình luôn sống tới khung cuối."""
    lay = np.zeros((H // 2, W // 2, 3), np.uint8)
    for x, y, v, size, ph in embers():
        yy, xx = y - v * (t - 9), x + 14 * np.sin(5 * t + ph)
        if 0 < yy < H:
            g = .55 + .45 * np.sin(17 * t + 3 * ph)
            cv2.circle(lay, (int(xx * 8), int(yy * 8)), int(size * 8), (int(70 * g), int(165 * g), int(255 * g)), -1, cv2.LINE_AA, 4)
    glow = cv2.addWeighted(lay, 1, cv2.GaussianBlur(lay, (0, 0), 5), 1.6, 0)
    return cv2.add(im, cv2.resize(glow, (W, H), interpolation=cv2.INTER_LINEAR))


def stamp(im, item, t):
    at, cx, cy, (color, alpha) = item
    u = (t - at + 1e-6) * FPS / 5
    if u < 0:
        return
    k = 1 + .55 * (1 - ease(u + .2))
    k += .035 * max(0, t - at)                       # chữ vẫn nhích dần tới khung cuối
    c = cv2.resize(color, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
    a = cv2.resize(alpha, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)[..., None] * min(1, .45 + u)
    h, w = a.shape[:2]
    x, y = int(cx - w / 2), int(cy - h / 2)
    if t > 9.5:                                      # vệt sáng quét qua chữ vàng, trái sang phải
        yy, xx = np.mgrid[y:y + h, x:x + w].astype(np.float32)
        band = np.exp(-((xx + .45 * (yy - BASE) - (-150 + (t - 9.5) / .5 * (W + 200))) / 70) ** 2)[..., None]
        c = np.minimum(255, c + band * np.clip((c[..., 2:] - 60) / 150, 0, 1) * np.array([105, 85, 50]))
    sx, sy = max(0, -x), max(0, -y)
    ex, ey = min(w, W - x), min(h, H - y)
    part = im[y + sy:y + ey, x + sx:x + ex]
    part[:] = np.uint8(part * (1 - a[sy:ey, sx:ex]) + c[sy:ey, sx:ex] * a[sy:ey, sx:ex])


def table(n):
    """Bàn 2D V5 giữ nguyên màu, quân, chữ; chỉ thêm động tác quân rơi xuống và máy lùi ra."""
    t = n / FPS
    k = n - CUT2D
    plate = jade.copy()
    for sq, p in sorted(board(START).items(), key=lambda q: -int(q[0][1])):
        x, y = pos(sq)
        wait = abs(ord(sq[0]) - ord("e")) * .55 + (0 if sq[1] in "36" else 1 if sq[1] in "27" else 2)
        u = min(1, max(0, (k - wait + 2.5) / 3.5))
        if u > 0:
            drop(plate, (x, y), p, round(90 * (1 - u * u)))
    push = 1 + .025 * k / 29
    z = SMALL * (push + .5 * (1 - ease(k / 11)))
    im = cv2.warpAffine(ground(), np.float32([[push, 0, W / 2 * (1 - push)], [0, push, H / 2 * (1 - push)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    m = np.float32([[z, 0, W / 2 - z * plate.width / 2], [0, z, MID - z * plate.height / 2]])
    top = cv2.warpAffine(np.array(plate.convert("RGB"))[:, :, ::-1], m, (W, H), flags=cv2.INTER_LINEAR)
    a = cv2.warpAffine(corners(), m, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    im = np.uint8(top * a + im * (1 - a))
    im = spark(im, t)
    for item in title():
        stamp(im, item, t)
    if k < len(FLASH):
        im = cv2.addWeighted(im, 1 - FLASH[k], np.full_like(im, (150, 214, 255)), FLASH[k], 0)
    return im


def frame(folder, n):
    return battle(folder, n) if n < CUT2D else table(n)


def probe(path):
    """(LUFS, đỉnh thật dBTP) của một tệp tiếng."""
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    tail = log[log.rindex("Summary:"):]
    return float(tail.split("I:")[1].split()[0]), float(tail.split("Peak:")[1].split()[0])


def master(path, target=-14.0):
    """Nâng nhạc hiệu lên −14 LUFS rồi chặn đỉnh; dò độ lợi vì bộ chặn đỉnh ăn bớt độ to."""
    x, gain = theme.compose(), 1.0
    for _ in range(7):
        y = theme.limit(gain * x, .86)
        wavfile.write(path, theme.SR, np.int16(np.clip(y, -1, 1) * 32767))
        loud, peak = probe(path)
        if abs(loud - target) < .1:
            break
        gain *= 10 ** ((target - loud) / 20)
    assert abs(loud - target) < .5 and peak <= -1, (loud, peak)
    return loud, peak


def render(folder, out):
    out = Path(out)
    tmp = out.with_name(out.stem + ".tam.mp4")
    with tempfile.TemporaryDirectory() as d:
        wav = d + "/nhac.wav"
        loud, peak = master(wav)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                              "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
                              "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                              "-t", "10", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
        for n in range(FRAMES):
            p.stdin.write(frame(folder, n).tobytes())
        p.stdin.close()
        assert p.wait() == 0
    tmp.replace(out)
    return dict(lufs=loud, dbtp=peak, tep=str(out))


if __name__ == "__main__":
    if "--thu" in sys.argv:
        k = sys.argv.index("--thu")
        for n in map(int, sys.argv[k + 1:]):
            cv2.imwrite(f"{sys.argv[2]}_{n:04d}.jpg", frame(sys.argv[1], n), [1, 92])
    else:
        print(render(sys.argv[1], sys.argv[2]))
