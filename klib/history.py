"""Ván lịch sử có thật cho các loạt kỳ phổ (Tam Hùng Kỳ Đài, Lâm Dịch Tiên – Vô Địch Trung Pháo). Máy chỉ chấm điểm, không chọn nước.

Kỳ phổ gốc nằm trong Git (klib/records/<MÃ>.json): người chơi, giải, năm, kết quả, chuỗi nước
và các nguồn đã đối chiếu. Một kỳ phổ chỉ được dùng khi ít nhất hai trang độc lập cho đúng cùng
chuỗi nước và cùng kết quả. Nguồn lệch (thiếu đuôi, khác nước) vẫn ghi lại nhưng không được tính.
Ngoại lệ duy nhất, chủ kênh duyệt 22/12/2026: ván giữa Hồ Vinh Hoa và Vương Gia Lương chỉ cần một nguồn (ONE_SOURCE).

Máy chấm mọi thế của ván (trước mỗi nước và thế cuối), MultiPV 2, cùng một giới hạn nút, có nhật ký
UCI trong out/v5/history/<MÃ>. audit() kiểm niêm phong, kỳ phổ gốc và từng lần tìm, rồi trả cùng
dạng biên bản như audit.audit cho bộ dựng tập dài.

    python -m klib.history verify TH01
    python -m klib.history analyse TH01
    python -m klib.history audit TH01
"""

from collections import defaultdict
from pathlib import Path
import hashlib
import json
import re
import sys
from engine import START, board, legal, step, ff, V, up
from . import OUT, digest, save
from .audit import require, search_proof

RECORDS = Path(__file__).parent / "records"
NODES = 1_000_000
MULTI = 2
ONE_SOURCE = frozenset({"胡荣华", "王嘉良"})  # Hồ Vinh Hoa – Vương Gia Lương; muốn thêm cặp khác phải được chủ kênh duyệt
RESULTS = {"1-0": "Đỏ thắng", "0-1": "Đen thắng", "1/2-1/2": "hòa"}


def moves_sha(moves):
    return hashlib.sha1(" ".join(moves).encode()).hexdigest()


def path(rid):
    return RECORDS / f"{rid}.json"


def folder(rid):
    return OUT / "history" / rid


def support(data):
    """Số nguồn độc lập xác nhận từng lượt, điểm dừng và kết quả.

    Nguồn ghi chuỗi nước (có thể chỉ một đoạn đầu). Một lượt được tính cho nguồn khi nước ở đúng
    lượt đó trùng kỳ phổ chuẩn. Đổi thứ tự nước (cùng thế) vẫn bị tính là lệch ở các lượt đổi chỗ.
    """
    moves = data["moves"]
    sites = defaultdict(set)
    ends, results = set(), set()
    for s in data["sources"]:
        theirs = re.findall("....", s.get("moves", ""))
        for i, m in enumerate(theirs[: len(moves)]):
            if m == moves[i]:
                sites[i + 1].add(s["site"])
        if s.get("ends_at") == len(moves):
            ends.add(s["site"])
        if s.get("result") == data["result"]:
            results.add(s["site"])
    return {k: sorted(v) for k, v in sites.items()}, sorted(ends), sorted(results)


def needed(data):
    """Số nguồn tối thiểu cho từng lượt, điểm dừng và kết quả."""
    return 1 if {data["red"]["zh"], data["black"]["zh"]} == ONE_SOURCE else 2


def single(data):
    """Có lượt, điểm dừng hoặc kết quả chỉ dựa vào một nguồn: lời đọc và mô tả phải nói rõ."""
    plies, ends, results = support(data)
    return min(len(plies.get(k, [])) for k in range(1, len(data["moves"]) + 1)) < 2 or len(ends) < 2 or len(results) < 2


def twin(data):
    """Mã của ván đã có trong kho mà ván này lặp lại (kể cả bản cắt đuôi hoặc ghi sai tên giải), không có thì None."""
    mine = data["moves"]
    for f in sorted(RECORDS.glob("*.json")):
        other = json.loads(f.read_text())
        if other["id"] == data["id"]:
            continue
        same = 0
        for a, b in zip(mine, other["moves"]):
            if a != b:
                break
            same += 1
        if same >= .6 * min(len(mine), len(other["moves"])):
            return other["id"]
    return None


