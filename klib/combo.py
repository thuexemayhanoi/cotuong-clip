"""Tìm đòn phối hợp trong kho ván nháp (giữ nguyên thế hoặc bớt/dời vài quân), kể cả đòn dẫn tới chiếu bí.

    python -m klib.combo E05,E07,B09 <số thế có nước hợp đề tài> [hạt giống] [số kết quả] [few]   # ghi out/pool/<MÃ>.combo.jsonl

Khác klib.mutate: lọc tĩnh trước để chỉ hỏi máy ở thế CÓ SẴN nước đúng đề tài, và nhận cả thế thắng nhanh.
Thế ngắn thì ghép nhiều thế trong một tập bằng khóa "more".
"""
import json
import random
import sys

from engine import board, legal, step
from .compose import fen_of, valid
from .mutate import FILES, VAL, between, checks, king, pool_fens, source, squares, table, takers
from .pool import POOL, Quick
from .rollout import rollout


def poor(b, m):
    """Nước dâng quân: quân đi đáng giá hơn hẳn quân bị ăn."""
    return VAL[b[m[:2]].upper()] - VAL.get(b.get(m[2:], ".").upper(), 0) >= 2


def e03(b, f, m):
    return b[m[:2]] == "R" and b.get(m[2:]) == "a" and takers(f, m)


def e05(b, f, m):
    return b[m[:2]] == "C" and poor(b, m) and any(b.get(x[:2]) == "b" for x in takers(f, m))


def e07(b, f, m):
    return b[m[:2]] == "N" and poor(b, m) and takers(f, m) and any(b.get(x + r) == "C" for x in FILES for r in "9")


def e09(b, f, m):
    if not checks(f, m):
        return False
    g = step(f, m)
    r = legal(g)
    return 0 < len(r) <= 2 and all(board(g).get(x[:2]) == "a" for x in r)


def b09(b, f, m):
    if not checks(f, m):
        return False
    g = step(f, m)
    c = board(g)
    r, k = legal(g), king(b, "k")
    for q in [q for q, p in c.items() if p == "C" and (q[0] == k[0] or q[1] == k[1])]:
        line = between(q, k)
        if not any(z in c for z in line) and 0 < len(r) <= 2 and all(x[2:] in line for x in r):
            return True
    return False


def e08(b, f, m):
    return list(b.values()).count("R") == 2 and b[m[:2]] == "R" and checks(f, m) and not poor_take(f, m)


def poor_take(f, m):
    return bool(takers(f, m))


def b11(b, f, m):
    return not checks(f, m) and not b.get(m[2:]) and b[m[:2]] != "K"


def b06(b, f, m):
    return b[m[:2]] != "N"


