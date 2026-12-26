"""Lời bình Phong Vân. Không gọi mạng, không tự chấm cảm xúc, không sửa lời.

python -m klib.binh brief CODE     # đề bài sau khi có ván và log đo sâu
python -m klib.binh audit CODE     # soát nhịp, câu, giọng trước khi mời chấm
python -m klib.binh form CODE      # mẫu chấm gắn bản thảo, in ra stdout
python -m klib.binh verify CODE    # kiểm cả hồ sơ chấm trước khi dựng
"""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re

PROFILE = "PV9"
TARGET = {"A": 50, "B": 30, "C": 20}
# Dung sai hẹp khi viết. Cảnh thật có thêm khoảng lấy hơi và thời gian hạ quân.
WORD_LIMITS = {"A": (.48, .52), "B": (.28, .32), "C": (.185, .215)}
TIME_LIMITS = {"A": (.47, .53), "B": (.27, .33), "C": (.17, .23)}
SCRIPTS = Path(__file__).resolve().parent / "scripts"
GUIDE = SCRIPTS / "qa9" / "huong_dan.txt"
RUBRIC = {
    "nuoc_di": "Ký hiệu, bên đi, bắt quân, chiếu và kết quả đúng bàn",
    "chien_thuat": "Giải thích vì sao đòn đánh thành công và cách chống",
    "bien_phu": "Phân biệt biến với ván chính, nói rõ điểm khác sau nước đáp",
    "ky_nghe": "Thấy nước chờ, giá trị quân, quyền đi trước và chuyển thế",
    "kiem_hiep": "Động tác võ hiệp gắn đúng quân và đường đi",
    "tu_nhien": "Lời Việt nói được thành tiếng, nhịp câu linh hoạt",
    "kich_tinh": "Gài câu hỏi, giấu đáp án đến đúng lúc và có cao trào",
    "de_hieu": "Chỉ quân và giải thích thuật ngữ để người mới theo được",
    "chong_lap": "Ít câu khuôn, không lặp nhận xét máy hay tả cảnh đệm",
}
PIECE = re.compile(r"\b(xe|pháo|mã|tốt|chốt|tướng|sĩ|tượng)\b", re.I)
ACTION = re.compile(r"\b(chiếu|bí|bắt|ăn|đoạt|đổi|hạ|cản|chặn|đỡ|che|khóa|khoá|ghim|ngòi|"
                    r"ép|thí|dụ|bịt|giữ|mở|lùi|thoát|chém|chém rơi|vây|khép|xuyên|khống chế|"
                    r"phá|chắn|rút|tránh|tiến|bình|thoái|dọa|sát|đánh|nhảy)\b", re.I)
MACHINE = re.compile(r"\bmáy\b", re.I)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def active(data):
    if "commentary" not in data:
        return False
    require(data["commentary"] == PROFILE, "Không nhận ra phiên bản lời bình")
    return True


def enable_unwritten(folder, code):
    """Chỉ bật cho hồ sơ chưa viết. Bản cũ không có trường commentary tiếp tục dùng quy tắc cũ."""
    path = folder / f"{code}.json"
    data = json.loads(path.read_text())
    if not active(data) and not path.with_suffix(".txt").exists():
        from . import save
        data["commentary"] = PROFILE
        save(path, data)


def tactics(rows, i):
    """Gợi ý lý do bằng hình học bàn cờ, không gắn ý đồ cho người chơi."""
    from engine import board
    from .arts import features
    from .longform import NAMES
    from .story import screen

    row = rows[i]
    flags = features(rows, i)
    notes = []
    via = screen(row["before"], row["move"])
    if via:
        piece = board(row["before"])[via]
        notes.append("Pháo ăn qua ngòi " + NAMES[piece.upper()] + (" đỏ" if piece.isupper() else " đen"))
    for flag, reason in (
        ("openRook", "rời đường Xe, mở chiếu"),
        ("openCannon", "rút bớt quân chắn để Pháo chiếu"),
        ("newScreen", "quân vừa đi làm ngòi cho Pháo chiếu"),
        ("second", "thêm quân chắn thứ hai để giải chiếu của Pháo"),
        ("retake", "ăn trả trên chính ô vừa mất quân"),
        ("forced", "chỉ có nước này hợp lệ để giải chiếu"),
        ("reply1", "đối thủ chỉ còn một nước giải chiếu hợp lệ"),
        ("reply0", "chiếu bí, không còn nước hợp lệ"),
    ):
        if flag in flags:
            notes.append(reason)
    return " / ".join(notes)


