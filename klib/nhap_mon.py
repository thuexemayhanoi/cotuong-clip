"""Loạt Shorts "Cờ tướng cho người mới" (NM01–NM03): dạy từ con số 0, mỗi clip 2 phút 45 tới 2 phút 55 kể cả INTRO SHORTS.

Nội dung nằm trong klib/scripts/nhap_mon/bai.json. Mỗi bài là một chuỗi nhịp; mỗi nhịp có một câu đọc và phần minh họa trên bàn:
quân dán tên tiếng Việt, chấm chỉ ô đi được, dấu cấm, vòng nhấn, mũi tên, máy quay phóng gần. Khung, chữ, tiếng dùng lại klib.the_co.

    python -m klib.nhap_mon kiem                 # mọi nước và mọi khẳng định (chiếu, chiếu bí, hết nước đi, số ô) đúng luật
    python -m klib.nhap_mon loi NM01             # plan cho klib.speech
    cache/v5/tts/bin/python -m klib.speech out/nhap_mon/NM01.plan.json
    python -m klib.nhap_mon do NM01              # đo thời lượng theo tiếng thật
    python -m klib.nhap_mon xem NM01             # tờ ảnh giữa mỗi nhịp để soát hình
    python -m klib.nhap_mon dung NM01            # mp4 có XQW1, srt, jpg, json, timeline
    python -m klib.namegate post out/nhap_mon/NM01/NM01.mp4
    python -m klib.nhap_mon qa NM01
"""
import json
import math
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.io import wavfile

import engine
from jade import jade
from . import brand_intro, digest
from . import the_co as T
from .audit import require
from .namegate import passed, pre, require_clean, strings
from .studio import music, stamp

DATA = Path(__file__).parent / "scripts/nhap_mon/bai.json"
OUT = T.ROOT / "out/nhap_mon"
W, H, FPS, BLOCK, RATE, I = T.W, T.H, T.FPS, T.BLOCK, T.RATE, T.I
Z = 2                                        # bàn vẽ gấp đôi để phóng gần vẫn nét
CW, CH, U = T.BW * Z, T.BH * Z, 90 * T.SC * Z    # khung bàn và cạnh một ô trên bàn vẽ
TARGET = 159                                 # giây nội dung, chưa tính 10 giây intro
PACE = .86                                   # đọc chậm hơn các Shorts khác một chút, cao độ giữ nguyên
GAP = 34                                     # phần dư tối đa rải vào cuối mỗi nhịp, để người mới kịp nhìn
STEP = 18                                    # khung từ lúc nhấc quân tới lúc đặt xuống
NAME = dict(k="TƯỚNG", a="SĨ", b="TƯỢNG", r="XE", n="MÃ", c="PHÁO", p="TỐT")
HEAD = "CỜ TƯỚNG CHO NGƯỜI MỚI"               # dòng nhỏ góc phải; các hằng dưới đây loạt khác (klib.the_kho) đặt lại
LO, HI = 165, 175                            # giới hạn cả clip, giây
TAG, KIND, PLAYLIST = "nhap_mon", "YouTube Shorts · dạy cờ tướng cho người mới", "Học cờ tướng cho người mới"
COLOR = dict(vang=(255, 207, 92), xanh=(112, 240, 212), do=(255, 90, 67))
START = "rnbakabnr/9/1c5c1/p1p1p1p1p/9/9/P1P1P1P1P/1C5C1/9/RNBAKABNR"


# ---------- luật cho bàn dạy (có thể không có Tướng) ----------
def sq(c, r):
    return chr(97 + c) + str(r)


def xy(q):
    """Ô 'e4' hoặc cặp số [cột, hàng] lẻ (giữa ô vuông)."""
    return (ord(q[0]) - 97, int(q[1])) if isinstance(q, str) else tuple(q)


