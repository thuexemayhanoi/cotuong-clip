"""Chuỗi dựng một tập dài của Matrix 100 (AI đấu AI), theo đúng các bước CP16 trong README.

    python -m klib.m100 play D01     # ván chính từ thế xuất phát trong klib/scripts/ep/D01.json, có nhật ký và niêm phong
    python -m klib.m100 deep D01     # đo sâu các lượt ứng viên nhánh, thêm khảo sát nhiều nước ở lượt trong "survey"
    python -m klib.m100 film D01     # kiểm lời → plan → giọng → dựng (thủy vân XQW1) → videoqa, master → cổng tên MC
    python -m klib.m100 render D01   # nửa đầu của film; finish D01 là nửa sau, chờ render xong rồi chạy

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
    for part in [data] + data.get("more", []):  # tập so nhiều thế: mỗi thế một ván riêng
        folder = OUT / part["source"]
        if (folder / "seal.json").exists():
            continue
        require(not folder.exists(), ("Ván dở dang, xóa thư mục rồi đấu lại", str(folder)))
        trial(folder, data.get("players", [RED, BLACK]), start=L.start_fen(part), nodes=data.get("nodes", NODES), hash_mb=256, agree=data.get("agree", True))
    return L.game(data)


def cut(code):
    """Ván đã đấu tới hết luật đếm trước khi có quy tắc thỏa thuận hòa: dừng ở đúng lượt mà quy tắc đó sẽ dừng.
    Máy chạy một luồng, đủ số nút, nên các nước trước điểm dừng không đổi. Ván gốc giữ trong <nguồn>_goc."""
    from . import digest, save
    from .referee import deal

    folder = OUT / L.spec(code)["source"]
    old = folder.with_name(folder.name + "_goc")
    require(not old.exists(), "Đã cắt rồi")
    game = json.loads((folder / "game.json").read_text())
    n = next((i for i in range(1, len(game["rows"]) + 1) if deal(game["rows"][:i])), None)
    require(n, "Ván không có đoạn thỏa thuận hòa")
    folder.rename(old)
    folder.mkdir()
    for name in ("red.uci", "black.uci"):
        (folder / name).write_bytes((old / name).read_bytes())
    game.update(rows=game["rows"][:n], result="1/2-1/2", reason=deal(game["rows"][:n]), rankable=True)
    save(folder / "game.json", game)
    text = (old / "game.pgn").read_text()
    head, body = text.rsplit("\n\n", 1)
    head = "\n".join(f'[Result "1/2-1/2"]' if x.startswith("[Result ") else x for x in head.splitlines())
    (folder / "game.pgn").write_text(head + "\n\n" + " ".join(body.split()[:n]) + " 1/2-1/2\n")
    save(folder / "seal.json", {x: digest(folder / x) for x in ("game.json", "game.pgn", "red.uci", "black.uci")})
    print(code, "dừng ở lượt", n, "ván gốc dài", len(json.loads((old / "game.json").read_text())["rows"]))
    L.game(L.spec(code))


def deep(code):
    """Khóa "pair" trong hồ sơ: {"lượt": [nước A, nước B]}, hai cách đi mà tập cần so. Nước nào không được chọn trong
    ván thật thì thành nhánh; nếu ván đi nước thứ ba thì so với nước A."""
    data = L.spec(code)
    if data.get("pair"):
        rows = L.game(data)["rows"]
        for ply, moves in data["pair"].items():
            played = rows[int(ply) - 1]["move"]
            data.setdefault("alternatives", {})[ply] = next(m for m in moves if m != played)
        (L.EP / f"{code}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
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


def render(code):
    """Kiểm lời → plan → giọng → dựng, có thủy vân XQW1. Xong thì để dấu cache/m100/<MÃ>.dung cho làn hoàn thiện."""
    py = sys.executable
    L.check_opening(code)
    L.check(code)
    mark = LOGS / f"{code}.dung"
    if not mark.exists():
        run(f"{py} -m klib.longform build {code}", f"{code}_plan.log")
        run(" & ".join(f"cache/v5/tts/bin/python -m klib.speech out/v5/{code}.json --shard={k}/2" for k in range(2)) + " & wait", f"{code}_tts.log")
        run(f"cache/v5/tts/bin/python -m klib.speech out/v5/{code}.json", f"{code}_tts2.log")
        run(f"XQ_X264=veryfast:21 {py} -m klib.studio out/v5/{code}.json", f"{code}_studio.log")
        mark.write_text("")


def finish(code):
    """Đo hậu kỳ, chuẩn âm lượng và cổng tên MC trên đúng tệp giao 1080p (bỏ bản xem trước 720p để đỡ tốn máy).
    Chạy được song song với việc dựng tập sau: tự chờ tới khi tập này dựng xong."""
    py = sys.executable
    while not (LOGS / f"{code}.dung").exists():
        time.sleep(5)
    master, gate = OUT / f"{code}_master.mp4", OUT / f"{code}.namegate.json"
    if not (OUT / f"{code}.qa.json").exists():
        run(f"{py} -m klib.videoqa out/v5/{code}.mp4", f"qa_{code}.log")
    if not master.exists():
        run(f"{py} -m klib.master out/v5/{code}.mp4 out/v5/{code}_master.part.mp4", f"master_{code}.log")
        (OUT / f"{code}_master.part.mp4").rename(master)
    require(master.stat().st_size < 395 * 2**20, ("Tệp giao quá 400 MiB", code))
    if not gate.exists() or json.loads(gate.read_text()).get("status") != "PASS":
        run(f"{py} -m klib.namegate post out/v5/{code}_master.mp4 --threads=2", f"namegate_{code}.log")
    require(json.loads(gate.read_text())["status"] == "PASS", ("Cổng tên MC", code))
    print(code, "xong", master.stat().st_size // 2**20, "MiB", flush=True)


def film(code):
    render(code)
    finish(code)


if __name__ == "__main__":
    {"play": play, "cut": cut, "deep": deep, "render": render, "finish": finish, "film": film}[sys.argv[1]](sys.argv[2])
