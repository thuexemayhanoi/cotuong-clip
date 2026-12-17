"""Đối chứng tra cứu trên cùng lịch sử, không chấm Elo qua các thế đã thấy."""

import json
import sqlite3
import time
import sys
from contextlib import closing
from pathlib import Path
from engine import legal, load
from . import OUT, save
from .audit import require, search_proof
from .knowledge import hints
from .uci import UCI, NET_HASH


def compare(dest):
    dest.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    groups = ["engine", "opening", "klib", "profile"]
    samples = []
    tb = json.loads((OUT / "krk.json").read_text())
    with closing(
        sqlite3.connect((OUT / "knowledge.sqlite").resolve().as_uri() + "?mode=ro", uri=True)
    ) as db:
        require(db.execute("SELECT label FROM _scope").fetchall() == [("USE",)], "Kho chưa duyệt")
        for group in ["reference", *groups]:
            with UCI(dest / (group + ".uci"), threads=1, hash_mb=512) as bot:
                require(bot.info["network"] == NET_HASH, "Chưa có mạng")
                for name, ply in [
                    ("first", 1),
                    ("return", 2),
                    ("first", 13),
                    ("first", 42),
                    ("return", 36),
                    ("masters", 286),
                ]:
                    tags, moves, fens = load(Path(__file__).parent / "evidence" / (name + ".pgn"))
                    f = fens[ply - 1]
                    hist = moves[: ply - 1]
                    player = tags["Red" if ply % 2 else "Black"]
                    bot.new()
                    t = time.monotonic()
                    advice = (
                        []
                        if group in ("engine", "reference")
                        else hints(
                            db,
                            f,
                            hist,
                            player if group == "profile" else None,
                            tb,
                            book_only=group == "opening",
                        )
                    )
                    cost = (time.monotonic() - t) * 1000
                    r = bot.search(hist, nodes=5000000 if group == "reference" else 1000000)
                    search_proof(r, fens[0], hist, f, dest)
                    require(r["bestmove"] in legal(f) and not r["spec"]["restrict"], "Sai nước")
                    save(dest / f"{group}-{name}-{ply}.json", r)
                    v = r["pv"][0]
                    record = dict(
                        group=group,
                        game=name,
                        ply=ply,
                        profile=player if group == "profile" else None,
                        hints=advice,
                        lookup_ms=round(cost, 3),
                        seconds=r["seconds"],
                        nodes=r["nodes"],
                        depth=v["depth"],
                        peak_kib=r["peak_kib"],
                        bestmove=r["bestmove"],
                        kind=v["kind"],
                        value=v["value"],
                        bound=v["bound"],
                    )
                    if group != "reference":
                        ref = next(
                            x
                            for x in samples
                            if x["group"] == "reference" and x["game"] == name and x["ply"] == ply
                        )
                        record["match"] = record["bestmove"] == ref["bestmove"]
                        if record["kind"] == ref["kind"] == "cp" and not (
                            v["bound"] or ref["bound"]
                        ):
                            record["abs_cp"] = abs(v["value"] - ref["value"])
                    samples.append(record)
                    print(group, name, ply, record["bestmove"], flush=True)
                    save(
                        dest / "report.json",
                        dict(seconds=time.monotonic() - start, samples=samples),
                    )


if __name__ == "__main__":
    compare(Path(sys.argv[1]))
