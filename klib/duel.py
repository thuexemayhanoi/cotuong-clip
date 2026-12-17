"""Ba bản thử cùng một thế trận đã khóa bằng kỳ phổ và hai log MultiPV."""

import json
from .arts import match

from . import OUT, save, digest
from .audit import require
from .story import HOME, game_for, deep, segment, screen
from .excerpt import cue
from .editorial import line_checks
from .vo import script, STYLES
from engine import board, legal

TARGET = OUT / "duyet"
# Sau lượt, chuyển quân, vòng nhấn, tiêu đề. Hai nhánh đều xuất phát trước nước thật.
CUT = [
    (39, False, "h6", "Một xe, hai ngòi"),
    (40, True, "i4", "Pháo biên lùi bước"),
    (41, True, "c4", "Tốt làm ngòi"),
    (41, False, "i4 h3", "Chọn pháo nào?"),
    (42, "h3e3 e5e3", "", "Thử pháo phía dưới"),
    (42, True, "g4", "Mượn Tượng Xuyên Cung"),
    (42, False, "g4 e1", "Hai chiếc ngòi"),
    (43, True, "e1 e2", "Thêm quân chắn"),
    (44, True, "e6", "Xe chiếm trung lộ"),
    (44, False, "h0 h3", "Ăn pháo ngay?"),
    (45, "h0h3 e6e5", "", "Thử lấy pháo trước"),
    (45, True, "e6", "Nhất Xa Dẫn Song Lôi"),
    (45, False, "e6 e8", "Vượt xe, chiếu qua sĩ"),
    (46, True, "e6", "Mượn lại ngòi xe"),
    (47, True, "", "Thu pháo cánh"),
    (47, False, "e6", "Dư âm"),
]


def verify_facts(g):
    rows = g["rows"]
    require(
        [r["move"] for r in rows[39:47]] == "i3i4 b4e4 i4e4 g4e2 h6e6 e5e7 e4e7 h0h3".split(),
        "Sai đoạn",
    )
    require([r["ply"] for r in rows[39:47] if r["check"]] == [42, 45], "Sai thời điểm chiếu")
    for n, sq, p, capture in [
        (41, "c4", "P", "n"),
        (42, "g4", "B", "C"),
        (45, "e6", "r", "b"),
        (46, "e6", "r", "C"),
    ]:
        r = rows[n - 1]
        require(
            screen(r["before"], r["move"]) == sq
            and board(r["before"])[sq] == p
            and r["capture"] == capture,
            "Ngòi hoặc đích",
        )
    for n, sq, p in [(42, "e1", "A"), (43, "e2", "B"), (45, "e8", "a"), (47, "e6", "r")]:
        require(board(rows[n - 1]["after"])[sq] == p, "Sai vị trí")
    require("h0h3" in legal(rows[43]["after"]) and rows[46]["capture"] == "c", "Pháo cánh")


def variation(g, n, route, label):
    row = g["rows"][n - 1]
    moves = route.split()
    rec = deep(g, n, moves)
    require(rec["bestmove"] == row["move"], "Thay đổi khuyến nghị")
    root = f = row["before"]
    parts = []
    for m in moves:
        c = cue(f, m, n - 1, label, screen(f, m), "", "variation")
        c.update(root=root, proof=rec["cache_key"])
        parts.append(c)
        f = c["after"]
    # Với Đen đi ở 42, đổi dấu để hai bảng điểm đều nhìn từ Đỏ.
    sign = 1 if row["side"] == "w" else -1
    values = {
        pv["line"][0]: sign * pv["value"]
        for pv in rec["pv"]
        if pv["kind"] == "cp" and not pv["bound"]
    }
    actual, other = values[row["move"]], values[moves[0]]
    depth = {x["depth"] for x in rec["pv"] if x["line"][0] in (row["move"], moves[0])}
    require(depth == {21}, "Độ sâu hai đường đã thay đổi")
    if n == 42:
        require(
            other - actual >= 500 and parts[1]["marks"] == ["e4"] and parts[1]["capture"] == "c",
            "Không đủ bằng chứng bất lợi",
        )
    else:
        require(
            abs(actual - other) <= 15
            and [c["capture"] for c in parts] == ["c", "C"]
            and board(f).get("e7") == "b",
            "Không cùng nhận định",
        )
    back = cue(root, "", n - 1, "So sánh hai ngả", row["move"][:2], "", "return")
    back.update(root=root, comparison=[[row["move"], actual], [moves[0], other]])
    return parts + [back]


def make(style, g=None):
    require(style in STYLES, "Phong cách")
    if g is None:
        g = game_for("rapid/first")
    require(
        digest(OUT / "rapid/first/game.pgn") == digest(HOME / "evidence/first.pgn"), "Kỳ phổ mẫu"
    )
    require(
        digest(OUT / "rapid/first/seal.json") == digest(HOME / "evidence/first.sha256.json"),
        "Biên bản gốc CP13",
    )
    hashes = json.loads((HOME / "evidence/CP14/analysis.sha256.json").read_text())
    require(
        all(digest(OUT / "first-deep" / file) == sha for file, sha in hashes.items()),
        "Sai hồ sơ MultiPV đã biên tập",
    )
    verify_facts(g)
    scenes = []
    for n, motion, marks, label in CUT:
        if isinstance(motion, str):
            scenes.extend(variation(g, n, motion, label))
        else:
            scenes.append(segment(g["rows"][n - 1], label, "", motion, marks))
    for i, (scene, words) in enumerate(zip(scenes, script(style), strict=True)):
        scene.update(words)
        if i in [7, 15]:
            scene["art"] = scene["label"]
            require(
                match(g["rows"], scene["ply"] - 1) == scene["art"]
                and scene["art"] in words["text"],
                "Tên chiêu",
            )
    plan = dict(
        style=style,
        source="rapid/first",
        players=g["players"],
        title="Một xe, hai ngòi",
        brand="Kỳ Đài Phong Vân",
        result=g["result"],
        format="sample",
        scenes=scenes,
    )
    plan["lines"] = line_checks(plan, g, OUT / "first-deep")
    require([x["ply"] for x in plan["lines"]] == [42, 45], "Cần hai biến")
    return plan


def validate(plan, g):
    from .score import DURATIONS

    expected = make(plan["style"], g)
    for key, value in expected.items():
        if key != "scenes":
            require(plan[key] == value, "Sai hồ sơ " + key)
    for c, ref, slot in zip(plan["scenes"], expected["scenes"], DURATIONS, strict=True):
        require(
            all(c[k] == v for k, v in ref.items())
            and all(c.get(k) == ref.get(k) for k in ("art", "comparison", "root", "proof")),
            "Lệch lời hoặc bàn cờ",
        )
        require(
            c["to_frame"] - c["from_frame"] == slot and c["preset"] == STYLES[plan["style"]][1],
            "Nhịp / giọng",
        )


def prepare():
    TARGET.mkdir(parents=True, exist_ok=True)
    for k in STYLES:
        save(TARGET / (k + ".json"), make(k))
        print(k, "OK", flush=True)


if __name__ == "__main__":
    prepare()
