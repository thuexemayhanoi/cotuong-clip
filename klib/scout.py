"""Tìm thế trong kho ván nháp (klib.pool) khớp đề tài một tập của Matrix 100.

    python -m klib.scout D01 [tối đa]      # in các thế ứng viên, xếp theo độ rõ của đề tài

Kết quả chỉ là gợi ý ở mức tính nông; thế được chọn phải đo lại bằng klib.longform deep/survey trên ván chính.
"""
import json
import sys
from collections import Counter

from engine import START, board, ff, legal, step, up, V
from .pool import POOL, Quick, scale

HEAVY = "RNC"


def games():
    for path in sorted(p for p in POOL.glob("*.jsonl") if ".compose" not in p.name):
        for line in path.read_text().splitlines():
            yield json.loads(line)


def positions(g):
    fen = START
    for n, m in enumerate(g["moves"]):
        yield n, fen, m, g["evals"][n][0]
        fen = step(fen, m)


def mine(piece, side):
    return piece.isupper() == (side == "w")


def side_of(fen):
    return fen.split()[1]


def flip(fen):
    a = fen.split()
    a[1] = "b" if a[1] == "w" else "w"
    return " ".join(a)


def checked(fen):
    """Bên đi đang bị chiếu."""
    return ff.gives_check(V, fen, [])


def count(fen, side, kinds):
    return sum(mine(p, side) and p.upper() in kinds for p in board(fen).values())


def crossed(sq, side):
    return int(sq[1]) >= 5 if side == "w" else int(sq[1]) <= 4


def d01(e):
    """Ăn Xe được nhưng thua vì bỏ qua đòn dọa; có nước phòng giữ được thế."""
    for g in games():
        for n, fen, m, v in positions(g):
            s = side_of(fen)
            if not 20 <= n <= 120 or checked(fen):
                continue
            grab = [x for x in legal(fen) if board(fen).get(x[2:], ".").upper() == "R"]
            mover = v if s == "w" else -v
            if not grab or m in grab or not -60 <= mover <= 350:
                continue
            bad = e.search(fen, 60000, len(grab), grab)
            if not bad or scale(*bad[0][1:3]) > mover - 450:
                continue
            threat = e.search(flip(fen), 60000, 1) if not checked(flip(fen)) else None
            good = e.search(fen, 200000, 4)
            yield (scale(*good[0][1:3]) - scale(*bad[0][1:3]), g["id"], n, s, "ăn", grab, bad[0][1:3], bad[0][3][:8],
                   "tốt", [(x[0], x[1], x[2]) for x in good], "dọa", threat and (threat[0][1:3], threat[0][3][:5]))


def f01(e):
    """Một Tốt đã qua sông: tiến và bình chênh nhau rõ."""
    for g in games():
        last = -9
        for n, fen, m, v in positions(g):
            s = side_of(fen)
            pawns = [q for q, p in board(fen).items() if p.upper() == "P" and mine(p, s)]
            if n - last < 8 or len(pawns) != 1 or not crossed(pawns[0], s) or checked(fen) or sum(count(fen, x, HEAVY) for x in "wb") > 4:
                continue
            q = pawns[0]
            opts = [x for x in legal(fen) if x[:2] == q]
            ahead = [x for x in opts if x[1] != x[3]]
            across = [x for x in opts if x[1] == x[3]]
            if not ahead or not across:
                continue
            a = e.search(fen, 20000, 1, ahead)[0]
            b = e.search(fen, 20000, len(across), across)[0]
            best = e.search(fen, 60000, 3)
            d = scale(*b[1:3]) - scale(*a[1:3])
            top = scale(*best[0][1:3])
            if abs(d) >= 120 and best[0][0] in ahead + across and top >= 60:
                last = n
                yield (min(abs(d), 3000) - min(top, 800) * .1, g["id"], n, s, fen, "tiến", a[:3], "bình", b[:3], [(x[0], x[1], x[2]) for x in best])


def e01(e):
    """Đổi một Xe lấy Pháo và Mã trong một chuỗi bắt quân ngắn."""
    for g in games():
        caps = [(n, side_of(f), board(f).get(m[2:])) for n, f, m, _ in positions(g) if board(f).get(m[2:])]
        for i in range(len(caps)):
            for j in range(i + 2, min(i + 4, len(caps) + 1)):
                win = caps[i:j]
                if win[-1][0] - win[0][0] > 6:
                    continue
                lost = {x: Counter(p.upper() for _, s, p in win if s != x) for x in "wb"}
                for x, y in ("wb", "bw"):
                    if lost[x] == Counter("R") and lost[y] == Counter("NC"):
                        yield (-(win[-1][0]), g["id"], win[0][0], "bên phế Xe", x, win, [g["evals"][k][0] for k in (win[0][0], min(win[-1][0] + 2, len(g["evals"]) - 1))], g["evals"][-1][0], len(g["moves"]))


def a02(e):
    """Hai Xe cùng dồn một cánh bên đất địch, bên kia còn Xe để giữ."""
    for g in games():
        last = -99
        for n, fen, m, v in positions(g):
            s = side_of(fen)
            b = board(fen)
            rooks = [q for q, p in b.items() if p.upper() == "R" and mine(p, s)]
            if n - last < 20 or len(rooks) != 2 or not all(crossed(q, s) for q in rooks) or count(fen, "b" if s == "w" else "w", "R") < 1:
                continue
            files = [ord(q[0]) - 97 for q in rooks]
            if not (max(files) <= 3 or min(files) >= 5) or not 24 <= n <= 90:
                continue
            mover = v if s == "w" else -v
            if 60 <= mover <= 500:
                last = n
                yield (300 - abs(mover - 220), g["id"], n, s, rooks, mover, m, fen, len(g["moves"]), g["evals"][-1][0])


def b03(e):
    """Ba quân công quanh cung gồm một Tốt: Tốt đi trước thì thắng thế, Xe đi trước thì hụt."""
    for g in games():
        last = -99
        for n, fen, m, v in positions(g):
            s = side_of(fen)
            b = board(fen)
            mover = v if s == "w" else -v
            if n - last < 10 or mover < 220 or b[m[:2]].upper() != "P" or not crossed(m[:2], s) or checked(fen):
                continue
            near = [p.upper() for q, p in b.items() if mine(p, s) and p.upper() in "RNCP" and crossed(q, s)]
            if len(near) < 3 or "R" not in near:
                continue
            top = e.search(fen, 150000, 4)
            rook = [x for x in legal(fen) if b[x[:2]].upper() == "R"]
            r = e.search(fen, 100000, 1, rook)
            if b[top[0][0][:2]].upper() != "P" or not r or scale(*top[0][1:3]) - scale(*r[0][1:3]) < 200:
                continue
            last = n
            yield (min(scale(*top[0][1:3]), 1500) - scale(*r[0][1:3]) - 100 * abs(len(near) - 3), g["id"], n, s, "".join(sorted(near)), fen,
                   [(x[0], x[1], x[2]) for x in top], "xe trước", r[0][:3], len(g["moves"]) - n)


TOPICS = {k.upper(): v for k, v in list(globals().items()) if len(k) == 3 and k[1:].isdigit() and callable(v)}

if __name__ == "__main__":
    engine = Quick()
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    found = sorted(TOPICS[sys.argv[1]](engine), key=lambda x: -x[0])
    print(sys.argv[1], len(found), "thế")
    for x in found[:limit]:
        print(*x)
    engine.close()