def verify(data):
    """Kiểm kỳ phổ gốc: nước hợp lệ, người chơi, và mỗi lượt, điểm dừng, kết quả đủ số nguồn độc lập (needed)."""
    for side in ("red", "black"):
        p = data[side]
        require(p["name"] and p["zh"] and p["team"], ("Thiếu tên người chơi", side))
    require(data["red"]["zh"] != data["black"]["zh"], "Hai bên trùng người")
    require(data["result"] in RESULTS, "Kết quả")
    # Năm phải là số; ván cổ không rõ năm thì để null và ghi "era" đúng như nguồn phân loại (ví dụ: cận đại).
    require((isinstance(data["year"], int) or (data["year"] is None and data.get("era"))) and data["event"] and data["event_zh"],
            "Giải và năm")
    fen = START
    for i, m in enumerate(data["moves"]):
        require(m in legal(fen), ("Nước không hợp lệ", i + 1, m))
        fen = step(fen, m)
    require(len(data["moves"]) >= 20, "Kỳ phổ quá ngắn")
    for s in data["sources"]:
        require(s["url"].startswith("http") and s["site"] and s.get("note"), ("Nguồn cần địa chỉ và ghi chú", s.get("site")))
        require(len(s.get("moves", "")) % 4 == 0, ("Chuỗi nước nguồn", s["site"]))
    plies, ends, results = support(data)
    need = needed(data)
    weak = [k for k in range(1, len(data["moves"]) + 1) if len(plies.get(k, [])) < need]
    require(not weak, (f"Lượt chưa đủ {need} nguồn", weak[:10]))
    require(len(ends) >= need, (f"Điểm dừng chưa đủ {need} nguồn", ends))
    require(len(results) >= need, (f"Kết quả chưa đủ {need} nguồn", results))
    for c in data.get("context", []):
        require(c["text"] and c["url"].startswith("http"), "Bối cảnh cần nguồn")
    return fen


def record(rid):
    data = json.loads(path(rid).read_text())
    require(data["id"] == rid, "Mã kỳ phổ")
    verify(data)
    again = twin(data)
    require(not again, ("Ván này đã làm rồi", again))
    return data


def when(h):
    """Nhãn thời điểm in lên hình: năm nếu có, không thì thời kỳ theo nguồn (không đoán năm)."""
    return str(h["year"]) if h.get("year") else h.get("era", "")


def players(data):
    return [data["red"]["name"], data["black"]["name"]]


def analyse(rid, nodes=NODES, threads=1):
    """Chấm mọi thế của ván. Một tiến trình, ucinewgame trước mỗi thế để lần tìm độc lập."""
    from .uci import UCI

    data = record(rid)
    dest = folder(rid)
    require(not (dest / "seal.json").exists(), "Đã có biên bản chấm, mở mã mới nếu cần chấm lại")
    dest.mkdir(parents=True, exist_ok=True)
    moves = data["moves"]
    searches = []
    with UCI(dest / "analysis.uci", threads=threads, hash_mb=256) as engine:
        last = START
        for m in moves:
            last = step(last, m)
        for i in range(len(moves) + 1):
            if i == len(moves) and not legal(last):
                # Ván dừng ở thế hết nước (bị chiếu bí hoặc bị vây): không có gì để máy tìm.
                searches.append(terminal(last))
                print(i, "hết nước", flush=True)
                break
            engine.new()
            searches.append(engine.search(moves[:i], start=START, nodes=nodes, multi=MULTI))
            print(i, searches[-1]["bestmove"], searches[-1]["pv"][0]["kind"], searches[-1]["pv"][0]["value"], flush=True)
        info = engine.info
    fen, rows = START, []
    for i, m in enumerate(moves):
        after = step(fen, m)
        rows.append(
            dict(
                ply=i + 1,
                side=fen.split()[1],
                move=m,
                before=fen,
                after=after,
                capture=board(fen).get(m[2:]),
                check=ff.gives_check(V, fen, [up(m)]),
                search=searches[i],
            )
        )
        fen = after
    game = dict(
        mode="history",
        id=rid,
        record_sha256=digest(path(rid)),
        players=players(data),
        start=START,
        result=data["result"],
        reason="theo kỳ phổ",
        nodes=nodes,
        multi=MULTI,
        engines=[info],
        rows=rows,
        final=searches[-1],
    )
    save(dest / "game.json", game)
    with (dest / "game.pgn").open("x") as f:
        f.write(
            f'[Event "{data["event_zh"]}"]\n[Date "{data.get("date") or data["year"]}"]\n'
            f'[Red "{data["red"]["name"]}"]\n[Black "{data["black"]["name"]}"]\n[Result "{data["result"]}"]\n\n'
            + " ".join(moves)
            + f" {data['result']}\n"
        )
    save(dest / "seal.json", {k: digest(dest / k) for k in ("game.json", "game.pgn", "analysis.uci")})
    return audit(rid)


