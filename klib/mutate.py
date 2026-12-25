"""Soạn thế từ ván nháp: lấy một thế trong kho, bớt hoặc dời vài quân, rồi lọc theo đề tài bằng máy.

    python -m klib.mutate E03 <số thế thử> [hạt giống]     # ghi out/pool/E03.compose.jsonl

Thế luôn được chuẩn hóa thành Đỏ đi trước. Thế tìm được là "thế do kênh tự soạn": ghi vào khóa "fen" của hồ sơ tập,
đấu lại bằng klib.m100 play. Mỗi dòng có điểm 4 nước đầu ở 150 nghìn nút, số lượt và kết cục của một ván thử nhanh.
"""
import json
import random
import sys

from engine import START, board, legal, step
from .compose import PALACE, fen_of, flip_sq, place, valid
from .pool import POOL, Quick, scale
from .rollout import rollout

VAL = dict(R=9, N=4, C=4.5, P=1, A=2, B=2, K=99)
FILES = "abcdefghi"
CORNER = ("d7", "f7")  # góc cung Đen: ô quải giác mã
TROUGH = ("c8", "g8")  # chân tượng Đen: ô ngọa tào mã


def swap(fen):
    """Đổi màu và lật bàn: thế của Đen thành thế của Đỏ."""
    b = {flip_sq(q): p.swapcase() for q, p in board(fen).items()}
    return fen_of(b, "w" if fen.split()[1] == "b" else "b")


def squares(p):
    t = p.upper()
    z = PALACE.get(t) or ([f + str(r) for f in FILES for r in range(5, 10)] + [f + r for f in "acegi" for r in "34"] if t == "P" else [f + str(r) for f in FILES for r in range(10)])
    return z if p.isupper() or t not in "KABP" else [flip_sq(s) for s in z]


def pool_fens():
    """Mọi thế từ lượt 20 của kho ván nháp, tính một lần rồi cất lại (đi lại cả ván mỗi lần thì rất chậm)."""
    from .scout import games

    path = POOL / "fens.json"
    if not path.exists():
        out = []
        for g in games():
            fen = START
            for n, m in enumerate(g["moves"]):
                if n >= 20:
                    out.append(fen)
                fen = step(fen, m)
        path.write_text(json.dumps(out))
    return json.loads(path.read_text())


def source(rng, fens):
    fen = rng.choice(fens)
    if fen.split()[1] == "b":
        fen = swap(fen)
    b = board(fen)
    for _ in range(rng.choice((0, 1, 1, 2, 2, 3))):
        q = rng.choice([q for q, p in b.items() if p.upper() != "K"] or [None])
        if q is None:
            break
        p = b.pop(q)
        if rng.random() < .6:
            free = [s for s in squares(p) if s not in b]
            b[rng.choice(free)] = p
    return fen_of(b, "w")


def between(a, z):
    if a[0] == z[0]:
        return [a[0] + str(k) for k in range(min(int(a[1]), int(z[1])) + 1, max(int(a[1]), int(z[1])))]
    if a[1] == z[1]:
        x, y = sorted((ord(a[0]), ord(z[0])))
        return [chr(k) + a[1] for k in range(x + 1, y)]


def king(b, p):
    return next(q for q, x in b.items() if x == p)


def takers(fen, m):
    """Các cách bắt lại quân vừa đi tới ô đích."""
    return [x for x in legal(step(fen, m)) if x[2:] == m[2:]]


def checks(fen, m):
    from engine import V, ff

    return bool(ff.gives_check(V, step(fen, m), []))


def crossed(b, kinds):
    return [q for q, p in b.items() if p in kinds and int(q[1]) >= 5]


# Mỗi đề tài: (lọc tĩnh trên bàn cờ, lọc trên bảng điểm). Bảng điểm: [(nước, điểm Đỏ, biến)] từ tốt nhất.
def E02(b, f, L):
    """Trùng Pháo: nước hay là Pháo chiếu mà ngòi chính là Pháo nhà."""
    m, v = L[0][:2]
    g = board(step(f, m))
    k = king(b, "k")
    if v < 300 or L[1][1] > v - 200 or not checks(f, m) or list(b.values()).count("C") != 2:
        return False
    for c in [q for q, p in g.items() if p == "C" and (q[0] == k[0] or q[1] == k[1])]:
        n = [z for z in between(c, k) if z in g]
        if len(n) == 1 and g[n[0]] == "C":
            return True
    return False


def E03(b, f, L):
    m, v = L[0][:2]
    return b[m[:2]] == "R" and b.get(m[2:]) == "a" and takers(f, m) and len(legal(step(f, m))) > len(takers(f, m)) and v >= 180 and L[1][1] <= v - 180


def E04(b, f, L):
    m, v = L[0][:2]
    return any(b.get(q) == "N" for q in CORNER) and b[m[:2]] == "R" and checks(f, m) and v >= 350 and any(b[x[0][:2]] == "R" and checks(f, x[0]) and x[1] <= v - 300 for x in L[1:])