def reach(g, q):
    """Mọi ô quân ở q đi tới được theo luật đi quân, chưa xét hở Tướng."""
    p, (c, r) = g[q], xy(q)
    red, kind, out = p.isupper(), p.lower(), []

    def ok(x, y):
        return 0 <= x < 9 and 0 <= y < 10 and (sq(x, y) not in g or g[sq(x, y)].isupper() != red)
    if kind in "rc":
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            x, y, jump = c + dx, r + dy, False
            while 0 <= x < 9 and 0 <= y < 10:
                here = sq(x, y) in g
                if kind == "r" or not jump:
                    if not here or (kind == "r" and ok(x, y)):
                        out.append(sq(x, y))
                    if here:
                        if kind == "r":
                            break
                        jump = True
                elif here:
                    if ok(x, y):
                        out.append(sq(x, y))
                    break
                x, y = x + dx, y + dy
    elif kind == "n":
        for dx, dy in ((1, 2), (-1, 2), (1, -2), (-1, -2), (2, 1), (2, -1), (-2, 1), (-2, -1)):
            leg = (c + (dx // 2 if abs(dx) == 2 else 0), r + (dy // 2 if abs(dy) == 2 else 0))
            if ok(c + dx, r + dy) and sq(*leg) not in g:
                out.append(sq(c + dx, r + dy))
    elif kind == "b":
        for dx, dy in ((2, 2), (2, -2), (-2, 2), (-2, -2)):
            if ok(c + dx, r + dy) and (r + dy <= 4 if red else r + dy >= 5) and sq(c + dx // 2, r + dy // 2) not in g:
                out.append(sq(c + dx, r + dy))
    elif kind in "ak":
        for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)) if kind == "a" else ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if ok(c + dx, r + dy) and 3 <= c + dx <= 5 and (r + dy <= 2 if red else r + dy >= 7):
                out.append(sq(c + dx, r + dy))
    else:
        f = 1 if red else -1
        for dx, dy in [(0, f)] + ([(1, 0), (-1, 0)] if (r >= 5 if red else r <= 4) else []):
            if ok(c + dx, r + dy):
                out.append(sq(c + dx, r + dy))
    return sorted(out)


def fen_of(g, side):
    rows = []
    for r in range(9, -1, -1):
        s, n = "", 0
        for c in range(9):
            p = g.get(sq(c, r))
            if p:
                s, n = s + (str(n) if n else "") + p, 0
            else:
                n += 1
        rows.append(s + (str(n) if n else ""))
    return "/".join(rows) + f" {side} - - 0 1"


def kings(g):
    return {"k", "K"} <= set(g.values())


# ---------- dữ liệu ----------
def lessons():
    return json.loads(DATA.read_text())


def lesson(code):
    return next(e for e in lessons() if e["id"] == code)


def walk(e):
    """Trạng thái bàn trước mỗi nhịp và các nước đi trong nhịp."""
    g = {}
    for b in e["nhip"]:
        if "the" in b:
            g = engine.board(START if b["the"] == "dau" else b["the"])
        before, g = dict(g), dict(g)
        moves = []
        for o in b.get("ve", []):
            if o["k"] == "di":
                a, z = o["m"][:2], o["m"][2:]
                moves.append((o["m"], dict(g)))
                g[z] = g.pop(a)
        yield b, before, moves, dict(g)


def check(e):
    """Mỗi nước đi và mỗi câu khẳng định về luật đều được máy thử lại."""
    n = 0
    for i, (b, before, moves, after) in enumerate(walk(e), 1):
        where = (e["id"], "nhịp", i)
        for m, g in moves:
            require(m[2:] in reach(g, m[:2]), (*where, "nước sai luật đi quân", m))
            if kings(g):
                side = "w" if g[m[:2]].isupper() else "b"
                f = fen_of(g, side)
                require(engine.ff.validate_fen(f, engine.V) == 1 and m in engine.legal(f), (*where, "nước không hợp lệ", m, f))
            n += 1
        k = b.get("kiem", {})
        if k:
            f = fen_of(after, k.get("ben", "b"))
            require(engine.ff.validate_fen(f, engine.V) == 1 or not kings(after), (*where, "thế không hợp lệ", f))
        if "chieu" in k:
            require(T.gives_check(f) == k["chieu"], (*where, "chiếu", f))
        if "bi" in k:
            require((not engine.legal(f) and T.gives_check(f)) == k["bi"], (*where, "chiếu bí", f))
        if "het" in k:
            require(not engine.legal(f) and not T.gives_check(f), (*where, "hết nước đi", f))
        if "duoc" in k:                       # các nước nói là đi được
            require(set(k["duoc"]) <= set(engine.legal(f)), (*where, "phải đi được", f))
        if "cam" in k:                        # các nước nói là bị cấm: đúng cách đi quân hoặc sát bên nhưng luật không cho
            require(not set(k["cam"]) & set(engine.legal(f)), (*where, "phải bị cấm", f))
        if "ghim" in k:                       # quân không có nước nào hợp lệ
            require(reach(after, k["ghim"]) and not [m for m in engine.legal(f) if m[:2] == k["ghim"]], (*where, "ghim", f))
        if "giu" in k:                        # [ô bị nhắm, ô quân giữ]
            for a, z in k["giu"]:
                g2 = dict(after)
                g2[a] = "p" if g2[z].isupper() else "P"
                require(a in reach(g2, z), (*where, "không giữ được", a, z))
        for o in b.get("ve", []):
            if o["k"] == "cham":
                got = reach(after if o["o"] in after else before, o["o"])
                require(got and ("so" not in o or len(got) == o["so"]), (*where, "số ô", o["o"], len(got)))
            if o["k"] == "cam":
                src = o.get("cua")
                if src:
                    require(not set(o["o"]) & set(reach(after, src)), (*where, "ô ghi cấm mà đi được", src))
    return n


def plan(e):
    return dict(id=e["id"], format="short", scenes=[dict(kind=f"n{i}", text=b["loi"]) for i, b in enumerate(e["nhip"])])


@lru_cache(None)
def voice(text):
    a = T.speech(text)
    b = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-af", f"rubberband=tempo={PACE}:formant=preserved",
                        "-f", "f32le", "-"], input=a.astype(np.float32).tobytes(), stdout=subprocess.PIPE, check=True).stdout
    b = np.frombuffer(b, np.float32).copy()
    require(abs(len(b) / len(a) * PACE - 1) < .03, ("đổi nhịp đọc", len(a), len(b)))
    return b


