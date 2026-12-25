"""Bản xem trước tập dài khi chưa có gói duyệt (out/v5/rapid/first, first-deep).

Dựng từ biên bản trong Git đã niêm phong SHA-256 (klib/evidence/<ván>.pgn) và điểm nhánh gốc
trong klib/evidence/editorial.json. Mọi nước được pyffish đi lại và kiểm hợp lệ, chiếu và ăn quân
tính lại từ thế cờ. Không có nhật ký UCI gốc nên không chứng minh được từng nước do engine chọn:
plan mang cờ "preview", trạng thái REVIEW. Bản phát hành dựng lại trên máy có gói duyệt.

    python -m klib.preview M        # out/v5/PV01M.json
"""

import json
import sys
from engine import load, board, ff, V, up
from . import OUT, save, digest
from .audit import require
from .mix import HOME

EVIDENCE = HOME / "evidence"
GAMES = {"rapid/first": "first", "rapid/return": "return", "masters": "masters"}


def game(source):
    """Ván từ biên bản trong Git, cùng dạng audit() trả về cho các trường dựng cần."""
    name = GAMES[source]
    pgn = EVIDENCE / f"{name}.pgn"
    seal = json.loads((EVIDENCE / f"{name}.sha256.json").read_text())
    require(digest(pgn) == seal["game.pgn"], "Biên bản khác niêm phong")
    tags, moves, fens = load(pgn)
    require(len(fens) == len(moves) + 1, "Sai số lượt")
    rows = [
        dict(
            ply=i + 1,
            side=fens[i].split()[1],
            move=m,
            before=fens[i],
            after=fens[i + 1],
            capture=board(fens[i]).get(m[2:]),
            check=ff.gives_check(V, fens[i], [up(m)]),
        )
        for i, m in enumerate(moves)
    ]
    return dict(
        rows=rows,
        start=fens[0],
        players=[tags["Red"], tags["Black"]],
        result=tags["Result"],
        engines=[],
        preview=True,
    )


def proof(code="PV01"):
    """Điểm máy chấm gốc của từng nhánh, đúng số mà lời bình đã viết theo."""
    entry = next(e for e in json.loads((EVIDENCE / "editorial.json").read_text()) if e["code"] == code)
    lines = {x["ply"]: x for x in entry["lines"]}

    def prove(g, ply, line):
        x = lines[ply]
        require(
            x["alternative"] == line and x["played"] == g["rows"][ply - 1]["move"] != line[0],
            ("Nhánh khác bằng chứng", ply),
        )
        pv = [dict(line=[m], value=v, bound=False, kind="cp") for m, v in x["cp_for_side"].items()]
        return dict(cache_key=x["proof"], pv=pv)

    return prove


def source(plan):
    """Ván để kiểm plan: gói duyệt nếu có, biên bản trong Git nếu là bản xem trước."""
    if plan.get("preview"):
        return game(plan["source"])
    if plan.get("history"):
        from .history import audit as history_audit

        return history_audit(plan["history"]["id"])
    if plan.get("episode"):
        from . import longform

        if (longform.EP / f"{plan['episode']}.json").exists() and longform.spec(plan["episode"]).get("more"):
            return longform.game(longform.spec(plan["episode"]))
    from .audit import audit

    return audit(OUT / plan["source"])


def build(style="M"):
    from .story import episode

    g = game("rapid/first")
    plan = episode(style, game=g, proof=proof("PV01"))
    plan.update(
        code="PV01",
        preview=dict(
            game="klib/evidence/first.pgn",
            seal="klib/evidence/first.sha256.json",
            lines="klib/evidence/editorial.json",
            note="Không có nhật ký UCI gốc trong Git. REVIEW, dựng lại trên máy có gói duyệt trước khi phát hành.",
        ),
    )
    return plan


if __name__ == "__main__":
    style = sys.argv[1] if len(sys.argv) > 1 else "M"
    save(OUT / f"PV01{style}.json", build(style))
    print(OUT / f"PV01{style}.json")
