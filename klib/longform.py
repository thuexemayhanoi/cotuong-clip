"""Tập dài Phong Vân cho ván mới (C01, C02, B01, B02...), PV9 cho lời mới, giữ nguyên hồ sơ trước PV9.

Một tập gồm ván AI đấu AI có đủ nhật ký UCI (out/v5/<nguồn>, kiểm bằng audit) và hồ sơ trong Git:
    klib/scripts/ep/<MÃ>.json   tiêu đề, khai cuộc dựng sẵn, chương, cửa sổ cao trào, nhánh
    klib/scripts/ep/<MÃ>.txt    lời "lượt|mã|lời", mã A/B/C như M.txt

Lời chỉ được dùng con số có trong bảng sự kiện máy tính ra từ ván (facts), viết bằng chữ số;
giọng đọc và phụ đề nhận bản đã đổi số thành chữ. Nhánh "Nếu đổi nước" phải nằm trong một lượt đo
sâu có nhật ký (out/v5/<nguồn>-deep), so nước đã đi với nước biến trong cùng một lần tìm.

    python -m klib.longform facts C01     # bảng sự kiện cho người viết lời
    python -m klib.longform deep C01      # đo sâu các lượt ứng viên nhánh
    python -m klib.longform check C01     # kiểm lời và ước thời lượng
    python -m klib.longform build C01     # out/v5/C01.json
"""

from pathlib import Path
from collections import Counter, defaultdict
import json
import math
import re
import sys
from engine import START, board, legal, step, ff, V, up
from . import OUT, save, binh
from .audit import audit, require, search_proof
from .excerpt import cue
from .story import screen, segment
from .mix import TONES, SHARE, tag, words
from .vo import MC
from .ldseries import TH, teaser

EP = Path(__file__).parent / "scripts" / "ep"
NAMES = {"K": "Tướng", "A": "Sĩ", "B": "Tượng", "N": "Mã", "R": "Xe", "C": "Pháo", "P": "Tốt"}
STRAIGHT = set("KRCP")
SIDE = {"w": "Đỏ", "b": "Đen"}
OPENING = 20
DEEP_NODES = 3_000_000
LIMITS = dict(chapters=18, windows=6, width=5, branches=12, arts=8)
# Nhịp bình luận (giây mỗi lượt) cho loạt Lâm Dịch Tiên: khai cuộc 5–8, trung cuộc 10–20, nước then chốt 20–40.
PACE = {"opening": (5, 8), "middle": (10, 20), "key": (20, 40)}
# Nhịp gọn cho ván quá dài (TH21–TH38, xem ldt.budget): giữ nguyên khai cuộc, rút trung cuộc và then chốt để cả ván vừa 30 phút.
PACE_COMPACT = {"opening": (5, 8), "middle": (5, 12), "key": (10, 24)}
WPS = 4.37  # tốc độ đọc Hải Đăng đo trên PV01M
SECONDS = (930, 1170)  # ước lượng phải nằm trong khoảng này trước khi tổng hợp giọng
HISTORY_SECONDS = (900, 1800)  # Tam Hùng Kỳ Đài: tập 15–30 phút, hồ sơ tập chọn khoảng hẹp hơn
# Ngưỡng điểm mất (phía bên đi) để máy gắn nhãn nước đi trong ván lịch sử.
LOSS = ((300, "sai lầm nặng"), (150, "sai lầm"), (70, "nước kém chính xác"))
ONLY = 150  # nước trùng máy chọn và hơn hẳn nước thứ hai
# Ván người thật: không gán suy nghĩ, cảm xúc, lời nói hay tiểu sử chưa kiểm cho kỳ thủ.
INNER = re.compile(
    r"\b(?:thầm nghĩ|nghĩ rằng|nghĩ bụng|trong lòng|trong đầu|lo sợ|hoảng|run tay|run rẩy|tức giận|"
    r"nói rằng|tuyên bố|mỉm cười|cười thầm|đắc ý|toan tính|bực|sợ hãi|chủ quan|kiêu)\b|[\"“”]",
    re.I,
)
DIGITS = "không một hai ba bốn năm sáu bảy tám chín".split()


def spoken_number(n):
    """Số nguyên không âm thành chữ, cách đọc của MC."""
    if n < 10:
        return DIGITS[n]
    if n < 100:
        t, u = divmod(n, 10)
        head = "mười" if t == 1 else DIGITS[t] + " mươi"
        if not u:
            return head
        tail = {1: "mốt" if t > 1 else "một", 5: "lăm"}.get(u, DIGITS[u])
        return head + " " + tail
    if n < 1000:
        h, r = divmod(n, 100)
        out = DIGITS[h] + " trăm"
        return out if not r else out + (" linh " + DIGITS[r] if r < 10 else " " + spoken_number(r))
    for size, word in ((10**9, "tỷ"), (10**6, "triệu"), (1000, "nghìn")):
        if n >= size:
            q, r = divmod(n, size)
            out = spoken_number(q) + " " + word
            if not r:
                return out
            if r < 100:
                return out + " không trăm " + ("linh " + DIGITS[r] if r < 10 else spoken_number(r))
            return out + " " + spoken_number(r)


def spoken(text):
    return re.sub(r"\d+", lambda x: spoken_number(int(x.group())), text)


def numbers(text):
    """Con số người nghe sẽ nghe thấy. Phần trong ngoặc vuông của bảng sự kiện không được đọc."""
    return Counter(re.findall(r"\d+", re.sub(r"\[[^\]]*\]", "", text)))


def notation(fen, m):
    """Ký hiệu Việt: Pháo 2 bình 5, Mã 8 tiến 7, Xe trước thoái 2."""
    g = board(fen)
    p = g[m[:2]]
    red, t = p.isupper(), p.upper()
    col = (lambda x: 9 - (ord(x) - 97)) if red else (lambda x: ord(x) - 96)
    same = sorted((int(s[1]) for s, q in g.items() if q == p and s[0] == m[0]), reverse=red)
    if len(same) == 1:
        head = f"{NAMES[t]} {col(m[0])}"
    else:
        order = ["trước", "sau"] if len(same) == 2 else ["trước", "giữa", "sau", "thứ tư", "thứ năm"]
        head = f"{NAMES[t]} {order[same.index(int(m[1]))]}"
    dy = (int(m[3]) - int(m[1])) * (1 if red else -1)
    if not dy:
        return f"{head} bình {col(m[2])}"
    amount = abs(dy) if t in STRAIGHT else col(m[2])
    return f"{head} {'tiến' if dy > 0 else 'thoái'} {amount}"


