"""Đấu thử nhanh từ một thế để biết trước độ dài và kết cục, tránh phí công đấu chính.

    python -m klib.rollout "<fen>" [số nút]      # hoặc truyền nhiều fen
"""
import sys

from engine import board, legal, step
from .pool import Quick, scale


def rollout(e, fen, nodes=60_000, cap=200):
    n, quiet, last, caps = 0, 0, 0, 0
    e.send("ucinewgame")
    while legal(fen) and n < cap:
        m = e.search(fen, nodes, 1)[0]
        v = scale(*m[1:3]) * (1 if fen.split()[1] == "w" else -1)
        took = board(fen).get(m[0][2:])
        caps += bool(took)
        quiet = 0 if took or abs(v) > 10 else quiet + 1
        fen, last, n = step(fen, m[0]), v, n + 1
        if quiet >= 30:
            return n, "hòa", caps
    if not legal(fen):
        return n, "Đen thắng" if fen.split()[1] == "w" else "Đỏ thắng", caps
    return n, f"dở {last:+d}", caps


if __name__ == "__main__":
    args = sys.argv[1:]
    nodes = int(args.pop()) if args[-1].isdigit() else 60_000
    e = Quick(128)
    for f in args:
        print(*rollout(e, f, nodes), "|", f, flush=True)
    e.close()
