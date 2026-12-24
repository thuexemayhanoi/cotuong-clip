"""Soạn thế ngẫu nhiên hợp lệ rồi lọc theo đề tài (cờ thế, cờ tàn của Matrix 100).

    python -m klib.compose B03 <giây> [hạt giống]     # ghi out/pool/B03.compose.jsonl, in từng thế tìm được

Thế tìm được là "thế do kênh tự soạn": ghi vào khóa "fen" của hồ sơ tập, đấu lại bằng klib.m100 play.
"""
import json
import random
import sys
import time

from engine import V, board, ff, legal
from .pool import POOL, Quick, scale

PALACE = {"K": [f + r for f in "def" for r in "012"], "A": ["d0", "f0", "e1", "d2", "f2"], "B": ["c0", "g0", "a2", "e2", "i2", "c4", "g4"]}
FILES = "abcdefghi"


def flip_sq(s):
    return s[0] + str(9 - int(s[1]))


def fen_of(pieces, side):
    rows = []
    for y in range(9, -1, -1):
        row, gap = "", 0
        for x in FILES:
            p = pieces.get(x + str(y))
            if p:
                row += (str(gap) if gap else "") + p
                gap = 0
            else:
                gap += 1
        rows.append(row + (str(gap) if gap else ""))
    return "/".join(rows) + f" {side} - - 0 1"


def place(rng, red, black, zones=None):
    """red, black: chuỗi quân (không tính Tướng). zones: {'R': danh sách ô} cho quân đỏ, 'r' cho quân đen."""
    zones = zones or {}
    pieces = {}

    def put(p, squares):
        free = [s for s in squares if s not in pieces]
        if not free:
            return False
        pieces[rng.choice(free)] = p
        return True

    allsq = [f + str(r) for f in FILES for r in range(10)]
    for side, names in ((True, "K" + red), (False, "K" + black)):
        for t in names:
            p = t if side else t.lower()
            z = zones.get(p)
            if z is None:
                z = PALACE.get(t) or ([f + str(r) for f in FILES for r in range(5, 9)] if t == "P" else allsq)
                z = z if side else [flip_sq(s) for s in z] if t in "KABP" else z
            if not put(p, z):
                return None
    return pieces


def valid(fen):
    if ff.validate_fen(fen, V) != 1 or not legal(fen):
        return False
    a = fen.split()
    a[1] = "b" if a[1] == "w" else "w"
    # bên không đi không được đang bị chiếu
    return not ff.gives_check(V, " ".join(a), [])


def area(files, ranks):
    return [f + str(r) for f in files for r in ranks]


def value(line):
    return scale(*line[1:3])


def b03(rng, e):
    red = "R" + rng.choice("NC") + "P" + rng.choice(["AABB", "AAB", "ABB", "AA"])
    black = rng.choice(["AABB", "AAB", "ABB"]) + rng.choice(["R", "RP", "NC", "RN", "RC", "CN"]) + rng.choice(["", "P"])
    pieces = place(rng, red, black, {"P": area("cdefg", (6, 7, 8)), "R": area(FILES, range(4, 10)), "N": area(FILES, range(4, 9)), "C": area(FILES, range(0, 10))})
    if not pieces:
        return None
    fen = fen_of(pieces, "w")
    if not valid(fen) or ff.gives_check(V, fen, []):
        return None
    b = board(fen)
    pawn = [m for m in legal(fen) if b[m[:2]] == "P"]
    if not pawn:
        return None
    top = e.search(fen, 6000, 2)
    if b[top[0][0][:2]] != "P" or value(top[0]) < 500 or len(top) < 2 or value(top[1]) > 160 or b.get(top[0][0][2:], "").lower() in ("r", "n", "c"):
        return None
    top = e.search(fen, 250000, 4)
    if b[top[0][0][:2]] != "P" or value(top[0]) < 500 or value(top[1]) > 120:
        return None
    rook = e.search(fen, 120000, 1, [m for m in legal(fen) if b[m[:2]] == "R"])[0]
    return dict(fen=fen, top=[t[:3] for t in top], line=top[0][3][:10], other=rook[:3], reply=rook[3][:6])


def f01(rng, e):
    """Một Tốt qua sông cùng một quân: đi ngang thắng, tiến thẳng hòa (hoặc ngược lại)."""
    red = rng.choice(["RP", "NP", "CP", "RP", "NP"]) + rng.choice(["AABB", "AA", "AAB", "BB", "A"])
    black = rng.choice(["AABB", "AAB", "ABB", "AA", "BB", "AB", "R", "RA", "RAB", "N", "NAA", "CAA", "NBB"])
    pieces = place(rng, red, black, {"P": area(FILES, (5, 6, 7, 8))})
    if not pieces:
        return None
    fen = fen_of(pieces, "w")
    if not valid(fen) or ff.gives_check(V, fen, []):
        return None
    b = board(fen)
    moves = [m for m in legal(fen) if b[m[:2]] == "P"]
    ahead, across = [m for m in moves if m[1] != m[3]], [m for m in moves if m[1] == m[3]]
    if not ahead or not across or any(b.get(m[2:]) for m in moves):
        return None
    top = e.search(fen, 5000, 2)
    if top[0][0] not in moves or value(top[0]) < 300 or len(top) < 2 or value(top[1]) > 150:
        return None
    top = e.search(fen, 200000, 4)
    if top[0][0] not in moves or value(top[0]) < 350 or value(top[1]) > 120:
        return None
    rest = e.search(fen, 100000, 1, ahead if top[0][0] in across else across)[0]
    return dict(fen=fen, kind="bình" if top[0][0] in across else "tiến", top=[t[:3] for t in top], line=top[0][3][:12], other=rest[:3], reply=rest[3][:6])


TOPICS = {k.upper(): v for k, v in list(globals().items()) if len(k) == 3 and k[1:].isdigit() and callable(v)}

if __name__ == "__main__":
    code, seconds = sys.argv[1], int(sys.argv[2])
    rng = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 7)
    engine = Quick()
    stop, tried, found = time.time() + seconds, 0, 0
    POOL.mkdir(parents=True, exist_ok=True)
    with (POOL / f"{code}.compose.jsonl").open("a") as f:
        while time.time() < stop:
            tried += 1
            hit = TOPICS[code](rng, engine)
            if hit:
                found += 1
                print(json.dumps(hit, ensure_ascii=False), file=f, flush=True)
                print(json.dumps(hit, ensure_ascii=False), flush=True)
    print(code, "thử", tried, "được", found)
