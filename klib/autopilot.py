"""Một dòng Matrix đã sẵn sàng cho mỗi lần gọi. Không có lịch tự chạy hay xuất bản."""

import argparse, json, re, os, subprocess, time
from openpyxl import load_workbook
from engine import legal, board
from . import save, OUT, CACHE
from .matrix import TARGET, JOBS, CLOCKS, MC_COLUMNS
from .vo import STYLES
from .selector import rank
from .match import trial
from .analysis import inspect
from .audit import audit, require
from .uci import NET_HASH
from .studio import render, note
from .story import segment, screen, short, episode
from .excerpt import cue
from .delivery import package
from .videoqa import verify

PIECES = dict(k="tướng", r="xe", c="pháo", n="mã", b="tượng", a="sĩ", p="tốt")
RESULT = {
    "1-0": "Đỏ giành chiến thắng.",
    "0-1": "Đen giành chiến thắng.",
    "1/2-1/2": "Hai bên hòa cờ.",
}
TIME = {"10+5": "rapid", "40+15": "standard", "60+30": "classical"}


def resolve(k, workbook=TARGET, *, with_style=False):
    require(re.fullmatch("PV[0-9]{2,3}|S[0-9]{2}", k), "Mã tập")
    wb = load_workbook(workbook, read_only=True)
    try:
        rows = wb["DRAFT " + ("Shorts" if k.startswith("S") else "Phim dài")].values
        fields = next(rows)
        matches = [r for r in rows if r[0] == k]
    finally:
        wb.close()
    require(len(matches) == 1, "Mã thiếu hoặc trùng")
    _, title, source, state, engine, clock, *_ = matches[0]
    require(state == "READY" and title and source, "Chỉ nhận dòng READY, có tên và nguồn")
    require(
        isinstance(title, str) and isinstance(source, str) and not title.startswith("="),
        "Tiêu đề / nguồn",
    )
    require(engine == "Fairy NNUE", "Engine chưa duyệt")
    if k in JOBS:
        require(clock == CLOCKS.get(k, "10+5"), "Thể thức khác ván gốc")
    elif source == "NEW":
        require(clock in TIME, "Đồng hồ chưa duyệt")
    else:
        require(
            clock in TIME
            or clock in ("500000 nodes", "1000000 nodes", "5000000 nodes", "10000000 nodes"),
            "Thể thức",
        )
    if source != "NEW":
        require(
            re.fullmatch("[a-zA-Z0-9_/-]+", source)
            and (OUT / source).resolve().is_relative_to(OUT.resolve()),
            "Ngoài vùng V5",
        )
    style = None
    if len(fields) > 8:
        require(fields[8:10] == MC_COLUMNS, "Cột phong cách không khớp")
        style, review = matches[0][8:10]
        if style or review:
            require(style in STYLES and review == "DUYỆT " + style, "Chờ duyệt đúng phong cách MC")
            require(k not in JOBS, "Dùng mã mới, giữ kịch bản CP13")
    job = title, source, TIME.get(clock, clock)
    return (*job, style) if with_style else job


def text_for(r, players):
    f, m = r["before"], r["move"]
    side = int(r["side"] == "b")
    whom = players[side]
    kind = PIECES[board(f)[m[:2]].lower()]
    move = note(f, m)
    cap = r["capture"]
    screen_sq = screen(f, m)
    left = len(legal(r["after"]))
    if not left:
        return (
            "Chiếu bí! Tướng không còn đường thoát."
            if r["check"]
            else "Hết nước đi! Theo luật cờ tướng, bên bị khóa không thể tiếp tục và phải chịu thua."
        )
    if r["check"]:
        return f"{whom} đưa {kind} chiếu tướng! " + (
            "Chỉ một cách đỡ hợp lệ." if left == 1 else f"Đối phương còn {left} cách giải chiếu."
        )
    if screen_sq:
        p = board(f)[screen_sq]
        team = "nhà" if p.isupper() == (side == 0) else "địch"
        return f"Pháo nhảy qua {PIECES[p.lower()]} {team}, lấy {PIECES[cap.lower()]}. Ngòi pháo nằm trong vòng sáng."
    if cap:
        replies = [x for x in legal(r["after"]) if x[2:] == m[2:]]
        return f"{whom} dùng {kind} bắt {PIECES[cap.lower()]}. " + (
            "Liệu đối thủ có ăn lại ngay không?"
            if replies
            else "Đối thủ chưa thể ăn lại ngay trên ô này."
        )
    v = r["search"]["pv"][0]["line"]
    if len(v) > 1 and v[0] == m:
        return f"{whom} chọn {move.lower()}. Một cách đáp máy đã tính tới là {note(r['after'], v[1]).lower()}."
    return f"{whom} đi {move.lower()}."