def att(b, q, z):
    """Quân ở q đánh được ô z, chưa xét chiếu và lộ mặt Tướng."""
    p = b[q]
    t = p.upper()
    x = between(q, z)
    if t in "RC" and x is not None:
        return sum(i in b for i in x) == (0 if t == "R" else 1)
    dx, dy = ord(z[0]) - ord(q[0]), int(z[1]) - int(q[1])
    if t == "N" and sorted((abs(dx), abs(dy))) == [1, 2]:
        leg = chr(ord(q[0]) + (dx // 2 if abs(dx) == 2 else 0)) + str(int(q[1]) + (dy // 2 if abs(dy) == 2 else 0))
        return leg not in b
    return False


def shield(b):
    """Quân duy nhất đứng giữa hai Tướng (nếu có)."""
    x = between(king(b, "K"), king(b, "k")) or []
    n = [q for q in x if q in b]
    return n[0] if len(n) == 1 else None


def b08(b, f, m):
    """Đỏ đưa quân vào miệng quân Đen đang chắn hai Tướng: nó không ăn được vì lộ mặt Tướng."""
    q = shield(b)
    if not q or b[q] not in "rnc" or m[2:][0] == q[0]:
        return False
    c = board(step(f, m))
    return shield(c) == q and att(c, q, m[2:]) and not any(x[:2] == q and x[2:] == m[2:] for x in legal(step(f, m)))


def g05(b, f, m):
    """Xe Đỏ là vật chắn duy nhất giữa hai Tướng và có quân ngon ở ngoài lộ mà không được ăn."""
    q = shield(b)
    return bool(q) and b[q] == "R" and m[:2] == q and any(p in "rnc" and z[0] != q[0] and att(b, q, z) for z, p in b.items())


def pre(code, b, f, L):
    if code == "B11":
        return sum(checks(f, x) for x in L) >= 3
    if code in ("B08", "G05"):
        return shield(b)
    if code == "B06":
        ns = [q for q, p in b.items() if p == "N"]
        if len(ns) != 1 or int(ns[0][1]) < 5:
            return False
        x, y = ord(ns[0][0]), int(ns[0][1])
        stuck = sum((chr(x + dx) + str(y + dy)) in b for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)))
        return stuck and any(m[:2] == ns[0] and b.get(m[2:]) in ("n", "c") for m in L)
    if code == "E07":
        return "N" in b.values() and any(b.get(x + "9") == "C" for x in FILES)
    if code == "E08":
        return list(b.values()).count("R") == 2
    return True


def extra(code, b, f, T):
    """Điều kiện thêm trên bảng điểm: T = [(nước, điểm Đỏ, biến)]."""
    m, v, pv = T[0]
    if code == "E03":
        return len(legal(step(f, m))) > len(takers(f, m))
    if code == "E05":
        return len(legal(step(f, m))) > len(takers(f, m))
    if code == "E08":
        if len(pv) < 5:
            return False
        g, n = f, 0
        last = None
        for i, x in enumerate(pv[:7]):
            if i % 2 == 0:
                r = board(g).get(x[:2]) == "R" and checks(g, x)
                n += r and x[:2] != last
                last = x[2:]
            g = step(g, x)
        return n >= 2
    if code == "B06":
        ns = next(q for q, p in b.items() if p == "N")
        return any(z[0][:2] == ns and b.get(z[0][2:]) in ("n", "c") and z[1] <= v - 180 for z in T[1:])
    if code == "B11":
        return any(checks(f, z[0]) for z in T[1:4])
    return True


def good(code, b, f, T):
    m, v = T[0][:2]
    gap = 180 if v < 20000 else 0
    if v < 180 or not globals()[code.lower()](b, f, m):
        return False
    if T[1][1] > (v - gap if v < 20000 else 700):
        return False
    if v >= 20000 and len(T[0][2]) < 5:
        return False
    return extra(code, b, f, T)


# Ít quân thì tìm nhanh hơn hẳn: bộ quân Đỏ, bộ quân Đen (không kể Tướng); quân công Đỏ đặt bên đất Đen
FEW = dict(
    E03=(["RNA", "RCAA", "RRA", "RNPA", "RNCA"], ["AABBR", "AABR", "AARC", "AABBN", "AABRP"]),
    E05=(["RCAA", "RCNA", "CNPA", "RCPA", "CCPA", "RRCA"], ["AABBR", "AABBN", "ABBR", "AABBC", "AABBP"]),
    E07=(["RNCA", "NCPA", "RCNAA", "CNPPA"], ["AABBR", "AABBN", "AABR", "AABBC", "AABBRP"]),
    E08=(["RRA", "RRAA", "RRPA"], ["AABBR", "AABBRC", "AABBRN", "AABBNN", "AABBCC", "AABRC"]),
    E09=(["RCAA", "RNA", "RRA", "RCPA", "CNPA", "RPPA", "RNPA"], ["AAR", "AANB", "AABB", "AABR", "AAC", "AABBR"]),
    B06=(["RNA", "NCPA", "RNPA", "RNCA"], ["AABR", "AABBNR", "AABBC", "AABN", "AABBNP"]),
    B09=(["RCAA", "CNPA", "RCPA", "CCPA", "RCNA"], ["AAR", "AABB", "AABR", "AABN", "AABBR", "ABBR"]),
    B11=(["RNA", "RCA", "RNPA", "RRA", "RCNA"], ["AABBR", "AABR", "AABBN", "AABBC", "AABBRP"]),
)
FAR = [x + str(y) for x in FILES for y in range(4, 10)]


