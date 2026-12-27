"""Phim trường V5 dùng quân và bàn V3. Mọi mốc thời gian là số khung hình."""

import json, math, os, sys, tempfile, time
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw
import av
import numpy as np
from scipy.io import wavfile
from engine import board, ff, V, up, legal
from film import font, label, gold, cream, pos
from jade import jade, drop
from .speech import voice_file
from .move_cue import draw_move_cue, move_landed, split_at_landing, subtitle_start
from . import CACHE, OUT, save

ROOT = OUT.parent.parent
from .audit import require
from .copyright_guard import load_owner, seal, write_evidence
from . import text_cache

text_cache.install()  # dùng lại nét chữ đã vẽ; hình giữ nguyên từng điểm ảnh

FPS = 30
RATE = 48000
BLOCK = RATE // FPS
HIT = 16
DARK = "#07121b"
COL = ["#ff9272", "#80e8ee"]
BRANCH = "#a1eeff"
CHESS = {"K": "Tướng", "A": "Sĩ", "E": "Tượng", "H": "Mã", "R": "Xe", "C": "Pháo", "P": "Tốt"}


def stamp(n):
    t = round(n * 1000 / FPS)
    return f"{t // 3600000:02}:{t // 60000 % 60:02}:{t // 1000 % 60:02},{t % 1000:03}"


def subtitles(scenes):
    cues = []
    for scene in scenes:
        if not scene["text"]:
            continue
        start = subtitle_start(scene, HIT)
        end = scene["to_frame"]
        if start < end:
            cues.append((start, end, scene["text"]))
    return "".join(
        f"{i}\n{stamp(start)} --> {stamp(end)}\n{text}\n\n"
        for i, (start, end, text) in enumerate(cues, 1)
    )