def reach(fen, sq):
    """(ô đi được, ô bị cấm vì hở Tướng) của Xe, Mã, Tượng, Sĩ hoặc Tướng đứng ở sq, tính cho bên có quân đó dù chưa tới lượt."""
    grid = board(fen)
    p = grid[sq]
    red = p.isupper()
    x, y = "abcdefghi".index(sq[0]), int(sq[1])
    seen = set()

    def put(u, v):
        if not (0 <= u < 9 and 0 <= v < 10):
            return False
        q = "abcdefghi"[u] + str(v)
        if q in grid and (grid[q].isupper() == red or grid[q] in "Kk"):
            return False
        seen.add(q)
        return q not in grid

    steps = ((1, 0), (-1, 0), (0, 1), (0, -1))
    if p in "Rr":
        for dx, dy in steps:
            k = 1
            while put(x + k * dx, y + k * dy):
                k += 1
    elif p in "Nn":
        for dx, dy in steps:
            if 0 <= x + dx < 9 and 0 <= y + dy < 10 and "abcdefghi"[x + dx] + str(y + dy) not in grid:
                for e in (1, -1):
                    put(x + 2 * dx + e * dy, y + 2 * dy + e * dx)
    elif p in "KkAa":
        for dx, dy in steps if p in "Kk" else ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            if 3 <= x + dx <= 5 and y + dy in ((0, 1, 2) if red else (7, 8, 9)):
                put(x + dx, y + dy)
    elif p in "Bb":
        for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            if y + 2 * dy in (range(5) if red else range(5, 10)) and 0 <= x + dx < 9 and "abcdefghi"[x + dx] + str(y + dy) not in grid:
                put(x + 2 * dx, y + 2 * dy)
    else:
        raise ValueError(("Chưa hỗ trợ tô ô cho quân", p))
    a = fen.split()
    a[1] = "w" if red else "b"
    allowed = {m[2:] for m in legal(" ".join(a)) if m[:2] == sq}
    return sorted(seen & allowed), sorted(seen - allowed)


def material(fen):
    g = board(fen)

    def say(red):
        c = Counter(p.upper() for p in g.values() if p.isupper() == red)
        return ", ".join(f"{c[k]} {NAMES[k].lower()}" for k in "RNCPAB" if c[k]) or "chỉ còn tướng"

    return f"Đỏ còn {say(True)}; Đen còn {say(False)}"


def heavy(fen):
    return sum(p.upper() in "RNC" for p in board(fen).values())


def evaluation(record, side):
    """Điểm của biến chính, quy về phía Đỏ. Trả (loại, giá trị)."""
    best = next(v for v in record["pv"] if v["line"][0] == record["bestmove"])
    value = best["value"] * (1 if side == "w" else -1)
    return best["kind"], value


def rank(kind, value):
    """Quy điểm về một trục để so: chiếu bí luôn hơn mọi điểm số, bí càng nhanh càng mạnh."""
    if kind == "mate":
        return (100000 - abs(value)) * (1 if value > 0 else -1)
    return value


def say_eval(kind, value):
    if kind == "mate":
        return f"máy thấy chiếu bí, có lợi cho {'Đỏ' if value > 0 else 'Đen'}"
    return f"máy chấm [{value:+d}] cho Đỏ"


def spec(code):
    data = json.loads((EP / f"{code}.json").read_text())
    require(data["code"] == code and data["source"] and data["title"], "Hồ sơ tập")
    return data


def game(data):
    if data.get("history"):
        from .history import audit as history_audit

        require(not data.get("prefix") and data["source"] == "history/" + data["history"], "Ván lịch sử đi từ thế gốc")
        return history_audit(data["history"])
    g = audit(OUT / data["source"])
    require(g["engines"] and g.get("nodes"), "Cần ván giới hạn nút có nhật ký máy")
    require(start_fen(data) == g["start"], "Thế xuất phát khác khai cuộc dựng sẵn")
    more = []
    for part in data.get("more", []):
        h = audit(OUT / part["source"])
        require(h["engines"] and h.get("nodes") == g["nodes"] and h["players"] == g["players"], "Các ván phải cùng cấu hình")
        require(start_fen(part) == h["start"], ("Thế thêm khác hồ sơ", part["source"]))
        more.append(h)
    return join(g, more) if more else g


def join(g, more):
    """Tập so nhiều thế (khóa "more"): nối các ván sau vào ván thứ nhất. Trước mỗi ván sau có một lượt "bày bàn mới"
    không ai đi; mỗi ván vẫn là một biên bản riêng, kiểm và đo sâu riêng."""
    rows, parts = list(g["rows"]), [(0, g)]
    for h in more:
        n, fen = len(rows) + 1, h["start"]
        rows.append(dict(ply=n, side=fen.split()[1], before=fen, after=fen, move="", capture=None, check=False, bridge=True))
        rows += [dict(r, ply=r["ply"] + n) for r in h["rows"]]
        parts.append((n, h))
    return dict(more[-1], start=g["start"], rows=rows, parts=parts)


def root(g, n):
    """Thế xuất phát và các nước trước lượt n, trong đúng ván chứa lượt đó."""
    skip, start = 0, g["start"]
    for offset, part in g.get("parts", []):
        if n > offset:
            skip, start = offset, part["start"]
    return start, [r["move"] for r in g["rows"][skip : n - 1]]


def start_fen(data):
    """Thế xuất phát của tập: thế gốc đi qua các nước dựng sẵn (prefix), hoặc thế tự soạn (fen)."""
    fen = data.get("fen")
    if fen:
        require(not data.get("prefix") and ff.validate_fen(fen, V) == 1 and legal(fen), ("Thế tự soạn", fen))
        return fen
    fen = START
    for m in data.get("prefix", []):
        require(m in legal(fen), ("Khai cuộc dựng sẵn", m))
        fen = step(fen, m)
    return fen


