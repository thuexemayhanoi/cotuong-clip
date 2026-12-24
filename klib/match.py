"""Trận đấu độc lập. Cả hai ván cùng thế xuất phát, không ép khai cuộc."""

from pathlib import Path
import math, argparse, json
from engine import V, START, ff, board, step, up
from . import OUT, save, digest
from .referee import finish, agreed, AGREED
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
    agree=False,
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
            end = finish(fen, rows) or (("1/2-1/2", AGREED) if agree and agreed(rows) else None)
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
    a.add_argument("--library", type=Path, help="Kho USE có sẵn, chỉ đọc")
    args = a.parse_args()
    names = ["Xích Long", "Huyền Cơ"]
    from contextlib import ExitStack, closing

    with ExitStack() as context:
        lookup = None
        if args.library:
            import sqlite3
            from .knowledge import hints

            db = context.enter_context(
                closing(sqlite3.connect(args.library.resolve().as_uri() + "?mode=ro", uri=True))
            )
            if db.execute("SELECT label FROM _scope").fetchall() != [("USE",)]:
                raise PermissionError("Kho không đạt USE")
            tb = json.loads((OUT / "krk.json").read_text()) if (OUT / "krk.json").exists() else None

            def lookup(fen, moves, name):
                return hints(db, fen, moves, name, tb)

        for key, direction in (
            [("", 1)] if args.single or args.pilot else [("first", 1), ("return", -1)]
        ):
            trial(
                args.dest / key,
                names[::direction],
                args.mode,
                lookup=lookup,
                nodes=500000 if args.pilot else args.nodes,
                engines=args.engines[::direction],
                threads=args.threads,
                hash_mb=args.hash_mb,
            )