def enrich(facts, game):
    """Tách ván ở mốc bày bàn mới để tránh nhận nhầm đòn ăn trả giữa hai ván."""
    result = facts.copy()
    for offset, part in game.get("parts") or [(0, game)]:
        for i, row in enumerate(part["rows"]):
            note = tactics(part["rows"], i)
            if note:
                result[offset + row["ply"]] += " • " + note
    return result


def variation(fen, line):
    """Chỉ được gọi cho đường đã qua proof. Xét từng bàn sau nước giả định."""
    from engine import board, ff, step, up, V
    rows = []
    for move in line:
        after = step(fen, move)
        rows.append(dict(before=fen, move=move, after=after, capture=board(fen).get(move[2:]),
                         check=ff.gives_check(V, fen, [up(move)])))
        fen = after
    return "".join(f" • {label} trong biến: {note}" for i, label in enumerate(("Nước thử", "Nước đáp"))
                   if (note := tactics(rows, i)))


def word_report(lines, branches, spoken):
    counts = Counter()
    for _, tone, text in lines:
        counts[tone] += len(spoken(text).split())
    extra = sum(len(spoken(t).split()) for b in branches.values() for t in [*b["text"], b["back"]])
    counts["A"] += extra
    total = sum(counts.values())
    require(total > 0, "Kịch bản trống")
    return {k: counts[k] / total for k in TARGET}, extra, total


def fingerprint(data, lines):
    payload = json.dumps([data, lines], ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode()).hexdigest()


def audit(data, lines, spoken):
    """Kiểm dấu hiệu đo được. Không suy điểm hay/dở từ số từ hoặc dấu câu."""
    require(active(data), "Cần hồ sơ PV9 cho tập mới")
    shares, branch_words, total = word_report(lines, data["branches"], spoken)
    issues = []
    for k, (lo, hi) in WORD_LIMITS.items():
        if not lo <= shares[k] <= hi:
            diff = round(total * (TARGET[k] / 100 - shares[k]))
            issues.append(f"{k} {shares[k]:.1%}, cần {TARGET[k]}%, điều chỉnh khoảng {diff:+d} từ ở cùng tổng độ dài")
    plies = defaultdict(list)
    seen, engine, climaxes = {}, set(), set()
    opening = []
    for n, tone, t in lines:
        if n == 0:
            opening.append(t)
        else:
            plies[n].append(t)
            if MACHINE.search(t):
                engine.add(n)
        if tone == "C":
            if not n or not any(a <= n <= b for a, b in data["windows"]):
                issues.append(f"Lượt {n} ngoài cửa sổ cao trào")
            if not PIECE.search(t) or not ACTION.search(t):
                issues.append(f"Lượt {n} cần gắn câu C với quân cờ và hành động cụ thể")
            climaxes.add(n)
        phrase = " ".join(re.findall(r"\w+", t.casefold()))
        if len(phrase.split()) >= 8 and phrase in seen:
            issues.append(f"Lặp nguyên câu ở lượt {seen[phrase]} và {n}")
        seen[phrase] = n
    from .brand_intro import SUMMARY_WORDS
    if not 5 <= len(opening) <= 6:
        issues.append("Giới thiệu cần 5 hoặc 6 câu")
    if len(spoken(" ".join(opening)).split()) > SUMMARY_WORDS:
        issues.append("Giới thiệu vượt ngân sách từ")
    if not data.get("history") and "ai đấu ai" not in " ".join(opening).casefold():
        issues.append("Cần nói rõ AI đấu AI ở mở đầu")
    if not data["branches"]:
        issues.append("Thiếu biến đối chứng đã đo sâu")
    if len(engine) > len(plies) * .25:
        issues.append("Nhắc máy trong hơn 1/4 số lượt có lời. Giữ nguồn nhận định, lược nhận xét vụn")
    for n in data.get("pauses", {}):
        previous = plies.get(int(n) - 1, []) if int(n) > 1 else opening
        if not previous or not previous[-1].endswith("?"):
            issues.append(f"Thiếu câu hỏi ngay trước lượt dừng {n}")
    return dict(profile=PROFILE, sha256=fingerprint(data, lines), words=total, branch_words=branch_words,
                percent={k: round(v * 100, 2) for k, v in shares.items()}, machine_plies=len(engine),
                spoken_plies=len(plies), climax_plies=sorted(climaxes), issues=issues)