def few(rng, code):
    red, black = (rng.choice(x) for x in FEW[code])
    b = {}
    for p in "K" + red + ("K" + black).lower():
        z = FAR if p in "RN" or (p == "C" and rng.random() < .6) else squares(p)
        if code == "E07" and p == "C":
            z = [x + "9" for x in FILES]
        free = [q for q in z if q not in b]
        b[rng.choice(free)] = p
    aim(rng, code, b)
    return fen_of(b, "w")


def aim(rng, code, b):
    """Dời quân chủ đề vào đúng tầm để đỡ phải thử hàng nghìn thế vô ích."""
    if code == "E03":
        r = next(q for q, p in b.items() if p == "R")
        a = rng.choice([q for q, p in b.items() if p == "a"])
        b.pop(r)
        free = [x + str(y) for x in FILES for y in range(10) if x + str(y) not in b and between(x + str(y), a) is not None and not any(z in b for z in between(x + str(y), a))]
        if free:
            b[rng.choice(free)] = "R"
    if code == "B06":
        n = next(q for q, p in b.items() if p == "N")
        foe = [q for q, p in b.items() if p in "nc"]
        b.pop(n)
        free = [x + str(y) for x in FILES for y in range(5, 10) if x + str(y) not in b]
        good = [q for q in free if any(att({**b, q: "N"}, q, z) for z in foe) and any((chr(ord(q[0]) + dx) + str(int(q[1]) + dy)) in b for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)))]
        b[rng.choice(good or free)] = "N"


def hunt(code, limit, seed=1, want=12, small=False):
    test = globals()[code.lower()]
    rng, e, pool = random.Random(seed * 104729 + sum(map(ord, code))), Quick(64), None if small else pool_fens()
    seen, tried, found, drawn = set(), 0, 0, 0
    with (POOL / f"{code}.combo.jsonl").open("a") as out:
        while tried < limit and found < want and drawn < limit * 400:
            drawn += 1
            try:
                f = few(rng, code) if small else source(rng, pool)
            except (ValueError, IndexError, StopIteration):
                continue
            if f in seen or not valid(f):
                continue
            seen.add(f)
            b = board(f)
            if small:  # ít quân: hỏi máy trước, rồi mới xét nước hay nhất có đúng đề tài không
                T = table(e, f, 2500, 4)
                if len(T) < 2 or not good(code, b, f, T) or not pre(code, b, f, legal(f)):
                    continue
            else:
                L = legal(f)
                if not pre(code, b, f, L) or not any(test(b, f, m) for m in L):
                    continue
            tried += 1
            T = table(e, f, 8000, 4)
            if len(T) < 2 or not good(code, b, f, T):
                continue
            T = table(e, f, 200000, 4)
            if len(T) < 2 or not good(code, b, f, T):
                continue
            n, how, caps = rollout(e, f, 30000, 150)
            row = dict(fen=f, best=[(x[0], x[1], x[2][:8]) for x in T], plies=n, end=how, caps=caps)
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
            found += 1
            print(code, n, how, caps, [(x[0], x[1]) for x in T[:3]], f, flush=True)
    print(code, "xem", drawn, "hỏi máy", tried, "được", found, flush=True)
    e.close()


if __name__ == "__main__":
    for c in sys.argv[1].split(","):
        hunt(c, int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1, int(sys.argv[4]) if len(sys.argv) > 4 else 12, len(sys.argv) > 5)
