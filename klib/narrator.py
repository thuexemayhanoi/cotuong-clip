"""Dựng lời cho một tập Matrix đã duyệt. Không gửi chỉ thị chơi cho engine."""

from engine import board, legal
from . import OUT
from .arts import match, library
from .audit import require
from .editorial import line_checks
from .story import screen, segment
from .excerpt import cue
from .studio import note
from .vo import STYLES

OPEN = {
    "A": "Vén rèm kỳ đài. {0} gặp {1}. Ai sẽ tìm thấy kẽ hở?",
    "B": "Trống đã điểm! {0} đối đầu {1}. Ai sẽ bẻ được thế trận?",
    "C": "Mây cuộn trên kỳ đài. {0} gặp {1}. Cán cân sẽ nghiêng về đâu?",
}
ENTRY = {
    "A": [
        "Chư vị nhìn kỹ",
        "Một nét kiếm",
        "Kiếm khí dâng",
        "Đường kiếm đổi chiều",
        "Chờ đúng một nhịp",
    ],
    "B": ["Nghe trống nổi", "Đòn đã tới", "Tới lượt ra đòn", "Chớ chớp mắt", "Ngay lúc này"],
    "C": [
        "Lôi đài chuyển sắc",
        "Gió dậy dưới cờ",
        "Một tiếng ngân",
        "Mây rẽ hai miền",
        "Dưới cờ phong thần",
    ],
}
LINKS = {
    "A": [
        "Khẽ xoay thế kiếm",
        "Thêm một nét vào thế trận",
        "Một nhịp thăm dò",
        "Trên bàn cờ lặng gió",
        "Một bước giữa hai bờ",
    ],
    "B": [
        "Vào thế",
        "Bám sát nhịp trống",
        "Gió nổi trên kỳ đài",
        "Đổi nhịp giao tranh",
        "Tiếp tục bám bàn",
    ],
    "C": [
        "Dưới bóng tinh kỳ",
        "Trong màn mây mỏng",
        "Giữa hai đạo quân",
        "Theo tiếng chiêng đồng",
        "Bên dòng nước chia đôi trận địa",
    ],
}
PIECES = dict(r="xe", n="mã", c="pháo", k="tướng", a="sĩ", b="tượng", p="tốt")
RESULT = {"1-0": "Đỏ thắng.", "0-1": "Đen thắng.", "1/2-1/2": "Hai bên hòa cờ."}


def fact(r):
    f, m = r["before"], r["move"]
    b = board(f)
    p = b[m[:2]]
    cap = r["capture"]
    replies = legal(r["after"])
    if not replies:
        return (
            "Chiếu bí, không còn cách gỡ."
            if r["check"]
            else "Không bị chiếu nhưng đã hết nước đi, bên tới lượt thua."
        )
    via = screen(f, m)
    if via:
        team = "nhà" if b[via].isupper() == p.isupper() else "địch"
        why = f"Pháo nhờ {PIECES[b[via].lower()]} {team} làm ngòi để bắt {PIECES[cap.lower()]}."
    elif cap:
        why = f"{PIECES[p.lower()].capitalize()} bắt {PIECES[cap.lower()]}."
    else:
        why = note(f, m) + "."
    if r["check"]:
        return why + (
            " Chỉ một cách giải chiếu."
            if len(replies) == 1
            else f" Có {len(replies)} nước đỡ chiếu."
        )
    if cap:
        retakes = sum(x[2:] == m[2:] for x in replies)
        return why + (
            f" Có {retakes} cách ăn trả tại chỗ." if retakes else " Chưa thể ăn trả ngay tại chỗ."
        )
    return why


def chapter(r):
    if len(board(r["after"])) <= 10:
        return "Tàn cuộc"
    return "Bố trận" if r["ply"] <= 18 else "Giao phong"


def branch(c, proof):
    played = proof["played"]
    alt, reply = proof["alternative"]
    if c["kind"] == "return":
        cp = proof["cp_for_side"]
        score = None
        if played in cp and alt in cp:
            sign = 1 if c["before"].split()[1] == "w" else -1
            score = [[m, sign * cp[m]] for m in (played, alt)]
            diff = cp[played] - cp[alt]
            msg = (
                "Máy chấm hai đường bằng điểm."
                if not diff
                else ("Máy chấm nước thật cao hơn" if diff > 0 else "Máy chấm biến vừa xem cao hơn")
                + f" {abs(diff)} điểm."
            )
        else:
            msg = "Trở về thế gốc, xem lựa chọn trên bàn."
        return msg, score
    m = c["move"]
    move = note(c["before"], m).lower()
    if c["before"] == c["root"]:
        require(m == alt, "Nước rẽ")
        return "Tạm dừng. Nếu đi " + move + " thì sao?", None
    require(m == reply, "Nước đáp")
    return "Trong biến này, máy tính đến " + move + ".", None