def auto_story(g, source, title, vertical, folder, style=None):
    # Mọi câu về nước thật đến từ hàng đã kiểm. Biến có log riêng và nút quay về.
    rows = g["rows"]
    importance = lambda r: (
        4 * r["check"] + 2 * bool(r["capture"]) + int(r["check"] and len(legal(r["after"])) == 1)
    )
    if vertical:
        require(len(rows) >= 8, "Cần 8 lượt liên tiếp")
        start = max(range(len(rows) - 7), key=lambda i: sum(map(importance, rows[i : i + 8])))
        subset = rows[start : start + 8]
        branch = []
    else:
        subset = rows
        branch = []
        for r in sorted(rows, key=importance, reverse=True):
            if (
                not importance(r)
                or any(abs(i - r["ply"]) < 4 for i in branch)
                or len(legal(r["before"])) < 2
            ):
                continue
            branch.append(r["ply"])
            if len(branch) == 12:
                break
    focus = {r["ply"] for r in subset if importance(r)}
    if branch:
        inspect(g, folder, sorted(branch), threads=4, minimum=5000000, multi=3)
    scenes = [
        cue(
            subset[0]["before"],
            "",
            subset[0]["ply"] - 1,
            "Khai đài",
            "",
            f"Kỳ Đài Phong Vân! {g['players'][0]} cầm đỏ, {g['players'][1]} cầm đen.",
            "main",
        )
    ]
    for j, r in enumerate(subset):
        i = r["ply"]
        if i in branch:
            search = json.loads((folder / f"{i:03}.json").read_text())
            alt = next(
                (p for p in search["pv"] if p["line"][0] != r["move"] and len(p["line"]) >= 2), None
            )
            if alt:
                original = f = r["before"]
                for move, prompt in zip(alt["line"][:2], ["Nếu đổi sang", "Máy tính đến cách đáp"]):
                    c = cue(
                        f,
                        move,
                        i - 1,
                        "Một ngả khác",
                        screen(f, move),
                        prompt + " " + note(f, move).lower() + ".",
                        "variation",
                    )
                    c.update(root=original, proof=search["cache_key"])
                    scenes.append(c)
                    f = c["after"]
                scenes.append(
                    cue(
                        original,
                        "",
                        i - 1,
                        "Về thế cũ",
                        r["move"][:2],
                        "Trở lại thế cũ, ta xem nước thực chiến.",
                        "return",
                    )
                )
        t = (
            text_for(r, g["players"])
            if not style and (vertical or i in focus or j % max(1, round(len(subset) / 180)) == 0)
            else ""
        )
        scenes.append(segment(r, "Giao phong", t, True))
    if not vertical:
        scenes.append(
            segment(
                rows[-1],
                "Kết cuộc",
                RESULT[g["result"]] + " Xin hẹn gặp lại chư vị tại Kỳ Đài Phong Vân!",
                False,
            )
        )
    plan = dict(
        source=source,
        title=title,
        players=g["players"],
        result=g["result"],
        scenes=scenes,
        brand="Kỳ Đài Phong Vân",
        format="short" if vertical else "long",
    )
    if style:
        from .narrator import direct

        direct(plan, g, style, str(folder.relative_to(OUT)))
    return plan


