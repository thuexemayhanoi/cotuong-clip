"""Tìm cặp thế cho các tập so hai thế (khóa "more" trong hồ sơ): hai thế chỉ khác đúng một chi tiết mà kết cục khác hẳn.

    python -m klib.pairs B07,F05,F07,F08,B15 <số thế thử> [hạt giống]     # ghi out/pool/<MÃ>.pairs.jsonl

B07: dịch một Tốt sang lộ bên cạnh. F05: Tốt lệch một hàng. F08: hai Tốt đứng sát hay tách. F07: một Xe gặp đủ
Sĩ Tượng, bày kín hay hở. B15: cùng bàn cờ, đổi bên đi trước. Thế đều do kênh tự soạn, đấu lại bằng klib.m100 play.
"""
import json
import random
import sys

from engine import board
from .compose import PALACE, area, fen_of, flip_sq, place, valid
from .mutate import FILES, checks, pool_fens, source, table
from .pool import POOL, Quick
from .rollout import rollout

DEFENCE = ["AA", "BB", "AAB", "ABB", "AABB", "AB", "N", "NA", "C", "CA"]


def moved(fen, a, z):
    b = board(fen)
    b[z] = b.pop(a)
    return fen_of(b, fen.split()[1])


def pawns(b, red=None):
    return [q for q, p in b.items() if p.upper() == "P" and (red is None or p.isupper() == red)]


def b07(rng, pool):
    fen = source(rng, pool)
    b = board(fen)
    q = rng.choice(pawns(b) or [None])
    if q is None:
        return None
    z = chr(ord(q[0]) + rng.choice((-1, 1))) + q[1]
    home = (int(q[1]) <= 4) == b[q].isupper()  # chưa qua sông thì Tốt chỉ đứng được ở lộ gốc
    return None if z[0] not in FILES or z in b or home else (fen, moved(fen, q, z))


def f05(rng, pool):
    pieces = place(rng, rng.choice(["NP", "CPAA", "RP", "NPA", "PP", "CPA", "PA"]), rng.choice(DEFENCE + ["A", "B", "P"]), {"P": area(FILES, (6, 7, 8))})
    if not pieces:
        return None
    fen = fen_of(pieces, "w")
    q = rng.choice(pawns(pieces, True))
    z = q[0] + str(int(q[1]) + 1)
    return None if z in pieces else (fen, moved(fen, q, z))


def f08(rng, pool):
    pieces = place(rng, "PP" + rng.choice(["", "A", "AA", "N", "C", "AABB", "BB"]), rng.choice(DEFENCE + ["A", "B"]), {"P": area(FILES, (5, 6, 7))})
    if not pieces:
        return None
    x, y = pawns(pieces, True)
    if not (x[1] == y[1] and abs(ord(x[0]) - ord(y[0])) == 1):
        z = rng.choice([chr(ord(x[0]) + d) + x[1] for d in (-1, 1) if chr(ord(x[0]) + d) in FILES])
        if z in pieces:
            return None
        pieces[z] = pieces.pop(y)
        y = z
    far = rng.choice(FILES) + y[1]
    if far in pieces or abs(ord(far[0]) - ord(x[0])) < 3:
        return None
    fen = fen_of(pieces, "w")
    return fen, moved(fen, y, far)


def f07(rng, pool):
    red = "R" + rng.choice(["AA", "BB", "AABB", "A", ""])
    a = place(rng, red, "AABB")
    if not a:
        return None
    b = {q: p for q, p in a.items() if p.isupper()}
    for p in "kaabb":
        free = [flip_sq(s) for s in PALACE[p.upper()] if flip_sq(s) not in b]
        b[rng.choice(free)] = p
    return fen_of(a, "w"), fen_of(b, "w")


def b15(rng, pool):
    fen = source(rng, pool)
    return fen, fen.replace(" w ", " b ")


def judge(code, A, B, x, y):
    """x, y: bảng điểm hai thế (điểm của bên đi)."""
    if len(x) < 2 or len(y) < 2 or max(abs(x[0][1]), abs(y[0][1])) > 20000:
        return None
    if code == "b07":
        same = next((v[1] for v in y if v[0] == x[0][0]), -999)
        ok = x[0][1] >= 300 and x[1][1] <= x[0][1] - 200 and y[0][0] != x[0][0] and y[0][1] >= 250 and same <= y[0][1] - 250
        ok = ok and not any(board(f).get(v[0][0][2:], "p") in "rnc" for f, v in ((A, x), (B, y)))  # nước giải không phải ăn quân lớn treo sẵn
    elif code == "b15":
        ok = x[0][1] >= 350 and y[0][1] >= 350 and not board(A).get(x[0][0][2:]) and not board(B).get(y[0][0][2:])
    else:
        ok = x[0][1] >= 300 and abs(y[0][1]) <= 45
        if not ok and abs(x[0][1]) <= 45 and y[0][1] >= 300 and code != "f05":
            return B, A
    return (A, B) if ok else None


def hunt(code, limit, seed, want=6):
    make, rng, e, pool = globals()[code], random.Random(seed * 131 + sum(map(ord, code))), Quick(64), pool_fens() if code[0] == "b" else None
    tried = found = 0
    with (POOL / f"{code.upper()}.pairs.jsonl").open("a") as out:
        while tried < limit and found < want:
            try:
                pair = make(rng, pool)
            except (ValueError, IndexError, StopIteration):
                continue
            if not pair or not all(map(valid, pair)) or (code == "b15" and checks_side(pair[0])):
                continue
            tried += 1
            if not judge(code, *pair, *(table(e, f, 6000, 6) for f in pair)):
                continue
            pair = judge(code, *pair, *(table(e, f, 150000, 8) for f in pair))
            if not pair:
                continue
            best = [table(e, f, 100000, 3) for f in pair]
            ends = [rollout(e, f, 25000, 130) for f in pair]
            row = dict(fens=pair, best=[[(x[0], x[1], x[2][:6]) for x in t] for t in best], ends=ends)
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
            found += 1
            print(code.upper(), ends, [[(x[0], x[1]) for x in t[:2]] for t in best], *pair, sep=" | ", flush=True)
    print(code.upper(), "thử", tried, "được", found, flush=True)
    e.close()


def checks_side(fen):
    from engine import V, ff

    return ff.gives_check(V, fen, []) or ff.gives_check(V, fen.replace(" w ", " b "), [])


if __name__ == "__main__":
    for c in sys.argv[1].lower().split(","):
        hunt(c, int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1)
