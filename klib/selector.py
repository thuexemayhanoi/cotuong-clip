"""Xếp hạng độ giàu tình huống, độc lập với tỷ lệ thắng hoặc danh hiệu."""

from collections import Counter
from statistics import median
from pathlib import Path
import json, sys, math
from engine import board, legal
from . import save, OUT
from .referee import poskey
from .audit import audit
from .uci import key, PIKA_NET


def material(fen, side):
    weights = {"r": 9, "c": 4.5, "n": 4, "a": 2, "b": 2, "p": 1, "k": 0}
    return sum(
        weights[p.lower()] * (1 if p.isupper() == (side == "w") else -1)
        for p in board(fen).values()
    )


def evaluate(g):
    rows = g["rows"]
    flags = {
        k: []
        for k in (
            "check",
            "capture",
            "reply",
            "offer_candidate",
            "cooperation",
            "sharp",
            "ending",
            "forced",
            "trap_candidate",
            "mate",
        )
    }
    moves = []
    seen = set()
    values = []
    depths = []
    repeated = 0
    for i, r in enumerate(rows):
        p = i + 1
        m = r["move"]
        f = r["before"]
        sq = poskey(f)
        side = r["side"]
        piece = board(f)[m[:2]].lower()
        moves.append((side, piece))
        if sq in seen:
            repeated += 1
            continue
        seen.add(sq)
        search = r["search"]
        v = search["pv"][0]
        depths.append(v["depth"])
        if v["kind"] == "cp" and not v["bound"]:
            values.append(v["value"] * (1 if side == "w" else -1))
        if r["capture"]:
            flags["capture"].append(p)
        if r["check"]:
            flags["check"].append(p)
            if len(legal(r["after"])) == 1:
                flags["forced"].append(p)
        if not (r["check"] or r["capture"]):
            continue
        if (
            i
            and (rows[i - 1]["capture"] or rows[i - 1]["check"])
            and (r["check"] or m[2:] != rows[i - 1]["move"][2:])
        ):
            flags["reply"].append(p)
        if len(board(f)) <= 16:
            flags["ending"].append(p)
        if 16 <= i and len(board(f)) > 16 and len(legal(f)) >= 22:
            flags["sharp"].append(p)
        if {"r", "c", "n"} <= {x for s, x in moves[-14:] if s == side}:
            flags["cooperation"].append(p)
        if (
            i + 1 < len(rows)
            and rows[i + 1]["capture"]
            and rows[i + 1]["move"][2:] == m[2:]
            and piece in "rcn"
        ):
            swing = material(rows[i + 1]["after"], side) - material(f, side)
            if swing <= -2:
                flags["offer_candidate"].append(p)
                if any(
                    x["check"] or x["capture"] for x in rows[i + 2 : i + 6] if x["side"] == side
                ):
                    flags["trap_candidate"].append(p)
    if rows and not legal(rows[-1]["after"]) and rows[-1]["check"]:
        flags["mate"] = [len(rows)]
    # Hạn chế lợi thế của ván dài và chuỗi chiếu lặp. Không gọi dấu hiệu là bằng chứng thí quân.
    weights = dict(
        check=(1, 8),
        capture=(1, 18),
        reply=(2, 5),
        offer_candidate=(2, 4),
        cooperation=(2, 4),
        sharp=(1, 8),
        ending=(1, 6),
        forced=(2, 5),
        trap_candidate=(1, 4),
        mate=(12, 1),
    )
    parts = {k: min(cap, len(flags[k])) * w for k, (w, cap) in weights.items()}
    parts["evaluation_range"] = min(7, int((max(values) - min(values)) / 40)) if values else 0
    parts["depth"] = min(8, int(median(depths) / 3)) if depths else 0
    parts["repeat_penalty"] = -min(12, repeated // 4)
    score = sum(parts.values())
    research = any(e["network"] == PIKA_NET for e in g["engines"])
    reason = (
        "research"
        if research
        else "referee"
        if not g["rankable"]
        else "quiet"
        if score < 35 or not rows
        else ""
    )
    return dict(
        plies=len(rows),
        score=score,
        components=parts,
        events=flags,
        result=g["result"],
        reason=g["reason"],
        excluded=reason,
        unique_positions=len(seen),
        median_depth=median(depths) if depths else None,
        duplicate_key=key([g["start"], [r["move"] for r in rows]]),
        seconds=sum(r["search"]["seconds"] for r in rows),
    )


def rank(names):
    table = []
    seen = set()
    for name in names:
        try:
            row = evaluate(audit(OUT / name))
        except (ValueError, KeyError, IndexError, OSError, RuntimeError) as exc:
            row = dict(score=-1, excluded="invalid", error=str(exc))
        else:
            if row["duplicate_key"] in seen:
                row["excluded"] = "duplicate"
            if not row["excluded"]:
                seen.add(row["duplicate_key"])
        table.append(dict(game=name, **row))
    table.sort(key=lambda x: (bool(x["excluded"]), -x["score"]))
    return dict(selected=next((x["game"] for x in table if not x["excluded"]), None), games=table)


if __name__ == "__main__":
    data = rank(sys.argv[1:])
    save(OUT / "ranking.json", data)
    for x in data["games"]:
        print(x["game"], x["score"], x["excluded"])
