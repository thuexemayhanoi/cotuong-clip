"""V6 lớp 2D 1920x1080: khung chiến trường 3D (trái 30%), bàn cờ ngọc V5 giữ nguyên (giữa 45%),
bảng thông tin xanh ngọc ánh đồng (phải 25%), phụ đề tiếng Việt (dưới).

Bàn cờ, quân, chữ Hán, hoa văn, 楚河漢界 và hoạt cảnh đi quân lấy nguyên từ klib.studio.table (V5 đã duyệt).
Mọi dữ liệu máy trên bảng phải là dữ liệu thật của Fairy-Stockfish NNUE trong hồ sơ ván (klib.history.audit),
chỉ hiện sau khi nước đi chạm bàn (hit_frame), không bao giờ cho thấy nước tương lai.
"""
from __future__ import annotations

from PIL import Image, ImageDraw

from engine import legal
from film import font, label, gold, cream
from klib.move_cue import move_landed, split_at_landing
from klib.studio import table, draw_landscape_subtitle, note, HIT, COL, BRANCH

W, H = 1920, 1080
HOLE = (8, 10, 568, 922)            # 3D battle panel: 560 x 912 at (8, 10)
BOARD_XY = (588, 2)                 # V5 jade board 840 x 928, unchanged
PANEL_X = 1440                      # right info panel 1440..1920
SUB_Y = 936
JADE_BG = "#0a221d"
JADE = "#123a31"
JADE_HI = "#2f7a63"
BRONZE = "#b58a4c"
BRONZE_HI = "#e0b56e"
INK = "#06130f"
RED = COL[0]
BLACK_SIDE = COL[1]

ALERTS = {
    "nước hay": ("NƯỚC HAY", "#1f8f6a"),
    "sai lầm nặng": ("SAI LẦM NẶNG", "#b3261e"),
    "sai lầm": ("SAI LẦM", "#c0392b"),
    "thiếu chính xác": ("THIẾU CHÍNH XÁC", "#a8661c"),
    "bỏ lỡ": ("BỎ LỠ CHIẾU BÍ", "#a8661c"),
}


def opening_name(first_move):
    # phân loại theo nước đầu (dữ kiện kỳ phổ, không phải lời bình của nguồn)
    return {"h2e2": "Pháo đầu (中炮)", "b2e2": "Pháo đầu (中炮)", "c3c4": "Tiến Tốt (仙人指路)", "g3g4": "Tiến Tốt (仙人指路)",
            "b0c2": "Khởi Mã (起马局)", "h0g2": "Khởi Mã (起马局)", "c0e2": "Phi Tượng (飞相局)", "g0e2": "Phi Tượng (飞相局)"}.get(first_move, "")


def engine_rows(code, game=None):
    from klib.history import audit
    from klib.longform import judge, evaluation, after_search

    g = game if game is not None else audit(code)
    j = judge(g)
    rows = {}
    for r in g["rows"]:
        k = r["ply"]
        kind, value = j[k]["after"]
        s = after_search(g, k)[0]
        pv = s["pv"][0]
        rows[k] = {"kind": kind, "value": value, "depth": pv.get("depth"), "nodes": s.get("nodes"),
                   "best": j[k]["best"], "played_best": j[k]["played_best"], "label": j[k]["label"],
                   "before": r["before"], "move": r["move"], "check": r["check"], "capture": r["capture"]}
    return rows, g["rows"][0]["move"]