def E05(b, f, L):
    m, v = L[0][:2]
    t = takers(f, m)
    return b[m[:2]] == "C" and any(board(step(f, m)).get(x[:2]) == "b" for x in t) and VAL[b.get(m[2:], "p").upper()] <= 2 and v >= 180 and L[1][1] <= v - 180


def E06(b, f, L):
    m, v = L[0][:2]
    return b[m[:2]] == "N" and m[2:] in TROUGH and v >= 180 and L[1][1] <= v - 180


def E07(b, f, L):
    m, v = L[0][:2]
    return b[m[:2]] == "N" and takers(f, m) and VAL[b.get(m[2:], "p").upper()] <= 2 and "C" in b.values() and any(b.get(x + r) == "C" for x in FILES for r in "789") and v >= 180 and L[1][1] <= v - 180


def E09(b, f, L):
    m, v = L[0][:2]
    g = step(f, m)
    r = legal(g)
    return checks(f, m) and v >= 180 and L[1][1] <= v - 180 and len(r) <= 2 and all(board(g).get(x[:2]) == "a" for x in r)


def B06(b, f, L):
    """Mã Đỏ bị cản ít nhất một chân, đổi nó đi thì mất thế."""
    m, v = L[0][:2]
    ns = [q for q, p in b.items() if p == "N"]
    if len(ns) != 1 or v < 120:
        return False
    x, y = ord(ns[0][0]), int(ns[0][1])
    stuck = sum((chr(x + dx) + str(y + dy)) in b for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)))
    bad = [z for z in L[1:] if z[0][:2] == ns[0] and b.get(z[0][2:], ".") in "nc" and takers(f, z[0]) and z[1] <= v - 180]
    return stuck >= 1 and bad and m[:2] != ns[0]


def B09(b, f, L):
    """Pháo thiếu ngòi: nước hay buộc quân Đen tự bước vào làm ngòi."""
    m, v = L[0][:2]
    g = step(f, m)
    r = legal(g)
    if not checks(f, m) or v < 180 or L[1][1] > v - 180 or not 1 <= len(r) <= 3:
        return False
    k = king(b, "k")
    for c in [q for q, p in board(g).items() if p == "C" and (q[0] == k[0] or q[1] == k[1])]:
        if not any(z in board(g) for z in between(c, k)) and all(x[2:] in between(c, k) for x in r):
            return True


def B10(b, f, L):
    """Xe Đỏ là vật chắn trước Tướng nhà trên lộ có Pháo/Xe Đen."""
    k = king(b, "K")
    for r in [q for q, p in b.items() if p == "R" and (q[0] == k[0] or q[1] == k[1])]:
        for z, p in b.items():
            if p in "rc" and between(z, k) and r in between(z, k):
                n = [x for x in between(z, k) if x in b]
                if (p == "r" and n == [r]) or (p == "c" and len(n) == 2):
                    m, v = L[0][:2]
                    return "C" in b.values() and v >= 150 and L[1][1] <= v - 200
    return False


def B11(b, f, L):
    m, v = L[0][:2]
    return v >= 220 and not checks(f, m) and not b.get(m[2:]) and sum(checks(f, x) for x in legal(f)) >= 2 and L[1][1] <= v - 200


def B12(b, f, L):
    """Đỏ có Xe Đen để bắt, nhưng nước hay là cứu Tướng (hoặc ngược lại)."""
    m, v = L[0][:2]
    grab = [x for x in L[1:] if b.get(x[0][2:]) == "r"]
    return b.get(m[2:]) != "r" and v >= 100 and grab and grab[0][1] <= v - 350


def B13(b, f, L):
    m, v = L[0][:2]
    return b[m[:2]] == "N" and not checks(f, m) and not b.get(m[2:]) and v >= 300 and any(b[x[0][:2]] == "N" and checks(f, x[0]) and x[1] <= v - 250 for x in L[1:])


def B14(b, f, L):
    m, v = L[0][:2]
    return b[m[:2]] == "K" and m[3] > m[1] and crossed(b, "P") and v >= 200 and L[1][1] <= v - 150


def B16(b, f, L):
    """Đen hết Sĩ, Xe Đỏ đánh đáy; chấm cho bên Đen thủ (thế đã lật màu khi dùng)."""
    return "A" not in b.values() and any(p == "r" and int(q[1]) <= 1 for q, p in b.items()) and L[0][1] >= -60 and L[1][1] <= -300


def B17(b, f, L):
    m, v = L[0][:2]
    return any(b.get(q) == "C" for q in ("a0", "i0", "a9", "i9")) and b[m[:2]] == "C" and m[:2] in ("a0", "i0", "a9", "i9") and v >= 200 and L[1][1] <= v - 150


def F03(b, f, L):
    """Mã Tốt: chỉ một trong hai quân đi trước là thắng."""
    m, v = L[0][:2]
    big = sorted(p for p in b.values() if p in "RNC")
    return big == ["N"] and not any(p in "rnc" for p in b.values()) and crossed(b, "P") and b[m[:2]] in "NP" and v >= 180 and any(b[x[0][:2]] in "NP" and b[x[0][:2]] != b[m[:2]] and x[1] <= v - 150 for x in L[1:])


