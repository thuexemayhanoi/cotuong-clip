"""Intro Shorts 10 giây, khung dọc 1080×1920: cùng nhạc, cùng cảnh, cùng quân và bàn cờ với mở màn video dài.

0–9 s: trận 3D dựng lại ở khung dọc (capture.mjs 1080 1920, ống kính dọc trong v6/web/battle/js/intro.js).
9–10 s: bàn 2D V5 giữ nguyên màu, quân, chữ; hai nhân vật (cắt nét từ tranh gốc) nhìn nhau ở trên, tên kênh vàng kim ở dưới.
Nhạc: chép nguyên luồng tiếng của assets/brand/mo-man-10s.mp4, không mã hóa lại.

Chạy: node v7/brand/capture.mjs <thư mục khung> 1080 1920 0 269 1
      python -m v7.brand.doc <thư mục khung> <ra.mp4>            (thêm --thu 272 285 299 để xem khung lẻ)"""
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from engine import board
from film import font, pos
from jade import drop, hall, jade
from klib.brand_intro import FILE as INTRO, SHA256, digest
from v7.brand.film import CUT2D, FLASH, FPS, FRAMES, LABEL, START, corners, curve, ease, rule, word

W, H = 1080, 1920
TOP = 150                                      # tâm dải tên kênh ở cảnh 3D, dưới các nút phía trên của Shorts
BOARD_W, BOARD_TOP = 830, 470                  # bàn ở khung kết: rộng 830, mép trên ở 470 (hai nhân vật đủ đầu ở trên, tránh cột nút bên phải)
Z = BOARD_W / jade.width
MID = BOARD_TOP + Z * jade.height / 2
BASE = BOARD_TOP + Z * jade.height + 112       # chân dòng tên kênh, còn trong vùng an toàn của Shorts


@lru_cache(None)
def vignette():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((x - W / 2) / (W / 2), (y - H / 2) / (H / 2))
    v = 1 - .42 * np.clip((r - .55) / .85, 0, 1) ** 1.6
    return cv2.merge([np.uint8(255 * v)] * 3)