def frame_base():
    im = Image.new("RGB", (W, H), JADE_BG)
    d = ImageDraw.Draw(im)
    # cloud-pattern bands (simple, original) behind the panels
    for y in range(0, SUB_Y, 24):
        d.line((0, y, W, y), fill="#0c2620", width=1)
    # battle panel frame: bronze double border with corner brackets
    x0, y0, x1, y1 = HOLE
    d.rectangle((x0 - 6, y0 - 6, x1 + 5, y1 + 5), outline=BRONZE, width=3)
    d.rectangle((x0 - 2, y0 - 2, x1 + 1, y1 + 1), outline="#3b2a14", width=2)
    for cx, cy, sx, sy in ((x0 - 6, y0 - 6, 1, 1), (x1 + 5, y0 - 6, -1, 1), (x0 - 6, y1 + 5, 1, -1), (x1 + 5, y1 + 5, -1, -1)):
        d.line((cx, cy, cx + 34 * sx, cy), fill=BRONZE_HI, width=5)
        d.line((cx, cy, cx, cy + 34 * sy), fill=BRONZE_HI, width=5)
    # right panel frame
    d.rounded_rectangle((PANEL_X + 6, 8, W - 10, SUB_Y - 10), 14, fill=JADE, outline=BRONZE, width=3)
    # subtitle band
    d.rectangle((0, SUB_Y, W - 1, H - 1), fill="#05110d")
    d.line((0, SUB_Y, W - 1, SUB_Y), BRONZE, 3)
    return im


BASE = None


def mixed(d, cx, y, parts, size, col=cream):
    """Một dòng ghép chữ Latin (Noto Sans) và chữ Hán (Noto Serif CJK), căn giữa tại cx."""
    fonts = [font(size, 2 if any("\u4e00" <= ch <= "\u9fff" for ch in t) else 0) for t in parts]
    widths = [f.getlength(t) for f, t in zip(fonts, parts)]
    x = cx - sum(widths) / 2
    for f, t, w in zip(fonts, parts, widths):
        d.text((x, y), t, font=f, fill=col, anchor="lm", stroke_width=1, stroke_fill="#061422")
        x += w


def eval_text(kind, value):
    if kind == "mate":
        return ("Đỏ" if value > 0 else "Đen") + f" chiếu bí sau {abs(value)}"
    return f"{value / 100:+.2f}"


