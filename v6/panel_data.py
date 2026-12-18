"""Dữ liệu bảng V6 từ hồ sơ đã kiểm. Chỉ truyền một bản cho các tiến trình ghép."""
import json
from pathlib import Path

from klib.audit import require
from klib.preview import source
from klib.uci import CLOCKS, NET_HASH
from klib.videoqa import sequence

ROOT = Path(__file__).resolve().parents[1]


def prepare(code):
    from .ui import engine_rows

    tl = json.loads((ROOT / "out/v5" / f"{code}.timeline.json").read_text())
    game = source(tl)
    sequence(tl, game)
    if tl.get("history"):
        require(game["history"] == tl["history"], "Sai hồ sơ lịch sử")
        return tl, tl["history"], engine_rows(code, game)
    require(not tl.get("preview") and len(game["engines"]) == 2
            and all(e["network"] == NET_HASH for e in game["engines"]), "Thiếu chứng cứ Fairy NNUE")
    if not tl.get("style") and any(c["kind"] == "variation" for c in tl["scenes"]):
        from klib.editorial import line_checks

        line_checks(tl, game, ROOT / "out/v5" / (tl["source"].split("/")[-1] + "-deep"))
    mode = game["mode"]
    if mode in CLOCKS:
        base, inc = CLOCKS[mode]
        control = f"{base // 60} phút + {inc} giây mỗi nước"
    else:
        control = f"{game['nodes']:,} nút mỗi lượt"
    hist = dict(event="AI đấu AI · Kỳ Đài Phong Vân", control=control,
                red=dict(name=game["players"][0], team="AI"), black=dict(name=game["players"][1], team="AI"))
    rows = {}
    for r in game["rows"]:
        search = r["search"]
        pv = search["pv"][0]
        sign = 1 if r["side"] == "w" else -1
        require(search["bestmove"] == r["move"] == pv["line"][0], "PV không khớp nước đã đi")
        bound = pv["bound"]
        if bound and sign < 0:
            bound = "lowerbound" if bound == "upperbound" else "upperbound"
        rows[r["ply"]] = dict(kind=pv["kind"], value=sign * pv["value"], bound=bound,
                              depth=pv["depth"], nodes=search["nodes"], best=search["bestmove"],
                              played_best=True, label="", before=r["before"], move=r["move"],
                              check=r["check"], capture=r["capture"])
    return tl, hist, (rows, game["rows"][0]["move"])
