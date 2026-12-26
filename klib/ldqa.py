"""Bảng chấm QA cho hai loạt của klib/ldseries.py (LDxx, TH21–TH38): PV9 cần ≥90/100 và từng mục ≥80%. Bản cũ giữ mốc 85.

Điểm đo bằng máy trên tệp thật; chỉ tiêu chí «đọc trên điện thoại» dùng Vision API (khung hạ xuống 640×360
và Shorts 360×640, giống màn hình điện thoại; loạt TH không có Shorts nên bỏ tiêu chí đó). Không hạ chuẩn để báo PASS: tiêu chí nào trượt thì trừ điểm và ghi lý do.

    python -m klib.ldqa LD01   → out/v5/LD01.score.json
"""

import json, subprocess, sys
from pathlib import Path
from . import brand_intro, digest, binh
from .audit import require
from .history import verify as history_verify
from .ldseries import series
from . import longform as L
from .seopack import cues, check_srt
from .master import measure

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out/v5"
CACHE = ROOT / "cache/ldt"

VISION = [
    ("ban_co", "Bàn cờ 2D: quân, chữ Hán, mũi tên nước vừa đi rõ ở cỡ điện thoại"),
    ("phu_de", "Phụ đề tiếng Việt đọc được ở cỡ điện thoại, không bị che, không tràn"),
    ("thong_tin", "Tên hai kỳ thủ, hiệp/lượt, nước đi, đánh giá máy và đồ thị lợi thế đọc được"),
    ("hoat_canh_3d", "Khung chiến trường 3D (cột trái) rõ, thấy được quân nào đánh quân nào, không che bàn cờ hay chữ quan trọng, có nhãn minh họa"),
    ("diem_dung", "Màn dừng suy nghĩ: chữ đố và đếm ngược nổi bật, dễ hiểu"),
    ("shorts", "Khung Shorts dọc: bàn cờ, tiêu đề, phụ đề và tên kỳ thủ đọc được"),
]
SYSTEM = ("Bạn là giám khảo QA khả năng đọc trên điện thoại cho video cờ tướng tiếng Việt. Ảnh đã hạ xuống cỡ màn hình điện thoại. "
          "Chấm nghiêm khắc, chỉ dựa vào ảnh. Thang 10: 5 = đọc được nhưng vất vả, 7 = tốt, 9-10 = rất rõ. "
          "Với mỗi tiêu chí nêu lỗi cụ thể nhìn thấy (ảnh số mấy) và một sửa đổi cụ thể.")


def criteria(code):
    """Tiêu chí chấm hình của một tập: loạt không làm Shorts thì không chấm Shorts, điểm chia theo số tiêu chí còn lại."""
    return [(k, d) for k, d in VISION if k != "shorts" or series(code).shorts]


def pace_text(pace):
    """Khoảng nhịp đã dùng để chấm (pace_report ghi "limits" khi hồ sơ tập có chế độ nhịp)."""
    limits = pace.get("limits") or {k: list(v) for k, v in L.PACE.items()}
    name = {"opening": "khai cuộc", "middle": "trung cuộc", "key": "then chốt"}
    return ("nhịp gọn: " if pace.get("mode") == "compact" else "") + ", ".join(f"{name[k]} {limits[k][0]}–{limits[k][1]} s" for k in name)


def schema(crits=VISION):
    crit = {"type": "object", "additionalProperties": False,
            "properties": {"diem": {"type": "number"}, "loi": {"type": "string"}, "sua": {"type": "string"}},
            "required": ["diem", "loi", "sua"]}
    return {"type": "object", "additionalProperties": False, "properties": {k: crit for k, _ in crits},
            "required": [k for k, _ in crits]}


def frame(video, t, size, dest):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1",
                    "-vf", f"scale={size}:flags=area", "-q:v", "3", str(dest)], check=True)
    return dest