# ---------- hình ----------
def at(q):
    c, r = xy(q)
    return Z * T.SC * (60 + 90 * c), Z * T.SC * (60 + 90 * (9 - r))


@lru_cache(None)
def stone(c):
    """Quân ngọc cỡ gấp đôi, dán tên tiếng Việt dưới chân."""
    im = Image.new("RGBA", (260, 290))
    sh = Image.new("RGBA", im.size)
    ImageDraw.Draw(sh).ellipse((30, 40, 230, 244), fill="#040b10d8")
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(im)
    for off, col in [(12, "#462715"), (8, "#905025"), (4, "#c38440")]:
        d.ellipse((130 - 86, 124 - 86 + off, 130 + 86, 124 + 86 + off), fill=col)
    raw = T.big_disc(c).resize((194, 194), Image.Resampling.LANCZOS)
    im.alpha_composite(raw, (130 - 97, 124 - 97))
    s = NAME[c.lower()]
    f = T.font(40)
    w = int(f.getlength(s)) + 34
    d.rounded_rectangle((130 - w // 2, 190, 130 + w // 2, 242), 26, fill="#a3201a" if c.isupper() else "#0f2b33",
                        outline="#ffe1a6" if c.isupper() else "#8cf2da", width=4)
    d.text((130, 215), s, font=f, fill="#fff6db", anchor="mm")
    return T.rgba(im)


def put(canvas, sprite, x, y, zoom=1.0, alpha=1.0):
    """Dán ảnh có nền trong vào bàn vẽ (khác the_co.paste ở chỗ giới hạn theo bàn vẽ)."""
    rgb, a = sprite
    if zoom != 1.0:
        size = (max(2, round(rgb.shape[1] * zoom)), max(2, round(rgb.shape[0] * zoom)))
        rgb = cv2.resize(rgb, size, interpolation=cv2.INTER_LINEAR)
        a = cv2.resize(a, size, interpolation=cv2.INTER_LINEAR)[..., None]
    h, w = rgb.shape[:2]
    x, y = round(x - w / 2), round(y - h / 2)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(canvas.shape[1], x + w), min(canvas.shape[0], y + h)
    if x1 <= x0 or y1 <= y0 or alpha <= 0:
        return
    s = np.s_[y0 - y:y1 - y, x0 - x:x1 - x]
    k = a[s] * alpha
    box = canvas[y0:y1, x0:x1]
    box[:] = np.uint8(box * (1 - k) + rgb[s] * k)


@lru_cache(None)
def bare():
    return np.asarray(jade.convert("RGB").resize((CW, CH), Image.Resampling.LANCZOS)).copy()


@lru_cache(12)
def board_image(items):
    im = bare().copy()
    for q, c in sorted(items, key=lambda i: -int(i[0][1])):
        put(im, stone(c), at(q)[0], at(q)[1] + 21)
    return im


def ease(k):
    return T.ease(k)


def tile(s, color, ink=T.DARK, size=60):
    return T.pill(s, color, ink, size)


def draw_op(im, o, k, t, g):
    """Vẽ một chỉ dẫn; k là độ hoàn thành 0..1, t là số khung của nhịp."""
    kind, col = o["k"], COLOR[o.get("mau", "vang")]
    if kind == "vung":
        (a, b), (c, d) = map(xy, o["o"])
        pad = o.get("le", .45)
        x0, y1 = at([min(a, c) - .45, min(b, d) - pad])
        x1, y0 = at([max(a, c) + .45, max(b, d) + pad])
        p, q = (int(x0), int(y0)), (int(x1), int(y1))
        box = im[p[1]:q[1], p[0]:q[0]]
        cv2.addWeighted(np.full_like(box, col), .24 * k, box, 1 - .24 * k, 0, box)
        cv2.rectangle(im, p, q, col, 8, cv2.LINE_AA)
        if o.get("chu"):
            put(im, tile(o["chu"], "#%02x%02x%02x" % col, size=o.get("co", 64)), (x0 + x1) / 2, (y0 + y1) / 2 if "tren" not in o else (y0 if o["tren"] else y1), .6 + .4 * T.back(k), k)
    elif kind == "cham":
        spots = reach(g, o["o"])
        c, r = xy(o["o"])
        spots.sort(key=lambda q: (max(abs(xy(q)[0] - c), abs(xy(q)[1] - r)), q))
        for i, q in enumerate(spots):
            z = (k * (len(spots) + 3) - i) / 3
            if z <= 0:
                continue
            x, y = (int(v) for v in at(q))
            z = min(1, z)
            if q in g:
                cv2.circle(im, (x, y), int(112 + 24 * (1 - z)), (8, 24, 28), 22, cv2.LINE_AA)
                cv2.circle(im, (x, y), int(112 + 24 * (1 - z)), COLOR["xanh"], 11, cv2.LINE_AA)
            else:
                cv2.circle(im, (x, y), int(44 * T.back(z)) + 2, (8, 24, 28), -1, cv2.LINE_AA)
                cv2.circle(im, (x, y), int(35 * T.back(z)) + 1, COLOR["xanh"], -1, cv2.LINE_AA)
    elif kind == "cam":
        for q in o["o"]:
            x, y = (int(v) for v in at(q))
            s = int((52 if isinstance(q, str) else 46) * T.back(k))
            for w, c in ((38, (20, 6, 5)), (22, COLOR["do"])):
                cv2.line(im, (x - s, y - s), (x + s, y + s), c, w, cv2.LINE_AA)
                cv2.line(im, (x - s, y + s), (x + s, y - s), c, w, cv2.LINE_AA)
    elif kind == "vong":
        for q in o["o"]:
            x, y = (int(v) for v in at(q))
            b = (t % 24) / 24
            cv2.circle(im, (x, y), int(108 + 60 * (1 - k)), (8, 24, 28), 20, cv2.LINE_AA)
            cv2.circle(im, (x, y), int(108 + 60 * (1 - k)), col, 11, cv2.LINE_AA)
            if k >= 1:
                cv2.circle(im, (x, y), int(112 + 44 * b), tuple(int(v * (1 - b) + 40 * b) for v in col), 5, cv2.LINE_AA)
    elif kind == "ten":
        (x, y), (u, v) = at(o["m"][0]), at(o["m"][1])
        L = math.hypot(u - x, v - y)
        ex, ey = (u - x) / L, (v - y) / L
        s, end = 104, L - o.get("ho", 150)
        e = s + (end - s) * ease(k)
        if e - s > 8:
            p, q = (int(x + ex * s), int(y + ey * s)), (int(x + ex * e), int(y + ey * e))
            for w, c in ((36, (8, 24, 28)), (20, col)):
                cv2.line(im, p, q, c, w, cv2.LINE_AA)
            tip = np.array([[q[0] + ex * 52, q[1] + ey * 52], [q[0] - ey * 42 - ex * 8, q[1] + ex * 42 - ey * 8], [q[0] + ey * 42 - ex * 8, q[1] - ex * 42 - ey * 8]])
            cv2.fillConvexPoly(im, np.int32(tip), c, cv2.LINE_AA)
        if o.get("chu"):
            put(im, tile(o["chu"], "#%02x%02x%02x" % col, size=78), x + ex * L * o.get("cho", .55), y + ey * L * o.get("cho", .55), T.back(k), k)
    elif kind == "duong":
        pts = [at(q) for q in o["o"]]
        seg = ease(k) * (len(pts) - 1)
        for i in range(len(pts) - 1):
            z = min(1, max(0, seg - i))
            if z > 0:
                a, b = pts[i], pts[i + 1]
                p, q = (int(a[0]), int(a[1])), (int(a[0] + (b[0] - a[0]) * z), int(a[1] + (b[1] - a[1]) * z))
                for w, c in ((38, (8, 24, 28)), (22, col)):
                    cv2.line(im, p, q, c, w, cv2.LINE_AA)
                if z >= 1:
                    cv2.circle(im, q, 34, (8, 24, 28), -1, cv2.LINE_AA)
                    cv2.circle(im, q, 26, col, -1, cv2.LINE_AA)
    elif kind == "nhan":
        for q, s in o["o"]:
            x, y = at(q)
            put(im, tile(s, "#%02x%02x%02x" % col, size=o.get("co", 58)), x, y - o.get("len", 142), T.back(k), k)


def under(o, g):
    """Các quân phải vẽ lại đè lên chỉ dẫn: quân trong vòng, quân ở gốc và dọc theo mũi tên."""
    if o["k"] == "vong":
        return [q for q in o["o"] if q in g]
    if o["k"] == "duong":
        return [q for q in o["o"] if q in g]
    if o["k"] == "ten":
        (a, b), (c, d) = map(xy, o["m"])
        n = max(abs(c - a), abs(d - b))
        return [q for q in (sq(a + (c - a) * i // n, b + (d - b) * i // n) for i in range(1, n) if (c - a) * i % n == 0 == (d - b) * i % n) if q in g]
    return []


def layout(e):
    """Đặt nhịp theo tiếng thật, rồi rải đều phần dư để nội dung dài đúng TARGET giây."""
    S = []
    for b, before, moves, after in walk(e):
        v = voice(b["loi"])
        n = math.ceil(len(v) / BLOCK)
        lead = b.get("dan", 5)
        ops = []
        for o in b.get("ve", []):
            a = lead + round(o.get("luc", 0) * n)
            size = STEP if o["k"] == "di" else o.get("dai", 22 if o["k"] == "cham" else 26 if o["k"] == "duong" else 12)
            ops.append(dict(o, a=a, b=a + size))
        for x, y in zip([o for o in ops if o["k"] == "di"], [o for o in ops if o["k"] == "di"][1:]):
            if y["a"] < x["b"] + 8:
                y["b"] += x["b"] + 8 - y["a"]
                y["a"] = x["b"] + 8
        need = max([lead + n + b.get("nghi", 7)] + [o["b"] + b.get("ngam", 16) for o in ops])
        S.append(dict(beat=b, before=before, after=after, lead=lead, voice=v, n=n, ops=ops, size=need, clock=b.get("dem", 0)))
    base = sum(s["size"] + (s["clock"] * FPS + 10 if s["clock"] else 0) for s in S)
    spare = round(TARGET * FPS) - base
    each = max(0, min(GAP, spare // len(S)))
    f = 0
    for i, s in enumerate(S):
        s["a"], s["say"] = f, f + s["lead"]
        extra = each + (1 if 0 < spare < GAP * len(S) and i < spare - each * len(S) else 0)
        s["tick0"] = s["size"] + 2
        s["size"] += extra if not s["clock"] else s["clock"] * FPS + 10
        f += s["size"]
        s["b"] = f
    return S, f, spare


def camera(S):
    """Tâm và độ phóng mỗi nhịp, giữ trong mép bàn."""
    cur, out = (4, 4.5, 1.0), []
    for s in S:
        m = s["beat"].get("may")
        cur = (4, 4.5, 1.0) if m == "het" else tuple(m) if m else cur
        out.append(cur)
    return out


def window(cam):
    c, r, z = cam
    x, y = at([c, r])
    w, h = CW / z, CH / z
    return min(max(x - w / 2, 0), CW - w), min(max(y - h / 2, 0), CH - h), w, h


def compose(e, S, total, subs):
    base = T.backdrop().copy()
    tag = T.text(f"{HEAD}  •  {e['so']}", 27, T.MUTED, T.SANS, 560, False)
    T.paste(base, tag, 962 - tag[0].shape[1] / 2, 92)
    ember = T.Embers(int(e["id"][2:]) + 70)
    cams = [window(c) for c in camera(S)]
    sub_at = {}
    for i, (a, b, s) in enumerate(subs):
        end = next(x["b"] for x in S if x["a"] <= a < x["b"])
        hold = subs[i + 1][0] if i + 1 < len(subs) and subs[i + 1][0] < end else end
        clock = next(x for x in S if x["a"] <= a < x["b"])
        for f in range(a, min(hold, clock["a"] + clock["tick0"] - 2) if clock["clock"] else hold):
            sub_at[f] = s
    title, since, chip = None, 0, e["nhan"]
    order = sorted(engine.board(START), key=lambda q: abs(ord(q[0]) - 101) + abs(int(q[1]) - 4.5))
    fly = {q: 2 + round(26 * i / len(order)) for i, q in enumerate(order)}
    for i, s in enumerate(S):
        b = s["beat"]
        if b.get("chu") and b["chu"] != title:
            title, since = b["chu"], s["a"]
        chip = b.get("nhan", chip)
        prev = S[i - 1] if i else None
        fresh = "the" in b and prev and prev["after"] != s["before"]
        for f in range(s["a"], s["b"]):
            t = f - s["a"]
            g, lift = dict(s["before"]), None
            for o in s["ops"]:
                if o["k"] == "di" and t >= o["a"]:
                    a, z = o["m"][:2], o["m"][2:]
                    if t < o["b"]:
                        lift = (g[a], a, z, (t - o["a"]) / (o["b"] - o["a"]), z in g, o)
                        g.pop(a)
                    else:
                        g[z] = g.pop(a)
            if i == 0 and b.get("vao") and t < 46:
                im = bare().copy()
                for q in sorted(g, key=lambda q: -int(q[1])):
                    k = (t - fly.get(q, 0)) / 9
                    if k > 0:
                        put(im, stone(g[q]), at(q)[0], at(q)[1] + 21 - 300 * (1 - ease(k)), 1 + .35 * (1 - ease(k)), min(1, 2.2 * k))
            else:
                im = board_image(tuple(sorted(g.items()))).copy()
            if fresh and t < 8:
                old = board_image(tuple(sorted(prev["after"].items())))
                im = cv2.addWeighted(im, ease(t / 8), old, 1 - ease(t / 8), 0)
            for o in s["ops"]:
                if o["k"] in ("di", "dau") or t < o["a"] or ("toi" in o and t > s["lead"] + o["toi"] * s["n"]):
                    continue
                draw_op(im, o, min(1, (t - o["a"]) / (o["b"] - o["a"])), t, g)
                for q in under(o, g):              # vòng và mũi tên nằm dưới quân để không che tên quân
                    put(im, stone(g[q]), at(q)[0], at(q)[1] + 21)
            if lift:
                p, a, z, k, hit, o = lift
                (x, y), (u, v), w = at(a), at(z), ease(k)
                high = 230 if p in "cC" and hit else 60
                if p in "nN" and not o.get("thang"):       # Mã đi đúng hình chữ L: thẳng một ô rồi chéo một ô
                    (c, r), (c2, r2) = xy(a), xy(z)
                    leg = at([c + (0 if abs(c2 - c) == 1 else (c2 - c) // 2), r + (0 if abs(r2 - r) == 1 else (r2 - r) // 2)])
                    (x, y), (u, v), w = ((x, y), leg, ease(k / .45)) if k < .45 else (leg, (u, v), ease((k - .45) / .55))
                up = math.sin(math.pi * k)
                put(im, stone(p), x + (u - x) * w, y + (v - y) * w + 21 - high * up, 1 + .14 * up)
            # --- máy quay ---
            here = cams[i]
            if i and cams[i - 1] != here and t < 16:
                k = ease(t / 16)
                here = tuple(p + (q - p) * k for p, q in zip(cams[i - 1], here))
            x, y, w, h = here
            view = im if w >= CW - 1 else im[int(y):int(y + h), int(x):int(x + w)]
            frame = base.copy()
            frame[T.BY:T.BY + T.BH, T.BX:T.BX + T.BW] = cv2.resize(view, (T.BW, T.BH), interpolation=cv2.INTER_AREA if w > CW * .55 else cv2.INTER_LINEAR)
            cv2.rectangle(frame, (T.BX, T.BY), (T.BX + T.BW - 1, T.BY + T.BH - 1), (138, 107, 60), 4, cv2.LINE_AA)
            # --- chữ ---
            u = f - since
            al, z = min(1, u / 5), T.back(u / 9)
            T.paste(frame, T.text(title[0], 84, T.GOLD), T.MIDDLE, 205, al, z)
            T.paste(frame, T.text(title[1], 58, T.CREAM), T.MIDDLE, 296, al, z)
            T.paste(frame, T.pill(chip, "#17323a", "#f3d9a0", 31), T.MIDDLE, 376)
            for o in s["ops"]:
                if o["k"] == "dau" and t >= o["a"]:
                    k = t - o["a"]
                    T.paste(frame, tile(o["chu"], "#ffcf5c", size=110) if o.get("tot") else T.stamp_bad(o["chu"]), T.MIDDLE, T.BY + T.BH * o.get("cao", .52), min(1, k / 4), 1 + 1.1 * (1 - ease(k / 7)))
            q = sub_at.get(f)
            if q:
                lines = T.wrap(q, 46, 830)
                for j, l in enumerate(lines):
                    T.paste(frame, T.text(l, 46, T.CREAM, T.SANS, 880, False), T.MIDDLE, 1565 + (j - (len(lines) - 1) / 2) * 62)
            elif s["clock"] and t >= s["tick0"] - 2:
                T.clock(frame, s["clock"], t - s["tick0"])
            # Vạch tiến độ mảnh để người xem biết còn bao lâu.
            cv2.rectangle(frame, (45, 1702), (945, 1708), (30, 55, 60), -1)
            cv2.rectangle(frame, (45, 1702), (45 + int(900 * (f + 1) / total), 1708), (255, 207, 92), -1)
            ember.draw(frame, f)
            yield frame


def subtitles(S):
    out = []
    for s in S:
        for a, b, c in T.cut_lines(s["beat"]["loi"], s["voice"]):
            out.append((s["say"] + round(a / BLOCK), s["say"] + round(b / BLOCK), c))
    return out


def audio(e, S, total):
    mix = np.zeros(total * BLOCK, np.float32)
    bed = np.zeros(total * BLOCK, np.float64)
    seed = int(e["id"][2:])
    music(bed, seed * 233, False)
    env = np.full(len(bed), 3.0, np.float32)
    for s in S:
        a = s["say"] * BLOCK
        mix[a:a + len(s["voice"])] += s["voice"]
        env[max(0, a - 4800):a + len(s["voice"]) + 4800] = 1.4
    mix += (bed * cv2.blur(env[None], (9601, 1))[0]).astype(np.float32)
    if S[0]["beat"].get("vao"):
        for i in range(0, 32, 2):
            T.knock(mix, 11 + round(26 * i / 32), .10)
    for s in S:
        g = dict(s["before"])
        for o in s["ops"]:
            a = s["a"] + o["a"]
            if o["k"] == "di":
                hit = o["m"][2:] in g
                g[o["m"][2:]] = g.pop(o["m"][:2])
                T.knock(mix, s["a"] + o["b"], .24 if hit else .17, hit)
            elif o["k"] == "cam":
                T.knock(mix, a + 3, .16, True)
            elif o["k"] == "cham":
                for j in range(4):
                    T.tick(mix, a + j * 5)
            elif o["k"] in ("vong", "ten", "nhan", "vung", "duong"):
                T.tick(mix, a)
            elif o["k"] == "dau":
                T.thud(mix, a)
        if s["clock"]:
            a = s["a"] + s["tick0"]
            T.pulse(mix, a, a + s["clock"] * FPS)
            T.suspense(mix, a, a + s["clock"] * FPS, seed)
            for j in range(s["clock"]):
                T.tick(mix, a + j * FPS)
            T.tick(mix, a + s["clock"] * FPS, True)
    mix[-RATE // 2:] *= np.linspace(1, 0, RATE // 2)
    return np.int16(np.clip(mix, -.99, .99) * 32767)


def sheet(code, every=None):
    """Tờ ảnh: mỗi nhịp một khung gần cuối, để soát mắt trước khi dựng."""
    e = lesson(code)
    S, total, _ = layout(e)
    subs = subtitles(S)
    want = {(s["a"] + s["tick0"] + 20 if s["clock"] else s["say"] + int(s["n"] * .93)): i for i, s in enumerate(S)}
    shots = [Image.fromarray(im).resize((360, 640), Image.Resampling.LANCZOS) for f, im in enumerate(compose(e, S, total, subs)) if f in want]
    cols = 6
    out = Image.new("RGB", (360 * cols, 640 * math.ceil(len(shots) / cols)))
    for i, im in enumerate(shots):
        out.paste(im, (360 * (i % cols), 640 * (i // cols)))
    OUT.mkdir(parents=True, exist_ok=True)
    out.save(OUT / f"{code}.xem.jpg", quality=86)
    return dict(id=code, nhip=len(S), giay=round(total / FPS, 1))


def build(code):
    e = lesson(code)
    check(e)
    folder = OUT / code
    folder.mkdir(parents=True, exist_ok=True)
    video = folder / f"{code}.mp4"
    require(not video.exists(), ("Không ghi đè", video.name))
    S, total, _ = layout(e)
    require(LO <= (total + I) / FPS <= HI, (code, "thời lượng", round((total + I) / FPS, 1)))
    subs = subtitles(S)
    body = np.repeat(audio(e, S, total)[:, None], 2, 1)
    pcm, wav = np.concatenate([brand_intro.matched(body), body]), folder / "tieng.wav"
    lufs = T.master(pcm, wav)
    cg = T.watermark()
    require(cg, "Thiếu copyright-owner.local.json")
    raw = cg.register(f"{TAG}:{code}")
    mark = T.QuickMark(raw)
    tmp, only = folder / f"{code}.tam.mp4", folder / "than.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                          "-maxrate", "9M", "-bufsize", "18M", *T.COLOR, str(only)], stdin=subprocess.PIPE)
    n = 0
    try:
        for im in brand_intro.pictures(dict(format="short")):
            p.stdin.write(mark.apply(np.ascontiguousarray(im)).tobytes())
        for im in compose(e, S, total, subs):
            p.stdin.write(mark.apply(im).tobytes())
            n += 1
    finally:
        p.stdin.close()
    require(p.wait() == 0 and n == total, (code, "mã hóa", n, total))
    for limit in (.76, .70, .64, None):
        T.join([only], wav, tmp)
        if T.measure(tmp)[1] <= -1.05 or limit is None:
            break
        lufs = T.master(pcm, wav, limit)
    only.unlink()
    wav.unlink()
    proof = cg.seal(tmp, raw, f"{TAG}:{code}")
    tmp.replace(video)
    cg.write_evidence(video, proof)
    thumb(e, folder / f"{code}.jpg")
    (folder / f"{code}.srt").write_text("".join(f"{i}\n{stamp(a + I)} --> {stamp(b + I)}\n" + "\n".join(T.wrap(s, 46, 830)) + "\n\n"
                                                for i, (a, b, s) in enumerate(subs, 1)))
    write_seo(e, folder, total)
    tl = dict(title=e["seo"]["title"], fps=FPS, frames=total + I, lufs=lufs, brand_intro=brand_intro.record(dict(format="short")),
              scenes=[dict(kind=f"n{i}", from_frame=s["a"] + I, to_frame=s["b"] + I, text=s["beat"]["loi"]) for i, s in enumerate(S)])
    (folder / f"{code}.timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=1))
    return dict(id=code, giay=round((total + I) / FPS, 1), lufs=lufs, ma=proof["video_id"])


def write_seo(e, folder, total):
    s = e["seo"]
    sec = round((total + I) / FPS, 2)
    seo = dict(e.get("them", {}), code=e["id"], type=KIND, bai=e["so"], title=s["title"], title_length=len(s["title"]),
               title_options=s["title_options"], description=s["description"], primary_keyword=s["primary_keyword"], keywords=s["keywords"],
               keyword_data=s["keyword_data"], tags=s["tags"], hashtags=s["hashtags"], thumbnail_text=" ".join(e["bia"]["chu"]),
               playlist=PLAYLIST, pinned_comment=s["pinned_comment"],
               metadata=dict(duration_seconds=sec, duration=f"{int(sec // 60):02d}:{int(sec % 60):02d}", resolution="1080x1920", fps=FPS, language="vi",
                             caption_language="vi", categoryId=27, category="Giáo dục", channel="Kỳ Đài Phong Vân (@kydaiphongvan)",
                             privacy="private", publish_at=s["publish_at"], timezone="Asia/Ho_Chi_Minh", made_for_kids=False,
                             watermark="XQW1", hook_at_seconds=10))
    require(len(s["title"]) <= 100 and len(s["description"]) <= 5000 and len(",".join(s["tags"])) <= 480, (e["id"], "giới hạn YouTube"))
    require_clean(list(strings(seo)), "seo")
    (folder / f"{e['id']}.json").write_text(json.dumps(seo, ensure_ascii=False, indent=2))


def thumb(e, path):
    """Bìa dọc: câu lớn, vài quân cờ cỡ to có tên tiếng Việt."""
    b = e["bia"]
    g = engine.board(START if b["the"] == "dau" else b["the"])
    im = board_image(tuple(sorted(g.items()))).copy()
    for o in b.get("ve", []):
        draw_op(im, o, 1, 0, g)
        for q in under(o, g):
            put(im, stone(g[q]), at(q)[0], at(q)[1] + 21)
    x, y, w, h = window(tuple(b["may"]))
    frame = T.backdrop().copy()
    frame[T.BY:T.BY + T.BH, T.BX:T.BX + T.BW] = cv2.resize(im[int(y):int(y + h), int(x):int(x + w)], (T.BW, T.BH), interpolation=cv2.INTER_AREA)
    cv2.rectangle(frame, (T.BX, T.BY), (T.BX + T.BW - 1, T.BY + T.BH - 1), (255, 207, 92), 6, cv2.LINE_AA)
    T.paste(frame, T.text(b["chu"][0], 118, T.GOLD, T.SERIF, 960), 520, 205)
    T.paste(frame, T.text(b["chu"][1], 84, T.CREAM, T.SERIF, 960), 520, 330)
    T.paste(frame, T.pill(e["so"].upper(), "#b3261e", "#fff6db", 60), T.MIDDLE, 1500)
    T.paste(frame, T.text(b["duoi"], 60, T.CREAM, T.SANS, 880, False), T.MIDDLE, 1610)
    Image.fromarray(frame).save(path, quality=92)


def qa(code):
    folder = OUT / code
    video = folder / f"{code}.mp4"
    meta = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)]))
    v = next(s for s in meta["streams"] if s["codec_type"] == "video")
    a = next(s for s in meta["streams"] if s["codec_type"] == "audio")
    sec = float(meta["format"]["duration"])
    require(LO <= sec <= HI and (v["width"], v["height"], v["avg_frame_rate"], v["pix_fmt"]) == (W, H, "30/1", "yuv420p") and a["sample_rate"] == "48000",
            (code, "quy cách", sec))
    tl = json.loads((folder / f"{code}.timeline.json").read_text())
    require(int(v["nb_frames"]) == tl["frames"], (code, "số khung"))
    intro = brand_intro.verify_short(video)
    lufs, peak = T.measure(video)
    require(abs(lufs + 14) <= .5 and peak <= -1, (code, "âm lượng", lufs, peak))
    end, X = 0, re.compile(r"(\d\d):(\d\d):(\d\d),(\d{3})")
    blocks = (folder / f"{code}.srt").read_text().strip().split("\n\n")
    for b in blocks:
        x, y = [((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(z) for h, m, s, z in X.findall(b.splitlines()[1])]
        require(max(end, 10000) <= x < y <= sec * 1000, (code, "SRT", b))
        end = y
    require(passed(video), (code, "chưa qua cổng tên MC"))
    r = dict(id=code, status="PASS", seconds=round(sec, 2), lufs=lufs, true_peak=peak, cues=len(blocks), intro=intro, bytes=video.stat().st_size, sha256=digest(video))
    (folder / f"{code}.qa.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    return r


def main(what, codes):
    if what == "kiem":
        for e in lessons():
            print(e["id"], check(e), "nước đúng luật;", len(e["nhip"]), "nhịp;", sum(len(b["loi"].split()) for b in e["nhip"]), "từ")
    elif what == "loi":
        OUT.mkdir(parents=True, exist_ok=True)
        for c in codes:
            f = OUT / f"{c}.plan.json"
            f.write_text(json.dumps(plan(lesson(c)), ensure_ascii=False, indent=1))
            pre(f)
    elif what == "do":
        for c in codes:
            S, total, spare = layout(lesson(c))
            print(c, "cả clip", round((total + I) / FPS, 1), "giây; lời", round(sum(s["n"] for s in S) / FPS, 1), "giây; dư", round(spare / FPS, 1), "giây")
    else:
        for c in codes:
            print(json.dumps(dict(dung=build, xem=sheet, qa=qa)[what](c), ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