@lru_cache(None)
def label():
    """Dải tên kênh nhỏ phía trên cảnh 3D (bản ngang đặt ở viền dưới): (màu BGR, độ phủ)."""
    tall, f, space = 66, font(32, 1), 7
    im, a = Image.new("RGB", (W, tall), 0), Image.new("L", (W, tall), 0)
    wide = [f.getlength(c) + space for c in LABEL]
    x, foot = (W - sum(wide) + space) / 2, tall // 2 + 12
    for d, ink in ((ImageDraw.Draw(im), None), (ImageDraw.Draw(a), 255)):
        for side in (-1, 1):
            cx = W / 2 + side * (sum(wide) / 2 + 60)
            d.line((cx - 40, tall // 2, cx + 40, tall // 2), fill=ink or "#8a6a35", width=2)
            d.regular_polygon((cx, tall // 2, 7), 4, rotation=45, fill=ink or "#f4cf86")
        xx = x
        for c, k in zip(LABEL, wide):
            d.text((xx, foot), c, font=f, fill=ink or "#f4cf86", anchor="ls")
            xx += k
    return np.float32(np.array(im)[:, :, ::-1]), np.float32(np.array(a))[..., None] / 255


@lru_cache(None)
def shade():
    """Tối dần ở mép trên để dải tên kênh đọc rõ mà không cắt khung thành viền đen."""
    v = np.interp(np.arange(H), [0, TOP + 70, TOP + 260], [.38, .55, 1])[:, None, None]
    return np.float32(v)


def battle(folder, n):
    im = cv2.imread(str(Path(folder) / f"{n:04d}.jpg"))
    assert im is not None and im.shape[:2] == (H, W), n
    im = cv2.multiply(cv2.LUT(im, curve()), vignette(), scale=1 / 255)
    if n < 9:
        im = cv2.convertScaleAbs(im, alpha=(n + 1) / 10)
    im = im * shade()
    color, a = label()
    y = TOP - color.shape[0] // 2
    part = im[y:y + color.shape[0]]
    part[:] = part * (1 - a) + color * a
    return np.uint8(im)


@lru_cache(None)
def backdrop():
    """Nền khung kết: hai nhân vật của tranh nền nét, đủ đầu và vai, nhìn nhau phía trên bàn; áo đỏ và áo lam lộ hai bên bàn.

    Cắt thẳng từ tranh gốc 1672×941 ở tỉ lệ dưới 1 (không phóng to, không làm mờ), nên mặt người giữ nét."""
    src = cv2.imread("assets/hall.jpg")
    assert src is not None and src.shape[:2] == (941, 1672)
    s, y0, ramp = .86, 26, 200                       # cằm người trẻ (y≈480 ở tranh gốc) rơi vào ≈ 440, ngay trên mép bàn 470
    out = np.zeros((H, W, 3), np.float32)
    mist = cv2.resize(src[330:941, 560:1110], (W, H), interpolation=cv2.INTER_AREA)   # mây núi giữa tranh làm nền
    out[:] = cv2.GaussianBlur(mist, (0, 0), 6) * .5
    for side, (x0, x1) in ((0, (0, 700)), (1, (972, 1672))):
        piece = cv2.resize(src[:, x0:x1], None, fx=s, fy=s, interpolation=cv2.INTER_AREA).astype(np.float32)
        h, w = piece.shape[:2]
        a = np.ones((h, w), np.float32)
        fade = np.linspace(1, 0, ramp) ** 1.5
        if side == 0:
            a[:, -ramp:] *= fade
            xs = 0
        else:
            a[:, :ramp] *= fade[::-1]
            xs = W - w
        a *= np.interp(np.arange(h), [0, h - 260, h], [1, 1, 0])[:, None]
        region = out[y0:y0 + h, xs:xs + w]
        region[:] = region * (1 - a[..., None]) + piece * a[..., None]
    out = cv2.multiply(np.uint8(np.clip(out * .92, 0, 255)), vignette(), scale=1 / 255)
    v = np.interp(np.arange(H), [0, BASE - 300, BASE - 120, H], [1, 1, .42, .28])[:, None, None]   # chân khung tối dần cho tên kênh
    return np.uint8(out * v)


GOLD = ((255, 247, 222), (255, 222, 120), (244, 184, 64), (255, 232, 160))   # RGB: đỉnh trắng ngà → vàng kim sáng → vàng đậm → ánh phản chiếu
BRONZE = (34, 16, 4)                                                      # viền nâu đồng sẫm, tách chữ khỏi nền


@lru_cache(None)
def gold(text, size, sup=2):
    """Chữ vàng kim sáng, viền đồng sẫm mảnh; dựng ở cỡ gấp `sup` lần rồi thu nhỏ khi đóng chữ nên nét chữ sắc.

    Trả về (màu BGR, độ phủ, tâm ảnh cao hơn chân chữ bao nhiêu), tất cả ở cỡ gấp `sup` lần."""
    big = size * sup
    f, pad, stroke = font(big, 1), 40 * sup, 4 * sup
    x0, y0, x1, y1 = f.getbbox(text, stroke_width=stroke)
    w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    at = (pad - x0, pad - y0)
    face, edge = Image.new("L", (w, h)), Image.new("L", (w, h))
    ImageDraw.Draw(face).text(at, text, font=f, fill=255)
    ImageDraw.Draw(edge).text(at, text, font=f, fill=255, stroke_width=stroke)
    glow = np.float32(edge.filter(ImageFilter.GaussianBlur(9 * sup)))[..., None] / 255
    foot = at[1] + f.getmetrics()[0]
    v = ((np.arange(h) - foot) / (.72 * big) + 1)[:, None]               # 0 ở đỉnh chữ hoa, 1 ở chân chữ
    rgb = np.stack([np.interp(v, [0, .46, .56, 1.02], [c[i] for c in GOLD]) for i in range(3)], -1)
    a = np.float32(face)[..., None] / 255
    e = np.float32(edge)[..., None] / 255
    halo = np.array((150, 200, 255), np.float32)                         # quầng vàng ấm (BGR) rất nhẹ quanh chữ
    color = (rgb[..., ::-1] * a + np.float32(BRONZE[::-1]) * (e - a) + halo * glow * .35 * (1 - e)) / np.maximum(e + glow * .35 * (1 - e), 1e-6)
    alpha = np.clip(e + glow * .35 * (1 - e), 0, 1)
    return np.float32(np.clip(color, 0, 255)), np.float32(alpha), (foot - h / 2)


@lru_cache(None)
def title():
    """Tên kênh một dòng dưới bàn, đóng xuống đúng ba nốt hiệu như bản ngang; chữ vàng kim sáng, có hạt thoi bên dưới."""
    size = 90
    f, words = font(size, 1), ("KỲ ĐÀI", "PHONG", "VÂN")
    gap = f.getlength(" ") + 6
    wide = [f.getlength(w) for w in words]
    x = (W - sum(wide) - gap * 2) / 2
    out = []
    for at, w, k in zip((9.25, 9.375, 9.5), words, wide):
        color, alpha, above = gold(w, size)
        out.append((at, x + k / 2, BASE + .36 * size - above / 2, (color, alpha), 2))   # chân chữ đặt như bản ngang
        x += k + gap
    color, alpha = rule(520)
    color[:] = GOLD[1][::-1]
    out.append((9.5, W / 2, BASE + 118, (color, alpha), 1))   # thấp hẳn dưới chữ: hạt thoi không được trông như dấu nặng
    return out


@lru_cache(None)
def embers():
    r = np.random.default_rng(68)
    return np.stack([r.uniform(10, W - 10, 120), r.uniform(150, H + 420, 120), r.uniform(260, 520, 120),
                     r.uniform(1.2, 3.4, 120), r.uniform(0, 6.3, 120)], 1)


def spark(im, t):
    """Tàn lửa bay lên quanh bàn (bàn đặt đè lên sau), giữ hình luôn sống tới khung cuối."""
    lay = np.zeros((H // 2, W // 2, 3), np.uint8)
    for x, y, v, size, ph in embers():
        yy, xx = y - v * (t - 9), x + 14 * np.sin(5 * t + ph)
        if 0 < yy < H:
            g = .55 + .45 * np.sin(17 * t + 3 * ph)
            cv2.circle(lay, (int(xx * 8), int(yy * 8)), int(size * 8), (int(70 * g), int(165 * g), int(255 * g)), -1, cv2.LINE_AA, 4)
    glow = cv2.addWeighted(lay, 1, cv2.GaussianBlur(lay, (0, 0), 5), 1.6, 0)
    return cv2.add(im, cv2.resize(glow, (W, H), interpolation=cv2.INTER_LINEAR))


def stamp(im, item, t):
    at, cx, cy, (color, alpha), sup = item
    u = (t - at + 1e-6) * FPS / 5
    if u < 0:
        return
    k = 1 + .55 * (1 - ease(u + .2))
    k += .035 * max(0, t - at)
    k /= sup                                         # chữ dựng ở cỡ gấp `sup` lần: thu nhỏ bằng INTER_AREA nên sắc nét
    how = cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR
    c = cv2.resize(color, None, fx=k, fy=k, interpolation=how)
    a = cv2.resize(alpha, None, fx=k, fy=k, interpolation=how)
    a = (a if a.ndim == 3 else a[..., None]) * min(1, .45 + u)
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
    """Bàn 2D V5 giữ nguyên màu, quân, chữ và động tác quân rơi của bản ngang; chỉ đổi chỗ đặt cho khung dọc."""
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
    z = Z * (push + .5 * (1 - ease(k / 11)))
    im = cv2.warpAffine(backdrop(), np.float32([[push, 0, W / 2 * (1 - push)], [0, push, H / 2 * (1 - push)]]), (W, H),
                        flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    im = spark(im, t)
    m = np.float32([[z, 0, W / 2 - z * plate.width / 2], [0, z, MID - z * plate.height / 2]])
    top = cv2.warpAffine(np.array(plate.convert("RGB"))[:, :, ::-1], m, (W, H), flags=cv2.INTER_LINEAR)
    a = cv2.warpAffine(corners(), m, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    im = np.uint8(top * a + im * (1 - a))
    for item in title():
        stamp(im, item, t)
    if k < len(FLASH):
        im = cv2.addWeighted(im, 1 - FLASH[k], np.full_like(im, (150, 214, 255)), FLASH[k], 0)
    return im


def frame(folder, n):
    return battle(folder, n) if n < CUT2D else table(n)


def render(folder, out):
    """Ghép 300 khung dọc với luồng tiếng chép nguyên từ intro video dài."""
    assert INTRO.is_file() and digest(INTRO) == SHA256, "Thiếu hoặc sai tệp intro thương hiệu"
    out = Path(out)
    tmp = out.with_name(out.stem + ".tam.mp4")
    with tempfile.TemporaryDirectory():
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-i", str(INTRO), "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                              "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709",
                              "-color_trc", "bt709", "-c:a", "copy", "-t", "10", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
        for n in range(FRAMES):
            p.stdin.write(frame(folder, n).tobytes())
        p.stdin.close()
        assert p.wait() == 0
    tmp.replace(out)
    return dict(tep=str(out), khung=FRAMES, nhac="chép nguyên từ " + INTRO.name)


if __name__ == "__main__":
    if "--thu" in sys.argv:
        k = sys.argv.index("--thu")
        for n in map(int, sys.argv[k + 1:]):
            cv2.imwrite(f"{sys.argv[2]}_{n:04d}.jpg", frame(sys.argv[1], n), [1, 92])
    else:
        print(render(sys.argv[1], sys.argv[2]))