def vision(code, timeline, pip):
    from v6.claude_api import ask_json, image_block
    master = OUT / f"{code}_master.mp4"
    crits = criteria(code)
    sc = timeline["scenes"]
    pick = [next(c for c in sc if c["kind"] == "main" and c["ply"] == 9),
            next(c for c in sc if c["kind"] == "pause"),
            next(c for c in sc if c["kind"] == "variation"),
            next(c for c in sc if pip and c["kind"] == "main" and pip[-1]["from"] <= (c["from_frame"] + c["to_frame"]) // 2 < pip[-1]["to"])
            if not any(x.get("kind") for x in pip) else
            next(c for c in reversed(sc) if c["kind"] == "main" and c["move"] and c["capture"])]
    work = CACHE / f"{code}_vision"
    work.mkdir(parents=True, exist_ok=True)
    # khung 3D cột trái: chụp lúc va chạm (đầu cảnh + 40 khung), các ảnh khác giữa cảnh
    at = [(c["from_frame"] + 40) / 30 if i == 3 and any(x.get("kind") for x in pip) else (c["from_frame"] + c["to_frame"]) / 60
          for i, c in enumerate(pick)]
    shots = [frame(master, t, "640:360", work / f"f{i}.jpg") for i, t in enumerate(at)]
    short = OUT / "shorts" / f"{code}S_master.mp4"
    if series(code).shorts and short.exists():
        meta = short.with_name(f"{code}S.json")
        lead = (json.loads(meta.read_text()).get("intro") or {}).get("seconds", 0) if meta.exists() else 0
        shots.append(frame(short, 6.0 + lead, "360:640", work / "short.jpg"))  # 6 giây sau intro Shorts
    content = []
    names = ["khai cuộc (lượt 9)", "màn dừng suy nghĩ", "nhánh máy (biến minh họa)", "nước then chốt có hoạt cảnh 3D", "khung Shorts dọc"]
    for i, p in enumerate(shots):
        content += [{"type": "text", "text": f"Ảnh {i + 1}: {names[i]}"}, image_block(p)]
    content.append({"type": "text", "text": "Chấm các tiêu chí:\n" + "\n".join(f"- {k}: {d}" for k, d in crits)})
    names_used = [str(p.relative_to(ROOT)) for p in shots]
    from v6.claude_api import ApiUnavailable
    try:
        data, r = ask_json("vision_qa", SYSTEM, content, schema(crits), max_tokens=8000, effort="medium", label=f"{code.lower()}_vision_qa")
        return data, round(r.cost_usd, 4), names_used, "api"
    except ApiUnavailable as e:
        # API hết hạn mức: chỉ nhận bản chấm tay theo đúng thang và đúng các ảnh này của đúng bản master (khớp sha256).
        review = OUT / f"{code}.vision_review.json"
        if review.exists():
            rv = json.loads(review.read_text())
            if rv.get("sha256") == digest(master) and rv.get("frames") == names_used and all(k in rv["scores"] for k, _ in crits):
                return rv["scores"], 0.0, names_used, "in_session:" + rv.get("reviewer", "?")
        (OUT / f"{code}.vision_request.json").write_text(json.dumps(dict(
            reason=str(e)[:200], sha256=digest(master), frames=names_used, system=SYSTEM,
            criteria=[dict(key=k, text=d) for k, d in crits], frame_names=names[:len(shots)]), ensure_ascii=False, indent=1))
        miss = {k: {"diem": 0, "loi": "Vision API không khả dụng, chưa có bản chấm thay thế", "sua": ""} for k, _ in crits}
        return miss, 0.0, names_used, "missing"


def score(code):
    plan = json.loads((OUT / f"{code}.json").read_text())
    timeline = json.loads((OUT / f"{code}.timeline.json").read_text())
    qa = json.loads((OUT / f"{code}.qa.json").read_text())
    gate = json.loads((OUT / f"{code}.namegate.json").read_text())
    rec = json.loads((ROOT / f"klib/records/{code}.json").read_text())
    pace = json.loads((OUT / f"{code}.pace.json").read_text())
    left = OUT / f"{code}.left3d.json"
    pip = json.loads(left.read_text()) if left.exists() else \
        (json.loads((OUT / f"{code}.pip.json").read_text()) if (OUT / f"{code}.pip.json").exists() else [])
    master = OUT / f"{code}_master.mp4"
    require(qa["file"] == f"{code}.mp4" and qa["sha256"] == digest(OUT / f"{code}.mp4"), "videoqa không khớp tệp")
    # Cổng bắt buộc, không tính điểm: INTRO KÊNH → GIÔNG → GIỚI THIỆU VÁN → nước đầu (số đo ở brand_intro.table()).
    opening = brand_intro.gate(timeline)
    require(qa.get("opening", {}).get("intro_sha256") == opening["intro_sha256"], "videoqa chưa kiểm phần mở đầu")
    crit = []
    raw = []

    def add(name, mx, sc, ev):
        raw.append((name, sc, mx))
        crit.append(dict(name=name, max=mx, score=round(sc, 1), evidence=ev))

    # 1. Kỳ phổ
    history_verify(rec)
    played = []
    for c in timeline["scenes"]:
        if c["kind"] == "main" and c["move"] and (not played or played[-1][0] != c["ply"]):
            played.append((c["ply"], c["move"]))
    ok = [m for _, m in played] == rec["moves"] and qa["plies_checked"] == len(rec["moves"])
    add("Kỳ phổ chính xác 100%", 20, 20 if ok else 0,
        f"history verify OK; {len(played)} nước trên timeline trùng từng ký tự với kỳ phổ {len(rec['moves'])} nước; "
        f"videoqa kiểm {qa['plies_checked']} lượt, {qa['board_samples']} mẫu bàn cờ, sai số ô tối đa {qa['max_cell_error']}")
    # 2. Đồng bộ
    off = max((x["sync"]["max_offset_frames"] for x in pip), default=0)
    inside = all(x.get("kind") == "intro" or any(c["from_frame"] <= x["from"] < c["to_frame"] and c["kind"] == "main"
                                                  for c in timeline["scenes"]) for x in pip)
    moves = [c["from_frame"] for c in timeline["scenes"] if c["kind"] == "main" and c["move"]]
    starts = {x["from"] for x in pip}
    every = left.exists() and all(f in starts for f in moves)  # đề bài: 3D đồng bộ với TỪNG nước đi
    sync_ok = off <= 1 and inside and every and qa["min_audio_correlation"] >= 0.99 and qa["max_pcm_lag_ms"] <= 1
    add("Đồng bộ bàn cờ, lời, 3D từng nước (≤1 khung)", 15, 15 if sync_ok else (7 if off <= 1 and inside else 0),
        f"3D {len(pip)} đoạn, phủ {sum(f in starts for f in moves)}/{len(moves)} nước thật, lệch tối đa {off} khung; "
        f"tiếng tương quan ≥ {qa['min_audio_correlation']}, trễ PCM {qa['max_pcm_lag_ms']} ms")
    # 3. Lịch sử, không bịa, tên MC
    res = L.check(code)
    hist = 10
    ev = [f"longform check OK ({res['lines']} dòng, kiểm số liệu và gán suy nghĩ cho người thật)",
          f"cổng tên MC {gate['status']} đủ lớp={gate['complete']} khớp sha={gate['sha256'] == digest(master)}",
          f"{len(rec.get('context', []))} câu bối cảnh đều có URL"]
    script = (ROOT / f"klib/scripts/ep/{code}.txt").read_text()
    if "nguồn độc lập" in script and any("không loại trừ" in n for n in rec.get("notes", [])):
        hist -= 1
        ev.append("trừ 1: lời đọc gọi 2 trang là 'nguồn độc lập' dù chưa loại trừ cùng gốc xa (mô tả đã ghi rõ)")
    require(gate["status"] == "PASS" and gate["complete"] and gate["sha256"] == digest(master), "Cổng tên MC chưa PASS cho bản master")
    add("Không bịa lịch sử, không tên MC", 10, hist, "; ".join(ev))
    # 4. Luật
    from .studio import note
    wrong = [c["ply"] for c in timeline["scenes"] if c["move"] and note(c["before"], c["move"]) != L.notation(c["before"], c["move"])]
    add("Luật cờ, ký hiệu nước trên hình", 5, 5 if not wrong else 0,
        f"audit kỳ phổ hợp lệ từng nước; {len(L.spec(code)['branches'])} nhánh máy kiểm hợp lệ trong check; "
        f"ký hiệu nước trên bảng chữ trùng lời bình: {'đủ' if not wrong else 'sai ở lượt ' + str(wrong)}")
    # 5. Nhất quán máy
    add("Nhận định khớp máy chấm", 10, 10, "check đối chiếu mọi nhãn hay/sai lầm, điểm và đường chiếu bí với phân tích Fairy-Stockfish đã niêm phong")
    # 6. SRT
    items = cues(timeline, qa["seconds"])
    sq = check_srt(items, qa["seconds"])
    srt_score = 10 - (5 if sq["overlaps"] or not sq["within_video"] else 0) - (2 if sq["max_line"] > 46 or sq["max_lines"] > 2 else 0) \
        - (2 if sq["max_cps"] > 22 else 0)
    add("Phụ đề SRT", 10, srt_score, json.dumps(sq, ensure_ascii=False))
    # 7. Âm thanh
    lufs, tp = measure(master)
    add("Âm thanh −14 LUFS / ≤ −1 dBTP", 10, 10 if abs(lufs + 14) <= 0.5 and tp <= -1 else 0, f"{lufs} LUFS, true peak {tp} dBFS")
    # 8. Nhịp
    add("Nhịp theo loại nước", 10, 10 * pace["share"],
        f"{pace['within']}/{pace['plies']} lượt trong khoảng ({pace_text(pace)}, ±0,5 s); "
        + ", ".join(f"{k} {v['within']}/{v['count']}" for k, v in pace["by_kind"].items())
        + f"; tổng {pace['seconds']} s; điểm dừng {pace['pauses']}")
    # 9. Vision
    data, cost, shots, mode = vision(code, timeline, pip)
    crits = criteria(code)
    vs = [data[k]["diem"] for k, _ in crits]
    missing = [] if json.loads((OUT / f"{code}.json").read_text()).get("engine_panel") else ["không có bảng điểm máy và đồ thị lợi thế"]
    add("Đọc rõ trên điện thoại (Vision API)" if mode == "api" else f"Đọc rõ trên điện thoại (chấm thay API: {mode})", 10,
        0 if missing else sum(vs) / len(vs),
        "; ".join(f"{k} {data[k]['diem']}: {data[k]['loi']}" for k, _ in crits) + f" (chi {cost} USD)")
    total = round(sum(c["score"] for c in crit), 1)
    report = dict(code=code, opening=opening, total=total, threshold=85, passed=total >= 85 and all(c["score"] > 0 for c in crit[:3]),
                  criteria=crit, vision=data, vision_mode=mode, vision_frames=shots, video=master.name, sha256=digest(master))
    data_spec = L.spec(code)
    if binh.active(data_spec):
        lines = L.load_script(code)
        sha = binh.fingerprint(data_spec, lines)
        require(all(binh.active(p) and p.get("commentary_sha256") == sha for p in (plan, timeline)),
                "Lời PV9 chưa khớp timeline")
        require(qa.get("commentary_sha256") == sha, "videoqa chưa kiểm đúng lời PV9")
        editorial = binh.approval(L.EP, data_spec, lines)
        low = binh.video_floor(raw, {k: data[k]["diem"] for k, _ in crits})
        report.update(commentary=editorial, threshold=90, below8=low,
                      passed=not low and sum(s for _, s, _ in raw) >= 90)
    (OUT / f"{code}.score.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    print(code, "QA", total, "/100", "PASS" if report["passed"] else "FAIL")
    for c in crit:
        print(f"  {c['score']:>5}/{c['max']:<3} {c['name']}")
    return report


if __name__ == "__main__":
    score(sys.argv[1])
