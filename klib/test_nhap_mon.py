"""Loạt nhập môn: luật đi quân tự viết phải khớp máy cờ, nội dung 3 bài phải đúng luật và trong giới hạn YouTube."""
import random

import pytest

import engine
from klib import nhap_mon as n


def test_reach_matches_engine():
    """Mọi nước engine cho là hợp lệ đều nằm trong reach; nước reach thừa chỉ vì hở Tướng."""
    rng, seen = random.Random(7), 0
    for _ in range(12):
        fen = n.START + " w - - 0 1"
        for _ in range(60):
            legal = engine.legal(fen)
            if not legal:
                break
            g, side = engine.board(fen.split()[0]), fen.split()[1]
            mine = {q + z for q, p in g.items() if p.isupper() == (side == "w") for z in n.reach(g, q)}
            assert set(legal) <= mine
            for m in mine - set(legal):
                h = dict(g)
                h[m[2:]] = h.pop(m[:2])
                if {"k", "K"} <= set(h.values()):
                    after = n.fen_of(h, "b" if side == "w" else "w")
                    assert engine.ff.validate_fen(after, engine.V) != 1 or any(
                        h[r[2:]].lower() == "k" for r in [q + z for q, p in h.items() if p.isupper() != (side == "w") for z in n.reach(h, q)] if r[2:] in h) \
                        or [q for q, p in h.items() if p in "kK"][0][0] == [q for q, p in h.items() if p in "kK"][1][0], (fen, m)
                seen += 1
            m = rng.choice(legal)
            h = dict(g)
            h[m[2:]] = h.pop(m[:2])
            fen = n.fen_of(h, "b" if side == "w" else "w")
    assert seen


@pytest.mark.parametrize("e", n.lessons(), ids=lambda e: e["id"])
def test_lesson_is_legal_and_fits_youtube(e):
    assert n.check(e) > 0
    s = e["seo"]
    assert len(s["title"]) <= 100 and s["title"].endswith("#Shorts")
    assert len(",".join(s["tags"])) <= 480 and "<" not in s["description"] and ">" not in s["description"]
    assert s["publish_at"].endswith("T22:00:00+07:00")


def test_check_rejects_a_false_claim():
    e = dict(id="SAI", nhip=[dict(loi="x", the="4k4/9/9/9/9/4c4/9/4p4/9/4K4", kiem=dict(chieu=False, ben="w"))])
    with pytest.raises(ValueError):
        n.check(e)
