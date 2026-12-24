"""Chuỗi dựng một tập dài của Matrix 100 (AI đấu AI), theo đúng các bước CP16 trong README.

    python -m klib.m100 play D01     # ván chính từ thế xuất phát trong klib/scripts/ep/D01.json, có nhật ký và niêm phong
    python -m klib.m100 deep D01     # đo sâu các lượt ứng viên nhánh, thêm khảo sát nhiều nước ở lượt trong "survey"
    python -m klib.m100 film D01     # kiểm lời → plan → giọng → dựng (thủy vân XQW1) → videoqa, master → cổng tên MC

Không tự đăng. Bước nào có đầu ra hợp lệ thì bỏ qua để chạy tiếp sau khi máy dừng.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

from . import OUT
from . import longform as L
from .audit import require

ROOT = Path(__file__).resolve().parents[1]
LOGS = ROOT / "cache/m100"
NODES = 1_200_000
RED, BLACK = "Xích Long", "Huyền Cơ"


def play(code):
    from .match import trial

    data = L.spec(code)
    folder = OUT / data["source"]
    if (folder / "seal.json").exists():
        return L.game(data)
    require(not folder.exists(), ("Ván dở dang, xóa thư mục rồi đấu lại", str(folder)))
    trial(folder, data.get("players", [RED, BLACK]), start=L.start_fen(data), nodes=data.get("nodes", NODES), hash_mb=256)
    return L.game(data)


def deep(code):
    data = L.spec(code)
    for ply in data.get("survey", []):
        L.survey(code, int(ply))
    L.deep(code)


def run(cmd, log):
    LOGS.mkdir(parents=True, exist_ok=True)
    t = time.time()
    with (LOGS / log).open("w") as f:
        r = subprocess.run(cmd, shell=True, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    print(log, "mã", r.returncode, round(time.time() - t), "giây", flush=True)
    require(r.returncode == 0, ("Lỗi, xem", str(LOGS / log)))


def film(code):
    from .finish import finish

    py = sys.executable
    L.check_opening(code)
    L.check(code)
    if not (OUT / f"{code}.mp4").exists():
        run(f"{py} -m klib.longform build {code}", f"{code}_plan.log")
        run(" & ".join(f"cache/v5/tts/bin/python -m klib.speech out/v5/{code}.json --shard={k}/2" for k in range(2)) + " & wait", f"{code}_tts.log")
        run(f"cache/v5/tts/bin/python -m klib.speech out/v5/{code}.json", f"{code}_tts2.log")
        run(f"{py} -m klib.studio out/v5/{code}.json", f"{code}_studio.log")
    if not (OUT / f"{code}.namegate.json").exists() or not (OUT / f"{code}_preview720.mp4").exists():
        t = time.time()
        finish(code, LOGS, threads=2)
        print("kiểm và master", round(time.time() - t), "giây", flush=True)
    print(code, "xong", (OUT / f"{code}_master.mp4").stat().st_size // 2**20, "MiB", flush=True)


if __name__ == "__main__":
    {"play": play, "deep": deep, "film": film}[sys.argv[1]](sys.argv[2])