def form(data, lines):
    return dict(code=data["code"], sha256=fingerprint(data, lines), reviewer="",
                criteria={key: dict(label=label, score=None, ply=None, evidence="", fix="")
                          for key, label in RUBRIC.items()})


def review(data, lines, sheet):
    """Mỗi mục có chứng cứ, không làm tròn lên, không lấy trung bình che một điểm thấp."""
    require(sheet.get("code") == data["code"] and sheet.get("sha256") == fingerprint(data, lines),
            "Phiếu chấm khác tập hoặc lời và hồ sơ đã thay đổi, cần chấm lại")
    require(isinstance(sheet.get("reviewer"), str) and sheet["reviewer"].strip(), "Thiếu người chấm")
    criteria = sheet.get("criteria", {})
    require(isinstance(criteria, dict) and set(criteria) == set(RUBRIC), "Cần đủ đúng chín mục QA")
    plies = {n for n, _, _ in lines}
    scores, low = [], []
    for key, row in criteria.items():
        require(isinstance(row, dict), f"Sai định dạng {key}")
        score = row.get("score")
        require(type(score) in (int, float) and 0 <= score <= 10, f"Điểm {key} phải từ 0 đến 10")
        require(type(row.get("ply")) is int and row["ply"] in plies and
                isinstance(row.get("evidence"), str) and row["evidence"].strip(), f"Thiếu dẫn chứng {key}")
        if score < 8:
            low.append(key)
        scores.append(Decimal(str(score)))
    avg = sum(scores) / len(scores)
    return dict(mean=float(avg), minimum=float(min(scores)), below8=low,
                passed=not low and avg >= 9, reviewer=sheet["reviewer"])


def approval(folder, data, lines):
    path = folder / (data["code"] + ".review.json")
    require(path.is_file(), f"Chưa chấm lời PV9. Cần {path.name} trước khi dựng")
    result = review(data, lines, json.loads(path.read_text()))
    require(result["passed"], ("Sửa lời rồi chấm lại, yêu cầu trung bình ≥9 và từng mục ≥8", result))
    return result


def video_floor(criteria, vision):
    """Bảng LD/TH dùng trọng số khác nhau. So sánh trước khi làm tròn."""
    low = [name for name, score, maximum in criteria if not .8 * maximum <= score <= maximum]
    low += [key for key, score in vision.items() if type(score) not in (float, int) or not 8 <= score <= 10]
    return low


def check_saved(folder, code, data, lines):
    """Đối chiếu cả bản thu và bản dựng trước khi dùng lại kết quả cũ."""
    expected = fingerprint(data, lines)
    for suffix in (".json", ".timeline.json"):
        saved = json.loads((folder / (code + suffix)).read_text())
        require(saved.get("commentary_sha256") == expected and active(saved),
                ("Bản dựng cũ không khớp lời PV9", code, suffix))


def annotated_brief(data, body):
    if not active(data):
        return body
    old = "Tỷ lệ theo số từ: A khoảng 60%, B khoảng 30%, C khoảng 10% (C chỉ trong windows)."
    return GUIDE.read_text().strip() + "\n\n" + body.replace(old, "")


def main():
    from . import longform as L
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=["brief", "audit", "form", "verify"])
    cli.add_argument("code")
    cli.add_argument("--pilot", action="store_true", help="chỉ soát lời mẫu B15 trong qa9")
    command = cli.parse_args()
    if command.pilot:
        require(command.code == "B15" and command.action == "audit", "Mẫu chỉ để kiểm lời B15")
        L.EP = GUIDE.parent
    code = command.code
    data = L.spec(code)
    require(active(data), "Tập cũ được bảo toàn. Chỉ dùng PV9 cho hồ sơ mới")
    if command.action == "brief":
        g = L.game(data)
        print(annotated_brief(data, ""))
        print("Tập", code, data["title"])
        for k, fact in L.facts(data, g).items():
            print(f"{k}|{fact}")
        for k, fact in L.branch_facts(data, g).items():
            print(f"{k}|biến|{fact}")
        return
    lines = L.load_script(code)
    if command.action == "form":
        report = form(data, lines)
    elif command.action == "audit":
        report = audit(data, lines, L.spoken)
    else:
        report = dict(script=L.check(code), review=approval(L.EP, data, lines))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if report.get("issues"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