def music(mix, frame, talk):
    # Đàn gảy ngũ cung và trống, liên tục qua điểm cắt, hạ âm khi có lời.
    span = RATE * 6 // 5
    offset = frame * BLOCK
    melody = [
        0,
        2,
        3,
        4,
        2,
        1,
        0,
        1,
        3,
        4,
        6,
        5,
        3,
        2,
        1,
        0,
        1,
        3,
        4,
        3,
        6,
        4,
        3,
        2,
        0,
        2,
        3,
        4,
        5,
        4,
        2,
        1,
    ]
    for beat in range(max(0, offset // span - 3), (offset + len(mix) - 1) // span + 1):
        begin = beat * span - offset
        start = max(0, begin)
        end = min(len(mix), begin + 3 * span)
        if start >= end:
            continue
        z = (np.arange(start, end) - begin) / RATE
        hz = (146.83, 196, 220, 293.66, 329.63, 392, 440)[melody[beat % 32]]
        pluck = sum(
            amp * np.sin(2 * math.pi * hz * ratio * z + 0.04 * np.sin(20 * z))
            for ratio, amp in [(1, 1), (2.005, 0.42), (3.01, 0.21)]
        )
        sound = pluck * np.exp(-1.5 * z) * (1 - np.exp(-65 * z))
        if beat % 4 == 0:
            sound += 2 * np.sin(2 * math.pi * (73 * z - 16 * z * z)) * np.exp(-5 * z)
        mix[start:end] += 0.015 * sound
    if talk:
        n = int(0.18 * RATE)
        mix[:n] *= np.linspace(1, 0.54, n)
        mix[n:-n] *= 0.54
        mix[-n:] *= np.linspace(0.54, 1, n)


def turn(c):
    """Bên sắp đi, đọc từ thế cờ: thế tự bày có thể cho Đen đi trước nên không suy từ số lượt."""
    return "Đỏ" if c["after"].split()[1] == "w" else "Đen"


def sound(plan, path):
    if plan.get("style"):
        from .score import mix

        return mix(plan, path)
    rng = np.random.default_rng(5)
    from .storm_intro import match, eligible
    from v7.sound_cp08 import match_effects
    cinematic=match(plan)
    from . import brand_intro
    skip = brand_intro.FRAMES if brand_intro.leads(plan) else 0  # phim dài hai đối thủ và mọi Short có intro
    started = not brand_intro.applies(plan)  # chỉ phim dài có giông và giới thiệu ván cần đo
    track = []
    frame = skip
    for j, c in enumerate(plan["scenes"]):
        if not started and c["kind"] == "main" and c["move"]:
            started = True
            brand_intro.check_summary(frame - skip - brand_intro.STORM_FRAMES)
        text = c["text"]
        voice = np.zeros(0)
        if text:
            hz, a = wavfile.read(voice_file(text))
            require(hz == RATE and a.ndim == 1 and a.dtype == np.int16, "Sai âm thanh")
            a = a.astype(float) / 32768
            voice = a * min(0.135 / (np.mean(a * a) ** 0.5 + 1e-7), 0.87 / (np.max(abs(a)) + 1e-7))
        lead = 10 if c["move"] else 6
        duration = max(c.get("min_frames", 45), lead + math.ceil(len(voice) / BLOCK) + 14)
        if plan.get("format") == "long":
            lead = 7 if c["move"] else 4
            duration = max(
                38, lead + math.ceil(len(voice) / BLOCK) + (10 if text.endswith("?") else 6)
            )
        if plan.get("format") == "short":
            duration = max(duration, 141)
        if j == len(plan["scenes"]) - 1:
            duration += 26
        storm = j == 0 and eligible(plan, c, 0)
        if storm:  # MC chờ hết giông mới nói
            lead += brand_intro.STORM_FRAMES
            duration += brand_intro.STORM_FRAMES
        mix = np.zeros(duration * BLOCK)
        if plan.get("format"):
            music(mix, frame - skip, bool(text))
            if j == len(plan["scenes"]) - 1:
                fade = min(len(mix), RATE)
                mix[-fade:] *= np.linspace(1, 0, fade)
        mix[lead * BLOCK : lead * BLOCK + len(voice)] = voice

        def tone(at, hz, gain, decay, noise=0):
            arr = mix[at * BLOCK : at * BLOCK + int(RATE * decay * 6)]
            t = np.arange(len(arr)) / RATE
            arr += (
                gain
                * np.minimum(1, t * 1200)
                * np.exp(-t / decay)
                * (np.sin(2 * math.pi * hz * t) + rng.standard_normal(t.size) * noise)
            )

        if c["move"]:
            tone(HIT, 200 if c["capture"] else 365, 0.22, 0.035, 0.28)
            tone(HIT, 948, 0.085, 0.025)
            if c["check"]:
                tone(HIT, 660, 0.075, 0.34)
                tone(HIT + 4, 990, 0.044, 0.28)
        if not j or c["kind"] == "return" or j == len(plan["scenes"]) - 1:
            for k, hz in enumerate([220, 330, 440, 495, 660]):
                tone(2 + 3 * k, hz, 0.042, 0.43)
        c.update(
            from_frame=frame,
            to_frame=frame + duration,
            voice_start=frame * BLOCK + lead * BLOCK,
            voice_samples=len(voice),
            hit_frame=frame + HIT if c["move"] else None,
        )
        if storm:
            c["caption_frame"] = frame + brand_intro.STORM_FRAMES
        if cinematic:
            vocal=np.zeros(duration*BLOCK)
            vocal[lead*BLOCK:lead*BLOCK+len(voice)]=voice
            effects=match_effects(c,duration*BLOCK,frame-skip,vocal,storm)
            track.append(np.int16(np.tanh(mix[:,None]+effects)*31700))
        else:
            track.append(np.int16(np.tanh(mix) * 31700))
        frame += duration
    body = np.concatenate(track)
    if skip:
        plan["brand_intro"] = brand_intro.record(plan)
        body = np.concatenate([brand_intro.matched(body), body])
    wavfile.write(path, RATE, body)
    plan["frames"] = frame
    if cinematic:
        plan["sound_profile"] = "CP08"
    limits = {"long": (900, 1800 if plan.get("history") else 1200), "short": (40, 60)}
    if plan.get("format") in limits:
        a, b = limits[plan["format"]]
        own = (frame - brand_intro.overhead(plan)) / FPS
        require(a <= own <= b, ("Thời lượng", own))


def character_parts():
    sheet = Image.open("assets/rig.webp").convert("RGB")
    for side in range(2):
        pair = []
        for y in (0, 627):
            part = sheet.crop((627 * side, y, 627 * (side + 1), y + 627)).resize((428, 428))
            a = np.array(part).astype(float)
            other = np.maximum(a[:, :, 0], a[:, :, 2])
            mask = np.uint8(np.clip((105 - a[:, :, 1] + other) * 3, 0, 255))
            a[:, :, 1] = np.minimum(a[:, :, 1], other + 24)
            img = Image.fromarray(a.astype("uint8"))
            img.putalpha(Image.fromarray(mask))
            pair.append(img)
        yield pair


PARTS = list(character_parts())


@lru_cache(2)
def dais(side):
    y, x = np.mgrid[:565, :510]
    r = np.hypot(x - 255, y - 274)
    shade = np.exp(-(r**2) / 69000)[..., None]
    base = [11, 19, 28] + shade * np.array([[119, 37, 18], [3, 68, 77]][side])
    im = Image.fromarray(np.uint8(base))
    d = ImageDraw.Draw(im)
    col = ["#ab5f39", "#42898f"][side]
    for radius in (192, 198, 228):
        d.ellipse((255 - radius, 274 - radius, 255 + radius, 274 + radius), outline=col, width=2)
    for i in range(72):
        a = i * math.pi / 36
        d.line(
            [
                (255 + k * math.sin(a), 274 + k * math.cos(a))
                for k in (202, 224 if i % 3 == 0 else 211)
            ],
            col,
            2,
        )
    return im


@lru_cache(288)
def actor(side, tick, action):
    head, body = PARTS[side]
    im = dais(side).copy()
    d = ImageDraw.Draw(im)
    sg = 1 - 2 * side
    a = tick * math.pi / 24
    for n in range(32):
        x = int((n * 213 + 20 * math.sin(n + a)) % 500)
        y = (n * 121 - tick * 12) % 576
        d.ellipse((x, y, x + n % 4, y + n % 4), fill=COL[side])
    breath = round(6 * math.sin(a))
    im.paste(body, (41 + sg * action * 3, 294 + breath), body)
    h = head.copy()
    q = ImageDraw.Draw(h)
    x, y = [(308, 210), (132, 220)][side]
    q.ellipse((x - 16, y - 9, x + 16, y + 9), fill="#10131d")
    if tick not in [11, 12]:
        q.ellipse((x - 12, y - 6, x + 12, y + 5), fill=COL[side])
        x += sg * round(4 + 4 * math.cos(a * 2))
        q.ellipse((x - 4, y - 4, x + 4, y + 4), fill="white")
    q.line(
        (x - 17, y - 9 - sg * action * 2, x + 17, y - 9 + sg * action * 2),
        fill=["#644937", "#738c9e"][side],
        width=5,
    )
    h = h.rotate(
        sg * (2.9 * math.sin(a + 0.3) + action * 2.6),
        resample=Image.Resampling.BILINEAR,
        center=(214, 320),
    )
    im.paste(h, (41 + sg * (11 + action * 6), 1 + breath // 2 - 5 * action), h)
    return im


def caption(s):
    for size in range(52, 38, -2):
        face = font(size)
        words = s.split()
        opts = [[" ".join(words[:i]), " ".join(words[i:])] for i in range(1, len(words))]
        if face.getlength(s) < 1770:
            return [s], size
        best = min(opts, key=lambda row: max(map(len, row)))
        if all(face.getlength(l) < 1770 for l in best):
            return best, size
    raise ValueError(s)


def note(f, m):
    san = ff.get_san(V, f, up(m), False, ff.NOTATION_XIANGQI_WXF)
    from .longform import board, notation
    g = board(f)
    if not san[1].isdigit() or sum(q == g[m[:2]] and s[0] == m[0] for s, q in g.items()) > 1:
        # Hai quân cùng cột: ghi trước/sau như lời bình. WXF vẫn ghi số cột cho sĩ, tượng cùng cột
        # ("E7-5"), nên phải tự đếm; nếu không, hình ghi "Tượng 7" còn lời đọc nói "Tượng trước".
        return notation(f, m)
    return (
        CHESS[san[0]]
        + " "
        + san[1:].replace("=", " bình ").replace("+", " tiến ").replace("-", " thoái ")
    )


def played(plan):
    """Tên nước thật của từng lượt (để các câu bình nối tiếp vẫn ghi nước vừa đi)."""
    if "_played" in plan:
        return plan["_played"]
    return {c["ply"]: note(c["before"], c["move"]) for c in plan["scenes"]
            if c.get("move") and c["kind"] == "main"}


def banner(plan, c, *, show_caption=True):
    im = Image.new("RGB", (1920, 1080), DARK)
    d = ImageDraw.Draw(im)
    var = c["kind"] == "variation"
    col = BRANCH if var else gold
    for side, x in enumerate((268, 1652)):
        for y in (94, 665, 802, 918):
            d.line((x - 243, y, x + 243, y), fill="#87693f", width=2)
            d.polygon(((x - 9, y), (x, y + 5), (x + 9, y), (x, y - 5)), fill=gold)
        if not plan.get("style"):
            label(
                d, x, 46, (plan.get("brand", "Vân Các").upper(), "AI  ĐẤU  AI")[side], 32, gold, 1
            )
        label(d, x, 710, plan["players"][side], 51, COL[side], 1)
        label(d, x, 768, ("QUÂN ĐỎ", "QUÂN ĐEN")[side], 28 if plan.get("engine_panel") else 24)
    if plan.get("style"):
        from .stage import header

        header(plan, d, c)
    text = {"main": "THỰC CHIẾN", "return": "VỀ THẾ GỐC", "variation": "BIẾN MINH HỌA", "pause": "DỪNG SUY NGHĨ"}[c["kind"]]
    label(d, 268, 836, text, 26, col)
    n = c["ply"]
    label(
        d,
        268,
        880,
        "KHAI CUỘC"
        if not n
        else "Sau lượt " + str(n)
        if var
        else "Hiệp " + str((n + 1) // 2) + "   •   Lượt " + str(n),
        34,
    )
    tag = ("CHIẾU BÍ" if not legal(c["after"]) else "CHIẾU TƯỚNG") if c["check"] else c["label"]
    if c["kind"] == "pause":
        tag = "CÂU ĐỐ CHO KHÁN GIẢ"  # nhãn cảnh dừng là tên nước sắp đi: in ra là lộ đáp án
    label(d, 1652, 837, tag, min(34, int(448 * 34 / max(1, font(34).getlength(tag)))), col)
    m = c["move"]
    if m:
        desc = note(c["before"], m)
    elif c["kind"] == "pause":
        desc = f"Lượt {n + 1}: {turn(c)} sắp đi"
    elif n and c["kind"] == "main":
        desc = played(plan).get(n, plan["title"])  # câu bình tiếp theo của cùng lượt: giữ tên nước vừa đi
    elif c["kind"] == "return":
        desc = f"Tiếp lượt {n + 1} của ván thật"
    else:
        desc = plan["title"]
    label(d, 1652, 882, desc, min(34, int(464 * 34 / max(1, font(34).getlength(desc)))))
    d.rectangle((0, 936, 1919, 1079), fill="#05101a")
    d.line((0, 936, 1919, 936), col, 3)
    if show_caption:
        draw_landscape_subtitle(d, c["text"])
    if c.get("root") and var:
        panel = jade.copy()
        for k, piece in board(c["root"]).items():
            drop(panel, pos(turned(c)(k)), piece)
        im.paste(panel.resize((420, 465), Image.Resampling.LANCZOS), (58, 172))
        d.rectangle((35, 114, 500, 165), fill=DARK)
        label(d, 268, 139, "THẾ GỐC", 30, gold)
    return im


def draw_landscape_subtitle(draw, text):
    if not text:
        return
    lines, size = caption(text)
    for i, line in enumerate(lines):
        label(draw, 960, 1003 + int((i - (len(lines) - 1) / 2) * size * 1.23), line, size, cream)


def mark(d, sq, col, r=43):
    x, y = pos(sq)
    d.ellipse((x - r, y - r, x + r, y + r), outline=col, width=5)


def forbid(d, sq):
    """Dấu cấm đỏ: ô mà quân đi tới thì sai luật (hở mặt Tướng), không phải nước của ván."""
    x, y = pos(sq)
    for w, col in ((13, "#2a0505"), (8, "#ff422e")):
        d.ellipse((x - 27, y - 27, x + 27, y + 27), outline=col, width=w)
        d.line((x - 17, y - 17, x + 17, y + 17), col, w)


def turned(c):
    """Ô trên màn hình của một ô bàn cờ: xoay 180 độ khi cảnh nhìn từ phía Đen."""
    return (lambda q: chr(202 - ord(q[0])) + str(9 - int(q[1]))) if c.get("flip") else (lambda q: q[:2])


def numbered(im, flip):
    """Thu bàn 92% rồi ghi số lộ ngoài viền. Mỗi bên đếm từ tay phải mình nên cạnh dưới luôn là 9…1, cạnh trên 1…9."""
    out = Image.new("RGB", im.size, "#0b1720")
    out.paste(im.resize((768, 850), Image.Resampling.LANCZOS), (36, 40))
    d = ImageDraw.Draw(out)
    for k in range(9):
        x = 36 + (60 + 90 * k) * 768 // 840
        label(d, x, 20, str(k + 1), 34, COL[not flip], 1)
        label(d, x, 909, str(9 - k), 34, COL[flip], 1)
    return out


def table(c):
    at = turned(c)
    draw = layout(c, at)
    if not c.get("files"):
        return draw
    return lambda h: numbered(draw(h), bool(c.get("flip")))


def layout(c, at_):
    grid = board(c["after"])
    m = c["move"]
    plate = jade.copy()
    for k, p in grid.items():
        if m and k == m[2:]:
            continue
        drop(plate, pos(at_(k)), p)
    color = BRANCH if c["kind"] == "variation" else "#fff281"

    def at(h):
        im = plate.copy()
        d = ImageDraw.Draw(im)
        if m:
            x, y = pos(at_(m))
            u, v = pos(at_(m[2:]))
            dx, dy = u - x, v - y
            L = math.hypot(dx, dy)
            t = (1 - math.cos(math.pi * min(1, max(0, (h - 2) / (HIT - 2))))) / 2
            if h < HIT and c["capture"]:
                drop(im, (u, v), c["capture"])

            def arrow(w, col):
                # Tách nét đường đi để vẫn đọc được quân ở giữa.
                for k in range(0, int((L - 42) * t), 20):
                    if any(
                        math.hypot(
                            x + dx * (k + 5) / L - pos(at_(q))[0], y + dy * (k + 5) / L - pos(at_(q))[1]
                        )
                        < 39
                        for q in grid
                        if q != m[2:]
                    ):
                        continue
                    a = k / L
                    b = min(k + 11, L - 42) / L
                    d.line((x + dx * a, y + dy * a, x + dx * b, y + dy * b), col, w)

            arrow(9, "#113535")
            arrow(5, color)
            d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=color, outline=DARK, width=3)
            drop(im, (x + t * dx, y + t * dy), grid[m[2:]], round(16 * math.sin(t * math.pi)))
            if h >= HIT:
                ex, ey = u - 43 * dx / L, v - 43 * dy / L
                d.polygon(
                    [(ex, ey)]
                    + [
                        (ex + (-19 * dx + q * dy) / L, ey + (-19 * dy - q * dx) / L)
                        for q in (-13, 13)
                    ],
                    fill=color,
                )
                mark(d, at_(m[2:]), color)
                if h < HIT + 10:
                    mark(d, at_(m[2:]), color, 43 + 2 * (h - HIT))
                if c["check"]:
                    king = "K" if c["after"].split()[1] == "w" else "k"
                    mark(d, at_(next(k for k, p in grid.items() if p == king)), "#ff422e")
        if not m or h >= HIT:
            for sq in c["marks"]:
                mark(d, at_(sq), "#74fff3")
            for sq in c.get("cam", ()):
                forbid(d, at_(sq))
        if c["kind"] == "variation":
            d.rectangle((2, 2, 837, 927), outline=BRANCH, width=7)
        return im

    return at


def upright(plan, c, *, show_caption=True):
    im = Image.new("RGB", (1080, 1920), DARK)
    d = ImageDraw.Draw(im)
    h = plan.get("history")
    label(d, 540, 55, f"{plan['brand'].upper()}    /    KỲ PHỔ THẬT {h.get('year') or h.get('era', '')}" if h else "KỲ ĐÀI PHONG VÂN    /    AI ĐẤU AI", 37, gold)
    label(
        d,
        540,
        158,
        plan["title"],
        min(52, int(450 * 52 / font(52, 1).getlength(plan["title"]))),
        cream,
        1,
    )
    label(d, 540, 251, "LƯỢT  " + str(c["ply"]), 31, BRANCH)
    for j, x in enumerate([170, 910]):
        label(d, x, 306, plan["players"][j], 37, COL[j], 1)
    d.line((45, 1480, 1035, 1480), gold, 3)
    if show_caption:
        draw_portrait_subtitle(d, c["text"])
    return im


def draw_portrait_subtitle(draw, text):
    if not text:
        return
    for size in range(52, 37, -2):
        lines = [""]
        for word in text.split():
            line = (lines[-1] + " " + word).strip()
            if font(size).getlength(line) > 912:
                lines.append(word)
            else:
                lines[-1] = line
        if len(lines) <= 3:
            break
    require(len(lines) <= 3, "Phụ đề dọc")
    for i, t in enumerate(lines):
        label(draw, 540, 1660 + round((i - (len(lines) - 1) / 2) * size * 1.32), t, size, cream)


@lru_cache(192)
def bust(j, tick, act):
    return actor(j, tick, act).crop((0, 0, 510, 408)).resize((256, 204), Image.Resampling.BILINEAR)


@lru_cache(8)
def plaque(side, name, team, act):
    """Ván người thật: huy hiệu tên viết tắt và đơn vị, không vẽ chân dung hay nhân vật."""
    im = dais(side).copy()
    d = ImageDraw.Draw(im)
    r = 150 + 6 * bool(act)
    d.ellipse((255 - r, 274 - r, 255 + r, 274 + r), fill="#0b1620", outline=COL[side], width=6)
    d.ellipse((273 - r, 292 - r, 237 + r, 256 + r), outline=COL[side], width=2)
    label(d, 255, 274, "".join(w[0] for w in name.split()).upper(), 92, COL[side], 1)
    label(d, 255, 494, team.upper(), 30, cream, 1)
    return im


def character(plan, side, tick, act, small=False):
    if plan.get("history"):
        p = plan["history"][("red", "black")[side]]
        pic = plaque(side, p["name"], p["team"], bool(act))
        return pic.crop((0, 0, 510, 408)).resize((256, 204), Image.Resampling.BILINEAR) if small else pic
    ident = {"Xích Long": 0, "Huyền Cơ": 1}.get(plan["players"][side], side)
    pic = (bust if small else actor)(ident, tick, act)
    if ident != side:
        pic = pic.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return pic


def image_size(plan):
    return (1080, 1920) if plan.get("format") == "short" else (1920, 1080)


def canvas(plan, base, p):
    if plan.get("format") == "short":
        base.paste(p.resize((1008, 1116), Image.Resampling.BILINEAR), (36, 342))
    else:
        base.paste(p, (540, 2))


class Engine:
    """Bảng máy chấm ở cột phải (thay vòng chân dung bên Đen) cho tập ván lịch sử có cờ engine_panel:
    điểm sau nước vừa đi theo phía Đỏ, thanh lợi thế và đồ thị lợi thế tới lượt hiện tại (không lộ nước sau).
    Số liệu lấy từ phân tích Fairy-Stockfish đã niêm phong của ván (longform.game)."""

    BOX = (1404, 94, 1900, 662)
    CLIP = 800

    def __init__(self, plan):
        self.evals, self.last, self.over = None, 0, False
        if "_panel" in plan:
            self.evals, self.nodes, self.last, self.over = plan["_panel"]
        elif plan.get("engine_panel") and plan.get("history"):
            from .longform import game, spec, after_search, evaluation
            g = game(spec(plan["episode"]))
            self.evals = [evaluation(*after_search(g, k)) for k in range(len(g["rows"]) + 1)]
            self.nodes = g.get("nodes")

    def value(self, k):
        kind, v = self.evals[k]
        return (self.CLIP if v > 0 else -self.CLIP) if kind == "mate" else max(-self.CLIP, min(self.CLIP, v))

    def text(self, k):
        kind, v = self.evals[k]
        if kind == "mate":
            # "BÍ · ĐỎ" dễ đọc thành Đỏ bị bí: ghi rõ bên nào chiếu bí.
            who = "ĐỎ" if v > 0 else "ĐEN"
            return (f"{who} ĐÃ CHIẾU BÍ" if self.over else f"{who} CÓ ĐƯỜNG BÍ"), COL[0] if v > 0 else COL[1]
        x = round(v / 100, 1)
        s = "0,0" if x == 0 else f"{x:+.1f}".replace(".", ",")
        return s, cream if abs(v) < 30 else COL[0] if v > 0 else COL[1]

    def draw(self, base, c, landed=True):
        if self.evals is None:
            return
        if landed and c["kind"] in ("main", "pause"):
            self.last = min(c["ply"], len(self.evals) - 1)
            self.over = c["kind"] == "main" and not legal(c["after"])
        k = self.last  # nhánh biến/quay lại: giữ điểm ván thật trước nhánh
        l, t, r, b = self.BOX
        d = ImageDraw.Draw(base)
        d.rounded_rectangle(self.BOX, 14, fill=DARK, outline=gold, width=2)
        label(d, (l + r) // 2, t + 26, "MÁY CHẤM · SAU NƯỚC VỪA ĐI", 22, gold)
        s, col = self.text(k)
        label(d, (l + r) // 2, t + 80, s, 56 if len(s) <= 6 else 42, col, 1)
        side = self.evals[k][1]
        verdict = "cân bằng" if self.evals[k][0] == "cp" and abs(side) < 30 else ("nghiêng Đỏ" if side > 0 else "nghiêng Đen")
        if self.evals[k][0] == "mate":
            verdict = "máy thấy thế thắng " + ("Đỏ" if side > 0 else "Đen")
        label(d, (l + r) // 2, t + 128, f"Lượt {k}  •  {verdict}" if k else "Thế xuất phát  •  " + verdict, 28, cream, 1)
        x0, x1, y0, y1 = l + 22, r - 22, t + 150, t + 174
        mid = (x0 + x1) / 2 + self.value(k) / self.CLIP * (x1 - x0) / 2
        d.rectangle((x0, y0, mid, y1), fill="#c2412f")
        d.rectangle((mid, y0, x1, y1), fill="#2f7f93")
        d.line(((x0 + x1) / 2, y0 - 4, (x0 + x1) / 2, y1 + 4), fill=cream, width=2)
        gx0, gx1, gy0, gy1 = l + 26, r - 22, t + 206, b - 72
        zero = (gy0 + gy1) / 2
        span = max(12, k + 6)
        d.rectangle((gx0, gy0, gx1, gy1), outline="#3b5566", width=1)
        d.line((gx0, zero, gx1, zero), fill="#5d7684", width=1)
        label(d, gx0 + 40, gy0 + 18, "Đỏ +", 24, COL[0], 1)
        label(d, gx0 + 44, gy1 - 18, "Đen +", 24, COL[1], 1)
        pts = [(gx0 + (gx1 - gx0) * j / span, zero - self.value(j) / self.CLIP * (gy1 - gy0) / 2 * 0.92) for j in range(k + 1)]
        if len(pts) > 1:
            d.line(pts, fill=gold, width=5, joint="curve")
        x, y = pts[-1]
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=gold, outline=DARK, width=2)
        if c.get("art") or c.get("comparison"):
            return  # thẻ Tuyệt kỹ / so sánh biến phủ đáy bảng: bỏ hai dòng chú thích để không bị cắt chữ
        label(d, (l + r) // 2, b - 44, "ĐỒ THỊ LỢI THẾ (điểm theo phía Đỏ)", 24, cream, 1)
        label(d, (l + r) // 2, b - 16, f"Fairy-Stockfish NNUE • {round((self.nodes or 0) / 1e6, 1)} triệu nút/thế", 22, gold, 1)


class Pip:
    """Khung hoạt cảnh 3D (V6) chèn vào khung chân dung bên phải, đúng từng khung hình của timeline.

    out/v5/<mã>.pip.json: [{"file": "out/v6/X.battle.mp4", "from": f0, "to": f1}] — file dựng bởi
    python -m v6.make <mã> --from f0 --to f1 từ chính timeline này, nên khung i của file là khung f0 + i.
    """

    BOX = (1410, 100, 1895, 652)

    def __init__(self, plan):
        self.clips = []
        path = OUT / f"{plan.get('episode', '')}.pip.json"
        clips = plan.get("_clips")
        if clips is None:
            clips = json.loads(path.read_text()) if plan.get("episode") and path.exists() else []
        for x in clips:
            self.clips.append(dict(x, reader=None, index=-1, image=None))

    def covers(self, f, n):
        return next((x for x in self.clips if x["from"] < f + n and f < x["to"]), None)

    def frame(self, x, f):
        if x["reader"] is None:
            x["container"] = av.open(str(x["file"]))
            x["reader"] = x["container"].decode(video=0)
        while x["index"] < f - x["from"]:
            x["image"] = next(x["reader"]).to_image()
            x["index"] += 1
        return x["image"]

    def paste(self, base, f, c=None):
        x = self.covers(f, 1)
        if x is None:
            return
        l, t, r, b = self.BOX
        im = self.frame(x, f)
        h = b - t - 46
        w = round(im.width * h / im.height)
        d = ImageDraw.Draw(base)
        d.rectangle(self.BOX, fill=DARK)
        from PIL import ImageEnhance
        im = ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.3)).enhance(1.08)  # cảnh 3D tối trên điện thoại
        base.paste(im.resize((w, h), Image.Resampling.LANCZOS), ((l + r - w) // 2, t))
        d.rectangle((l, b - 44, r, b), fill="#05101a")
        tag = "HOẠT CẢNH 3D · MINH HỌA NƯỚC VỪA ĐI"
        label(d, (l + r) // 2, b - 22, tag, min(26, int((r - l - 16) * 26 / font(26, 1).getlength(tag))), gold, 1)


class Left3D:
    """Chiến trường 3D (V6) ở cột trái, thay huy hiệu kỳ thủ, cho MỌI nước của ván thật.

    out/v5/<mã>.left3d.json: [{"file", "from", "to", "ply", "kind"}] do klib.ldt battle3d dựng từ chính timeline
    này, nên khung i của tệp là khung from + i (va chạm 3D trùng hit_frame của bàn 2D, lệch ≤ 1 khung).
    Giữa hai nước giữ khung cuối của nước gần nhất; cảnh nhánh máy để cột trái cho bàn thế gốc V5.
    Khung luôn có nhãn MINH HỌA 3D (phần 3D là minh họa nghệ thuật, không phải ảnh tư liệu).
    """

    BOX = (15, 92, 519, 660)
    BAND = 42

    def __init__(self, plan):
        self.clips = []
        path = OUT / f"{plan.get('episode', '')}.left3d.json"
        clips = plan.get("_left")
        if clips is None:
            clips = json.loads(path.read_text()) if plan.get("episode") and path.exists() else []
        for x in sorted(clips, key=lambda x: x["from"]):
            self.clips.append(dict(x, reader=None, index=-1, image=None, edges=None))

    def __bool__(self):
        return bool(self.clips)

    def covers(self, f, n):
        return next((x for x in self.clips if x["from"] < f + n and f < x["to"]), None)

    def frame(self, x, f):
        if x["reader"] is None:
            x["container"] = av.open(str(ROOT / x["file"]))
            x["reader"] = x["container"].decode(video=0)
        while x["index"] < f - x["from"]:
            x["image"] = next(x["reader"]).to_image()
            x["index"] += 1
        return x["image"]

    def edges(self, x):
        if x["edges"] is None:
            with av.open(str(ROOT / x["file"])) as box:
                first = last = None
                for fr in box.decode(video=0):
                    last = fr.to_image()
                    first = first or last
            x["edges"] = (first, last)
        return x["edges"]

    def paste(self, base, f, c=None):
        if not self.clips or (c is not None and c["kind"] == "variation"):
            return
        x = self.covers(f, 1)
        if x is not None:
            im = self.frame(x, f)
            tag = "MINH HỌA 3D · TOÀN CẢNH TRẬN" if x["kind"] == "intro" else f"MINH HỌA 3D · LƯỢT {x['ply']} · NƯỚC THẬT"
        else:
            before = [y for y in self.clips if y["to"] <= f]
            if before:
                y = before[-1]
                im = self.edges(y)[1]
                tag = "MINH HỌA 3D · THẾ XUẤT PHÁT" if y["kind"] == "intro" else f"MINH HỌA 3D · THẾ SAU LƯỢT {y['ply']}"
            else:
                im, tag = self.edges(self.clips[0])[0], "MINH HỌA 3D · THẾ XUẤT PHÁT"
        from PIL import ImageEnhance
        l, t, r, b = self.BOX
        d = ImageDraw.Draw(base)
        d.rectangle(self.BOX, fill=DARK)
        im = ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.28)).enhance(1.08)  # cảnh 3D tối trên điện thoại
        w, h = r - l, b - t - self.BAND
        if im.size != (w, h):
            im = im.resize((w, h), Image.Resampling.LANCZOS)
        base.paste(im, (l, t))
        d.rectangle((l, b - self.BAND, r, b), fill="#05101a")
        d.rectangle(self.BOX, outline=gold, width=2)
        label(d, (l + r) // 2, b - self.BAND // 2, tag, min(25, int((r - l - 20) * 25 / font(25, 1).getlength(tag))), gold, 1)


def frames(plan, c, pip=None, engine=None):
    vertical = plan.get("format") == "short"
    from .brand_intro import offset
    from .storm_intro import enabled, overlay_board
    waits = bool(c.get("move")) or c.get("caption_frame") is not None  # phụ đề chờ quân đáp hoặc chờ hết giông
    base = (upright if vertical else banner)(plan, c, show_caption=not waits)
    at = table(c)
    stop = c["to_frame"] - c["from_frame"]
    end = at(28)
    scaled = end.resize((1008, 1116), Image.Resampling.BILINEAR) if vertical else None
    h = 0
    comparison = None
    cue_landed = None
    caption_shown = not waits
    if vertical:
        move_name = note(c["before"], c["move"]) if c["move"] else "KỲ ĐÀI PHONG VÂN"
        cue_event = ""
        if c["move"] and c.get("check"):
            cue_event = "CHIẾU TƯỚNG" if legal(c["after"]) else "CHIẾU BÍ"
        elif c["move"] and c.get("capture"):
            cue_event = "ĂN QUÂN"
    while h < stop:
        f = c["from_frame"] + h
        n = 1 if c["move"] and h < 22 else min(5 if vertical else 6, stop - h)
        if c["move"] and h == 22:
            n = min(6, stop - h)
        n = split_at_landing(c, f, n, HIT)
        if pip is not None and pip.covers(f, n):
            n = 1
        storm = not vertical and enabled(plan,c,f)
        if storm:
            n=1
        for j in (0, 1):
            lead = int(c["before"].split()[1] == "b")
            act = (2 if 6 <= h < 23 else 1 if h < 36 else 0) if c["move"] and lead == j else 0
            if j == 0 and c.get("root") and c["kind"] == "variation":
                continue
            tick = (f // (5 + j) + 17 * j) % 48
            if vertical:
                base.paste(character(plan, j, tick, act, True), (42 + 740 * j, 79))
            else:
                base.paste(character(plan, j, tick, act), (13 + j * 1384, 98))
        landed = move_landed(c, f, HIT)
        if landed and not caption_shown:
            draw_subtitle = draw_portrait_subtitle if vertical else draw_landscape_subtitle
            draw_subtitle(ImageDraw.Draw(base), c["text"])
            caption_shown = True
        if vertical:
            if landed != cue_landed:
                draw_move_cue(ImageDraw.Draw(base), landed, cue_event, move_name, font)
                cue_landed = landed
        if engine is not None and not vertical:
            engine.draw(base, c, not c["move"] or h >= HIT)
        if plan.get("style") and not vertical:
            from .stage import flourish

            flourish(base, plan, c, h)
        if comparison is not None:
            base.paste(comparison, (1412, 456))
        elif c.get("comparison"):
            d = ImageDraw.Draw(base)
            d.rounded_rectangle((1412, 456, 1894, 652), 15, fill=DARK, outline=gold, width=2)
            label(
                d,
                1653,
                483,
                "Trước lượt " + str(c["ply"] + (c["kind"] == "return")) + "   •   Điểm Đỏ (cp)",
                26,
                gold,
            )
            for k, (move, cp) in enumerate(c["comparison"]):
                if plan.get("style"):
                    label(d, 1478, 527 + 46 * k, (c.get("labels") or ["Gốc", "Biến"])[k], 23, gold)
                    label(d, 1641, 527 + 46 * k, note(c["root"], move), 28)
                else:
                    label(d, 1575, 527 + 46 * k, note(c["root"], move), 32)
                label(d, 1802, 527 + 46 * k, f"{cp:+d}", 32, BRANCH if cp > 0 else COL[0])
            if plan.get("format") == "sample":
                label(d, 1653, 621, "Fairy NNUE    •    Độ sâu 21", 23, gold)
            comparison = base.crop((1412, 456, 1895, 653))
        moving = c["move"] and h < 28
        if vertical and not moving:
            base.paste(scaled, (36, 342))
        else:
            canvas(plan, base, at(h) if moving else end)
        if pip is not None:
            pip.paste(base, f, c)
        # Chỉ compositing tạm trên ảnh giao, base/board đã duyệt không bị sửa.
        yield (overlay_board(base,f-offset(plan),size=end.size) if storm else base), n
        h += n


def marked_actors(mark, image, base):
    """Chỉ nhân vật đổi khi bàn đã dừng. Đọc thêm hai ô cho bộ lọc XQW1."""
    if image.size == (1920, 1080):
        # Nhân vật 510×565 ở (13,98) và (1397,98).
        patches = ((0, 16, 0, 19, 0, 570, 70, 690),
                   (32, 48, 0, 19, 1350, 1920, 70, 690))
    elif image.size == (1080, 1920):
        # Nhân vật 256×204 ở (42,79) và (782,79).
        patches = ((0, 10, 0, 10, 0, 330, 0, 330),
                   (17, 27, 0, 10, 750, 1080, 0, 330))
    else:
        return mark.apply(image)
    current = base.copy()
    for i, j, top, bottom, x0, x1, y0, y1 in patches:
        x, y = i * 40, top * 40
        rect = image.crop((x, y, j * 40, bottom * 40))
        tile = mark._apply(rect, mark.target[top:bottom, i:j])
        current.paste(tile.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))
    return current


def encode(plan, tmp, watermark=None):
    with av.open(str(tmp), "w") as out:
        st = out.add_stream("libx264", rate=FPS)
        st.codec_context.width, st.codec_context.height = image_size(plan)
        st.codec_context.pix_fmt = "yuv420p"
        st.codec_context.options = {
            # XQ_X264="veryfast:21": bản giao nhỏ hơn 400 MiB ngay từ lần dựng đầu, khỏi nén lại (mặc định giữ nguyên).
            "preset": os.environ.get("XQ_X264", "superfast:19").split(":")[0],
            "crf": os.environ.get("XQ_X264", "superfast:19").split(":")[1],
            "threads": "1" if "XQ_X264" in os.environ else "3",  # hai phần phim dựng song song đã đủ hai lõi
            "g": "150",
            "x264-params": "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        }
        count = 0
        if plan.get("_brand"):  # INTRO KÊNH (phim dài) hoặc INTRO SHORTS, cùng bộ mã hóa và thủy vân với phần ván
            from . import brand_intro

            for pixels in brand_intro.pictures(plan):
                im = Image.fromarray(pixels)
                im = watermark.apply(im) if watermark is not None else im
                v = av.VideoFrame.from_numpy_buffer(np.ascontiguousarray(im), format="rgb24").reformat(
                    format="yuv420p", dst_colorspace="ITU709"
                )
                v.pts = count
                count += 1
                for p in st.encode(v):
                    out.mux(p)
            require(count == plan["frames"], "Khung intro")
            for p in st.encode():
                out.mux(p)
            return
        pip = Left3D(plan) or Pip(plan)
        engine = Engine(plan)
        for i, c in enumerate(plan["scenes"]):
            start = count
            base = None
            for im, n in frames(plan, c, pip, engine):
                if watermark is not None:
                    if base is None:
                        im = watermark.apply(im)
                        if (not plan.get("style") and not pip.clips and engine.evals is None
                                and (not c.get("move") or count - start >= 28)):
                            base = im
                    else:
                        im = marked_actors(watermark, im, base)
                v = av.VideoFrame.from_numpy_buffer(np.asarray(im), format="rgb24").reformat(
                    format="yuv420p", dst_colorspace="ITU709"
                )
                for _ in range(n):
                    v.pts = count
                    count += 1
                    for p in st.encode(v):
                        out.mux(p)
            print(i, count, c["label"], flush=True)
        require(count == plan["frames"], "Khung hình")
        for p in st.encode():
            out.mux(p)


def render(src, preview=False, *, jobs=None):
    from .render_cache import locked

    work = CACHE / "render" / src.stem
    with locked(work):
        return _render(src, preview, jobs, work)


def _render(src, preview, jobs, work):
    from .parallel import cached_sound, early_pool, encode_v5, reserve
    from .audio_mux import mux, soundtrack

    start = time.monotonic()
    from .namegate import pre

    pre(src)  # QA Gate trước render: tên MC không được có trong bất kỳ chữ/lời nào của plan
    plan = json.loads(src.read_text())
    require(not {"_panel", "_clips", "_played", "_left", "_brand", "brand_intro"}.intersection(plan), "Dữ liệu bảng máy và clip phải do bộ dựng cấp")
    if not preview:
        load_owner()  # Fail before expensive work if private configuration is absent.
        require(not src.with_suffix(".mp4").exists() and not src.with_suffix(".copyright.json").exists(), "Bản dựng đã tồn tại")
    tmp = CACHE / (src.stem + ".mp4")
    wav = tmp.with_suffix(".wav")
    audio_cached = cached_sound(plan, wav, work)
    audio_done = time.monotonic()
    if plan.get("format") == "long":
        from .brand_intro import applies, gate

        if applies(plan):
            print("Cổng mở đầu", gate(plan), flush=True)
    if plan.get("format") == "short":
        from .brand_intro import gate_short

        print("Cổng intro Shorts", gate_short(plan), flush=True)
    save(src.with_suffix(".timeline.json"), plan)
    src.with_suffix(".srt").write_text(subtitles(plan["scenes"]))
    if preview:
        for i in [0, min(len(plan["scenes"]) - 1, 5), len(plan["scenes"]) - 1]:
            c = plan["scenes"][i]
            for frame, n in frames(plan, c):
                if n > 1:
                    break
            frame.save(CACHE / f"preview{i}.jpg", quality=93)
        return
    with (soundtrack(wav, work, jobs) as sound_job,
          early_pool(work / "parts", plan["frames"], len(plan["scenes"]), jobs) as pool):
        if plan.get("format"):
            from .videoqa import sequence
            from .preview import source

            sequence(plan, source(plan))
        checked = time.monotonic()
        raw = reserve(work, src.stem)
        segments = encode_v5(plan, tmp, raw, work / "parts", jobs=jobs, pool=pool)
    encoded = time.monotonic()
    final = src.with_suffix(".mp4")
    with tempfile.TemporaryDirectory(dir=src.parent) as folder:
        marked = Path(folder) / "sealed.mp4"
        aac_cached = mux(tmp, wav, marked, sound_job)
        muxed = time.monotonic()
        evidence = seal(marked, raw, src.stem)
        os.link(marked, final)  # atomic no-overwrite promotion on same filesystem
        write_evidence(final, evidence)

    stop = time.monotonic()
    save(
        src.with_suffix(".timing.json"),
        dict(
            mix=audio_done - start,
            audio_cached=audio_cached,
            aac_cached=aac_cached,
            segments=segments,
            proof=checked - audio_done,
            animation_encode=encoded - checked,
            mux=muxed - encoded,
            copyright_qa=stop - muxed,
            total=stop - start,
        ),
    )


if __name__ == "__main__":
    render(Path(sys.argv[1]), "--preview" in sys.argv)
