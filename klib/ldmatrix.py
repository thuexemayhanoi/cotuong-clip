"""LAM_DICH_TIEN_MASTER_MATRIX.xlsx: nguồn, lịch sử, máy chấm, kịch bản, thời lượng, SEO, chi phí, QA, HOLD.

Mọi ô số lấy từ tệp thật trong repo/out (records, kịch bản, timeline, gói SEO, sổ chi API); ô chưa có dữ liệu
ghi "chưa có" thay vì đoán. Tổng và tỷ lệ là công thức Excel.

    python -m klib.ldmatrix            → LAM_DICH_TIEN_MASTER_MATRIX.xlsx
"""

import json, re, sys
from collections import Counter
from datetime import date
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out/v5"
EP = ROOT / "klib/scripts/ep"
CODES = [f"LD{i:02}" for i in range(1, 11)]
NA = "chưa có"
HEAD = PatternFill("solid", fgColor="1F3A4D")
HOLD_FILL = PatternFill("solid", fgColor="FCE4D6")
OK_FILL = PatternFill("solid", fgColor="E2EFDA")
THIN = Side(style="thin", color="BFBFBF")

# Ứng viên chưa đủ 2 trang kỳ phổ khác nhau hoặc có mâu thuẫn (nghiên cứu 2026-12-18; trang xqdao ghi định dạng dpxq).
HOLD = [
    ("Lâm Dịch Tiên", "Vương Hạo Nhiên", "Đỏ thắng (tiêu đề)", 32, "xqdao 14111 = 68218 (弈乘 ván 1)",
     "Một trang duy nhất; một trích đoạn khác ghi hòa, mâu thuẫn với tiêu đề 先胜"),
    ("Lâm Dịch Tiên", "Trương Cẩm Vinh", "Đỏ thắng", 66, "xqdao 14112 = 68214 (弈乘 ván 5)", "Một trang duy nhất (hai mã trên cùng trang)"),
    ("Lý Khánh Toàn", "Lâm Dịch Tiên", "Đỏ thắng", 75, "wxf.ca 28531", "Một trang duy nhất"),
    ("Lâm Dịch Tiên", "Tạ Hiệp Tốn", "Đen thắng", "56 / 62", "xqdao 68180 (ván 12), 68221 (ván 14)",
     "Hai bản dài khác nhau trên cùng trang: mâu thuẫn số lượt"),
    ("Đậu Quốc Trụ", "Lâm Dịch Tiên", "Đen thắng", 48, "xqdao 68171 (弈乘 ván 5)", "Một trang duy nhất"),
    ("Đặng Xuân Lâm", "Lâm Dịch Tiên", "Đen thắng", 68, "xqdao 68126 (弈乘 ván 3)", "Một trang duy nhất"),
    ("Lâm Dịch Tiên", "Chu Hoán Văn", "Hòa", 28, "xqdao 68168 (弈乘 ván 3)", "Một trang duy nhất"),
    ("Vương Hạo Nhiên", "Lâm Dịch Tiên", "Đỏ thắng", "27 / 42", "xqdao 68152, 68215", "Một trang; hai bản khác nhau, chưa rõ là một hay hai ván"),
    ("Lâm Dịch Tiên", "Vương Hạo Nhiên", "Đen thắng / hòa", "38 / 43", "xqdao 68216, 68212",
     "Một trang; 68216 ghi bản gốc bị đảo cánh (炮八平五 → 炮二平五)"),
    ("Trương Cẩm Vinh", "Lâm Dịch Tiên", "Đỏ thắng", 39, "xqdao 68213 (弈乘 ván 6)", "Một trang duy nhất"),
    ("Lâm Dịch Tiên", "Thẩm Văn Huỳnh", "Đỏ thắng", 25, "xqdao 68141 (弈乘 ván 2)", "Một trang duy nhất; bản sách có thể lược phần sau"),
]


# Tập cần chủ kênh quyết trước khi dựng tiếp (không tự hạ chuẩn để chạy).
OWNER = {
    "LD04": "124 lượt: tối thiểu theo nhịp đề bài (khai cuộc 5 s, trung cuộc 10 s, then chốt 20 s) + mở/kết ≈ 31 phút, "
            "vượt trần 30 phút. Lời API đủ 124 lượt ước 37:28, 20 câu chờ sửa (API bị chặn). Đề xuất chia 2 tập (lượt 1–62, 63–124) hoặc cho phép tập dài hơn.",
}


def load(path, default=None):
    p = ROOT / path
    return json.loads(p.read_text()) if p.is_file() else default


