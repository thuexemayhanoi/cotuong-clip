"""Tập dài Phong Vân cho ván mới (C01, C02, B01, B02...), cùng khuôn phối 60/30/10 của PV01M.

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
from . import OUT, save
from .audit import audit, require, search_proof
from .excerpt import cue
from .story import screen, segment
from .mix import TONES, SHARE, tag, words
from .vo import MC

EP = Path(__file__).parent / "scripts" / "ep"
NAMES = {"K": "Tướng", "A": "Sĩ", "B": "Tượng", "N": "Mã", "R": "Xe", "C": "Pháo", "P": "Tốt"}
STRAIGHT = set("KRCP")
SIDE = {"w": "Đỏ", "b": "Đen"}
OPENING = 20
DEEP_NODES = 3_000_000
LIMITS = dict(chapters=18, windows=6, width=5, branches=12, arts=8)
WPS = 4.37  # tốc độ đọc Hải Đăng đo trên PV01M
SECONDS = (930, 1170)  # ước lượng phải nằm trong khoảng này trước khi tổng hợp giọng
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


def say_eval(kind, value):
    if kind == "mate":
        return f"máy thấy chiếu bí, có lợi cho {'Đỏ' if value > 0 else 'Đen'}"
    return f"máy chấm [{value:+d}] cho Đỏ"


def spec(code):
    data = json.loads((EP / f"{code}.json").read_text())
    require(data["code"] == code and data["source"] and data["title"], "Hồ sơ tập")
    return data


def game(data):
    g = audit(OUT / data["source"])
    require(g["engines"] and g.get("nodes"), "Cần ván giới hạn nút có nhật ký máy")
    fen = START
    for m in data.get("prefix", []):
        require(m in legal(fen), ("Khai cuộc dựng sẵn", m))
        fen = step(fen, m)
    require(fen == g["start"], "Thế xuất phát khác khai cuộc dựng sẵn")
    return g


def bounds(g):
    rows = g["rows"]
    end = next((r["ply"] for r in rows if heavy(r["after"]) <= 6), len(rows) + 1)
    return OPENING, max(end, OPENING + 1)


def found_arts(g):
    from .arts import match, library

    used, out = [], {}
    for i in range(len(g["rows"])):
        name = match(g["rows"], i, used)
        if name:
            used.append(name)
            out[i + 1] = (name, library()[name][1])
    return out


def facts(data, g=None):
    """Bảng sự kiện theo lượt {lượt: câu}. Lượt 0 là thông tin chung của ván."""
    g = g or game(data)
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
            else (f"Thế xuất phát dựng sẵn sau {len(prefix)} lượt, {SIDE[fen.split()[1]]} đi trước: {data.get('opening', '')}. " if prefix else "")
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
    for r in rows:
        k = r["ply"]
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
    return out


def deep_folder(data):
    return OUT / (data["source"].replace("/", "-") + "-deep")


def candidates(g, limit=36):
    rows = g["rows"]
    marks, previous = [], None
    for r in rows:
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
    moves = [r["move"] for r in rows]
    folder = deep_folder(data)
    folder.mkdir(parents=True, exist_ok=True)
    run = folder / f"deep{len(list(folder.glob('*.uci')))}.uci"
    with UCI(run, threads=threads, hash_mb=256) as engine:
        extra = [int(k) for k in data.get("alternatives", {})]
        for n in plies or sorted(set(candidates(g)) | set(extra)):
            path = folder / f"{n:03}.json"
            if path.exists():
                continue
            r = rows[n - 1]
            engine.new()
            alt = data.get("alternatives", {}).get(str(n))
            if not alt:
                first = engine.search(moves[: n - 1], start=g["start"], nodes=DEEP_NODES, multi=2)
                alt = next((v["line"][0] for v in first["pv"] if v["line"][0] != r["move"]), None)
            if not alt:
                continue
            engine.new()
            rec = engine.search(
                moves[: n - 1], start=g["start"], nodes=DEEP_NODES, multi=2, restrict=[r["move"], alt]
            )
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
    moves = [r["move"] for r in g["rows"][: ply - 1]]
    with UCI(folder / f"survey{ply:03}.uci", threads=threads, hash_mb=256) as engine:
        save(path, engine.search(moves, start=g["start"], nodes=DEEP_NODES, multi=multi))


def survey_facts(data, g):
    out = {}
    folder = deep_folder(data)
    for path in sorted(folder.glob("[0-9][0-9][0-9]_survey.json")):
        n = int(path.stem[:3])
        record = json.loads(path.read_text())
        r = g["rows"][n - 1]
        search_proof(record, g["start"], [x["move"] for x in g["rows"][: n - 1]], r["before"], folder)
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
    search_proof(record, g["start"], [x["move"] for x in g["rows"][: n - 1]], r["before"], folder)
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
            + ("biến tốt hơn cho bên đi" if (scores[line[0]][1] - scores[r["move"]][1]) * (1 if r["side"] == "w" else -1) > 0 else "nước đã đi tốt hơn hoặc ngang")
        )
    return out


MOVE = re.compile(r"(?:Tướng|Sĩ|Tượng|Mã|Xe|Pháo|Tốt) (?:\d|trước|sau|giữa) (?:tiến|thoái|bình) \d")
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


def check(code):
    data = spec(code)
    g = game(data)
    rows = g["rows"]
    n = len(rows)
    base = facts(data, g)
    lines = load_script(code)
    plies = [k for k, _, _ in lines]
    require(plies == sorted(plies) and plies[0] == 0 and plies[-1] == n, "Lượt phải tăng dần từ 0 tới hết ván")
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
            extra = numbers(t) - numbers(known[k]) - numbers(base[k])
            require(not extra, ("Số liệu mới trong nhánh", k, dict(extra)))
            claims(t, k, base, rows, 0, known[k])
    total = sum(words(spoken(t)) for _, _, t in lines)
    extra_a = sum(words(spoken(t)) for b in branches.values() for t in b["text"] + [b["back"]])
    share = {x: sum(words(spoken(t)) for _, y, t in lines if y == x) for x in TONES}
    share["A"] += extra_a
    share = {x: v / (total + extra_a) for x, v in share.items()}
    for x, (low, high) in SHARE.items():
        require(low <= share[x] <= high, ("Tỷ lệ", x, round(share[x], 3)))
    seconds = estimate(n, lines, [[spoken(t) for t in b["text"] + [b["back"]]] for b in branches.values()])
    require(SECONDS[0] <= seconds <= SECONDS[1], ("Ước thời lượng", round(seconds)))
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
    for k, tone, text in load_script(code):
        art = next((a for a in [arts.get(k)] if a and a.lower() in text.lower()), None)
        narration[k].append((spoken(text), tone, art))
    chapters = {int(k): v for k, v in data["chapters"].items()}
    branches = {int(k): v for k, v in data["branches"].items()}
    scenes = []
    for r in [dict(ply=0, after=g["start"])] + rows:
        n = r["ply"]
        title = chapters[max(k for k in chapters if k <= n)]
        if n in branches:
            b = branches[n]
            record, line, scores = proof(data, g, n, b["line"])
            f = r["before"]
            for m, t in zip(line, b["text"], strict=True):
                c = cue(f, m, n - 1, "Nếu đổi nước", screen(f, m), spoken(t), "variation")
                c.update(root=r["before"], proof=record["cache_key"])
                tag(c, n, "A", windows, bounds=edges)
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
            scenes.append(c)
        for j, (t, tone, art) in enumerate(narration[n] or [("", None, None)]):
            c = segment(r, title, t, n and not j, "")
            tag(c, n, tone or "A", windows, art, bounds=edges)
            scenes.append(c)
    return dict(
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


def validate(plan, g=None):
    """Đối chiếu bản dựng với hồ sơ tập (gọi từ mix.validate)."""
    expected = json.loads(json.dumps(build(plan["episode"])))
    keys = ("ply", "move", "kind", "text", "tone", "role", "theme", "art", "root", "comparison", "labels")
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
    elif action == "build":
        save(OUT / f"{code}.json", build(code))
        print(OUT / f"{code}.json")
