"""Biên tập Kỳ Đài Phong Vân. Khóa lời riêng vào đúng biên bản."""

from pathlib import Path
from collections import defaultdict
import json
from engine import board, legal
from . import OUT, save, digest
from .uci import PIKA_NET
from .audit import audit, require, search_proof
from .excerpt import cue

HOME = Path(__file__).parent


def script(name):
    return (HOME / "scripts" / (name + ".txt")).read_text().splitlines()


def game_for(name):
    folder = OUT / name
    require(
        digest(folder / "game.pgn") == digest(HOME / "evidence" / (folder.name + ".pgn")),
        "Sai biên bản cho kịch bản",
    )
    g = audit(folder)
    require(not any(e["network"] == PIKA_NET for e in g["engines"]), "Chỉ nghiên cứu")
    return g


def screen(fen, m):
    if not m:
        return ""
    g = board(fen)
    if g[m[:2]].lower() != "c" or m[2:] not in g:
        return ""
    dx, dy = ord(m[2]) - ord(m[0]), int(m[3]) - int(m[1])
    length = abs(dx) + abs(dy)
    between = [
        chr(ord(m[0]) + dx * j // length) + str(int(m[1]) + dy * j // length)
        for j in range(1, length)
    ]
    piece = [k for k in between if k in g]
    require(len(piece) == 1, "Ngòi pháo")
    return piece[0]


def segment(r, title, text, motion, marks=""):
    if motion:
        m = r["move"]
        return cue(r["before"], m, r["ply"], title, marks or screen(r["before"], m), text, "main")
    return cue(r["after"], "", r["ply"], title, marks, text, "main")


def deep(g, ply, line):
    folder = OUT / "first-deep"
    record = json.loads((folder / f"{ply:03}.json").read_text())
    r = g["rows"][ply - 1]
    search_proof(record, g["start"], [x["move"] for x in g["rows"][: ply - 1]], r["before"], folder)
    require(
        record["nodes"] > r["search"]["nodes"] and record["pid"] != r["search"]["pid"],
        "Tìm kiếm sâu",
    )
    require(
        any(x["line"][: len(line)] == line for x in record["pv"]) and line[0] != r["move"],
        "Biến ngoài PV",
    )
    return record


def episode(style=None, game=None, proof=None):
    """Tập dài PV01. style="M" dùng lời phối 60/30/10 đã duyệt, cùng ván và cùng mốc.

    game và proof chỉ dùng cho bản xem trước (klib.preview) khi chưa có gói duyệt.
    """
    require(style in (None, "M"), "Phong cách tập dài")
    g = game or game_for("rapid/first")
    prove = proof or deep
    rows = g["rows"]
    require([r["ply"] for r in rows if r["move"] == "g5g0"] == [68, 74, 78, 88], "Bốn lần chiếu")
    for n, count in [
        (68, 1),
        (74, 1),
        (78, 1),
        (88, 1),
        (90, 1),
        (99, 2),
        (178, 2),
        (231, 1),
        (233, 2),
    ]:
        require(rows[n - 1]["check"] and len(legal(rows[n - 1]["after"])) == count, n)
    for n, k in [
        (12, "e3"),
        (17, "e6"),
        (31, "e4"),
        (38, "h3"),
        (41, "c4"),
        (42, "g4"),
        (45, "e6"),
        (46, "e6"),
        (176, "b3"),
    ]:
        r = rows[n - 1]
        require(screen(r["before"], r["move"]) == k, "Ngòi " + str(n))
    require(
        [r["ply"] for r in rows if r["capture"]][-2:] == [91, 176] and len(rows) == 276, "Luật 8"
    )
    narration = defaultdict(list)
    windows = ()
    if style == "M":
        from .mix import narration as mixed, tag

        narration, windows = mixed()
    else:
        for l in script("first") + script("end"):
            i, t = l.split("|")
            narration[int(i)].append((t, None, None))
    branches = {int(l.split("|")[0]): l.split("|")[1:] for l in script("lines")}
    marks = {
        20: "g3 h3",
        22: "d4 e6",
        35: "g4",
        40: "b4 c4 e4 g4 i4",
        42: "g4 e1",
        43: "e2 e1",
        45: "e6 e8",
        47: "h3",
        67: "f0 g5",
        81: "c6",
        89: "f0 g0",
        91: "f0",
        165: "d3 a3",
        168: "b3 a3",
        172: "h3 b3 a3",
        175: "h3 b3 a3",
        178: "d0",
        179: "c0 d0",
        212: "d1 e1 d0",
        230: "f4 g6 f8",
        274: "f0 i0",
    }
    chapters = {
        0: "Bốn lần chiếu",
        1: "Dàn thế",
        12: "Đổi xe",
        20: "Mã qua sông",
        34: "Hai ngòi pháo",
        43: "Mượn xe địch",
        48: "Tốt vượt sông",
        64: "Cửa cung",
        88: "Lần thứ tư",
        92: "Mã đấu pháo",
        121: "Vòng sĩ tượng",
        165: "Tốt làm ngòi",
        176: "Đếm lại từ đầu",
        200: "Tốt nhập cung",
        225: "Mã truy kích",
        235: "Đếm tới một trăm",
        276: "Hòa sau 138 hiệp",
    }
    scenes = []
    for r in [dict(ply=0, after=g["start"])] + rows:
        n = r["ply"]
        title = chapters[max(k for k in chapters if k <= n)]
        if n in branches:
            path, l1, l2, back = branches[n]
            line = path.split()
            proof = prove(g, n, line)
            f = r["before"]
            for m, t in zip(line, [l1, l2], strict=True):
                c = cue(f, m, n - 1, "Nếu đổi nước", screen(f, m), t, "variation")
                c.update(root=r["before"], proof=proof["cache_key"])
                if style:
                    tag(c, n, "A", windows)
                scenes.append(c)
                f = c["after"]
            c = cue(r["before"], "", n - 1, "Trở về ván chính", r["move"][:2], back, "return")
            scores = [
                (p["line"][0], p["value"] * (1 if r["side"] == "w" else -1))
                for p in proof["pv"]
                if not p["bound"] and p["kind"] == "cp"
            ]
            if style:
                # Như bản CP14: chỉ so nước đã đi (Gốc) với nước biến (Biến), bỏ dòng máy không chấm.
                got = dict(scores)
                pairs = [(k, m) for k, m in (("Gốc", r["move"]), ("Biến", line[0])) if m in got]
                c.update(root=c["before"], comparison=[(m, got[m]) for _, m in pairs], labels=[k for k, _ in pairs])
            else:
                c.update(root=c["before"], comparison=scores)
            if style:
                tag(c, n, "A", windows)
            scenes.append(c)
        for j, (t, tone, art) in enumerate(narration[n] or [("", None, None)]):
            c = segment(r, title, t, n and not j, marks.get(n, ""))
            if style:
                tag(c, n, tone or "A", windows, art)
            scenes.append(c)
    plan = dict(
        source="rapid/first",
        players=g["players"],
        title="Bốn lần chiếu",
        scenes=scenes,
        result=g["result"],
        brand="Kỳ Đài Phong Vân",
        format="long",
    )
    if style:
        plan["style"] = style
    return plan


def short(i):
    name, chapter, indices = [
        ("control", "Một tốt, hai ngòi", [22, 22, 23, 24, 25, 26, 27, 27, 27]),
        ("rapid/first", "Lần chiếu thứ tư", [84, 85, 86, 87, 88, 89, 90, 91, 91]),
        ("rapid/return", "Đổi cả xe lẫn pháo", [31, 32, 33, 34, 35, 36, 37, 37, 37]),
        ("masters", "Tướng làm ngòi", [282, 283, 284, 285, 286, 287, 288, 288, 288]),
    ][i - 1]
    if i == 1:
        chapter = "Một ngòi, hai đòn"
    g = game_for(name)
    if i == 4:
        r = g["rows"]
        require(len(r) == 288 and r[-1]["check"] and not legal(r[-1]["after"]), "Chiếu bí")
        require(
            screen(r[285]["before"], "f0f2") == "f1"
            and legal(r[283]["after"]) == ["b2f2"]
            and legal(r[285]["after"]) == ["f1f0"],
            "Tướng làm ngòi",
        )
    texts = [x.split("|")[1] for x in script("shorts") if x.startswith(str(i) + "|")]
    marks = [
        ["e2 h6", "g6", "e3 e7", "g6", "e7 g6", "e8 e7", "g6", "g6", "g6"],
        ["g5 g0", "", "", "g5", "", "", "f0", "", "f0"],
        ["h6 h4", "h5", "h5", "", "g2", "g2", "", "h0", "h0"],
        ["f1 f0 b9", "f0", "f1", "f0 f1 f2", "f1", "f2 f4", "f4", "e0 e8 f4", "f4"],
    ][i - 1]
    scenes = [
        segment(g["rows"][n - 1], chapter, t, j and n != indices[j - 1], k)
        for j, (n, t, k) in enumerate(zip(indices, texts, marks, strict=True))
    ]
    return dict(
        source=name,
        players=g["players"],
        title=chapter,
        scenes=scenes,
        result=g["result"],
        brand="Kỳ Đài Phong Vân",
        format="short",
    )


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["M"]:
        # Bản phối 60/30/10 dùng tên riêng, không đè PV01 đã nghiệm thu.
        save(OUT / "PV01M.json", episode("M"))
        sys.exit()
    save(OUT / "PV01.json", episode())
    for i in (1, 2, 3, 4):
        save(OUT / f"S0{i}.json", short(i))