def F04(b, f, L):
    m, v = L[0][:2]
    big = sorted(p for p in b.values() if p in "RNC")
    return big == ["C"] and not any(p in "rnc" for p in b.values()) and crossed(b, "P") and v >= 180 and L[1][1] <= v - 150


def F12(b, f, L):
    """Nước chờ: nước hay không ăn, không chiếu, ít quân, và nước khác kém hẳn."""
    m, v = L[0][:2]
    return len([p for p in b.values() if p.upper() in "RNC"]) <= 3 and v >= 250 and not checks(f, m) and not b.get(m[2:]) and L[1][1] <= v - 200 and b[m[:2]] in "KAB"


# Tàn cuộc ít quân: đặt quân ngẫu nhiên thay vì lấy từ kho (kho có quá ít thế loại này)
PLACE = dict(
    F03=(["NPAA", "NPAABB", "NPA", "NPBB", "NPPAA"], ["AA", "BB", "AAB", "ABB", "AABB", "AB"]),
    F04=(["CPAA", "CPAABB", "CPPAA", "CPA", "CPPAABB"], ["AA", "BB", "AAB", "ABB", "AABB", "AB"]),
    F12=(["RP", "NPA", "PP", "RA", "R", "NP", "CPAA", "NA", "CPA", "PPA"], ["AA", "BB", "AAB", "N", "ABB", "AB", "A", "B", "NA", "CA", "P"]),
)


def E08(b, f, L):
    """Song Xe: nước hay là một Xe chiếu, Xe kia tiếp tục chiếu ở nước sau nữa."""
    m, v = L[0][:2]
    pv = L[0][2]
    if b[m[:2]] != "R" or not checks(f, m) or v < 350 or L[1][1] > v - 200 or len(pv) < 3:
        return False
    g = step(step(f, m), pv[1])
    return board(g).get(pv[2][:2]) == "R" and pv[2][:2] != m[2:] and checks(g, pv[2])


QUICKLY = dict(
    E08=lambda b: list(b.values()).count("R") == 2,
    E02=lambda b: list(b.values()).count("C") == 2 and list(b.values()).count("a") + list(b.values()).count("b") < 4,
    E03=lambda b: "R" in b.values() and "a" in b.values(),
    E04=lambda b: "R" in b.values() and any(b.get(q) == "N" for q in CORNER),
    E05=lambda b: "C" in b.values() and "b" in b.values(),
    E06=lambda b: "N" in b.values(),
    E07=lambda b: "N" in b.values() and "C" in b.values(),
    B16=lambda b: "A" not in b.values() and "r" in b.values(),
    B17=lambda b: any(b.get(q) == "C" for q in ("a0", "i0", "a9", "i9")),
    B14=lambda b: bool(crossed(b, "P")),
    B10=lambda b: "R" in b.values() and "C" in b.values(),
    B13=lambda b: "N" in b.values(),
    F03=lambda b: sorted(p for p in b.values() if p in "RNC") == ["N"],
    F04=lambda b: sorted(p for p in b.values() if p in "RNC") == ["C"],
)


def table(e, fen, nodes, multi):
    return [(x[0], scale(*x[1:3]), x[3]) for x in e.search(fen, nodes, multi)]


def hunt(code, limit, seed=1, want=8):
    test, pre = globals()[code], QUICKLY.get(code, lambda b: True)
    rng, e, pool = random.Random(seed * 7919 + sum(map(ord, code))), Quick(64), pool_fens()
    found, seen, tried = 0, set(), 0
    with (POOL / f"{code}.compose.jsonl").open("a") as out:
        while tried < limit and found < want:
            try:
                if code in PLACE:
                    pieces = place(rng, rng.choice(PLACE[code][0]), rng.choice(PLACE[code][1]))
                    fen = fen_of(pieces, "w") if pieces else source(rng, pool)
                else:
                    fen = source(rng, pool)
            except (ValueError, IndexError, StopIteration):
                continue
            b = board(fen)
            if fen in seen or not pre(b) or not valid(fen):
                continue
            seen.add(fen)
            tried += 1
            L = table(e, fen, 6000, 6)
            if len(L) < 2 or L[0][1] > 20000 or not test(b, fen, L):
                continue
            L = table(e, fen, 150000, 6)
            if L[0][1] > 20000 or not test(b, fen, L):
                continue
            n, how, caps = rollout(e, fen, 25000, 170)
            row = dict(fen=fen, best=[(x[0], x[1], x[2][:6]) for x in L[:4]], plies=n, end=how, caps=caps)
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
            found += 1
            print(code, n, how, caps, [(x[0], x[1]) for x in L[:3]], fen, flush=True)
    print(code, "thử", tried, "được", found, flush=True)
    e.close()


if __name__ == "__main__":
    for c in sys.argv[1].split(","):
        hunt(c, int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1)