def bounds(g):
    rows = g["rows"]
    end = next((r["ply"] for r in rows if heavy(r["after"]) <= 6), len(rows) + 1)
    return OPENING, max(end, OPENING + 1)


def found_arts(g):
    from .arts import match, library

    used, out = [], {}
    for offset, rows in [(o, p["rows"]) for o, p in g["parts"]] if g.get("parts") else [(0, g["rows"])]:
        for i in range(len(rows)):
            name = match(rows, i, used)
            if name:
                used.append(name)
                out[offset + i + 1] = (name, library()[name][1])
    return out


def history_mode(g):
    return g.get("mode") == "history"


def pace_range(data):
    """Khoảng giây từng loại nước của một tập. Chỉ có hai bộ số ở trên; hồ sơ tập chọn bộ, không tự đặt số."""
    mode = (data.get("pace") or {}).get("mode", "standard")
    require(mode in ("standard", "compact"), ("Chế độ nhịp", mode))
    return PACE_COMPACT if mode == "compact" else PACE


def seconds_range(data):
    low, high = data.get("seconds") or (HISTORY_SECONDS if data.get("history") else SECONDS)
    bound = HISTORY_SECONDS if data.get("history") else (min(SECONDS[0], low), max(SECONDS[1], high))
    require(bound[0] <= low < high <= bound[1], ("Khoảng thời lượng", low, high))
    return low, high


def after_search(g, k):
    """Lần chấm thế sau lượt k (thế trước lượt k+1, hoặc thế cuối)."""
    rows = g["rows"]
    if k < len(rows) and rows[k].get("bridge"):  # thế cuối của ván vừa xong
        offset, part = [(o, p) for o, p in g["parts"] if o < k][-1]
        return after_search(part, k - offset)
    return (rows[k]["search"], rows[k]["side"]) if k < len(rows) else (g["final"], rows[-1]["after"].split()[1])


def judge(g):
    """Nhận xét của máy cho từng nước trong ván lịch sử. Điểm quy về bên đi (dương là tốt cho bên đi)."""
    out = {}
    for r in g["rows"]:
        k, s = r["ply"], r["search"]
        sign = 1 if r["side"] == "w" else -1
        best_kind, best = evaluation(s, r["side"])
        kind, value = evaluation(*after_search(g, k))
        item = dict(best=s["bestmove"], played_best=r["move"] == s["bestmove"], after=(kind, value), best_eval=(best_kind, best))
        if item["played_best"]:
            pv = s["pv"]
            if len(pv) > 1 and pv[0]["kind"] == pv[1]["kind"] == "cp" and len(legal(r["before"])) > 1:
                item["gap"] = pv[0]["value"] - pv[1]["value"]
        elif kind == best_kind == "cp":
            item["loss"] = max(0, (best - value) * sign)
        elif best_kind == "mate" and best * sign > 0 and not (kind == "mate" and value * sign > 0):
            item["missed_mate"] = True
        elif kind == "mate" and value * sign < 0 and not (best_kind == "mate" and best * sign < 0):
            item["allows_mate"] = True
        label = None
        if "loss" in item:
            label = next((name for edge, name in LOSS if item["loss"] >= edge), None)
        elif item.get("missed_mate"):
            label = "bỏ lỡ đường chiếu bí máy thấy"
        elif item.get("allows_mate"):
            label = "sai lầm nặng, để bên kia có đường chiếu bí"
        elif item.get("gap", 0) >= ONLY:
            label = "nước hay: trùng nước máy chọn và hơn hẳn nước thứ hai"
        item["label"] = label
        out[k] = item
    return out


def history_facts(data, g):
    h = g["history"]
    rows = g["rows"]
    n = len(rows)
    red, black = h["red"], h["black"]
    result = {"1-0": "Đỏ thắng", "0-1": "Đen thắng", "1/2-1/2": "hòa"}[g["result"]]
    end = rows[-1]["after"]
    agree = sorted({s["site"] for s in h["sources"] if s.get("agree")})
    sup = h["support"]
    where = ", ".join(x for x in (h.get("place"), f"vòng {h['round']}" if h.get("round") else "") if x)
    out = {
        0: (
            f"Ván đấu có thật, kỳ phổ lịch sử, không phải AI đấu AI. Đỏ: {red['name']} ({red['team']}); "
            f"Đen: {black['name']} ({black['team']}). Giải: {h['event']}"
            + (f" ({where})" if where else "")
            + f". Kết quả theo kỳ phổ: {result}. Kỳ phổ có {n} lượt, dừng ở hiệp {(n + 1) // 2}"
            + ("; bên phải đi không còn nước hợp lệ." if not legal(end) else "; cách kết thúc chưa đủ 2 nguồn xác nhận.")
            + (f" Kỳ phổ này theo một nguồn ({', '.join(agree)}), chưa có nguồn thứ hai đối chiếu đủ ván; lời phải nói rõ điều đó."
               if h.get("single_source") else
               f" Kỳ phổ đối chiếu {len(agree)} nguồn độc lập ({', '.join(agree)}): mỗi nước có ít nhất {sup['min_per_ply']} nguồn trùng khớp, "
               f"điểm dừng có {len(sup['ends'])} nguồn, kết quả có {len(sup['results'])} nguồn.")
            + f" Máy Fairy-Stockfish NNUE chấm sau ván, {g['nodes']} nút mỗi thế; máy chỉ chấm, không chọn nước."
        )
    }
    for c in h.get("context") or []:
        out[0] += " Bối cảnh đã kiểm: " + c["text"]
    caps = [r["ply"] for r in rows if r["capture"]]
    if caps:
        out[0] += f" Có {len(caps)} lần ăn quân, lần cuối ở lượt {caps[-1]}."
    arts = found_arts(g)
    verdict = judge(g)
    previous = None
    for r in rows:
        k = r["ply"]
        who = (red if r["side"] == "w" else black)["name"]
        parts = [f"hiệp {(k + 1) // 2}", f"{SIDE[r['side']]} ({who})", notation(r["before"], r["move"])]
        if r["capture"]:
            parts.append(f"ăn {NAMES[r['capture'].upper()].lower()} {SIDE['b' if r['side'] == 'w' else 'w']}")
            via = screen(r["before"], r["move"])
            if via:
                parts.append(f"pháo bắn qua ngòi {NAMES[board(r['before'])[via].upper()].lower()}")
        if r["check"]:
            replies = len(legal(r["after"]))
            parts.append("chiếu" + (f", bên kia chỉ còn {replies} nước đáp" if replies <= 3 else ""))
        v = verdict[k]
        kind, value = v["after"]
        parts.append("sau nước này " + say_eval(kind, value))
        if previous and kind == previous[0] == "cp" and abs(value - previous[1]) >= 80:
            parts.append("điểm máy đổi chiều mạnh so với lượt trước")
        previous = (kind, value)
        if v["played_best"]:
            parts.append("trùng nước máy chọn")
        else:
            parts.append(f"máy thích {notation(r['before'], v['best'])} hơn ({say_eval(*v['best_eval'])})")
        if v["label"]:
            parts.append("máy đánh giá: " + v["label"])
        if r["capture"]:
            parts.append(material(r["after"]))
        if k in arts:
            parts.append(f"chiêu có thể gọi tên: {arts[k][0]} ({arts[k][1]})")
        if k == n:
            parts.append(f"hết kỳ phổ: {result}")
            if h["id"] in TH.codes and teaser(h["id"]):
                parts.append(f"ván của tập sau (chỉ dùng ở câu dẫn cuối, không nói kết quả): {teaser(h['id'])}")
        out[k] = "; ".join(parts)
    if deep_folder(data).exists():
        for k, text in survey_facts(data, g).items():
            out[k] += "; khảo sát: " + text
    return out


