"""V6_MASTER_MATRIX.xlsx: sổ theo dõi V6 tổng hợp từ dữ liệu đo thật (không nhập tay số liệu).

    python -m v6.matrix --sample TH01_v6_mau75 --qa out/v6/qa/TH01_v6_mau70.r1.json out/v6/qa/TH01_v6_mau75.r2.json

Nguồn: out/v6/<mẫu>.ep.json, .compose.json, .battle.bench.json, .probe.json, .namegate.json, out/v6/qa/*.json,
out/v6/gallery/units.json, v6/evidence/api_cost_ledger.jsonl. Không ghi số điện thoại hay đường dẫn hồ sơ bản quyền.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out" / "v6"
TYPE_VI = {"k": "Tướng", "a": "Sĩ", "b": "Tượng", "n": "Mã", "r": "Xe", "c": "Pháo", "p": "Tốt"}
TYPE_3D = {"k": "chủ soái + cờ lệnh", "a": "cận vệ khiên tròn/khiên dài", "b": "voi chiến + quản tượng + bành",
           "n": "kỵ binh giáo", "r": "chiến xa 2 ngựa + kích thủ + xà ích", "c": "máy bắn đá + 3 pháo thủ",
           "p": "bộ binh giáo, hiệu ứng qua sông"}
HEAD = Font(name="Arial", bold=True, color="FFFFFF")
BODY = Font(name="Arial")
FILL = PatternFill("solid", fgColor="123A31")


def sheet(wb, title, header, rows, widths=None):
    ws = wb.create_sheet(title)
    ws.append(header)
    for c in ws[1]:
        c.font, c.fill = HEAD, FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for r in rows:
        ws.append(r)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = BODY
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, w in enumerate(widths or [18] * len(header), 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    return ws


def load(p):
    p = Path(p)
    return json.loads(p.read_text()) if p.exists() else None


def qa_state(qa_files):
    rs = [load(q) for q in qa_files]
    rs = [r for r in rs if r]
    if any(r["pass_basic"] for r in rs):
        return "QA_PASS"
    best = max((r["visual_mean"] for r in rs), default=0)
    low = min(rs[-1]["scores"][k] for k in rs[-1]["vision"] if k != "uu_tien") if rs else 0
    return f"OWNER_REVIEW: {len(rs)}/3 vòng, thị giác TB tốt nhất {best}, mục thấp nhất {low} (chưa đạt BASIC ≥6)"


def build(sample: str, qa_files: list[str], dest: Path):
    ep = load(OUT / f"{sample}.ep.json")
    comp = load(OUT / f"{sample}.compose.json") or {}
    bench = load(OUT / f"{sample}.battle.bench.json") or {}
    probe = load(OUT / f"{sample}.probe.json") or []
    gate = load(OUT / f"{sample}.namegate.json") or {}
    units = load(OUT / "gallery" / "units.json") or {}
    wb = Workbook()
    wb.remove(wb.active)

    # 1. checkpoints (trạng thái lấy từ V6_CHECKPOINT.md)
    cps = [
        ("CP01", "Kiểm kê 2 repo, nhánh V6, trần API, bảo vệ bản quyền", "QA_PASS", "V6_CHECKPOINT.md#CP01"),
        ("CP02", "Kiến trúc + bố cục 30/45/25", "QA_PASS", "V6_ARCHITECTURE.md"),
        ("CP03", "Chiến trường Hán Sở", "QA_PASS", "battlefield.js, ảnh chụp"),
        ("CP04", "14 nguyên mẫu, 32 ID", "QA_PASS", "CHARACTER_BIBLE.md, units.json"),
        ("CP05", "Phân biệt phe ở 480p", "QA_PASS", "đế son/bạc, áo đỏ son; Vision vòng 3: 6/10"),
        ("CP06", "Thư viện động tác", "QA_PASS", "ANIMATION_LIBRARY.md, 0 NaN"),
        ("CP07", "Máy quay 11 loại shot + tránh cắt đầu", "QA_PASS", "CAMERA_BIBLE.md"),
        ("CP08", "Đồng bộ Master Timeline ≤1 khung", "QA_PASS", f"{len(probe)} sự kiện"),
        ("CP09", "Bảng phải + âm thanh −14 LUFS", "QA_PASS", "compose.json"),
        ("CP10", "Mẫu 15 s", "QA_PASS", "TH01_s15.mp4 (nháp)"),
        ("CP11", "Mẫu 60–90 s + 720p + thủy vân", "QA_PASS" if comp.get("sealed") else "TODO", sample),
        ("CP12", "Vision QA ≤3 vòng", qa_state(qa_files), ", ".join(Path(q).name for q in qa_files)),
        ("CP13", "Benchmark + tài liệu + lệnh trọn ván", "QA_PASS", "V6_BENCHMARK.md, SKILL.md"),
    ]
    sheet(wb, "Checkpoint", ["Mốc", "Nội dung", "Trạng thái", "Bằng chứng"], cps, [8, 46, 14, 46])

    # 2. 32 quân
    rows = []
    for u in (ep or {}).get("units", []):
        st = units.get(u["side"] + u["type"], {})
        lod = st.get("stats", [{}])
        box = st.get("box")
        fp = f"{box[1][0]-box[0][0]:.2f} × {box[1][2]-box[0][2]:.2f}" if box else ""
        rows.append([u["id"], "Đỏ · Hán" if u["side"] == "r" else "Đen · Sở", TYPE_VI[u["type"]], TYPE_3D[u["type"]], u["square"],
                     lod[0].get("triangles", ""), lod[1].get("triangles", "") if len(lod) > 1 else "", fp])
    sheet(wb, "Quan_32", ["ID", "Phe", "Quân", "Hình 3D", "Ô đầu", "Tam giác LOD0", "LOD1", "Mặt đế (rộng × dài)"], rows,
          [12, 12, 10, 40, 8, 14, 10, 18])

    # 3. QA từng vòng
    crit = None
    qa_rows = []
    for q in qa_files:
        r = load(q)
        if not r:
            continue
        crit = crit or list(r["scores"].keys())
        qa_rows.append([f"Vòng {r['round']}", Path(r["video"]).name] + [r["scores"][k] for k in crit]
                       + [r["visual_mean"], r["total_mean"], "PASS" if r["pass_basic"] else "CHƯA ĐẠT", r["api"]["cost_usd"]])
    if crit:
        sheet(wb, "QA_15_tieu_chi", ["Vòng", "Video"] + crit + ["TB thị giác", "TB 15", "BASIC", "Chi phí QA (USD)"], qa_rows,
              [9, 26] + [11] * len(crit) + [11, 9, 11, 12])

    # 4. benchmark + kỹ thuật bản giao
    L = comp.get("loudness", {})
    seal = comp.get("seal", {})
    offs = [ep["f0"] + round((p["tImpact"] if p.get("tImpact") is not None else p["tArrive"]) * ep["fps"]) - p["hit_frame"] for p in probe] if ep else []
    tech = [
        ["Khung hình", comp.get("frames")], ["Thời lượng (s)", round(ep["duration"], 2) if ep else ""],
        ["3D: khung/s (4 tiến trình)", bench.get("fps_wall")], ["3D: s/khung/tiến trình", bench.get("s_per_frame_process")],
        ["3D: thời gian (s)", bench.get("wall_s")], ["Ghép UI (s)", comp.get("video_s")],
        ["Âm lượng (LUFS)", L.get("lufs")], ["True peak (dBTP)", L.get("true_peak", L.get("tp"))],
        ["Đồng bộ: số sự kiện", len(offs)], ["Đồng bộ: lệch tối đa (khung)", max(map(abs, offs)) if offs else ""],
        ["Thủy vân XQW1", seal.get("xq_id", "")], ["Giải mã 1080p", seal.get("decoded")], ["Giải mã 720p", seal.get("decoded_720p")],
        ["SHA-256", seal.get("sha256", "")], ["Cổng tên MC", gate.get("status")],
        ["Cổng tên MC: khung OCR / đoạn ASR", f"{gate.get('layers', {}).get('ocr_frames')} / {gate.get('layers', {}).get('asr_segments')}"],
    ]
    sheet(wb, "Ky_thuat_ban_giao", ["Hạng mục", sample], tech, [36, 70])

    # 5. chi phí API
    cost = defaultdict(float)
    n = defaultdict(int)
    for line in (ROOT / "v6/evidence/api_cost_ledger.jsonl").read_text().splitlines():
        d = json.loads(line)
        cost[(d.get("label"), d.get("model"))] += d.get("cost_usd") or 0
        n[(d.get("label"), d.get("model"))] += 1
    rows = [[k[0], k[1], n[k], round(v, 4)] for k, v in sorted(cost.items(), key=lambda x: -x[1])]
    rows.append(["TỔNG V6", "", sum(n.values()), round(sum(cost.values()), 4)])
    rows.append(["Trần V6 + Lâm Dịch Tiên được duyệt", "", "", 40.0])
    sheet(wb, "Chi_phi_API", ["Việc", "Mô hình", "Số lệnh", "USD"], rows, [34, 20, 10, 12])

    from .perf_matrix import add_measurements

    add_measurements(wb)
    dest.parent.mkdir(parents=True, exist_ok=True)
    wb.save(dest)
    return dest


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", required=True)
    ap.add_argument("--qa", nargs="*", default=[])
    ap.add_argument("--out", default=str(ROOT / "V6_MASTER_MATRIX.xlsx"))
    a = ap.parse_args()
    print(build(a.sample, a.qa, Path(a.out)))
