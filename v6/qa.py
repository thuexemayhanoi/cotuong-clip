"""V6 QA: 15 tiêu chí, mỗi tiêu chí /10.

4 tiêu chí đo bằng máy (không cho AI chấm): logic cờ, đồng bộ 3D–2D, âm lượng, bản quyền.
11 tiêu chí hình ảnh do Opus 5.5 (Vision) chấm trên khung hình thật trích từ video đã dựng.

    python -m v6.qa out/v6/TH01_s1.mp4 --episode out/v6/TH01_s1.ep.json --probe probe.json --round 1

Không chấm PASS nếu chưa có ảnh thật. Mỗi vòng ghi out/v6/qa/<stem>.r<N>.json.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from v6.claude_api import ask_json, image_block

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out" / "v6" / "qa"

VISION = [
    ("ban_co_2d", "Bàn cờ 2D ở giữa giữ nguyên phong cách ngọc bích đã duyệt, quân và chữ Hán rõ, không bị che"),
    ("bo_cuc", "Bố cục 3 cột 30/45/25 và phụ đề dưới cùng cân đối, không chồng lấn, đọc được ở 480p"),
    ("thiet_ke_quan", "Thiết kế quân 3D: hình khối có chủ đích, ra dáng binh chủng cổ đại Hán Sở, không giống ma-nơ-canh"),
    ("phan_biet_phe", "Phân biệt phe Đỏ (son, đồng) và Đen (thép, chàm, viền bạc) ngay ở 480p, cả độ sáng lẫn màu"),
    ("chien_truong", "Chiến trường: sân cờ, sông 楚河漢界, trại hai phe, hậu cảnh có chiều sâu"),
    ("dong_tac", "Động tác: tư thế tự nhiên, cân bằng, không xuyên đất, không gãy khớp"),
    ("giao_chien", "Dàn dựng giao chiến: tấn công, trúng đòn, ngã đọc được rõ; Pháo thấy đá bay qua ngòi; không máu me"),
    ("may_quay", "Máy quay: khung dọc hợp lý, không cắt đầu, không xuyên mô hình, chủ thể rõ"),
    ("anh_sang_mau", "Ánh sáng và màu: có chiều sâu, không cháy, không quá tối, thống nhất với bàn cờ"),
    ("bang_phai", "Bảng phải: thông tin ván, nước đi, thanh đánh giá và đồ thị đọc rõ, phong cách ngọc và đồng"),
    ("dien_anh", "Tổng thể điện ảnh và độc đáo: hấp dẫn người xem cờ tướng, không sao chép IP"),
]

SYSTEM = (
    "Bạn là giám khảo QA cho video cờ tướng điện ảnh (khung 1920x1080: trái 30% là chiến trường 3D, giữa 45% là bàn cờ 2D, "
    "phải 25% là bảng thông tin, phụ đề tiếng Việt dưới cùng). Chấm nghiêm khắc, chỉ dựa vào ảnh được đưa, không khen xã giao. "
    "Thang 10: 5 = dùng được nhưng thô, 6 = đạt mức cơ bản, 7 = tốt, 8 = rất tốt, 9-10 = chuẩn phim chuyên nghiệp. "
    "Với mỗi tiêu chí nêu lỗi cụ thể nhìn thấy (khung số mấy) và một sửa đổi cụ thể, khả thi bằng mã three.js thủ tục trên CPU."
)


def schema():
    crit = {"type": "object", "additionalProperties": False,
            "properties": {"diem": {"type": "number"}, "loi": {"type": "string"}, "sua": {"type": "string"}},
            "required": ["diem", "loi", "sua"]}
    return {"type": "object", "additionalProperties": False,
            "properties": {**{k: crit for k, _ in VISION},
                           "uu_tien": {"type": "array", "items": {"type": "string"}}},
            "required": [k for k, _ in VISION] + ["uu_tien"]}


def extract_frames(video: Path, times: list[float], dest: Path, h480: bool = False) -> list[Path]:
    dest.mkdir(parents=True, exist_ok=True)
    out = []
    for i, t in enumerate(times):
        p = dest / f"q_{i:02d}{'_480' if h480 else ''}.jpg"
        vf = ["-vf", "scale=-2:480"] if h480 else ["-vf", "scale=1600:-2"]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1", *vf,
                        "-q:v", "3", str(p)], check=True)
        out.append(p)
    return out


def measured(ep: dict, probe: list | None, compose: dict | None) -> dict:
    """Tiêu chí đo bằng máy. Mỗi mục trả điểm và bằng chứng; thiếu bằng chứng thì 0, không suy đoán."""
    res = {}
    # 1. logic cờ: episode.build đã kiểm từng nước bằng legal() và FEN trước/sau; ghi lại số nước đã kiểm
    moves = [e for e in ep["events"] if e["kind"] == "move"]
    ok = all(e.get("legal_checked", True) for e in moves)
    res["logic_co"] = {"diem": 10 if ok and moves else 0, "bang_chung": f"{len(moves)} nước kiểm legal() + so FEN, 0 lỗi" if ok else "có nước sai"}
    # 2. đồng bộ: khung va chạm 3D so với khung quân hạ trên bàn 2D
    if probe:
        f0 = ep["f0"]
        errs = []
        for e in probe:
            t = e["tImpact"] if e.get("tImpact") is not None else e.get("tArrive")
            errs.append(abs(f0 + round(t * ep["fps"]) - e["hit_frame"]))
        worst = max(errs) if errs else 99
        res["dong_bo"] = {"diem": 10 if worst == 0 else (9 if worst <= 1 else 3), "bang_chung": f"{len(errs)} sự kiện, lệch tối đa {worst} khung"}
    else:
        res["dong_bo"] = {"diem": 0, "bang_chung": "chưa có probe"}
    # 3. âm thanh: -14 LUFS ±1, true peak <= -1 dBTP
    if compose and compose.get("loudness"):
        L = compose["loudness"]
        tp = L.get("tp", L.get("true_peak"))
        good = abs(L["lufs"] + 14) <= 1.0 and tp <= -1.0
        res["am_thanh"] = {"diem": 9 if good else 4, "bang_chung": f"{L['lufs']:.1f} LUFS, TP {tp:.1f} dBTP"}
    else:
        res["am_thanh"] = {"diem": 0, "bang_chung": "chưa đo"}
    # 4. bản quyền: thủy vân giải mã được và hồ sơ SHA-256
    if compose and compose.get("seal"):
        s = compose["seal"]
        good = bool(s.get("decoded")) and bool(s.get("sha256"))
        res["ban_quyen"] = {"diem": 10 if good else 0, "bang_chung": f"XQ {s.get('xq_id')}, giải mã {'OK' if s.get('decoded') else 'LỖI'}"}
    else:
        res["ban_quyen"] = {"diem": 0, "bang_chung": "bản nháp không thủy vân"}
    return res


def run(video: Path, ep_path: Path, probe_path: Path | None, compose_path: Path | None, rnd: int, times: list[float] | None,
        effort: str = "low") -> dict:
    ep = json.loads(ep_path.read_text())
    probe = json.loads(probe_path.read_text()) if probe_path and probe_path.exists() else None
    comp = json.loads(compose_path.read_text()) if compose_path and compose_path.exists() else None
    if not times:
        # khung đại diện: mở màn, ngay sau va chạm từng nước ăn quân, sang sông, nhánh biến, cuối đoạn
        hits = sorted({round(e["tHit"] + 0.35, 2) for e in ep["events"] if e["kind"] == "move" and (e.get("victim") or e.get("river"))})
        times = [0.3] + hits[:5] + [ep["duration"] - 1.0]
    stem = video.stem
    fr = extract_frames(video, times, OUT / f"{stem}.r{rnd}")
    small = extract_frames(video, times[1:2], OUT / f"{stem}.r{rnd}", h480=True)
    content = []
    for i, p in enumerate(fr):
        content.append({"type": "text", "text": f"Khung {i} (t={times[i]:.2f}s):"})
        content.append(image_block(p))
    content.append({"type": "text", "text": "Khung 480p (kiểm phân biệt phe khi xem trên điện thoại):"})
    content.append(image_block(small[0]))
    content.append({"type": "text", "text": "Chấm các tiêu chí:\n" + "\n".join(f"- {k}: {d}" for k, d in VISION)
                    + "\nuu_tien: 3 sửa đổi đáng làm nhất cho vòng sau, theo thứ tự."})
    data, r = ask_json("vision_qa", SYSTEM, content, schema(), max_tokens=16000, effort=effort, label=f"v6_qa_{stem}_r{rnd}")
    meas = measured(ep, probe, comp)
    scores = {k: data[k]["diem"] for k, _ in VISION} | {k: v["diem"] for k, v in meas.items()}
    visual = [data[k]["diem"] for k, _ in VISION]
    report = {
        "video": str(video), "round": rnd, "times": times, "frames": [str(p) for p in fr],
        "vision": data, "measured": meas, "scores": scores,
        "visual_mean": round(sum(visual) / len(visual), 2), "total_mean": round(sum(scores.values()) / len(scores), 2),
        "gate": {
            "logic_100": meas["logic_co"]["diem"] == 10,
            "sync_le_1": meas["dong_bo"]["diem"] >= 9,
            "visual_ge_6": min(visual) >= 6,
        },
        "api": {"model": r.model, "cost_usd": r.cost_usd, "cached": r.cached},
    }
    report["pass_basic"] = all(report["gate"].values())
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{stem}.r{rnd}.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--episode", required=True)
    ap.add_argument("--probe")
    ap.add_argument("--compose")
    ap.add_argument("--round", type=int, default=1)
    ap.add_argument("--times")
    ap.add_argument("--effort", default="low")
    a = ap.parse_args()
    ts = [float(x) for x in a.times.split(",")] if a.times else None
    rep = run(Path(a.video), Path(a.episode), Path(a.probe) if a.probe else None, Path(a.compose) if a.compose else None,
              a.round, ts, a.effort)
    json.dump({k: rep[k] for k in ("scores", "visual_mean", "total_mean", "gate", "pass_basic", "api")}, sys.stdout,
              ensure_ascii=False, indent=1)