def direct(plan, g, style, folder):
    """Tạo lại từ các lượt chính và hai nước đầu của từng PV độc lập."""
    require(style in STYLES and (OUT / folder).resolve().is_relative_to(OUT.resolve()), "Chỉ đạo")
    rows = g["rows"]
    short = plan["format"] == "short"
    lines = line_checks(plan, g, OUT / folder)
    require(short or lines, "Thiếu biến đã kiểm")
    require(all(len(x["alternative"]) == 2 for x in lines), "Mỗi biến phải đúng hai lượt")
    proofs = {x["ply"]: x for x in lines}
    base = [c for c in plan["scenes"] if c["kind"] != "main" or c["move"]]
    main = [c for c in base if c["kind"] == "main"]
    first, last = main[0]["ply"], main[-1]["ply"]
    require(short or (first == 1 and last == len(rows)), "Thiếu đầu hoặc cuối ván")
    candidates = []
    for c in main:
        n = c["ply"]
        if c["capture"] or c["check"] or (n > 1 and rows[n - 2]["check"]):
            # Không gọi chiêu dựa vào một nước đáp nằm ngoài đoạn phim.
            art = match(rows[:last], n - 1)
            if art:
                weight = (
                    10 * (not legal(c["after"]))
                    + 4 * (n in proofs)
                    + 2 * c["check"]
                    + bool(c["capture"])
                )
                candidates.append((weight, n, art))
    accents = {}
    for _, n, art in sorted(candidates, reverse=True):
        if art not in accents.values() and all(abs(prev - n) >= 5 for prev in accents):
            accents[n] = art
        if len(accents) >= (1 if short else 12):
            break
    intro = cue(
        rows[first - 1]["before"],
        "",
        first - 1,
        "Khai đài",
        "",
        OPEN[style].format(*g["players"]),
        "main",
    )
    intro["role"] = "story"
    out = [intro]
    said = {intro["text"]}
    link = accent = branch_index = 0
    seen_chapters = set()
    for source in base:
        c = {
            k: source[k]
            for k in (
                "kind",
                "ply",
                "move",
                "before",
                "after",
                "capture",
                "check",
                "marks",
                "label",
            )
        }
        n, m = c["ply"], c["move"]
        role = "analysis"
        if c["kind"] != "main":
            c["root"] = c["before"] if not m else source["root"]
            if m:
                c["proof"] = source["proof"]
            words, scores = branch(c, proofs[n + 1])
            if m and c["before"] == c["root"]:
                branch_index += 1
                role = "story"
                # Lời dẫn chỉ đặt câu hỏi về nước thật sự có trong PV.
                prompt = [
                    "Dừng một nhịp. Thử",
                    "Có một lối rẽ. Nếu",
                    "Đứng ở đây, liệu",
                    "Đổi đường kiếm. Nếu",
                    "Nhìn bên kia bàn. Thử",
                    "Một ngả khác. Nếu",
                    "Khoan hạ quân. Thử",
                    "Chư vị tính xem. Nếu",
                    "Còn đường này. Thử",
                    "Giữa hai ngả. Nếu",
                    "Chậm một nhịp. Thử",
                    "Có thể đổi sang",
                ][(branch_index - 1) % 12]
                words = (
                    prompt
                    + " "
                    + note(c["before"], m).lower()
                    + (" thì sao?" if prompt.endswith("Nếu") else " được chăng?")
                )
            if scores:
                c["comparison"] = scores
        else:
            r = rows[n - 1]
            c["label"] = chapter(r)
            move = note(c["before"], m).lower()
            who = g["players"][int(r["side"] == "b")]
            if n in accents:
                role = "climax"
                c["art"] = accents[n]
                lead = ENTRY[style][accent] if accent < len(ENTRY[style]) else who
                words = lead + "! " + c["art"] + "!"
                accent += 1
            elif r["check"] or r["capture"] or (n > 1 and rows[n - 2]["check"]):
                words = fact(r)
            elif c["label"] not in seen_chapters:
                seen_chapters.add(c["label"])
                role = "story"
                prefix = {
                    "Bố trận": "Hai bên mở thế",
                    "Giao phong": "Sang trung cuộc",
                    "Tàn cuộc": f"Trên bàn còn {len(board(c['after']))} quân",
                }[c["label"]]
                words = f"{prefix}. {who} chọn {move}."
            elif (n - first) % 3 == 0:
                role = "story"
                lead = LINKS[style][link] if link < len(LINKS[style]) else who
                words = f"{lead}, {move}."
                link += 1
            else:
                words = f"{who} đi {move}."
        if words in said:
            if c["kind"] == "main":
                words = f"{who}, {move}."
                if words in said:
                    words = ""
            else:
                words = f"Lượt {n + 1}. " + words
        c.update(text=words, role=role)
        said.add(words)
        out.append(c)
        if c.get("art"):
            # Dừng trên đúng thế sau nước thật, không đẩy thêm một lượt.
            desc = library()[c["art"]][1]
            hold = segment(rows[n - 1], "Giải chiêu", desc, False, m[2:])
            hold["role"] = "analysis"
            out.append(hold)
    if not short:
        checks = sum(int(r["check"]) for r in rows)
        captures = sum(bool(r["capture"]) for r in rows)
        comparisons = [
            (abs(a[1] - b[1]), c["ply"] + 1)
            for c in out
            if c.get("comparison")
            for a, b in [c["comparison"]]
        ]
        if comparisons:
            gap, ply = max(comparisons)
            recap = segment(
                rows[last - 1],
                "Nhìn lại",
                f"Trong các cặp đã chấm điểm, chênh lệch lớn nhất là {gap} điểm trước lượt {ply}.",
                False,
            )
            recap["role"] = "analysis"
            out.append(recap)
        end = segment(
            rows[last - 1],
            "Kết cuộc",
            f"{RESULT[g['result']]} Qua {last} lượt, có {checks} lần chiếu và {captures} lần bắt quân.",
            False,
        )
        end["role"] = "analysis"
        out.append(end)
    plan.update(style=style, proof_folder=folder, lines=lines, scenes=out)


def validate(plan, g):
    expected = plan.copy()
    direct(expected, g, plan["style"], plan["proof_folder"])
    require(plan["lines"] == expected["lines"], "Đổi biến")
    for a, b in zip(plan["scenes"], expected["scenes"], strict=True):
        require(
            all(a[k] == v for k, v in b.items())
            and all(a.get(k) == b.get(k) for k in ("comparison", "art", "root")),
            "Sai lời, chiêu hoặc điểm",
        )
        if a["text"]:
            require(a["preset"] == STYLES[plan["style"]][1], "Sai giọng")