def result_name(x):
    return {"1-0": "Đỏ thắng", "0-1": "Đen thắng", "1/2-1/2": "hòa"}.get(x, x)


def facts(data, g=None):
    """Bảng sự kiện theo lượt {lượt: câu}. Lượt 0 là thông tin chung của ván."""
    g = g or game(data)
    if history_mode(g):
        out = history_facts(data, g)
        return binh.enrich(out, g) if binh.active(data) else out
    rows = g["rows"]
    n = len(rows)
    out = {}
    prefix, fen = [], START
    for m in data.get("prefix", []):
        prefix.append(notation(fen, m))
        fen = step(fen, m)
    result = {"1-0": "Đỏ thắng", "0-1": "Đen thắng", "1/2-1/2": "hòa"}.get(g["result"], g["result"])
    out[0] = (
        f"AI đấu AI. Đỏ: {g['players'][0]}; Đen: {g['players'][1]}. Cả hai là Fairy-Stockfish NNUE, "
        f"{g['nodes']} nút mỗi nước, máy tự chọn mọi nước sau thế xuất phát. "
        + (
            f"Thế xuất phát: {data.get('opening', '')} sau {len(prefix) // 2} hiệp dựng sẵn ({', '.join(prefix)}). "
            if 0 < len(prefix) <= 8
            else (f"Thế xuất phát dựng sẵn sau {len(prefix)} lượt, {SIDE[fen.split()[1]]} đi trước: {data.get('opening', '')}. " if prefix
                  else (f"Thế xuất phát do kênh tự soạn, {SIDE[data['fen'].split()[1]]} đi trước: {data.get('opening', '')}. " if data.get("fen") else ""))
        )
        + f"Máy đi {n} lượt sau thế xuất phát, ván kết thúc ở hiệp {(len(prefix) + n + 1) // 2}. "
        + f"Kết quả: {result} ({g['reason']})."
    )
    caps = [r["ply"] for r in rows if r["capture"]]
    if caps:
        out[0] += f" Có {len(caps)} lần ăn quân, lần cuối ở lượt {caps[-1]}."
    if "đếm tự nhiên" in g["reason"]:
        out[0] += " Luật đếm tự nhiên: 100 lượt liên tiếp không ăn quân thì xử hòa."
    arts = found_arts(g)
    previous = None
    order = ["một", "hai", "ba", "bốn", "năm", "sáu"]
    done = {o: (i, p) for i, (o, p) in enumerate(g.get("parts", []))}
    if done:
        out[0] += f" Tập có {order[len(done) - 1]} thế độc lập: " + "; ".join(
            f"thế {order[i]} đi {len(p['rows'])} lượt, {result_name(p['result'])} ({p['reason']})" for i, p in done.values()) + "."
    for r in rows:
        k = r["ply"]
        if r.get("bridge"):
            i = done[k][0]
            out[k] = (f"BÀY THẾ {order[i].upper()} (thế trước đã hết: {result_name(g['parts'][i - 1][1]['result'])}): "
                      f"{data['more'][i - 1].get('opening', '')}, {SIDE[r['side']]} đi trước; {material(r['after'])}")
            previous = None
            continue
        parts = [f"hiệp {(len(prefix) + k + 1) // 2}", f"{SIDE[r['side']]} ({g['players'][r['side'] == 'b']})", notation(r["before"], r["move"])]
        if r["capture"]:
            parts.append(f"ăn {NAMES[r['capture'].upper()].lower()} {SIDE['b' if r['side'] == 'w' else 'w']}")
            via = screen(r["before"], r["move"])
            if via:
                parts.append(f"pháo bắn qua ngòi {NAMES[board(r['before'])[via].upper()].lower()}")
        if r["check"]:
            replies = len(legal(r["after"]))
            parts.append("chiếu" + (f", bên kia chỉ còn {replies} nước đáp" if replies <= 3 else ""))
        kind, value = evaluation(r["search"], r["side"])
        parts.append(say_eval(kind, value))
        if previous and kind == previous[0] == "cp" and abs(value - previous[1]) >= 80:
            parts.append("điểm máy đổi chiều mạnh so với lượt trước")
        previous = (kind, value)
        if r["capture"]:
            parts.append(material(r["after"]))
        if k in arts:
            parts.append(f"chiêu có thể gọi tên: {arts[k][0]} ({arts[k][1]})")
        if k == n:
            parts.append(f"hết ván: {result} ({g['reason']})")
        out[k] = "; ".join(parts)
    if deep_folder(data).exists():
        for k, text in survey_facts(data, g).items():
            out[k] += "; khảo sát: " + text
    return binh.enrich(out, g) if binh.active(data) else out


