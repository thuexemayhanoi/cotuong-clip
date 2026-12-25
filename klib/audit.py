from pathlib import Path
import json
import math
from engine import load, board, ff, V, up, legal
from .uci import key, parse, CLOCKS, PIKA_NET, iccs, confirmation
from .referee import finish, agreed, DEALS
from . import digest


def require(condition, label):
    if not condition:
        raise ValueError(label)


def search_proof(record, start, moves, fen, folder):
    spec = record["spec"]
    require(
        key(spec) == record["cache_key"]
        and spec["start"] == start
        and spec["history"] == moves
        and spec["fen"] == fen,
        "Lịch sử hoặc thế sai",
    )
    with (folder / Path(record["log"]).name).open("rb") as f:
        f.seek(record["offset"])
        log = f.read(record["end"] - record["offset"]).decode().splitlines()
    restrict = spec["restrict"]
    pika = spec["engine"]["network"] == PIKA_NET
    encode = iccs if pika else up
    expected = [
        "> setoption name MultiPV value " + str(spec["multi"]),
        "> position fen " + start + (" moves " + " ".join(map(encode, moves)) if moves else ""),
        "> isready",
        "> go "
        + spec["budget"]
        + (" searchmoves " + " ".join(map(encode, restrict)) if restrict else ""),
    ]
    require([l for l in log if l.startswith("> ")] == expected, "Lệnh UCI")
    best, pv = parse(log, pika)
    require(
        best == record["bestmove"] and best in (restrict or legal(fen)) and pv == record["pv"],
        "bestmove/PV",
    )
    require(record["nodes"] == max(x["nodes"] for x in pv), "Số nút")
    for v in pv:
        ff.get_san_moves(V, fen, [up(m) for m in v["line"]])
    require(any(confirmation(spec["engine"]) in l for l in log), "Chế độ đánh giá")


def audit(folder):
    hashes = json.loads((folder / "seal.json").read_text())
    require(set(hashes) == {"game.json", "game.pgn", "red.uci", "black.uci"}, "Thiếu niêm phong")
    require(all(digest(folder / k) == v for k, v in hashes.items()), "Biên bản đã thay đổi")
    game = json.loads((folder / "game.json").read_text())
    tags, moves, fens = load(folder / "game.pgn")
    rows = game["rows"]
    require(fens[0] == game["start"] and len(rows) == len(moves), "Sai số lượt")
    require(
        tags["Result"] == game["result"] and [tags["Red"], tags["Black"]] == game["players"],
        "Sai metadata",
    )
    if game["mode"] in CLOCKS:
        base, inc = CLOCKS[game["mode"]]
        left = [base * 1000] * 2
        inc *= 1000
    for i, (m, r) in enumerate(zip(moves, rows, strict=True)):
        j = int(fens[i].split()[1] == "b")
        require(
            r["ply"] == i + 1
            and r["side"] == fens[i].split()[1]
            and r["move"] == m
            and r["before"] == fens[i]
            and r["after"] == fens[i + 1],
            i,
        )
        require(
            r["capture"] == board(fens[i]).get(m[2:])
            and r["check"] == ff.gives_check(V, fens[i], [up(m)]),
            "Chiếu/ăn",
        )
        require(not finish(fens[i], rows[:i]), "Sau kết thúc")
        s = r["search"]
        if "pids" in game:
            require(len(set(game["pids"])) == 2 and s["pid"] == game["pids"][j], "PID sai")
        search_proof(s, game["start"], moves[:i], fens[i], folder)
        require(
            s["bestmove"] == m
            and not s["spec"]["restrict"]
            and s["spec"]["engine"] == game["engines"][j],
            "Không đi đúng bestmove",
        )
        require(Path(s["log"]).name == ("red.uci", "black.uci")[j], "Nhầm tiến trình")
        if game["mode"] in CLOCKS:
            require(
                s["spec"]["budget"] == f"wtime {left[0]} btime {left[1]} winc {inc} binc {inc}",
                "Lệnh giờ",
            )
            require(
                left == r["clock_before"] and math.ceil(1000 * s["seconds"]) < left[j], "Hết giờ"
            )
            left[j] += inc - math.ceil(1000 * s["seconds"])
            require(left == r["clock_after"], "Đồng hồ sau")
        else:
            require(s["spec"]["budget"] == f"nodes {game['nodes']}", "Giới hạn nút")
    end = finish(fens[-1], rows)
    if end:
        require(end == (game["result"], game["reason"]), "Sai kết quả")
    elif game["reason"] in DEALS:
        limits = DEALS[game["reason"]]
        require(game["result"] == "1/2-1/2" and agreed(rows, *limits) and not any(agreed(rows[:i], *limits) for i in range(len(rows))), "Thỏa thuận hòa")
    elif game["result"] != "*":
        j = int(fens[-1].split()[1] == "b")
        require(
            game["mode"] in CLOCKS
            and game["reason"] == "WXF 3.1B hết giờ"
            and game["timeout"]["side"] == j
            and game["timeout"]["left"] == left[j]
            and game["result"] == ("1-0" if j else "0-1"),
            "Kết thúc không có căn cứ",
        )
    require(game["rankable"] == (game["result"] != "*"), "Xếp hạng")
    return game


if __name__ == "__main__":
    import sys

    g = audit(Path(sys.argv[1]))
    print(g["players"], len(g["rows"]), g["result"], g["reason"])
