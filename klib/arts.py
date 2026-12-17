"""Đối chiếu điều kiện trên lịch sử đã kiểm, không đánh giá hay thay đổi nước đi."""

import csv, json
from functools import lru_cache
from engine import board, legal, load, ff, V, up
from . import digest
from .audit import require
from .story import screen, HOME
from .vo import SCRIPTS


@lru_cache(maxsize=1)
def library():
    items = {}
    for ln in (SCRIPTS / "arts.txt").read_text().splitlines():
        name, conditions, caption = ln.split("|")
        flags = frozenset(conditions.split())
        require(
            len(flags) >= 2
            and flags not in (x[0] for x in items.values())
            and name not in items
            and caption,
            "Trùng hoặc thiếu chiêu " + name,
        )
        items[name] = (flags, caption)
    return items


def rays(position, red):
    """Liệt kê xe, pháo cùng hàng hoặc cột với tướng đối thủ, kèm các ô ở giữa."""
    king = next(s for s, p in position.items() if p == ("k" if red else "K"))
    for sq, p in position.items():
        if p.isupper() != red or p.lower() not in ("r", "c"):
            continue
        if sq[0] == king[0]:
            line = [
                sq[0] + str(k)
                for k in range(min(int(sq[1]), int(king[1])) + 1, max(int(sq[1]), int(king[1])))
            ]
        elif sq[1] == king[1]:
            line = [
                chr(k) + sq[1]
                for k in range(min(ord(sq[0]), ord(king[0])) + 1, max(ord(sq[0]), ord(king[0])))
            ]
        else:
            continue
        yield sq, line, [s for s in line if s in position]


def features(rows, i):
    """Ô đích tính từ phía người đi. Chỉ gắn mác chuỗi nếu các lượt kế tiếp thực sự xảy ra."""
    r = rows[i]
    f, m = r["before"], r["move"]
    b = board(f)
    src, dst = m[:2], m[2:]
    p = b[src]
    red = p.isupper()
    rank = lambda s: int(s[1]) if red else 9 - int(s[1])
    x, y = dst[0], rank(dst)
    dx, dy = abs(ord(src[0]) - ord(x)), y - rank(src)
    flags = {p.lower(), "up" if dy > 0 else "down" if dy < 0 else "across"}
    if y >= 5:
        flags.add("far")
    if y == 9:
        flags.add("base")
    if y == 0:
        flags.add("home")
    if y >= 7 and x in "def":
        flags.add("palace")
    if x == "e":
        flags.add("center")
    if x in "ai":
        flags.add("edge")
    if dx + abs(dy) >= 5:
        flags.add("long")
    if rank(src) < 5 <= y:
        flags.add("cross")
    if rank(src) >= 5 > y:
        flags.add("back")
    if rank(src) == 0:
        flags.add("fromhome")
    if len(b) <= 10:
        flags.add("late")
    prev = rows[i - 1] if i else None
    nxt = rows[i + 1] if i + 1 < len(rows) else None
    if prev and prev["check"]:
        flags.add("evade")
        if len(legal(f)) == 1:
            flags.add("forced")
        if p.lower() != "k":
            for sq, _, occupied in rays(b, not red):
                if b[sq].lower() == "c" and len(occupied) == 1 and src not in occupied:
                    if any(
                        s == sq and len(inside) == 2 and dst in inside
                        for s, _, inside in rays(board(r["after"]), not red)
                    ):
                        flags.add("second")
        if nxt and nxt["move"][2:] == dst and board(r["after"])[nxt["move"][:2]].lower() == "c":
            flags.add("lostToCannon")
    cap = b.get(dst)
    if cap:
        flags.update(("take", "x" + cap.lower()))
        if prev and prev["capture"] and prev["move"][2:] == dst:
            flags.add("retake")
        if nxt and nxt["move"][2:] == dst:
            flags.add("taken")
        if not any(v[2:] == dst for v in legal(r["after"])):
            flags.add("safe")
        s = screen(f, m)
        if s:
            via = b[s]
            flags.update(("via" + via.lower(), "own" if via.isupper() == red else "enemy"))
            if nxt and nxt["move"][2:] == dst and screen(nxt["before"], nxt["move"]) == s:
                flags.add("shared")
    else:
        flags.add("quiet")
    if r["check"]:
        flags.add("check")
        flags.add("reply" + str(len(legal(r["after"]))))
        after = board(r["after"])
        for sq, line, inside in rays(after, red):
            if sq == dst:
                continue
            if after[sq].lower() == "r" and not inside and src in line:
                flags.add("openRook")
            if after[sq].lower() == "c" and len(inside) == 1:
                if src in line and dst not in line:
                    flags.add("openCannon")
                if src not in line and inside == [dst]:
                    flags.add("newScreen")
        if (
            nxt
            and nxt["move"][2:] == dst
            and after[nxt["move"][:2]].lower() == "k"
            and i + 2 < len(rows)
        ):
            third = rows[i + 2]
            if third["check"] and board(third["before"])[third["move"][:2]].lower() == "r":
                flags.add("kingThenRook")
        if prev and i >= 2 and rows[i - 2]["check"]:
            flags.add("repeat")
            if rows[i - 2]["move"][2:] == src:
                flags.add("follow")
    return flags


def match(rows, i, used=()):
    flags = features(rows, i)
    choices = [k for k, (needs, _) in library().items() if k not in used and needs <= flags]
    return max(choices, key=lambda k: len(library()[k][0]), default=None)


def replay(name):
    path = HOME / "evidence" / (name + ".pgn")
    require(
        digest(path) == json.loads(path.with_suffix(".sha256.json").read_text())["game.pgn"],
        "Sai PGN " + name,
    )
    _, moves, fens = load(path)
    return [
        dict(
            before=f,
            after=fens[i + 1],
            move=m,
            ply=i + 1,
            side=f.split()[1],
            capture=board(f).get(m[2:]),
            check=ff.gives_check(V, f, [up(m)]),
        )
        for i, (f, m) in enumerate(zip(fens, moves))
    ]


def witnesses():
    found = {}
    for game in ("first", "return", "masters"):
        rows = replay(game)
        for i, r in enumerate(rows):
            flags = features(rows, i)
            for k, (needs, _) in library().items():
                if needs <= flags:
                    found.setdefault(k, (game, i + 1, r["move"], r["before"]))
    return found


def export(path):
    examples = witnesses()
    require(len(examples) == len(library()) >= 100, sorted(set(library()) - examples.keys()))
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["Chiêu", "Căn cứ", "Điều kiện đồng thời", "PGN", "Lượt", "ICCS", "FEN trước"])
        for k, (needs, desc) in library().items():
            w.writerow([k, desc, " ".join(sorted(needs)), *examples[k]])