def run(k, workbook=TARGET, destination=OUT):
    title, source, mode, style = resolve(k, workbook, with_style=True)
    base = destination / k
    require(not base.with_suffix(".mp4").exists(), "Bản dựng đã có, dùng mã tập mới")
    require(k != "S01", "Ván thử đang chờ trọng tài")
    start = time.monotonic()
    metrics = {}

    def stage(label, fn, *args, **kwargs):
        t = time.monotonic()
        try:
            return fn(*args, **kwargs)
        finally:
            metrics[label] = time.monotonic() - t
            metrics["elapsed"] = time.monotonic() - start
            save(base.with_suffix(".stages.json"), metrics)

    if k in JOBS:
        require((title, source) == JOBS[k], "Cấu hình tập có kịch bản riêng không khớp")
        plan = stage("story", short, int(k[1:])) if k.startswith("S") else stage("story", episode)
    else:
        if source == "NEW":
            names = []
            for name, d in [("first", 1), ("return", -1)]:
                path = k + "-cup/" + name
                if not (OUT / path / "seal.json").exists():
                    stage(
                        name,
                        trial,
                        OUT / path,
                        ["Xích Long", "Huyền Cơ"][::d],
                        mode,
                        threads=4,
                        hash_mb=512,
                    )
                names.append(path)
        else:
            names = [source]
        result = stage("selection", rank, names)
        save(base.with_suffix(".selection.json"), result)
        source = result["selected"]
        require(source, "Không có ván hợp lệ đạt ngưỡng")
        g = stage("audit", audit, OUT / source)
        require(all(e["network"] == NET_HASH for e in g["engines"]), "Cần Fairy NNUE được duyệt")
        require(
            g.get("scope") != "research"
            and sorted(g["players"]) == sorted(["Xích Long", "Huyền Cơ"]),
            "Chưa duyệt nhân vật hoặc nguồn",
        )
        actual = str(g["nodes"]) + " nodes" if g["mode"] == "nodes" else g["mode"]
        require(mode == actual, "Thể thức khác biên bản")
        plan = stage(
            "analysis_script",
            auto_story,
            g,
            source,
            title,
            k.startswith("S"),
            OUT / (k + "-deep"),
            style,
        )
        if plan["format"] == "long":
            from .editorial import line_checks

            checked = stage("variations", line_checks, plan, g, OUT / (k + "-deep"))
            save(base.with_suffix(".lines.json"), checked)
    src = base.with_suffix(".json")
    save(src, plan)
    from . import namegate

    stage("name_gate_pre", namegate.pre, src)  # QA Gate bắt buộc: không hiển thị/đọc tên MC
    stage(
        "tts",
        subprocess.run,
        [str(CACHE / "tts/bin/python"), "-m", "klib.speech", str(src)],
        env=dict(os.environ, OPENBLAS_NUM_THREADS="1"),
        check=True,
    )
    stage("render", render, src)
    path = src.with_suffix(".mp4")
    stage("qa", verify, path)
    stage("metadata", package, path)
    stage("name_gate_post", namegate.post, path)  # OCR khung hình, ASR lời thật, phụ đề, SEO, bìa
    return path


def sample(style):
    from .duel import TARGET as folder, make

    require(style in STYLES, "Mã bản thử")
    folder.mkdir(parents=True, exist_ok=True)
    src = folder / (style + ".json")
    path = src.with_suffix(".mp4")
    require(not path.exists(), "Bản thử đã có, dùng thư mục V5 sạch để dựng lại")
    save(src, make(style))
    subprocess.run(
        [str(CACHE / "tts/bin/python"), "-m", "klib.speech", str(src)],
        check=True,
        env=dict(os.environ, OPENBLAS_NUM_THREADS="1"),
    )
    render(src)
    verify(path)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("id", nargs="?")
    group.add_argument("--sample", choices=STYLES)
    args = parser.parse_args()
    print(sample(args.sample) if args.sample else run(args.id))