def draw_panel(d, ctx):
    x0, cx = PANEL_X + 6, PANEL_X + 243
    hist = ctx["history"]
    label(d, cx, 42, "HÁN SỞ TRANH HÙNG", 30, BRONZE_HI, 1)
    label(d, cx, 74, "楚 河  ·  漢 界", 22, gold, 2)
    d.line((x0 + 24, 96, W - 34, 96), BRONZE, 2)
    # players (names from the verified record; factions are an artistic convention)
    for i, (side, who) in enumerate((("r", hist["red"]), ("b", hist["black"]))):
        y = 128 + i * 92
        col = RED if side == "r" else BLACK_SIDE
        d.rounded_rectangle((x0 + 20, y - 28, W - 30, y + 52), 10, fill="#0d2c25", outline=col, width=2)
        label(d, cx, y, who["name"], 32, col, 1)
        mixed(d, cx, y + 32, ["ĐỎ · HÁN " if side == "r" else "ĐEN · SỞ ", "漢" if side == "r" else "楚", "   •   " + who["team"]], 19)
    y = 305
    label(d, cx, y, hist["event"], min(22, int(440 * 22 / max(1, font(22).getlength(hist["event"])))), cream)
    sub = hist.get("control") or f"Vòng {hist['round']}   •   {hist['place']}   •   {hist['year']}"
    label(d, cx, y + 28, sub, 20, gold)
    if ctx["opening"]:
        name, zh = ctx["opening"].split(" (") if " (" in ctx["opening"] else (ctx["opening"], "")
        mixed(d, cx, y + 54, ["Khai cuộc: " + name + (" " if zh else ""), zh.rstrip(")")], 19)
    d.line((x0 + 24, y + 73, W - 34, y + 73), BRONZE, 2)
    # current move
    ply = ctx["ply"]
    y = 412
    if ctx["variation"]:
        d.rounded_rectangle((x0 + 20, y - 30, W - 30, y + 64), 10, fill="#0f3540", outline=BRANCH, width=3)
        label(d, cx, y - 6, "NHÁNH BIẾN · MINH HỌA", 26, BRANCH, 1)
        label(d, cx, y + 30, ctx["move_text"] or "Thế gốc trước lượt " + str(ply), 26, cream)
    else:
        label(d, cx, y - 6, ("Hiệp " + str((ply + 1) // 2) + "   •   Lượt " + str(ply)) if ply else "KHAI CUỘC", 28, gold, 1)
        label(d, cx, y + 30, ctx["move_text"] or "—", 30, cream)
    # last moves
    y = 492
    label(d, cx, y, "CÁC NƯỚC GẦN NHẤT", 19, BRONZE_HI)
    for k, (n, text, side, cur) in enumerate(ctx["recent"]):
        yy = y + 28 + k * 29
        if cur:
            d.rounded_rectangle((x0 + 26, yy - 14, W - 36, yy + 14), 6, fill="#1d4d40")
        d.text((x0 + 40, yy), f"{n:>3}.", font=font(20), fill=gold, anchor="lm")
        d.ellipse((x0 + 96, yy - 7, x0 + 110, yy + 7), fill="#c8402c" if side == "r" else "#23374a", outline=cream)
        d.text((x0 + 122, yy), text, font=font(21), fill=cream if cur else "#cfe3d9", anchor="lm")
    # evaluation bar + graph (real engine data, red-relative)
    y = 678
    ev = ctx["eval"]
    d.rounded_rectangle((x0 + 22, y - 18, W - 32, y + 18), 8, fill="#1b1b1b", outline=BRONZE, width=2)
    if ev:
        kind, value = ev
        frac = 0.5 + (0.48 if value > 0 else -0.48) if kind == "mate" else 0.5 + max(-0.48, min(0.48, value / 1000))
        bx0, bx1 = x0 + 25, W - 35
        split = int(bx0 + (bx1 - bx0) * frac)
        d.rectangle((bx0, y - 15, split, y + 15), fill="#c8402c")
        d.rectangle((split, y - 15, bx1, y + 15), fill="#27364a")
        d.line((int((bx0 + bx1) / 2), y - 18, int((bx0 + bx1) / 2), y + 18), fill=gold, width=2)
        txt = "Đỏ " + eval_text(kind, value) if kind == "cp" else eval_text(kind, value)
        txt = {"upperbound": "≤ ", "lowerbound": "≥ "}.get(ctx.get("bound"), "") + txt
        tw = font(21).getlength(txt)
        d.rounded_rectangle((cx - tw / 2 - 12, y - 14, cx + tw / 2 + 12, y + 14), 7, fill="#0b1712", outline=gold, width=1)
        label(d, cx, y, txt, 21, cream)
    gx0, gx1, gy0, gy1 = x0 + 24, W - 34, y + 26, y + 96
    d.rectangle((gx0, gy0, gx1, gy1), fill="#0b201b", outline="#2b5a4c")
    d.line((gx0, (gy0 + gy1) // 2, gx1, (gy0 + gy1) // 2), fill="#5f8f80", width=2)
    d.text((gx0 + 6, (gy0 + gy1) // 2 - 2), "0", font=font(14), fill="#8fb8a8", anchor="lb")
    d.text((gx0 + 6, gy0 + 3), "Đỏ", font=font(13), fill="#e0806a", anchor="lt")
    d.text((gx0 + 6, gy1 - 3), "Đen", font=font(13), fill="#8fa8c8", anchor="lb")
    pts = ctx["graph"]
    if len(pts) >= 2:
        n = max(ctx["graph_span"], len(pts))
        # trục Y tự co giãn theo biên độ thật (tối thiểu ±150 cp) để đường không phẳng lì
        span = max(150, 1.15 * max(abs(v) for v in pts))
        xy = [(gx0 + 30 + (gx1 - gx0 - 36) * i / (n - 1), (gy0 + gy1) / 2 - (gy1 - gy0) / 2 * max(-1, min(1, v / span))) for i, v in enumerate(pts)]
        d.line(xy, fill=BRONZE_HI, width=3)
        lx, ly = xy[-1]
        d.ellipse((lx - 5, ly - 5, lx + 5, ly + 5), fill=gold)
    el = ctx["engine_line"]
    label(d, cx, gy1 + 18, el, min(18, int(17 * 430 / max(1, font(17).getlength(el)))), "#d2e8de")
    label(d, cx, gy1 + 42, ctx["best_line"], 19, gold)
    # alerts / comparison
    y = 872
    if ctx.get("comparison"):
        rows = ctx["comparison"]
        d.rounded_rectangle((x0 + 20, y - 46, W - 30, y + 46), 10, fill="#0d2c25", outline=gold, width=2)
        for k, (mv_text, cp, lab) in enumerate(rows[:2]):
            label(d, x0 + 70, y - 22 + 42 * k, lab, 20, gold)
            label(d, cx + 10, y - 22 + 42 * k, mv_text, 22, cream)
            label(d, W - 80, y - 22 + 42 * k, f"{cp:+d}", 22, BRANCH if cp > 0 else RED)
    elif ctx.get("alert"):
        text, col = ctx["alert"]
        d.rounded_rectangle((x0 + 20, y - 30, W - 30, y + 30), 12, fill=col, outline=gold, width=3)
        label(d, cx, y - 2, text, 32, "#fff6e6", 1)


def art_tag():
    """Nhãn cố định trên khung 3D: tách minh họa nghệ thuật khỏi dữ kiện (ván cờ, sử liệu ở bảng phải)."""
    text = "Minh họa nghệ thuật · không phải sử liệu"
    f = font(17)
    w = int(f.getlength(text)) + 26
    im = Image.new("RGBA", (w, 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 29), 8, fill=(6, 19, 15, 170), outline=(181, 138, 76, 200), width=1)
    d.text((w // 2, 15), text, font=f, fill=(255, 246, 219, 235), anchor="mm")
    return im, (HOLE[0] + 10, HOLE[3] - 40)


def replay_tag():
    """Nhãn khi khung 3D đang phát lại chậm một pha đã diễn ra."""
    text = "PHÁT LẠI · CHẬM"
    f = font(22)
    w = int(f.getlength(text)) + 44
    im = Image.new("RGBA", (w, 38), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 37), 9, fill=(120, 24, 16, 215), outline=(224, 181, 110, 255), width=2)
    d.polygon([(14, 11), (14, 27), (27, 19)], fill=(255, 246, 219, 255))
    d.text((w // 2 + 9, 19), text, font=f, fill=(255, 246, 219, 255), anchor="mm")
    return im, (HOLE[0] + 12, HOLE[1] + 12)


def battle_caption(d, ctx):
    # small plate over the battle panel naming the subject of the shot (bottom edge of the 3D frame)
    if ctx.get("variation"):
        x0, y0, x1, y1 = HOLE
        d.rectangle((x0 - 6, y0 - 6, x1 + 5, y1 + 5), outline=BRANCH, width=5)


class UI:
    def __init__(self, ep, prepared=None):
        from .panel_data import prepare

        self.ep = ep
        self.tl, self.hist, (self.rows, first) = prepared or prepare(ep["code"])
        self.scenes = self.tl["scenes"]
        self.opening = opening_name(first)
        self.base = frame_base()
        self.span = len(self.rows)
        self._panel_cache = {}

    def scene_at(self, frame):
        for i, s in enumerate(self.scenes):
            if s["from_frame"] <= frame < s["to_frame"]:
                return i, s
        return len(self.scenes) - 1, self.scenes[-1]

    def panel_ctx(self, idx, s, landed):
        """Trạng thái bảng phải ở cảnh idx; landed = nước của cảnh đã chạm bàn chưa."""
        var = s["kind"] == "variation"
        # main-line ply shown: last main move that has landed
        ply = 0
        for j, sc in enumerate(self.scenes[: idx + 1]):
            if sc["kind"] == "main" and sc.get("move") and (j < idx or landed):
                ply = sc["ply"]
        if s["kind"] == "main" and not s.get("move"):
            ply = s["ply"]
        moves = [k for k in sorted(self.rows) if k <= ply]
        recent = []
        for k in moves[-5:]:
            r = self.rows[k]
            recent.append((k, note(r["before"], r["move"]), "r" if r["before"].split()[1] == "w" else "b", k == ply))
        row = self.rows.get(ply)
        ev = (row["kind"], row["value"]) if row else None
        graph = [(self.rows[k]["value"] if self.rows[k]["kind"] == "cp" else (900 if self.rows[k]["value"] > 0 else -900)) for k in moves]
        move_text = ""
        alert = None
        if var and s.get("move") and landed:
            move_text = note(s["before"], s["move"])
            if s.get("check"):
                alert = ("CHIẾU TƯỚNG", "#a3201a") if legal(s["after"]) else ("CHIẾU BÍ", "#7d0d0d")
        elif row:
            move_text = note(row["before"], row["move"])
            if row["check"]:
                alert = ("CHIẾU BÍ", "#7d0d0d") if not legal(self._after(ply)) else ("CHIẾU TƯỚNG", "#a3201a")
            elif row["label"]:
                for key, val in ALERTS.items():
                    if row["label"].startswith(key):
                        alert = val
                        break
        # Thế cuối không còn nước hợp lệ (chiếu bí/hết nước) không có lượt tìm của máy: không ghi độ sâu, số nút.
        engine_line = (f"Fairy-Stockfish NNUE   •   độ sâu {row['depth']}   •   {round(row['nodes'] / 1e6, 1)} triệu nút"
                       if row and row.get("depth") is not None and row.get("nodes") else "Fairy-Stockfish NNUE")
        best_line = ""
        if row:
            best_line = ("Trùng nước máy chọn" if row["played_best"] else "Máy chọn: " + note(row["before"], row["best"]))
        if "control" in self.hist and row:
            best_line = f"Điểm trước lượt {ply} · nước máy chọn"
        comparison = None
        if s["kind"] == "return" and s.get("comparison"):
            labs = s.get("labels") or [f"PV {i + 1}" for i in range(len(s["comparison"]))]
            comparison = [(note(s["root"], mv), cp, labs[k]) for k, (mv, cp) in enumerate(s["comparison"])]
        return {"history": self.hist, "opening": self.opening, "bound": row.get("bound") if row else None, "ply": ply if not var else s["ply"], "variation": var,
                "move_text": move_text, "recent": recent, "eval": ev, "graph": graph, "graph_span": max(2, ply + 6),
                "engine_line": engine_line, "best_line": best_line, "alert": alert, "comparison": comparison}

    def _after(self, ply):
        for s in self.scenes:
            if s["kind"] == "main" and s.get("move") and s["ply"] == ply:
                return s["after"]
        return self.scenes[-1]["after"]

    def panel_image(self, idx, s, landed):
        key = (idx, landed)
        if key not in self._panel_cache:
            im = self.base.copy()
            d = ImageDraw.Draw(im)
            ctx = self.panel_ctx(idx, s, landed)
            draw_panel(d, ctx)
            battle_caption(d, ctx)
            # Share the master landing-frame gate with the move label (V5 line wrapping).
            if landed:
                draw_landscape_subtitle(d, s["text"])
            self._panel_cache = {key: im}      # one scene at a time is enough
        return self._panel_cache[key]

    def frames(self, start=0, end=None):
        """(ảnh 1920x1080 có lỗ trái, số khung lặp) cho mọi khung f0..f1-1."""
        f0, f1 = self.ep["f0"], self.ep["f1"]
        f = f0 + start
        f1 = f1 if end is None else min(f0 + end, f1)
        from klib.brand_intro import offset
        from klib.storm_intro import enabled, overlay_board
        boards = {}
        while f < f1:
            idx, s = self.scene_at(f)
            h = f - s["from_frame"]
            landed = move_landed(s, f, HIT)
            if idx not in boards:
                boards = {idx: (table(s), None)}
            at, end = boards[idx]
            if h >= 28:
                if end is None:
                    end = at(28)
                    boards[idx] = (at, end)
                board_im = end
                n = min(s["to_frame"], f1) - f
            else:
                board_im = at(h)
                n = 1
            n = split_at_landing(s, f, n, HIT)
            im = self.panel_image(idx, s, landed).copy()
            im.paste(board_im, BOARD_XY)
            if enabled(self.tl, s, f):
                im = overlay_board(im, f - offset(self.tl), xy=BOARD_XY, size=board_im.size)
                n = 1
            yield im, n
            f += n