def deep_folder(data):
    return OUT / (data["source"].replace("/", "-") + "-deep")


def candidates(g, limit=36):
    rows = g["rows"]
    if history_mode(g):
        marks = [k for k, v in judge(g).items() if v["label"] and len(legal(rows[k - 1]["before"])) > 1]
        if len(marks) > limit:
            marks = sorted(marks, key=lambda k: -judge(g)[k].get("loss", judge(g)[k].get("gap", 0)))[:limit]
        return sorted(marks)
    marks, previous = [], None
    for r in rows:
        if r.get("bridge"):
            previous = None
            continue
        kind, value = evaluation(r["search"], r["side"])
        swing = previous is not None and kind == "cp" and abs(value - previous) >= 80
        previous = value if kind == "cp" else None
        if len(legal(r["before"])) > 1 and (r["capture"] or r["check"] or swing):
            marks.append(r["ply"])
    if len(marks) > limit:
        step_ = len(marks) / limit
        marks = [marks[int(i * step_)] for i in range(limit)]
    return marks


def deep(code, plies=None, threads=2):
    """Đo sâu ứng viên nhánh: tìm nước thay thế, rồi chấm nước đã đi và nước thay thế cùng lúc."""
    from .uci import UCI

    data = spec(code)
    g = game(data)
    rows = g["rows"]
    folder = deep_folder(data)
    folder.mkdir(parents=True, exist_ok=True)
    run = folder / f"deep{len(list(folder.glob('*.uci')))}.uci"
    with UCI(run, threads=threads, hash_mb=256) as engine:
        extra = [int(k) for k in data.get("alternatives", {})]
        for n in plies or sorted(set(candidates(g, 36 if history_mode(g) else 12)) | set(extra)):
            path = folder / f"{n:03}.json"
            if path.exists():
                continue
            r = rows[n - 1]
            start, before = root(g, n)
            engine.new()
            alt = data.get("alternatives", {}).get(str(n))
            if not alt:
                first = engine.search(before, start=start, nodes=DEEP_NODES, multi=2)
                alt = next((v["line"][0] for v in first["pv"] if v["line"][0] != r["move"]), None)
            if not alt:
                continue
            for scale in (1.0, 1.2, 1.5):
                engine.new()
                rec = engine.search(
                    before, start=start, nodes=int(DEEP_NODES * scale), multi=2, restrict=[r["move"], alt]
                )
                # Biến cụt một nhịp (cắt ở bảng băm) thì không dựng nhánh được, đo lại với nhiều nút hơn.
                if all(len(v["line"]) >= 2 or v["kind"] != "cp" for v in rec["pv"]):
                    break
            save(path, rec)
            print(n, r["move"], alt, [(v["line"][:2], v["kind"], v["value"]) for v in rec["pv"]], flush=True)


def survey(code, ply, threads=2, multi=5):
    """Câu đố: chấm cùng lúc nhiều nước đáp ở một lượt (nhật ký trong thư mục đo sâu)."""
    from .uci import UCI

    data = spec(code)
    g = game(data)
    folder = deep_folder(data)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{ply:03}_survey.json"
    if path.exists():
        return
    start, before = root(g, ply)
    with UCI(folder / f"survey{ply:03}.uci", threads=threads, hash_mb=256) as engine:
        save(path, engine.search(before, start=start, nodes=DEEP_NODES, multi=multi))


def survey_facts(data, g):
    out = {}
    folder = deep_folder(data)
    for path in sorted(folder.glob("[0-9][0-9][0-9]_survey.json")):
        n = int(path.stem[:3])
        record = json.loads(path.read_text())
        r = g["rows"][n - 1]
        search_proof(record, *root(g, n), r["before"], folder)
        sign = 1 if r["side"] == "w" else -1
        items = [
            f"{notation(r['before'], v['line'][0])}"
            + (f" (ăn {NAMES[board(r['before'])[v['line'][0][2:]].upper()].lower()})" if board(r["before"]).get(v["line"][0][2:]) else "")
            + (" (chiếu)" if ff.gives_check(V, r["before"], [up(v["line"][0])]) else "")
            + f" {say_eval(v['kind'], v['value'] * sign)}"
            for v in record["pv"]
        ]
        out[n] = f"{len(legal(r['before']))} nước hợp lệ; máy chấm {len(items)} nước tốt nhất: " + "; ".join(items)
    return out


def proof(data, g, n, line=None):
    """Bằng chứng một nhánh. Trả bản ghi, nước biến hai nhịp và điểm hai phía (Đỏ)."""
    folder = deep_folder(data)
    record = json.loads((folder / f"{n:03}.json").read_text())
    r = g["rows"][n - 1]
    search_proof(record, *root(g, n), r["before"], folder)
    require(
        record["nodes"] > r["search"]["nodes"] and record["pid"] != r["search"]["pid"],
        ("Tìm kiếm sâu", n),
    )
    require(set(record["spec"]["restrict"]) >= {r["move"]} and len(record["spec"]["restrict"]) == 2, ("Cặp so", n))
    alt = next(m for m in record["spec"]["restrict"] if m != r["move"])
    pv = {v["line"][0]: v for v in record["pv"]}
    require(alt in pv and r["move"] in pv and len(pv[alt]["line"]) >= 2, ("Thiếu điểm", n))
    if line is not None:
        require(line == pv[alt]["line"][:2] and line[0] != r["move"], ("Biến ngoài PV", n))
    scores = {m: (v["kind"], v["value"] * (1 if r["side"] == "w" else -1)) for m, v in pv.items()}
    return record, pv[alt]["line"][:2], scores