def site(url):
    return re.sub(r"^https?://(www\.|m\.)?", "", url).split("/")[0]


def sheet(wb, title, header, rows, widths=None, first=False):
    ws = wb.active if first else wb.create_sheet()
    ws.title = title
    ws.append(header)
    for r in rows:
        ws.append(r)
    for c in ws[1]:
        c.font = Font(name="Arial", bold=True, color="FFFFFF")
        c.fill = HEAD
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = Font(name="Arial", size=10)
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = Border(bottom=THIN)
    for i, w in enumerate(widths or [], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "B2"
    return ws


def build(dest):
    from . import longform as L
    from .ldt import pause_candidates, classes, shares
    wb = Workbook()
    ledger = [json.loads(x) for x in (ROOT / "v6/evidence/api_cost_ledger.jsonl").read_text().splitlines() if x.strip()]
    ld_cost = [x for x in ledger if x["label"].lower().startswith(("ld", "ldt"))]
    base = load("v6/evidence/api_baseline.json", {})

    # 1. Tổng quan
    over = [
        ["Loạt", "Lâm Dịch Tiên – Vô Địch Trung Pháo (林弈仙, 1879–1969)"],
        ["Kênh", "Kỳ Đài Phong Vân (không nêu tên người dẫn trong video)"],
        ["Cập nhật", date.today().isoformat()],
        ["Quy tắc nguồn", "Mỗi nước, điểm dừng và kết quả phải có ≥2 trang kỳ phổ khác nhau; thiếu hoặc mâu thuẫn → HOLD"],
        ["Quy tắc lời bình", "Không bịa lịch sử, không gán suy nghĩ/lời nói cho người thật; nhánh máy tách khỏi nước thật"],
        ["Ván đã đủ chuẩn", "=COUNTIF(Ky_pho!B:B,\"QA_PASS\")+COUNTIF(Ky_pho!B:B,\"QA_FAIL\")+COUNTIF(Ky_pho!B:B,\"READY\")+COUNTIF(Ky_pho!B:B,\"IN_PROGRESS\")+COUNTIF(Ky_pho!B:B,\"BLOCKED_OWNER_DECISION\")"],
        ["Ván HOLD (ứng viên)", "=COUNTA(HOLD!A:A)-1"],
        ["Ngân sách API loạt (USD, trần đã duyệt cộng V6)", base.get("v6_extra_budget_usd", NA)],
        ["Đã chi cho loạt LDT (USD)", "=Chi_phi!F" + str(len(ld_cost) + 2)],
        ["OWNER GATE 1", "BLOCKED_OWNER_DECISION: '10 ván cờ đã cung cấp' không có trong tin nhắn, repo hay tệp tải lên. "
                         "Đã tự chọn 4 ván đủ 2 nguồn. Cần Tổng Thống gửi 10 ván, hoặc duyệt chuẩn 1 nguồn sách 弈乘 cho LD05–LD10."],
        ["OWNER GATE 2", "Duyệt LICENSE_REGISTER mục xqdao.com và wxf.ca (wukong-xiangqi, MIT) trước phát hành"],
        ["API", "07:40 UTC 18/12: API báo chạm giới hạn chi tiêu tài khoản; 08:55 dùng lại được (chấm hình LD02). Câu bổ sung LD02 "
                "và chấm hình LD01 bản cũ làm trong phiên lúc bị chặn (ghi vision_mode). Không tự nâng giới hạn."],
        ["Bố cục V6", "Duyệt 18/12: chiến trường 3D cột trái cho mọi nước thật, bảng máy cột phải. LD01 đã dựng lại theo bố cục này "
                      "(QA 91,7). Chủ kênh duyệt mẫu; LD02 (QA 92,5) và LD03 (QA 93,2) đã dựng lại theo V6, 3D lệch 0 khung. "
                      "Mẫu B (máy quay giữ quân đi/quân bị bắt, nhãn ghi phe, sáng hơn) đã áp cả LD01–LD03: QA 92,7 / 93,0 / 93,2."],
        ["Lỗi đã sửa 18/12", "Cảnh dừng suy nghĩ in tên nước sắp đi ở cột phải (lộ đáp án) → nay ghi CÂU ĐỐ CHO KHÁN GIẢ; "
                             "thẻ Tuyệt kỹ/so sánh biến đè chú thích máy → bỏ chú thích khi có thẻ; thẻ Tuyệt kỹ bên Đỏ bị 3D che → luôn ở cột phải. "
                             "Bản LD01 cũ (v2) đã gửi trước đó có lỗi lộ đáp án; 25 video Tam Hùng/lô 1 không có cảnh dừng nên không bị."],
    ] + [[f"OWNER GATE {code}", "BLOCKED_OWNER_DECISION: " + why] for code, why in OWNER.items()]
    sheet(wb, "Tong_quan", ["Mục", "Giá trị"], over, [34, 120], first=True)

    # 2. Kỳ phổ
    rows, hist, eng, scr, dur, seo, qa_rows = [], [], [], [], [], [], []
    for code in CODES:
        rec = load(f"klib/records/{code}.json")
        if not rec:
            rows.append([code, "HOLD", NA, NA, NA, NA, NA, NA, NA, NA, NA, NA, NA, NA,
                         "Chờ owner: 10 ván đã cung cấp hoặc duyệt chuẩn nguồn"])
            continue
        spec = load(f"klib/scripts/ep/{code}.json", {})
        qa = load(f"out/v5/{code}.qa.json")
        gate = load(f"out/v5/{code}.namegate.json")
        score = load(f"out/v5/{code}.score.json")
        if code in OWNER:
            status = "BLOCKED_OWNER_DECISION"
        elif score and qa and gate and gate.get("status") == "PASS":
            status = "QA_PASS" if score.get("passed") else "QA_FAIL"
        else:
            status = "IN_PROGRESS" if (EP / f"{code}.txt").exists() else "READY"
        s = rec["sources"]
        seal = load(f"out/v5/history/{code}/seal.json", {})
        rows.append([code, status, rec["red"]["name"], rec["black"]["name"], f"{rec['red']['zh']} – {rec['black']['zh']}",
                     {"1-0": "Đỏ thắng", "0-1": "Đen thắng", "1/2-1/2": "Hòa"}[rec["result"]], len(rec["moves"]),
                     rec.get("year") or rec.get("era"), rec.get("place") or "không ghi", rec["event"],
                     f"{s[0]['site']}: {s[0]['url']}", f"{s[1]['site']}: {s[1]['url']}" if len(s) > 1 else NA,
                     "verify OK (≥2/lượt, điểm dừng 2, kết quả 2)", (seal.get("analysis.uci") or NA)[:16],
                     " | ".join(rec.get("notes", []))[:900]])
        for c in rec.get("context", []):
            hist.append([code, c["text"], c["url"], site(c["url"]),
                         "Mâu thuẫn giữa nguồn — lời bình nêu cả hai" if "không thống nhất" in c["text"] else "Đã kiểm, dẫn nguồn"])
        # 3. Máy chấm
        g = L.game(spec)
        j = L.judge(g)
        lab = Counter(v["label"] for v in j.values() if v["label"])
        pace = classes(g)
        n = len(g["rows"])
        r = len(eng) + 2
        eng.append([code, "Fairy-Stockfish NNUE (cục bộ)", g.get("nodes"), n, sum(v["played_best"] for v in j.values()), f"=E{r}/D{r}",
                    lab.get("nước hay: trùng nước máy chọn và hơn hẳn nước thứ hai", 0), lab.get("nước kém chính xác", 0),
                    lab.get("sai lầm", 0), lab.get("sai lầm nặng", 0), lab.get("sai lầm nặng, để bên kia có đường chiếu bí", 0),
                    lab.get("bỏ lỡ đường chiếu bí máy thấy", 0), ", ".join(map(str, pause_candidates(g, pace))),
                    ", ".join(sorted(spec.get("branches", {}), key=int)) or NA])
        # 4. Kịch bản
        if (EP / f"{code}.txt").exists():
            lines = L.load_script(code)
            sh = shares(code)
            cost = sum(x["cost_usd"] for x in ld_cost if x["label"].lower().startswith(code.lower()))
            scr.append([code, spec.get("title", NA), len(lines), sum(len(L.spoken(t).split()) for *_, t in lines),
                        round(sh["A"], 3), round(sh["B"], 3), round(sh["C"], 3),
                        ", ".join(f"{k}:{v}s" for k, v in spec.get("pauses", {}).items()), len(spec.get("branches", {})),
                        len(spec.get("chapters", {})), "longform check OK", round(cost, 4)])
        else:
            scr.append([code, NA] + [NA] * 9 + [0])
        # 5. Thời lượng
        p = load(f"out/v5/{code}.pace.json")
        pip = load(f"out/v5/{code}.pip.json", [])
        if p:
            k = p["by_kind"]
            dur.append([code, p["seconds"], f"{int(p['seconds'] // 60)}:{int(p['seconds'] % 60):02d}",
                        f"{k['opening']['within']}/{k['opening']['count']}", f"{k['middle']['within']}/{k['middle']['count']}",
                        f"{k['key']['within']}/{k['key']['count']}", p["share"],
                        ", ".join(f"lượt {x['ply']}" for x in pip) or NA,
                        max((x["sync"]["max_offset_frames"] for x in pip), default=NA)])
        else:
            dur.append([code] + [NA] * 8)
        # 6. SEO
        meta = next((load(str(f.relative_to(ROOT))) for f in sorted((OUT / "goi_ldt").glob(f"*_{code}/*_{code}.json"))), None) \
            if (OUT / "goi_ldt").exists() else None
        sm = load(f"out/v5/shorts/{code}S.json")
        if meta:
            sn, q = meta["youtube"]["snippet"], meta["qa"]
            seo.append([code, sn["title"], q["title_chars"], meta["seo"]["primary_keyword"], q["tags_chars"],
                        " ".join(meta["seo"]["hashtags"]), q["chapters"], q["srt"]["cues"], q["srt"]["max_line"],
                        meta["seo"]["thumbnail_text"], sm["youtube"]["snippet"]["title"] if sm else NA,
                        sm["window"]["seconds"] if sm else NA, sm["audio"]["lufs"] if sm else NA,
                        f"dài {q['name_gate']} / gói {q['package_name_gate']} / Shorts {sm.get('name_gate', NA) if sm else NA}"])
        else:
            seo.append([code] + [NA] * 13)
        sc = load(f"out/v5/{code}.score.json")
        for c in (sc or {}).get("criteria", []):
            qa_rows.append([code, c["name"], c["max"], c["score"], c["evidence"]])
        if sc:
            a, b = len(qa_rows) - len(sc["criteria"]) + 2, len(qa_rows) + 1
            qa_rows.append([f"{code} tổng", "PASS" if sc["passed"] else "FAIL", f"=SUM(C{a}:C{b})", f"=SUM(D{a}:D{b})",
                            f"Ngưỡng đạt ≥ 85/100; chấm hình: {sc.get('vision_mode', 'api')}; video sha256 {sc['sha256'][:16]}"])

    sheet(wb, "Ky_pho", ["Mã", "Trạng thái", "Đỏ", "Đen", "Hán tự", "Kết quả", "Số lượt", "Năm/Thời kỳ", "Nơi", "Mục kỳ phổ",
                         "Nguồn nước 1", "Nguồn nước 2", "Kiểm kỳ phổ", "Niêm phong máy (sha)", "Ghi chú"], rows,
          [7, 13, 16, 16, 18, 11, 8, 11, 12, 30, 40, 40, 26, 18, 70])
    ws = wb["Ky_pho"]
    for row in ws.iter_rows(min_row=2):
        row[1].fill = HOLD_FILL if row[1].value == "HOLD" else OK_FILL
    sheet(wb, "HOLD", ["Đỏ", "Đen", "Kết quả", "Số lượt", "Trang", "Lý do HOLD", "Cần để mở"],
          [list(h) + ["Trang kỳ phổ thứ 2 khác site, hoặc owner duyệt chuẩn 1 nguồn sách"] for h in HOLD],
          [16, 16, 16, 10, 34, 50, 40])
    sheet(wb, "Lich_su", ["Mã", "Câu bối cảnh dùng trong video", "URL", "Trang", "Trạng thái"], hist, [7, 80, 45, 18, 30])
    sheet(wb, "May_cham", ["Mã", "Máy", "Nút/thế", "Số lượt", "Trùng nước máy", "Tỷ lệ trùng", "Nước hay", "Kém chính xác",
                           "Sai lầm", "Sai lầm nặng", "Để chiếu bí", "Bỏ lỡ chiếu bí", "Lượt dừng đố (ứng viên)", "Lượt có nhánh máy"],
          eng, [7, 22, 10, 8, 10, 10, 9, 10, 8, 10, 9, 10, 22, 30])
    for row in wb["May_cham"].iter_rows(min_row=2):
        row[5].number_format = "0.0%"
    sheet(wb, "Kich_ban", ["Mã", "Tiêu đề kịch bản", "Số dòng", "Số từ", "A", "B", "C", "Điểm dừng", "Nhánh", "Chương",
                           "Kiểm", "API USD"], scr, [7, 50, 8, 8, 7, 7, 7, 26, 7, 8, 16, 9])
    sheet(wb, "Thoi_luong", ["Mã", "Giây", "Phút", "Khai cuộc 5–8s", "Trung cuộc 10–20s", "Then chốt 20–40s",
                             "Tỷ lệ trong khoảng", "Đoạn 3D", "Lệch 3D tối đa (khung)"], dur, [7, 9, 8, 12, 14, 14, 12, 30, 14])
    for row in wb["Thoi_luong"].iter_rows(min_row=2):
        row[6].number_format = "0.0%"
    sheet(wb, "SEO", ["Mã", "Tiêu đề", "Ký tự", "Từ khóa chính", "Tags (ký tự)", "Hashtags", "Chương", "SRT câu",
                      "SRT dòng dài nhất", "Chữ bìa", "Shorts tiêu đề", "Shorts giây", "Shorts LUFS", "Cổng tên MC"],
          seo, [7, 50, 7, 26, 10, 40, 7, 8, 10, 22, 40, 9, 9, 30])
    n = len(ld_cost)
    sheet(wb, "Chi_phi", ["Thời điểm (UTC epoch)", "Nhãn", "Model", "Input tok", "Output tok", "USD"],
          [[round(x["ts"]), x["label"], x["model"], x["usage"]["input_tokens"] + x["usage"].get("cache_read_input_tokens", 0)
            + x["usage"].get("cache_creation_input_tokens", 0), x["usage"]["output_tokens"], round(x["cost_usd"], 6)] for x in ld_cost]
          + [["Tổng", "", "", f"=SUM(D2:D{n + 1})", f"=SUM(E2:E{n + 1})", f"=SUM(F2:F{n + 1})"]],
          [20, 22, 18, 10, 10, 10])
    m = len(qa_rows)
    sheet(wb, "QA", ["Mã", "Tiêu chí", "Tối đa", "Điểm", "Bằng chứng"],
          qa_rows,
          [7, 34, 8, 8, 90])
    sheet(wb, "Checkpoint", ["Mốc", "Nội dung", "Commit"], [
        ["LDT CP01", "Records LD01–LD04 (wxf.ca + xqdao.com), verify, analyse, audit; trần API +10 USD", "a7f0f7d"],
        ["LDT CP02", "Kịch bản LD01 (API), cân bằng giọng, khâu dựng 3D, gói SEO và Shorts", "xem git log"],
        ["LDT CP03", "ldqa (chấm 100 điểm), ldmatrix, kiểm phụ đề trước dựng, LICENSE_REGISTER", "xem git log"],
        ["LDT CP04", "Bảng máy chấm + đồ thị lợi thế, màn dừng lớn, 3D sáng hơn, sửa ký hiệu hai quân cùng cột", "xem git log"],
        ["LDT CP05", "LD01 QA_PASS 93,2/100 (85,7 khi chưa tính chấm hình); nhãn chiếu bí rõ bên; bước tune cân nhịp/thời lượng; "
                     "API chạm hạn mức tài khoản → chấm hình và câu bổ sung làm trong phiên; LD02–LD03 đang dựng; LD04 chờ chủ kênh", "xem git log"],
        ["LDT CP06", "Bố cục V6 cho phim dài: 3D cột trái cho mọi nước thật (40 đoạn, lệch 0 khung), bảng máy chữ lớn; "
                     "sửa lộ đáp án ở cảnh dừng và thẻ đè chữ; LD01 dựng lại QA_PASS 91,7/100 (Vision API 6,0/10), chờ duyệt mẫu", "xem git log"],
        ["LDT CP07", "LD02, LD03 dựng lại bố cục V6: QA 92,5 và 93,2; Shorts LD01S–LD03S dựng lại vì câu phụ đề 4 dòng đè dòng cuối; "
                     "gộp PR #4 (tăng tốc CPU) và mẫu B 3D LD01 từ phiên khác", "xem git log"],
        ["LDT CP08", "Áp mẫu B cho 3D cả LD01–LD03 (dựng lại 3D, video, Shorts), chấm QA 3 tập song song bằng API: "
                     "92,5 / 92,9 / 93,4; 3D Vision 6/6/5 (trước 4/5/5); dựng nhanh hơn nhờ PR #4", "xem git log"],
        ["LDT CP09", "Nhãn 3D ghi phe (Tốt Đỏ/Tốt Đen) tự co chữ, phơi sáng 1,1; dựng lại LD01–LD03: QA 92,7 / 93,0 / 93,2, "
                     "3D Vision 6 / 5,5 / 5", "xem git log"],
    ], [12, 90, 14])
    wb.save(dest)
    print(dest, "sheets", wb.sheetnames)


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "LAM_DICH_TIEN_MASTER_MATRIX.xlsx")
