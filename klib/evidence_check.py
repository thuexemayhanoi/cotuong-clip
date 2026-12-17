"""Đối soát toàn bộ các biên bản và lượt tìm riêng đã lưu, không cần tái đấu."""

import json
from .audit import audit, require, search_proof
from . import save, OUT, digest
from engine import legal
from statistics import median


def report():
    data = []
    for src, reviews in [
        ("rapid/first", ["first-deep"]),
        ("rapid/return", ["return-deep"]),
        ("masters", ["masters-deep"]),
        ("control", ["control-review", "focus"]),
        ("pika-duel", []),
    ]:
        game = audit(OUT / src)
        rows = game["rows"]
        moves = [r["move"] for r in rows]
        rec = dict(
            game=src,
            seal=digest(OUT / src / "seal.json"),
            players=game["players"],
            result=game["result"],
            reason=game["reason"],
            mode=game["mode"],
            budget=game.get("nodes"),
            plies=len(rows),
            checks=sum(r["check"] for r in rows),
            captures=sum(bool(r["capture"]) for r in rows),
            nodes=sum(r["search"]["nodes"] for r in rows),
            median_depth=median(r["search"]["pv"][0]["depth"] for r in rows),
            seconds=sum(r["search"]["seconds"] for r in rows),
            pid=sorted({r["search"]["pid"] for r in rows}),
            mate=bool(rows[-1]["check"] and not legal(rows[-1]["after"])),
            reviews={},
        )
        require(len(rec["pid"]) == 2, "Hai tiến trình")
        for review in reviews:
            stats = []
            for f in sorted((OUT / review).glob("*.json")):
                n = int(f.stem.split("_")[0])
                r = rows[n - 1]
                s = json.loads(f.read_text())
                search_proof(s, game["start"], moves[: n - 1], r["before"], OUT / review)
                budget = int(s["spec"]["budget"].split()[1])
                require(
                    s["pid"] not in rec["pid"] and budget > r["search"]["nodes"],
                    "Cần tiến trình độc lập và tăng ngân sách",
                )
                if "_other" in f.stem:
                    require(
                        set(s["spec"]["restrict"]) == set(legal(r["before"])) - {r["move"]},
                        "Sai tập biến",
                    )
                stats.append(
                    dict(
                        ply=n,
                        exclude="_other" in f.stem,
                        budget=budget,
                        nodes=s["nodes"],
                        bestmove=s["bestmove"],
                        played=r["move"],
                        seconds=s["seconds"],
                        token=s["cache_key"],
                    )
                )
            rec["reviews"][review] = dict(
                searches=len(stats), seconds=sum(s["seconds"] for s in stats), details=stats
            )
        data.append(rec)
        print(
            src,
            rec["plies"],
            rec["result"],
            [(k, a["searches"]) for k, a in rec["reviews"].items()],
            flush=True,
        )
    save(OUT / "games.qa.json", data)


if __name__ == "__main__":
    report()