def branch_facts(data, g):
    out = {}
    folder = deep_folder(data)
    for path in sorted(folder.glob("[0-9][0-9][0-9].json")):
        n = int(path.stem)
        try:
            record, line, scores = proof(data, g, n)
        except ValueError as e:
            if "Thiếu điểm" not in str(e) and "Tìm kiếm sâu" not in str(e):
                raise
            continue  # biến không đủ hai nhịp hoặc máy dừng sớm (thấy chiếu bí), không dùng làm nhánh
        r = g["rows"][n - 1]
        after = step(r["before"], line[0])
        out[n] = (
            f"thay vì {notation(r['before'], r['move'])} ({say_eval(*scores[r['move']])}), "
            f"có thể đi {notation(r['before'], line[0])}, {SIDE['b' if r['side'] == 'w' else 'w']} đáp "
            f"{notation(after, line[1])} ({say_eval(*scores[line[0]])}); "
            + f"[nước: {line[0]} {line[1]}]; "
            + ("biến tốt hơn cho bên đi" if (rank(*scores[line[0]]) - rank(*scores[r["move"]])) * (1 if r["side"] == "w" else -1) > 0 else "nước đã đi tốt hơn hoặc ngang")
        )
        if binh.active(data):
            out[n] += binh.variation(r["before"], line)
    return out


MOVE = re.compile(r"(?:Tướng|Sĩ|Tượng|Mã|Xe|Pháo|Tốt) (?:\d|trước|sau|giữa|thứ tư|thứ năm) (?:tiến|thoái|bình) \d")
COUNT = re.compile(r"(\d+) (xe|mã|pháo|tốt|sĩ|tượng)\b")
PIECE = {"xe": "R", "mã": "N", "pháo": "C", "tốt": "P", "sĩ": "A", "tượng": "B"}


def claims(text, k, base, rows, offset, extra=""):
    """Ký hiệu nước, số quân và số hiệp trong câu phải khớp đúng thế cờ của lượt k."""
    known = base[k] + " " + base[0] + " " + extra
    for m in MOVE.findall(text):
        require(m in known, ("Ký hiệu nước không có ở lượt này", k, m))
    fens = [rows[k - 1]["before"], rows[k - 1]["after"]] if k else [rows[0]["before"]]
    for n, name in COUNT.findall(text):
        have = {sum(p == side(PIECE[name]) for p in board(f).values()) for f in fens for side in (str.upper, str.lower)}
        require(int(n) in have, ("Số quân sai", k, n, name))
    for n in re.findall(r"[Hh]iệp (\d+)", text):
        require(f"hiệp {n};" in base.get(k, "") + ";" or f"hiệp {n}." in base[0] or f"hiệp {n}" in extra, ("Sai hiệp", k, n))


def load_script(code):
    rows = []
    for k, line in enumerate((EP / f"{code}.txt").read_text().splitlines(), 1):
        if not line.strip():
            continue
        parts = line.split("|")
        require(len(parts) == 3, ("Dòng sai định dạng", k))
        n, tone, text = parts
        require(n.isdigit() and tone in TONES and text.strip() == text and text, ("Dòng", k))
        rows.append((int(n), tone, text))
    return rows


def target(n_plies, seconds=1050, per_line=15.0, n_branches=10):
    """Số từ lời chính để ước thời lượng chạm mốc, giả định câu trải đều trên các lượt."""
    best = None
    for total in range(1500, 6001, 25):
        count = round(total / per_line)
        spots = [round(i * n_plies / max(count - 1, 1)) for i in range(count)]
        text = " ".join(["từ"] * int(per_line)) + "."
        lines = [(k, "A", text) for k in spots]
        got = estimate(n_plies, lines, [[" ".join(["từ"] * 14)] * 3] * n_branches)
        if best is None or abs(got - seconds) < abs(best[2] - seconds):
            best = (total, count, got)
    return best


def estimate(n_plies, lines, branches):
    """Ước thời lượng giây theo cách score.mix xếp cảnh, giọng 4,37 từ/giây."""
    voiced = defaultdict(list)
    for n, tone, text in lines:
        voiced[n].append((tone, text))
    frames = 0
    for n in range(n_plies + 1):
        for j, (tone, text) in enumerate(voiced[n] or [(None, "")]):
            if not text:
                frames += 38
                continue
            accent = tone == "C"
            lead = 6 if accent else (6 if n and not j else 4)
            tail = 12 if text.endswith("?") or accent else 6
            frames += max(38, lead + math.ceil(words(spoken(text)) / WPS * 30) + tail)
    for texts in branches:
        for j, text in enumerate(texts):
            frames += max(38, (6 if j < 2 else 4) + math.ceil(words(text) / WPS * 30) + 6)
    return frames / 30


def opening_seconds(code):
    """Ước giây GIỚI THIỆU VÁN: mọi câu ở lượt 0, từ hết giông tới nước đầu."""
    return estimate(0, [(k, tone, text) for k, tone, text in load_script(code) if k == 0], [])


def check_opening(code):
    """Chặn trước khi tổng hợp giọng. Cổng đo thật nằm ở score.mix và videoqa."""
    from .brand_intro import SUMMARY_SECONDS

    seconds = opening_seconds(code)
    require(seconds <= SUMMARY_SECONDS,
            (f"Giới thiệu ván quá {SUMMARY_SECONDS} giây", code, round(seconds, 1), "rút bớt câu ở lượt 0 hoặc dời sang lượt sau"))
    return round(seconds, 1)


def check_sources(texts, h):
    """Ván chỉ có một nguồn thì lời phải nói vậy, không được khoe đã đối chiếu nhiều nguồn."""
    if not h.get("single_source"):
        return
    said = " ".join(texts).lower()
    require(re.search(r"\b(một|1) nguồn", said), "Ván chỉ có một nguồn kỳ phổ, lời phải nói rõ")
    claim = re.search(r"nguồn độc lập|nguồn trùng khớp|đối chiếu[^.]{0,30}\b(hai|ba|nhiều|[2-9]) nguồn", said)
    require(not claim, ("Lời nói quá số nguồn kỳ phổ", claim and claim.group()))


def check_name(code, lines, data):
    """Bắt tên MC ngay ở kịch bản và hồ sơ tập, trước khi tốn công tổng hợp giọng."""
    from .namegate import require_clean, strings

    require_clean([(f"{code}.txt lượt {k}", t) for k, _, t in lines], "kịch bản")
    require_clean(strings(data), f"{code}.json")


