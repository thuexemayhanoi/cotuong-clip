"""Chuỗi dựng một tập dài của Matrix 100 (AI đấu AI), theo đúng các bước CP16 trong README.

    python -m klib.m100 play D01     # ván chính từ thế xuất phát trong klib/scripts/ep/D01.json, có nhật ký và niêm phong
    python -m klib.m100 deep D01     # đo sâu các lượt ứng viên nhánh, thêm khảo sát nhiều nước ở lượt trong "survey"
    python -m klib.m100 film D01     # kiểm lời → plan → giọng → dựng (thủy vân XQW1) → videoqa, master → cổng tên MC
    python -m klib.m100 note D01     # sau khi giao: cất PGN, ghi trạng thái vào MATRIX_100
    python -m klib.m100 render D01   # nửa đầu của film; finish D01 là nửa sau, chờ render xong rồi chạy

Không tự đăng. Bước nào có đầu ra hợp lệ thì bỏ qua để chạy tiếp sau khi máy dừng.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

from . import OUT, binh, digest
from . import longform as L
from .audit import require

ROOT = Path(__file__).resolve().parents[1]
LOGS = ROOT / "cache/m100"
NODES = 1_200_000
RED, BLACK = "Xích Long", "Huyền Cơ"


def play(code):
    from .match import trial

    binh.enable_unwritten(L.EP, code)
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


def rejudge(code):
    """Xử lại ván dừng ở "*" vì lặp thế khi luật mới kết luận được: nước đi giữ nguyên, chỉ đổi kết quả và niêm phong."""
    from . import digest, save
    from .referee import finish as verdict

    folder = OUT / L.spec(code)["source"]
    game = json.loads((folder / "game.json").read_text())
    require(game["result"] == "*", "Ván đã có kết quả")
    got = verdict(game["rows"][-1]["after"], game["rows"])
    require(got and got[0] != "*", ("Vẫn cần trọng tài", got))
    game.update(result=got[0], reason=got[1], rankable=True)
    save(folder / "game.json", game)
    text = (folder / "game.pgn").read_text()
    require(text.rstrip().endswith("*"), "PGN lạ")
    text = "\n".join(f'[Result "{got[0]}"]' if x.startswith("[Result ") else x for x in text.rstrip().splitlines())
    (folder / "game.pgn").write_text(text[:-1] + got[0] + "\n")
    save(folder / "seal.json", {x: digest(folder / x) for x in ("game.json", "game.pgn", "red.uci", "black.uci")})
    print(code, *got)
    L.game(L.spec(code))


def deep(code):
    """Khóa "pair" trong hồ sơ: {"lượt": [nước A, nước B]}, hai cách đi mà tập cần so. Nước nào không được chọn trong
    ván thật thì thành nhánh; nếu ván đi nước thứ ba thì so với nước A."""
    binh.enable_unwritten(L.EP, code)
    data = L.spec(code)
    if any(":" in k for name in ("pair", "alternatives") for k in data.get(name, {})):
        # Khóa "nguồn:lượt" (lượt trong riêng ván đó) → lượt chung của cả tập, chỉ biết được sau khi đấu xong.
        skip = {x["source"]: n for x, (n, _) in zip([data, *data.get("more", [])], L.game(data)["parts"], strict=True)}
        for name in ("pair", "alternatives"):
            if name in data:
                data[name] = {str(skip[k.split(":")[0]] + int(k.split(":")[1])) if ":" in k else k: v for k, v in data[name].items()}
        (L.EP / f"{code}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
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


def check_resume(code):
    data = L.spec(code)
    if binh.active(data):
        lines = L.load_script(code)
        binh.approval(L.EP, data, lines)
        binh.check_saved(OUT, code, data, lines)


def check_delivery(code, data, gate, qa):
    """Xác nhận đúng bản phim PV9 đã kiểm, kể cả khi dùng lại kết quả từ lần chạy trước."""
    if not binh.active(data):
        return
    src = OUT / f"{code}.mp4"
    master = OUT / f"{code}_master.mp4"
    require(gate.get("complete") and gate.get("sha256") == digest(master), "Cổng tên MC khác bản giao")
    require(qa.get("sha256") == digest(src) and qa.get("commentary_sha256") ==
            binh.fingerprint(data, L.load_script(code)), "Cần kiểm lại hình và lời trên đúng phim")
    require(qa["min_audio_correlation"] >= .99 and qa["max_pcm_lag_ms"] <= 1,
            "Đồng bộ âm thanh dưới chuẩn PV9")


def render(code):
    """Kiểm lời → plan → giọng → dựng, có thủy vân XQW1. Xong thì để dấu cache/m100/<MÃ>.dung cho làn hoàn thiện."""
    py = sys.executable
    L.check_opening(code)
    L.check(code)
    mark = LOGS / f"{code}.dung"
    if mark.exists():
        check_resume(code)
    else:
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
    check_resume(code)
    master, gate = OUT / f"{code}_master.mp4", OUT / f"{code}.namegate.json"
    if not (OUT / f"{code}.qa.json").exists():
        run(f"{py} -m klib.videoqa out/v5/{code}.mp4", f"qa_{code}.log")
    if not master.exists():
        run(f"{py} -m klib.master out/v5/{code}.mp4 out/v5/{code}_master.part.mp4", f"master_{code}.log")
        (OUT / f"{code}_master.part.mp4").rename(master)
    require(master.stat().st_size < 395 * 2**20, ("Tệp giao quá 400 MiB", code))
    if not gate.exists() or json.loads(gate.read_text()).get("status") != "PASS":
        run(f"{py} -m klib.namegate post out/v5/{code}_master.mp4 --threads=2", f"namegate_{code}.log")
    result = json.loads(gate.read_text())
    require(result["status"] == "PASS", ("Cổng tên MC", code))
    check_delivery(code, L.spec(code), result, json.loads((OUT / f"{code}.qa.json").read_text()))
    print(code, "xong", master.stat().st_size // 2**20, "MiB", flush=True)


def note(code):
    """Tập đã qua cổng: cất PGN vào klib/evidence/M100, ghi trạng thái vào MATRIX_100.xlsx (sửa thẳng XML để giữ
    định dạng) và một dòng vào bảng lô 2 của MATRIX_100.md. QA để nguyên "Chưa kiểm": máy không tự duyệt nội dung."""
    import re
    import shutil
    import zipfile
    from html import escape

    check_resume(code)
    data = L.spec(code)
    g = L.game(data)
    gate = json.loads((OUT / f"{code}.namegate.json").read_text())
    qa = json.loads((OUT / f"{code}.qa.json").read_text())
    require(gate["status"] == "PASS" and gate["complete"], "Chưa qua cổng")
    check_delivery(code, data, gate, qa)
    home = ROOT / "klib/evidence/M100"
    home.mkdir(parents=True, exist_ok=True)
    for part in [data] + data.get("more", []):
        shutil.copyfile(OUT / part["source"] / "game.pgn", home / f"{part['source']}.pgn")
    book = ROOT / "MATRIX_100.xlsx"
    with zipfile.ZipFile(book) as z:
        files = [(i, z.read(i)) for i in z.infolist()]
    texts = dict((i.filename, b) for i, b in files)
    strings = [re.sub(r"<[^>]+>", "", x) for x in re.findall(r"<si>(.*?)</si>", texts["xl/sharedStrings.xml"].decode(), re.S)]
    sheet = next(n for n in texts if n.startswith("xl/worksheets/sheet") and b'"Q6:Q105"' in texts[n])
    xml = texts[sheet].decode()
    row = next(r for r, v in re.findall(r'<c r="B(\d+)"[^>]*t="s"[^>]*><v>(\d+)</v>', xml) if strings[int(v)] == code)
    start = data.get("fen") and "thế tự soạn" or (f"{len(data['prefix'])} lượt đầu dựng sẵn" if data.get("prefix") else "thế gốc")
    more = f" + {len(data['more'])} thế nữa" if data.get("more") else ""
    for col, value in (("Q", "Đã render"), ("S", f"{data['source']} • {start}{more} • klib/evidence/M100/{data['source']}.pgn")):
        cell = re.compile(rf'<c r="{col}{row}"((?: s="\d+")?)[^>]*?(?:/>|>.*?</c>)', re.S)
        require(len(cell.findall(xml)) == 1, ("Ô", col, row))
        xml = cell.sub(lambda m: f'<c r="{col}{row}"{m.group(1)} t="inlineStr"><is><t>{escape(value)}</t></is></c>', xml)
    with zipfile.ZipFile(book.with_suffix(".tmp"), "w", zipfile.ZIP_DEFLATED) as z:
        for i, b in files:
            z.writestr(i, xml.encode() if i.filename == sheet else b)
    book.with_suffix(".tmp").replace(book)
    page = ROOT / "MATRIX_100.md"
    text, head = page.read_text(), "## Lô 2 • tập P1 còn lại, P2, P3"
    if head not in text:
        text = text.rstrip() + f"\n\n{head}\n\nDựng bằng `klib.m100`. QA vẫn `Chưa kiểm`: máy đã kiểm nước đi, điểm số và cổng tên MC, chưa có người nghe hết.\n\n| Tập | Ván | Số lượt | Kết quả | Dài | Kiểm hình |\n|---|---|---|---|---|---|\n"
    seconds = round(json.loads((OUT / f"{code}.timeline.json").read_text())["frames"] / 30)
    moves = sum(bool(r["move"]) for r in g["rows"])
    line = f"| {code} | {data['source']}, {start}{more} | {moves} | {L.result_name(g['result'])} | {seconds // 60}:{seconds % 60:02} | {qa.get('main', moves)}/{moves} nước |\n"
    text = "".join(x for x in text.splitlines(True) if not x.startswith(f"| {code} | {data['source']},")).rstrip() + "\n" + line
    page.write_text(text)
    print(line.strip())


def film(code):
    render(code)
    finish(code)


if __name__ == "__main__":
    {"play": play, "cut": cut, "rejudge": rejudge, "deep": deep, "render": render, "finish": finish, "film": film, "note": note}[sys.argv[1]](sys.argv[2])
