"""Đối chiếu kịch bản đã dựng với biên bản, MultiPV và các mệnh đề chiến thuật."""

import json
from . import OUT, digest, save
from .audit import audit, require, search_proof
from .story import episode, short, screen
from .videoqa import sequence
from engine import legal, board


def line_checks(plan, game, folder):
    """Bằng chứng độc lập với hình vẽ. Xét cả chuỗi, không ghép hai PV."""
    line, reports = [], []
    for c in plan["scenes"]:
        if c["kind"] == "variation":
            line.append(c)
        elif c["kind"] == "return":
            n = c["ply"] + 1
            r = game["rows"][n - 1]
            record = json.loads((folder / f"{n:03}.json").read_text())
            search_proof(
                record,
                game["start"],
                [x["move"] for x in game["rows"][: n - 1]],
                r["before"],
                folder,
            )
            require(
                line
                and all(
                    x["proof"] == record["cache_key"]
                    and x["root"] == r["before"]
                    and x["ply"] == n - 1
                    for x in line
                ),
                "Neo nhánh",
            )
            moves = [x["move"] for x in line]
            require(
                moves[0] != r["move"]
                and any(p["line"][: len(line)] == moves for p in record["pv"]),
                "Không có biến liên tục trong PV",
            )
            cp = {
                p["line"][0]: p["value"]
                for p in record["pv"]
                if p["kind"] == "cp" and not p["bound"]
            }
            reports.append(
                dict(
                    ply=n,
                    played=r["move"],
                    alternative=moves,
                    cp_for_side=cp,
                    proof=record["cache_key"],
                )
            )
            line = []
    require(not line, "Nhánh chưa hoàn nguyên")
    return reports


def review(k):
    path = OUT / k

    def read(ext):
        return json.loads(path.with_suffix(ext).read_text())

    qa = read(".qa.json")
    require(qa["sha256"] == digest(path.with_suffix(".mp4")), "Sai phim")
    plan = read(".timeline.json")
    game = audit(OUT / plan["source"])
    stats = sequence(plan, game)
    source = episode() if k == "PV01" else short(int(k[1:]))
    clean = json.loads(json.dumps(source))
    require(clean == read(".json"), "Kịch bản đã thay đổi")
    for expected, current in zip(clean["scenes"], plan["scenes"], strict=True):
        require(all(current[a] == v for a, v in expected.items()), "Lời bình hoặc mốc sai")
    rows = game["rows"]
    proof = line_checks(plan, game, OUT / "first-deep")
    if k == "PV01":
        require(stats == dict(main=276, variation=24, returns=12), "Thiếu lượt")
        cp = {x["ply"]: x["cp_for_side"] for x in proof}
        require(
            cp[13]["b0b9"] - cp[13]["h6c6"] >= 50 and abs(cp[23]["e3e4"] - cp[23]["d4e6"]) <= 10,
            "Chênh lệch máy chấm",
        )
        require(
            board(rows[44]["before"])["e6"] == board(rows[45]["before"])["e6"] == "r", "Xe làm ngòi"
        )
    if k in ("PV01", "S02"):
        for i in [68, 74, 78, 88]:
            require(
                rows[i - 1]["move"] == "g5g0" and legal(rows[i - 1]["after"]) == ["f3f0"],
                "Đường chiếu",
            )
        require(legal(rows[89]["after"]) == ["e0f0"] and rows[90]["capture"] == "r", "Tướng bắt xe")
    if k == "S03":
        require(
            screen(rows[32]["before"], rows[32]["move"]) == "h5"
            and [r["capture"] for r in rows[32:37]] == ["c", "C", None, "R", "r"]
            and rows[35]["check"],
            "Đổi hai xe, hai pháo",
        )
    if k == "S04":
        require(
            rows[-1]["move"] == "f2a2"
            and board(rows[-1]["after"])["f4"] == "r"
            and not legal(rows[-1]["after"]),
            "Xe chiếu bí",
        )
    return dict(
        code=k,
        **stats,
        source=plan["source"],
        script_sha256=digest(path.with_suffix(".json")),
        timeline_sha256=digest(path.with_suffix(".timeline.json")),
        srt_sha256=digest(path.with_suffix(".srt")),
        lines=proof,
    )


if __name__ == "__main__":
    results = []
    for key in ["PV01", "S02", "S03", "S04"]:
        results.append(review(key))
        print(key, "OK", flush=True)
    save(OUT / "editorial.json", results)
