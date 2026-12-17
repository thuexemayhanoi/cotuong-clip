"""Tự giải ngược các thế Đỏ xe tướng, Đen tướng. Không phân xử chuỗi lặp."""

from itertools import product
from collections import Counter
from engine import ff, V, up, legal
from .xqf import fen_for
from .referee import poskey
from . import OUT, save


def positions():
    for a, b, r, side in product(
        (10 * x + y for x in (3, 4, 5) for y in (0, 1, 2)),
        (10 * x + y for x in (3, 4, 5) for y in (7, 8, 9)),
        range(90),
        "wb",
    ):
        if r in (a, b):
            continue
        if a // 10 == b // 10 and not (r // 10 == a // 10 and a < r < b):
            continue
        if side == "w" and (r // 10 == b // 10 or r % 10 == b % 10):
            continue
        from .xqf import square

        f = fen_for({square(a): "K", square(b): "k", square(r): "R"}, side)
        if ff.validate_fen(f, V) == 1:
            yield f


def generate():
    edges = {}
    wins = {}
    for f in positions():
        key = poskey(f)
        edges[key] = {m: poskey(ff.get_fen(V, f, [up(m)])) for m in legal(f)}
        if not edges[key] and key.endswith(" b"):
            wins[key] = (0, None)
    unknown = {k for k in edges if k not in wins}
    # Vòng đồng bộ để lấy chính xác min cho Đỏ, max cho Đen.
    while True:
        layer = {}
        for key in unknown:
            choices = edges[key]
            proof = [(wins[q][0] + 1, m) for m, q in choices.items() if q in wins]
            if proof and key.endswith(" w"):
                layer[key] = min(proof)
            elif proof and len(choices) == len(proof):
                layer[key] = max(proof)
        if not layer:
            break
        wins.update(layer)
        unknown.difference_update(layer)
    for key, (d, m) in wins.items():
        children = edges[key]
        if not d:
            if children or not key.endswith(" b"):
                raise ValueError(key)
        elif key.endswith(" b"):
            if d != 1 + max(wins[q][0] for q in children.values()):
                raise ValueError(key)
        elif wins[children[m]][0] + 1 != d:
            raise ValueError(key)
    return dict(
        material="KR-k",
        source="local",
        states=len(edges),
        unknown=len(unknown),
        distances=Counter(d for d, m in wins.values()),
        wins=wins,
    )


def probe(data, fen, history=()):
    # Chỉ kết luận cho thế mới có bộ đếm bằng không.
    if history or int(fen.split()[4]) != 0:
        return None
    value = data["wins"].get(poskey(fen))
    if value and value[0] < 100:
        return dict(distance=value[0], move=value[1], scope="KR-k • phân tích từ thế mới")
    return None


if __name__ == "__main__":
    result = generate()
    save(OUT / "krk.json", result)
    result.pop("wins")
    save(OUT / "krk-summary.json", result)
    print(result)