def check(code):
    data = spec(code)
    g = game(data)
    rows = g["rows"]
    n = len(rows)
    base = facts(data, g)
    lines = load_script(code)
    check_name(code, lines, data)
    plies = [k for k, _, _ in lines]
    require(plies == sorted(plies) and plies[0] == 0 and plies[-1] == n, "Lượt phải tăng dần từ 0 tới hết ván")
    if history_mode(g):
        opening = " ".join(t for k, _, t in lines if k == 0)
        require("có thật" in opening and "AI đấu AI" not in opening, "Mở đầu phải nói rõ ván có thật")
        for k, _, t in lines:
            hit = INNER.search(t)
            require(not hit, ("Gán suy nghĩ hoặc lời cho người thật", k, hit and hit.group()))
        check_sources([t for _, _, t in lines], g["history"])
    else:
        require(any("máy" in t or "AI" in t for k, _, t in lines if k == 0), "Mở đầu thiếu AI đấu AI")
    windows = [tuple(w) for w in data["windows"]]
    require(len(windows) <= LIMITS["windows"], "Quá nhiều cửa sổ cao trào")
    for a, b in windows:
        require(1 <= a <= b <= n and b - a <= LIMITS["width"], ("Cửa sổ", a, b))
        require(any(rows[k - 1]["capture"] or rows[k - 1]["check"] for k in range(a, b + 1)), ("Cửa sổ không có biến cố", a))
    require(all(w[1] < x[0] for w, x in zip(sorted(windows), sorted(windows)[1:])), "Cửa sổ chồng nhau")
    chapters = {int(k): v for k, v in data["chapters"].items()}
    require(0 in chapters and len(chapters) <= LIMITS["chapters"], "Chương")
    require(all(1 <= len(v.split()) <= 5 and max(chapters) <= n for v in chapters.values()), "Tên chương")
    arts = {k: v[0] for k, v in found_arts(g).items()}
    named = []
    side_facts = branch_facts(data, g)  # lời chính được nhắc nước của nhánh đã đo ở cùng lượt
    for k, tone, text in lines:
        require("|" not in text and not re.search(r"[\u4e00-\u9fff]", text), ("Ký tự", k))
        require(6 <= words(spoken(text)) <= 34, ("Độ dài câu", k, words(spoken(text))))
        require(tone != "C" or any(a <= k <= b for a, b in windows), ("Câu C ngoài cao trào", k))
        extra = numbers(text) - numbers(base[k]) - numbers(base[0]) - numbers(side_facts.get(k, ""))
        require(not extra, ("Số liệu mới", k, dict(extra)))
        claims(text, k, base, rows, 0, side_facts.get(k, ""))
        hit = [a for a in set(arts.values()) | set(_library()) if a.lower() in text.lower()]
        require(len(hit) <= 1, ("Hai tên chiêu", k))
        if hit:
            require(arts.get(k) == hit[0], ("Tên chiêu sai lượt", k, hit[0]))
            named.append(hit[0])
    require(len(named) == len(set(named)) and len(named) <= LIMITS["arts"], ("Tên chiêu", named))
    branches = {int(k): v for k, v in data["branches"].items()}
    require(len(branches) <= LIMITS["branches"], "Quá nhiều nhánh")
    known = branch_facts(data, g)
    for k, b in branches.items():
        require(k in known, ("Nhánh chưa đo sâu", k))
        proof(data, g, k, b["line"])
        texts = b["text"] + [b["back"]]
        require(len(b["text"]) == 2, ("Nhánh cần hai câu", k))
        for t in texts:
            require(4 <= words(spoken(t)) <= 30 and "|" not in t, ("Câu nhánh", k))
            require(not (history_mode(g) and INNER.search(t)), ("Gán suy nghĩ cho người thật", k))
            extra = numbers(t) - numbers(known[k]) - numbers(base[k])
            require(not extra, ("Số liệu mới trong nhánh", k, dict(extra)))
            claims(t, k, base, rows, 0, known[k])
    share, extra_a, all_words = binh.word_report(lines, branches, spoken)
    total = all_words - extra_a
    if binh.active(data):
        from .brand_intro import SUMMARY_SECONDS
        first = branches.get(1)
        intro_branch = [[spoken(t) for t in first["text"] + [first["back"]]]] if first else []
        opening = estimate(0, [line for line in lines if line[0] == 0], intro_branch)
        opening += int(data.get("pauses", {}).get("1", 0))
        require(opening <= SUMMARY_SECONDS, ("Dời nhánh hoặc rút lời trước nước đầu", opening))
        report = binh.audit(data, lines, spoken)
        require(not report["issues"], ("PV9", report["issues"]))
        by_ply = defaultdict(list)
        for k, _, text in lines:
            by_ply[k].append(text)
        for r in rows:
            key = r["ply"]
            if r.get("bridge"):
                require(by_ply[key], ("Thiếu lời chuyển ván", key))
                continue
            move = notation(r["before"], r["move"])
            require(any(move in MOVE.findall(t) for t in by_ply[key]), ("Thiếu nước thực chiến", key, move))
        for k, branch in branches.items():
            fen = rows[k - 1]["before"]
            for move, text in zip(branch["line"], branch["text"], strict=True):
                written = notation(fen, move)
                require(written in MOVE.findall(text), ("Thiếu ký hiệu biến", k, written))
                fen = step(fen, move)
    else:
        for x, (low, high) in SHARE.items():
            require(low <= share[x] <= high, ("Tỷ lệ", x, round(share[x], 3)))
    seconds = estimate(n, lines, [[spoken(t) for t in b["text"] + [b["back"]]] for b in branches.values()])
    low, high = seconds_range(data)
    require(low <= seconds <= high, ("Ước thời lượng", round(seconds), low, high))
    return dict(
        lines=len(lines),
        words=total,
        branch_words=extra_a,
        share={x: round(v, 4) for x, v in share.items()},
        arts=named,
        seconds=round(seconds),
        plies=n,
    )


