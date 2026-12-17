"""So cùng thế và lịch sử với hash trắng. Thang cp riêng cho từng engine."""

import time, sys, json
from pathlib import Path
from engine import load
from .uci import UCI
from .audit import search_proof
from . import save, OUT


def bench(dest):
    dest.mkdir(exist_ok=False, parents=True)
    _, moves, fens = load(Path(__file__).parent / "evidence/control.pgn")
    t = time.monotonic()
    records = []
    for name in ("pika", "fairy"):
        for threads, mb in [(1, 128), (2, 128), (4, 128), (4, 512), (4, 1024)]:
            with UCI(dest / f"{name}-{threads}-{mb}.uci", threads, kind=name, hash_mb=mb) as bot:
                for ply in [23, 1, 109] if mb == 512 else [23]:
                    for budget in [500000, 1000000, 5000000, 10000000] if mb == 512 else [1000000]:
                        bot.new()
                        res = bot.search(moves[: ply - 1], nodes=budget)
                        search_proof(res, fens[0], moves[: ply - 1], fens[ply - 1], dest)
                        v = res["pv"][0]
                        save(dest / f"{name}-{threads}-{mb}-{ply}-{budget}.json", res)
                        record = dict(
                            engine=name,
                            threads=threads,
                            hash_mb=mb,
                            ply=ply,
                            budget=budget,
                            actual=res["nodes"],
                            depth=v["depth"],
                            score=v["value"],
                            kind=v["kind"],
                            bound=v["bound"],
                            bestmove=res["bestmove"],
                            pv=v["line"],
                            ms=round(res["seconds"] * 1000),
                            nps=v["nps"],
                            peak_kib=res["peak_kib"],
                        )
                        print(
                            name,
                            threads,
                            mb,
                            ply,
                            budget,
                            v["depth"],
                            record["ms"],
                            res["bestmove"],
                            flush=True,
                        )
                        records.append(record)
                        save(
                            dest / "measurements.json",
                            dict(seconds=time.monotonic() - t, rows=records),
                        )


if __name__ == "__main__":
    bench(Path(sys.argv[1]))
