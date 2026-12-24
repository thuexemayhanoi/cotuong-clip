"""Kho ván nháp AI đấu AI để tìm thế đúng đề tài của Matrix 100.

Ván nháp chạy ít nút, có chọn ngẫu nhiên giữa các nước gần bằng nhau nên KHÔNG dùng làm ván của tập.
Chỉ dùng để tìm thế; tập dựng từ thế đó phải đấu lại bằng klib.match với đủ ngân sách nút và nhật ký.

    python -m klib.pool play <hạt giống> <số ván>     # out/pool/<hạt giống>.jsonl
"""
import json
import random
import subprocess
import sys
from pathlib import Path

from engine import START, board, down, legal, step, up
from . import CACHE, OUT
from .uci import NET

POOL = OUT.parent / "pool"
NODES = 25_000


class Quick:
    """Fairy-Stockfish cục bộ, không ghi nhật ký."""

    def __init__(self, hash_mb=64):
        self.p = subprocess.Popen([str((CACHE / "fs5").resolve())], cwd=CACHE, stdin=-1, stdout=-1, text=True)
        self.send("uci")
        self.until("uciok")
        for k, v in (("UCI_Variant", "xiangqi"), ("Threads", 1), ("Hash", hash_mb), ("EvalFile", NET), ("Use NNUE", "true")):
            self.send(f"setoption name {k} value {v}")
        self.send("isready")
        self.until("readyok")

    def send(self, s):
        print(s, file=self.p.stdin, flush=True)

    def until(self, key):
        out = []
        for line in self.p.stdout:
            out.append(line.strip())
            if line.startswith(key):
                return out
        raise RuntimeError("Máy cờ dừng")

    def search(self, fen, nodes=NODES, multi=3, only=None):
        """[(nước, loại, điểm phía bên đi, biến)] xếp từ tốt nhất."""
        self.send(f"setoption name MultiPV value {multi}")
        self.send("position fen " + fen)
        self.send(f"go nodes {nodes}" + (" searchmoves " + " ".join(map(up, only)) if only else ""))
        best = {}
        for line in self.until("bestmove"):
            if " pv " not in line or "bound" in line:
                continue
            a = line.split()
            j = a.index("score")
            pv = [down(x) for x in a[a.index("pv") + 1:]]
            best[int(a[a.index("multipv") + 1])] = (pv[0], a[j + 1], int(a[j + 2]), pv)
        return [best[k] for k in sorted(best)]

    def close(self):
        self.send("quit")
        self.p.wait(5)


def scale(kind, value):
    return value if kind == "cp" else (30000 - abs(value)) * (1 if value > 0 else -1)


def play(seed, count):
    rng = random.Random(seed)
    POOL.mkdir(parents=True, exist_ok=True)
    e = Quick()
    with (POOL / f"{seed}.jsonl").open("a") as f:
        for g in range(count):
            fen, moves, evals, quiet, seen = START, [], [], 0, {}
            e.send("ucinewgame")
            while legal(fen) and len(moves) < 260 and quiet < 70 and max(seen.values(), default=0) < 3:
                n = len(moves)
                top = e.search(fen, multi=5 if n < 14 else 3)
                best = scale(*top[0][1:3])
                slack = 45 if n < 14 else (130 if rng.random() < .10 else 0)
                pick = rng.choice([t for t in top if best - scale(*t[1:3]) <= slack])
                quiet = 0 if board(fen).get(pick[0][2:]) else quiet + 1
                evals.append([best * (1 if fen.split()[1] == "w" else -1), pick[0] == top[0][0]])
                moves.append(pick[0])
                fen = step(fen, pick[0])
                key = " ".join(fen.split()[:2])
                seen[key] = seen.get(key, 0) + 1
            print(json.dumps(dict(id=f"{seed}-{g}", moves=moves, evals=evals, mate=not legal(fen))), file=f, flush=True)
    e.close()


if __name__ == "__main__":
    play(int(sys.argv[2]), int(sys.argv[3]))