def _library():
    from .arts import library

    return library()


def build(code):
    """Plan tập dài của một tập. Cùng dạng episode("M"), thêm khóa episode."""
    data = spec(code)
    g = game(data)
    check(code)
    rows = g["rows"]
    edges = bounds(g)
    windows = {tuple(w) for w in data["windows"]}
    arts = {k: v[0] for k, v in found_arts(g).items()}
    narration = defaultdict(list)
    lines = load_script(code)
    for k, tone, text in lines:
        art = next((a for a in [arts.get(k)] if a and a.lower() in text.lower()), None)
        narration[k].append((spoken(text), tone, art))
    chapters = {int(k): v for k, v in data["chapters"].items()}
    branches = {int(k): v for k, v in data["branches"].items()}
    pauses = {int(k): int(v) for k, v in data.get("pauses", {}).items()}
    pace = {int(k): v for k, v in (data.get("pace") or {}).get("classes", {}).items()}
    limits = pace_range(data)
    # "files": viền số lộ quanh bàn suốt tập. "flip": [[lượt, câu], …] mỗi mục là một lần xoay bàn 180 độ từ câu đó.
    turns, flip = {tuple(x) for x in data.get("flip", [])}, False
    view = lambda c: c.update({k: True for k, on in (("files", data.get("files")), ("flip", flip)) if on})
    scenes = []
    for r in [dict(ply=0, after=g["start"])] + rows:
        n = r["ply"]
        title = chapters[max(k for k in chapters if k <= n)]
        if n in pauses:
            # Dừng cho khán giả tự tìm nước trước nước then chốt: bàn đứng yên, đếm ngược, không lời.
            c = cue(r["before"], "", n - 1, title, "", "", "pause")
            c.update(slot=pauses[n] * 30, pause=pauses[n])
            tag(c, n, "A", windows, bounds=edges)
            view(c)
            scenes.append(c)
        if n in branches:
            b = branches[n]
            record, line, scores = proof(data, g, n, b["line"])
            f = r["before"]
            for m, t in zip(line, b["text"], strict=True):
                c = cue(f, m, n - 1, "Nếu đổi nước", screen(f, m), spoken(t), "variation")
                c.update(root=r["before"], proof=record["cache_key"])
                tag(c, n, "A", windows, bounds=edges)
                view(c)
                scenes.append(c)
                f = c["after"]
            c = cue(r["before"], "", n - 1, "Trở về ván chính", r["move"][:2], spoken(b["back"]), "return")
            pairs = [("Gốc", r["move"]), ("Biến", line[0])]
            c.update(
                root=c["before"],
                comparison=[(m, scores[m][1]) for _, m in pairs if scores[m][0] == "cp"],
                labels=[k for k, m in pairs if scores[m][0] == "cp"],
            )
            tag(c, n, "A", windows, bounds=edges)
            view(c)
            scenes.append(c)
        first = len(scenes)
        for j, (t, tone, art) in enumerate(narration[n] or [("", None, None)]):
            c = segment(r, title, t, n and not j, "")
            tag(c, n, tone or "A", windows, art, bounds=edges)
            flip ^= (n, j + 1) in turns
            view(c)
            sq = data.get("hints", {}).get(str(n), {}).get(str(j + 1))
            if sq:  # tô ô đi được (vòng xanh) và ô sai luật (dấu cấm đỏ), không phải nước của kỳ phổ
                require(not c["move"], ("Chỉ tô ô ở câu không có nước đi", n, j + 1))
                c["marks"], c["cam"] = reach(c["after"], sq)
            scenes.append(c)
        if n in pace:
            # Nhịp tối thiểu theo loại nước (khai cuộc / trung cuộc / then chốt); score.mix đệm tối đa 2,5 giây.
            scenes[-1].update(pace_min=limits[pace[n]][0] * 30, pace_from=first, pace_class=pace[n])
    plan = dict(
        source=data["source"],
        players=g["players"],
        title=data["title"],
        scenes=scenes,
        result=g["result"],
        brand="Kỳ Đài Phong Vân",
        format="long",
        style="M",
        episode=code,
    )
    if binh.active(data):
        binh.approval(EP, data, lines)
        plan.update(commentary=binh.PROFILE, commentary_sha256=binh.fingerprint(data, lines))
    if history_mode(g):
        plan.update(brand=data.get("brand", "Tam Hùng Kỳ Đài"), history=g["history"], seconds=list(seconds_range(data)),
                    engine_panel=bool(data.get("engine_panel")))
    return plan


def validate(plan, g=None):
    """Đối chiếu bản dựng với hồ sơ tập (gọi từ mix.validate)."""
    expected = json.loads(json.dumps(build(plan["episode"])))
    for key in ("commentary", "commentary_sha256"):
        require(plan.get(key) == expected.get(key), ("Sai bản lời bình", key))
    keys = ("ply", "move", "kind", "text", "tone", "role", "theme", "art", "root", "comparison", "labels", "cam", "files", "flip")
    for a, b in zip(plan["scenes"], expected["scenes"], strict=True):
        require(all(a.get(k) == b.get(k) for k in keys), ("Sai lời, mã hoặc nhạc", a.get("ply")))
        if a["text"]:
            require(a.get("preset") == MC, "Sai giọng MC")


if __name__ == "__main__":
    action, code = sys.argv[1], sys.argv[2]
    if action == "facts":
        data = spec(code)
        g = game(data)
        base = facts(data, g)
        extra = branch_facts(data, g) if deep_folder(data).exists() else {}
        for k in sorted(base):
            print(f"{k}|{base[k]}")
        for k in sorted(extra):
            print(f"{k}|biến|{extra[k]}")
    elif action == "survey":
        survey(code, int(sys.argv[3]))
    elif action == "deep":
        deep(code, [int(x) for x in sys.argv[3:]] or None)
    elif action == "check":
        print(json.dumps(check(code), ensure_ascii=False, indent=1))
    elif action == "opening":
        print(code, "giới thiệu ván ước", check_opening(code), "giây")
    elif action == "build":
        save(OUT / f"{code}.json", build(code))
        print(OUT / f"{code}.json")
