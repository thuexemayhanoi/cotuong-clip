"""Trận đấu độc lập. Cả hai ván cùng thế xuất phát, không ép khai cuộc."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import math, argparse, json
from engine import V, START, ff, legal, board, step, up
from . import OUT, save, digest
from .referee import finish
from .uci import UCI, CLOCKS


def elapsed(ms, seconds, inc):
    used = math.ceil(seconds * 1000)
    if used >= ms:
        raise TimeoutError()
    return ms - used + inc


def trial(
    folder,
    players,
    mode="rapid",
    *,
    start=START,
    lookup=None,
    limit=500,
    nodes=None,
    engines=("fairy", "fairy"),
    threads=1,
    hash_mb=128,
):
    folder.mkdir(parents=True, exist_ok=False)
    base, plus = CLOCKS[mode]
    clocks = [base * 1000] * 2
    inc = plus * 1000
    if nodes is not None and nodes < 500000:
        raise ValueError("Ngân sách thử quá thấp")
    rows = []
    game = dict(
        label="AI đấu AI",
        players=players,
        mode=mode if not nodes else "nodes",
        nodes=nodes,
        start=start,
        rows=rows,
    )
    moves = []
    fen = start
    options = dict(threads=threads, hash_mb=hash_mb)
    with (
        UCI(folder / "red.uci", kind=engines[0], **options) as red,
        UCI(folder / "black.uci", kind=engines[1], **options) as black,
    ):
        bots = [red, black]
        game["pids"] = [e.p.pid for e in bots]
        game["scope"] = "research" if "pika" in engines else "internal"
        game["engines"] = [e.info for e in bots]
        for i in range(limit + 1):
            end = finish(fen, rows)
            if end or i == limit:
                result, reason = end or ("*", "giới hạn kỹ thuật")
                break
            j = int(fen.split()[1] == "b")
            hint = lookup(fen, moves, players[j]) if lookup else []
            try:
                before = clocks[:] if not nodes else None
                if nodes:
                    rec = bots[j].search(moves, start=start, nodes=nodes)
                else:
                    rec = bots[j].search(moves, start=start, clock=clocks, inc=inc)
                    clocks[j] = elapsed(clocks[j], rec["seconds"], inc)
            except TimeoutError as exc:
                if nodes or str(exc) not in ("", "bestmove ", "Hết giờ"):
                    raise
                game["timeout"] = dict(side=j, left=clocks[j], deadline=str(exc))
                result, reason = ("1-0" if j else "0-1", "WXF 3.1B hết giờ")
                break
            m = rec["bestmove"]
            nxt = step(fen, m)
            rows.append(
                dict(
                    ply=i + 1,
                    side=fen.split()[1],
                    move=m,
                    before=fen,
                    after=nxt,
                    capture=board(fen).get(m[2:]),
                    check=ff.gives_check(V, fen, [up(m)]),
                    hint=hint,
                    search=rec,
                    clock_before=before,
                    clock_after=clocks[:] if not nodes else None,
                )
            )
            moves.append(m)
            fen = nxt
            save(folder / "checkpoint.json", game)
            print(folder.name, i + 1, m, rec["nodes"], clocks if not nodes else "", flush=True)
    game.update(result=result, reason=reason, rankable=result != "*")
    with (folder / "game.json").open("x") as f:
        json.dump(game, f, ensure_ascii=False, indent=2)
    tags = dict(
        Event="AI đấu AI • V5",
        Red=players[0],
        Black=players[1],
        FEN=start,
        Result=result,
        TimeControl="-" if nodes else f"{base}+{plus}",
    )
    with (folder / "game.pgn").open("x") as f:
        f.write(
            "".join(f'[{k} "{v}"]\n' for k, v in tags.items())
            + "\n"
            + " ".join(moves)
            + " "
            + result
            + "\n"
        )
    save(
        folder / "seal.json",
        {file: digest(folder / file) for file in ["game.json", "game.pgn", "red.uci", "black.uci"]},
    )
    print(folder, result, reason, flush=True)
    return result


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("dest", type=Path)
    a.add_argument("--mode", choices=CLOCKS, default="rapid")
    a.add_argument("--pilot", action="store_true", help="Một ván thử 500.000 nodes mỗi lượt")
    a.add_argument("--engines", nargs=2, choices=["fairy", "pika"], default=["fairy", "fairy"])
    a.add_argument("--threads", type=int, default=4)
    a.add_argument("--hash-mb", type=int, default=512)
    a.add_argument("--nodes", type=int)
    a.add_argument("--single", action="store_true")
    args = a.parse_args()
    names = ["Xích Long", "Huyền Cơ"]
    if args.pilot:
        trial(args.dest, names, nodes=500000)
    else:
        for key, direction in [("", 1)] if args.single else [("first", 1), ("return", -1)]:
            trial(
                args.dest / key,
                names[::direction],
                args.mode,
                nodes=args.nodes,
                engines=args.engines[::direction],
                threads=args.threads,
                hash_mb=args.hash_mb,
            )