def audit(rid):
    """Biên bản chấm khớp kỳ phổ gốc trong Git, từng lần tìm có nhật ký đúng thế."""
    data = record(rid)
    dest = folder(rid)
    hashes = json.loads((dest / "seal.json").read_text())
    require(set(hashes) == {"game.json", "game.pgn", "analysis.uci"}, "Thiếu niêm phong")
    require(all(digest(dest / k) == v for k, v in hashes.items()), "Biên bản đã thay đổi")
    g = json.loads((dest / "game.json").read_text())
    require(g["mode"] == "history" and g["id"] == rid, "Không phải ván lịch sử")
    require(g["record_sha256"] == digest(path(rid)), "Kỳ phổ gốc đã đổi sau khi chấm")
    require(g["players"] == players(data) and g["result"] == data["result"] and g["start"] == START, "Sai metadata")
    moves = data["moves"]
    rows = g["rows"]
    require([r["move"] for r in rows] == moves, "Sai chuỗi nước")
    fen = START
    for i, r in enumerate(rows):
        m = moves[i]
        require(r["ply"] == i + 1 and r["before"] == fen and r["side"] == fen.split()[1], ("Lượt", i + 1))
        require(r["after"] == step(fen, m), ("Sau nước", i + 1))
        require(r["capture"] == board(fen).get(m[2:]) and r["check"] == ff.gives_check(V, fen, [up(m)]), "Chiếu/ăn")
        checked(r["search"], g, moves[:i], fen, dest)
        fen = r["after"]
    if g["final"].get("terminal"):
        require(not legal(fen) and g["final"] == terminal(fen), "Thế cuối hết nước")
    else:
        checked(g["final"], g, moves, fen, dest)
    g["history"] = public(data)
    return g


def terminal(fen):
    """Thế cuối không còn nước hợp lệ: bên phải đi thua (luật cờ tướng). Điểm ghi như chiếu bí ngay cho bên kia."""
    side = fen.split()[1]
    win = 1 if side == "b" else -1  # dương là có lợi cho Đỏ
    return {"terminal": "no_legal_moves", "fen": fen, "bestmove": "", "pv": [{"line": [""], "kind": "mate", "value": -1}],
            "winner": "w" if win > 0 else "b"}


def checked(s, g, history, fen, dest):
    search_proof(s, START, history, fen, dest)
    spec = s["spec"]
    require(
        spec["budget"] == f"nodes {g['nodes']}"
        and not spec["restrict"]
        and spec["multi"] == min(g["multi"], len(legal(fen)))
        and spec["engine"] == g["engines"][0]
        and Path(s["log"]).name == "analysis.uci",
        "Lần chấm sai cấu hình",
    )


def public(data):
    """Phần metadata đi vào plan và bảng sự kiện (không kèm chuỗi nước)."""
    keys = ("id", "red", "black", "event", "event_zh", "year", "era", "date", "place", "round", "result", "context", "notes")
    out = {k: data.get(k) for k in keys}
    plies, ends, results = support(data)
    counted = set().union(*plies.values())
    out["sources"] = [
        dict({k: v for k, v in s.items() if k != "moves"}, agree=s["site"] in counted) for s in data["sources"]
    ]
    out["support"] = dict(min_per_ply=min(len(v) for v in plies.values()), ends=ends, results=results)
    out["single_source"] = single(data)
    return out


if __name__ == "__main__":
    action, rid = sys.argv[1], sys.argv[2]
    if action == "verify":
        data = record(rid)
        print(rid, players(data), len(data["moves"]), data["result"], "OK")
    elif action == "analyse":
        g = analyse(rid, threads=int(sys.argv[3]) if len(sys.argv) > 3 else 1)
        print(rid, len(g["rows"]), "OK")
    elif action == "audit":
        g = audit(rid)
        print(rid, g["players"], len(g["rows"]), g["result"], "OK")
