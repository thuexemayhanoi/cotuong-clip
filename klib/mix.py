"""Phong Vân PV9 dùng 50/30/20 cho lời mới theo klib.binh. Tập cũ giữ khuôn ngày 17/12/2026.

Mỗi câu mang mã A (kiếm hiệp, phân tích), B (phim chưởng, đấu trí) hoặc C (Phong Thần,
cao trào). Một MC Hải Đăng đọc xuyên suốt. Nhạc nền theo diễn biến: khai cuộc A, trung cuộc
B, tàn cuộc A, các cửa sổ cao trào có câu C dùng nhạc C. Lời chỉ được diễn đạt lại sự kiện
đã kiểm chứng ở cùng lượt trong first.txt và end.txt.
"""

from pathlib import Path
from collections import Counter, defaultdict
import csv
import json
import re
from .audit import require
from .vo import SCRIPTS, MC

HOME = Path(__file__).parent
TONES = {"A": "analysis", "B": "story", "C": "climax"}
SHARE = {"A": (0.55, 0.65), "B": (0.25, 0.35), "C": (0.07, 0.13)}
# Lượt được phép mang câu C và cũng là cửa sổ nhạc sát cục.
WINDOWS = ((42, 47), (68, 91), (99, 99), (176, 179), (231, 233), (274, 276))
OPENING, ENDGAME = 20, 176
WORDS = (3150, 3450)
MAX_ARTS = 8


def load(path=SCRIPTS / "M.txt"):
    rows = []
    for k, line in enumerate(Path(path).read_text().splitlines(), 1):
        if not line.strip():
            continue
        parts = line.split("|")
        require(len(parts) == 3, ("Dòng sai định dạng", k))
        n, tone, text = parts
        require(n.isdigit() and tone in TONES and text.strip() == text and text, ("Dòng", k))
        rows.append((int(n), tone, text))
    return rows


def original():
    out = defaultdict(list)
    for name in ("first", "end"):
        for line in (HOME / "scripts" / (name + ".txt")).read_text().splitlines():
            n, text = line.split("|")
            out[int(n)].append(text)
    return out


def arts():
    found = defaultdict(set)
    with open(HOME / "evidence" / "CP14" / "chieu.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["PGN"] == "first":
                found[r["Chiêu"]].add(int(r["Lượt"]))
    return found


def art_of(n, text, table=None):
    table = arts() if table is None else table
    named = [k for k in table if k.lower() in text.lower()]
    require(len(named) <= 1, ("Hai tên chiêu trong một câu", n))
    if named:
        require(n in table[named[0]], ("Tên chiêu sai lượt", n, named[0]))
        return named[0]
    return None


def in_window(n):
    return any(a <= n <= b for a, b in WINDOWS)


def climax_windows(rows):
    return {w for w in WINDOWS for n, tone, _ in rows if tone == "C" and w[0] <= n <= w[1]}


def theme(n, windows, bounds=(OPENING, ENDGAME)):
    """Nhạc nền của một cảnh ở lượt n. bounds: (hết khai cuộc, vào tàn cuộc) của ván."""
    if any(a <= n <= b for a, b in windows):
        return "C"
    return "A" if n < bounds[0] or n >= bounds[1] else "B"


def numbers(text):
    return Counter(re.findall(r"\d+", text))


def words(text):
    return len(text.split())


def check(rows=None):
    """Kiểm kịch bản phối trước khi tổng hợp giọng. Trả về số liệu."""
    rows = load() if rows is None else rows
    base = original()
    plies = [n for n, _, _ in rows]
    require(plies == sorted(plies), "Lượt phải tăng dần")
    require(set(plies) == set(base), ("Lệch tập lượt", sorted(set(plies) ^ set(base))))
    table = arts()
    named = []
    for n, tone, text in rows:
        require("|" not in text and not re.search(r"[\u4e00-\u9fff]", text), ("Ký tự", n))
        require(6 <= words(text) <= 34, ("Độ dài câu", n, words(text)))
        require(tone != "C" or in_window(n), ("Câu C ngoài cao trào", n))
        extra = numbers(text) - sum((numbers(t) for t in base[n]), Counter())
        require(not extra, ("Số liệu mới", n, dict(extra)))
        art = art_of(n, text, table)
        if art:
            named.append(art)
    require(len(named) == len(set(named)) and len(named) <= MAX_ARTS, ("Tên chiêu", named))
    total = sum(words(t) for _, _, t in rows)
    require(WORDS[0] <= total <= WORDS[1], ("Tổng số từ", total))
    share = {k: sum(words(t) for _, x, t in rows if x == k) / total for k in TONES}
    for k, (low, high) in SHARE.items():
        require(low <= share[k] <= high, ("Tỷ lệ", k, round(share[k], 3)))
    require(any("máy" in t or "AI" in t for n, _, t in rows if n == 0), "Mở đầu thiếu AI đấu AI")
    return dict(
        lines=len(rows),
        words=total,
        share={k: round(v, 4) for k, v in share.items()},
        arts=named,
        windows=sorted(climax_windows(rows)),
    )


def narration(rows=None):
    """Lời theo lượt cho story.episode: {lượt: [(lời, mã, chiêu)]}."""
    rows = load() if rows is None else rows
    check(rows)
    table = arts()
    out = defaultdict(list)
    for n, tone, text in rows:
        out[n].append((text, tone, art_of(n, text, table)))
    return out, climax_windows(rows)


def tag(c, n, tone, windows, art=None, bounds=(OPENING, ENDGAME)):
    c.update(tone=tone, role=TONES[tone], theme=theme(n, windows, bounds))
    if art:
        c["art"] = art
    return c


def shares(plan):
    """Tỷ lệ thời lượng các cảnh có lời theo mã, sau khi phối tiếng."""
    spent = Counter()
    for c in plan["scenes"]:
        if c["text"]:
            spent[c["tone"]] += c["to_frame"] - c["from_frame"]
    total = sum(spent.values())
    return {k: round(spent[k] / total, 4) for k in TONES}


def check_duration(plan):
    """Một cổng dùng chung khi phối âm và khi kiểm lại timeline."""
    from .binh import active, TIME_LIMITS
    got = shares(plan)
    limits = TIME_LIMITS if active(plan) else SHARE
    for k, (low, high) in limits.items():
        require(low <= got[k] <= high, ("Tỷ lệ thời lượng", k, got[k], low, high))
    return got


def validate(plan, g=None):
    """Đối chiếu bản dựng với kịch bản phối, giọng và tỷ lệ đã duyệt."""
    from .story import episode

    require(plan.get("style") == "M" and plan.get("format") == "long", "Không phải tập phối")
    if plan.get("episode"):
        from .longform import validate as episode_validate

        episode_validate(plan, g)
        expected = None
    elif plan.get("preview"):
        from .preview import proof

        expected = episode("M", game=g, proof=proof(plan["code"]))
    else:
        expected = episode("M")
    if expected is not None:
        expected = json.loads(json.dumps(expected))
        keys = ("ply", "move", "kind", "text", "tone", "role", "theme", "art", "root", "comparison", "labels")
        for a, b in zip(plan["scenes"], expected["scenes"], strict=True):
            require(all(a.get(k) == b.get(k) for k in keys), ("Sai lời, mã hoặc nhạc", a.get("ply")))
            if a["text"]:
                require(a.get("preset") == MC, "Sai giọng MC")
    return check_duration(plan)


if __name__ == "__main__":
    import json

    print(json.dumps(check(), ensure_ascii=False, indent=1))
