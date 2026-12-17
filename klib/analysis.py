"""Tách hậu kiểm khỏi tiến trình thi đấu, giữ đủ đường diễn và bằng chứng."""

import json, argparse
from pathlib import Path
from engine import legal
from .audit import audit, require, search_proof
from .uci import UCI, key
from . import save, digest


def inspect(g, folder, plies, threads=1, minimum=650000, multi=1, exclude=False):
    rows = g["rows"]
    moves = [r["move"] for r in rows]
    folder.mkdir(parents=True, exist_ok=True)
    run = folder / ("analyse" + str(len(list(folder.glob("*.uci")))) + ".uci")
    with UCI(run, threads=threads) as engine:
        for i in plies:
            r = rows[i - 1]
            fen = r["before"]
            target = max(minimum, int(r["search"]["nodes"] * 1.1) + 1)
            for suffix, restriction in [
                ("", []),
                ("_other", [m for m in legal(fen) if m != r["move"]]),
            ]:
                if suffix and (not exclude or not restriction):
                    continue
                path = folder / f"{i:03}{suffix}.json"
                if path.exists():
                    s = json.loads(path.read_text())
                else:
                    if multi > 1 or exclude:
                        engine.new()
                    s = engine.search(
                        moves[: i - 1],
                        start=g["start"],
                        nodes=target,
                        multi=1 if suffix else multi,
                        restrict=restriction,
                    )
                    save(path, s)
                search_proof(s, g["start"], moves[: i - 1], fen, folder)
                require(
                    s["spec"]["budget"] == f"nodes {target}"
                    and s["spec"]["restrict"] == restriction
                    and s["spec"]["multi"] == min(len(legal(fen)), 1 if suffix else multi),
                    "Cấu hình lượt đo",
                )
                print(i, suffix, s["bestmove"], s["nodes"], flush=True)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("src", type=Path)
    a.add_argument("dest", type=Path)
    a.add_argument("--threads", type=int, default=1)
    a.add_argument("--multi", type=int, default=1)
    a.add_argument("--exclude", action="store_true")
    a.add_argument("--plies", nargs="+", type=int)
    a.add_argument("--minimum", type=int, default=650000)
    x = a.parse_args()
    g = audit(x.src)
    inspect(
        g, x.dest, x.plies or range(1, len(g["rows"]) + 1), x.threads, x.minimum, x.multi, x.exclude
    )
