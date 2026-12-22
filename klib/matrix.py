"""Cập nhật bản V5, giữ bốn sheet và các cột biên tập của người dùng."""

import json, os
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from . import OUT, digest
from .sources import SRC, catalog
from .profiles import profiles
from .store import DDL

BASE = Path("MASTER_MATRIX.xlsx")
TARGET = OUT / "MASTER_MATRIX.xlsx"
SLOTS = {"PV": 100, "S": 60}
JOBS = {
    "PV01": ("Bốn lần chiếu", "rapid/first"),
    "S01": ("Một ngòi, hai đòn", "control"),
    "S02": ("Lần chiếu thứ tư", "rapid/first"),
    "S03": ("Đổi cả xe lẫn pháo", "rapid/return"),
    "S04": ("Tướng làm ngòi", "masters"),
}


CLOCKS = {"S01": "500000 nodes", "S04": "5000000 nodes"}


def media_status(k):
    report = read(k + ".qa.json", {})
    path = OUT / (k + ".mp4")
    if report and path.is_file() and digest(path) == report.get("sha256"):
        return report
    return {}


def read(file, default):
    p = OUT / file
    return json.loads(p.read_text()) if p.is_file() else default


def table(wb, name, header, rows, editable=False):
    title = "DRAFT " + name
    new = title not in wb.sheetnames
    ws = wb.create_sheet(title) if new else wb[title]
    if not new and [c.value for c in ws[1]][: len(header)] != header:
        raise ValueError("Không ghi đè tiêu đề đã sửa " + title)
    if new:
        ws.append(header)
        ws.freeze_panes = "B2"
        if editable and name != "Duyệt tay":
            dv = DataValidation(type="list", formula1='"HOLD,READY,REVIEW,DONE"', allow_blank=False)
            dv.error = "Chọn trạng thái trong danh mục"
            dv.showErrorMessage = True
            ws.add_data_validation(dv)
            dv.add("D2:D200")
    indices = {r[0].value: r[0].row for r in ws.iter_rows(min_row=2) if r[0].value}
    if len(indices) != sum(1 for r in ws.iter_rows(min_row=2) if r[0].value):
        raise ValueError("Trùng mã trong " + title)
    for row in rows:
        i = indices.get(row[0])
        if i is None:
            ws.append(row)
        elif editable:
            # Giữ nguyên toàn bộ thông tin biên tập. Cột G dành cho trạng thái máy.
            ws.cell(i, 7).value = row[6]
        else:
            for j, v in enumerate(row, 1):
                ws.cell(i, j).value = v
    if new:
        for i, row in enumerate(ws.rows):
            ws.row_dimensions[i + 1].height = 35 if not i else 48
            for j, c in enumerate(row):
                c.fill = PatternFill(
                    "solid", fgColor="123845" if not i else "DCF2EB" if i % 2 else "FFFAEE"
                )
                c.font = Font(
                    name="Calibri", size=11, bold=not i, color="FFE4AA" if not i else "163243"
                )
                c.alignment = Alignment(wrap_text=True, vertical="center")
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = min(
                66, max(14, max(len(str(c.value or "")) for c in col) + 3)
            )
    ws.auto_filter.ref = ws.dimensions


MC_COLUMNS = ("Phong cách MC", "Duyệt MC")


def style_columns(ws):
    from copy import copy
    from openpyxl.comments import Comment
    from .vo import STYLES

    for j, title in enumerate(MC_COLUMNS, 9):
        header = ws.cell(1, j)
        if header.value == title:
            continue
        if any(ws.cell(i, j).value is not None for i in range(1, ws.max_row + 1)):
            raise ValueError(f"Cột {header.column_letter} đã có dữ liệu trên {ws.title}")
        header.value = title
        for i in range(1, ws.max_row + 1):
            ws.cell(i, j)._style = copy(ws.cell(i, 8)._style)
        desc = "\n".join(k + " • " + v[0] + " • " + v[1] for k, v in STYLES.items())
        header.comment = Comment(
            desc
            + "\nChỉ ghi DUYỆT kèm đúng mã sau khi xem mẫu. Để trống cả hai cột để giữ quy trình CP13.",
            "Kỳ Đài Phong Vân",
            height=140,
            width=320,
        )
        choices = "A,B,C" if j == 9 else "CHỜ,DUYỆT A,DUYỆT B,DUYỆT C"
        dv = DataValidation(type="list", formula1='"' + choices + '"', allow_blank=True)
        dv.showErrorMessage = True
        dv.error = "Chọn từ danh sách"
        ws.add_data_validation(dv)
        col = header.column_letter
        dv.add(f"{col}2:{col}{ws.max_row}")
        ws.column_dimensions[col].width = 23
    ws.auto_filter.ref = ws.dimensions


def upgrade(src, dest):
    """Sao chép workbook đã biên tập, không truy vấn lại báo cáo cũ."""
    if dest.exists() or src.resolve() == dest.resolve():
        raise ValueError("Cần đích mới")
    wb = load_workbook(src)
    old = {s.title: list(s.values) for s in wb}
    for title in ["DRAFT Phim dài", "DRAFT Shorts"]:
        style_columns(wb[title])
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".new.xlsx")
    wb.save(tmp)
    check = load_workbook(tmp)
    if list(old) != check.sheetnames or any(
        row != new[: len(row)]
        for k, rows in old.items()
        for row, new in zip(rows, check[k].values, strict=True)
    ):
        raise ValueError("Thay đổi dữ liệu cũ")
    tmp.replace(dest)


def export(path=TARGET):
    if path.resolve() == BASE.resolve():
        raise ValueError("Bảo vệ V3")
    path.parent.mkdir(parents=True, exist_ok=True)
    wb = load_workbook(path if path.exists() else BASE)
    old = {s.title: list(s.values) for s in wb.worksheets[:4]}
    metrics = read("knowledge.counts.json", {})
    ranks = read("ranking.json", {}).get("games", [])
    qa = {}
    for prefix, count in SLOTS.items():
        for n in range(1, count + 1):
            k = f"{prefix}{n:02}"
            if k in JOBS or (OUT / (k + ".qa.json")).is_file():
                qa[k] = media_status(k)
    for prefix, count in SLOTS.items():
        jobs = []
        for n in range(1, count + 1):
            k = f"{prefix}{n:02}"
            title, src = JOBS.get(k, ("", ""))
            jobs.append(
                [
                    k,
                    title,
                    src,
                    "REVIEW" if src else "HOLD",
                    "Fairy NNUE",
                    CLOCKS.get(k, "10+5"),
                    "QA kỹ thuật" if qa.get(k) else "Chưa QA",
                    "Chờ trọng tài, chỉ thử kỹ thuật" if k == "S01" else None,
                ]
            )
        table(
            wb,
            "Phim dài" if prefix == "PV" else "Shorts",
            [
                "Mã",
                "Tên tập",
                "Biên bản",
                "Trạng thái",
                "Engine",
                "Đồng hồ",
                "Kết xuất",
                "Ghi chú duyệt",
            ],
            jobs,
            True,
        )
        style_columns(wb["DRAFT Phim dài" if prefix == "PV" else "DRAFT Shorts"])
    table(wb, "Nguồn", ["Mã", "Tên", "URL", "Quyền", "Phạm vi"], SRC)
    table(
        wb,
        "12 nhóm sách",
        [
            "Mã",
            "Tên Hán",
            "URL",
            "Quyền",
            "Ghi chú",
            "Nhóm",
            "Mục",
            "Tác giả cần xác nhận",
            "Cây số",
            "Tệp",
        ],
        list(catalog()),
    )
    tables = [l.split()[2].split("(")[0] for l in DDL.splitlines() if l.startswith("CREATE TABLE")]
    table(
        wb,
        "18 bảng",
        ["Bảng", "Vai trò", "Bản ghi"],
        [[t, "chính" if i < 18 else "bổ sung", metrics.get(t)] for i, t in enumerate(tables)],
    )
    table(
        wb,
        "Cao thủ",
        ["Mã", "Tên", "Định hướng", "Ứng viên", "Giọng", "Trạng thái"],
        [
            [p["id"], p["name"], p["theme"], p["opening_candidates"][0], p["voice"], p["status"]]
            for p in profiles()
        ],
    )
    table(
        wb,
        "Giải",
        ["Ván", "Kết quả", "Lượt", "Điểm tuyển", "Lý do loại", "Kết thúc"],
        [
            [r["game"], r.get("result"), r.get("plies"), r["score"], r["excluded"], r.get("reason")]
            for r in ranks
        ],
    )
    table(
        wb,
        "CPU",
        [
            "Lượt đo",
            "Engine",
            "Luồng",
            "Hash MiB",
            "Lượt",
            "Ngân sách",
            "Nodes thực",
            "Depth",
            "ms",
            "ICCS",
        ],
        [
            [i]
            + [
                r[k]
                for k in [
                    "engine",
                    "threads",
                    "hash_mb",
                    "ply",
                    "budget",
                    "actual",
                    "depth",
                    "ms",
                    "bestmove",
                ]
            ]
            for i, r in enumerate(read("cpu/measurements.json", {}).get("rows", []), 1)
        ],
    )
    table(
        wb,
        "Tuyển chọn",
        ["Ván", "Điểm thành phần", "Trung vị depth"],
        [[r["game"], json.dumps(r.get("components")), r.get("median_depth")] for r in ranks],
    )
    table(
        wb,
        "Phân tích",
        ["Trước lượt", "Nước máy", "Nodes", "Depth", "PV 1"],
        [
            [i, s["bestmove"], s["nodes"], s["pv"][0]["depth"], " ".join(s["pv"][0]["line"])]
            for i, s in [
                (int(p.stem), json.loads(p.read_text()))
                for p in sorted((OUT / "first-deep").glob("???.json"))
            ]
        ],
    )

    def main(name):
        return read(name + ".timeline.json", {}).get("scenes", [])

    table(
        wb,
        "Khai cuộc",
        ["Ván", "16 lượt đầu", "Quyền"],
        [
            [
                x["game"],
                " ".join(
                    r["move"] for r in read(x["game"] + "/game.json", {}).get("rows", [])[:16]
                ),
                "Nội bộ",
            ]
            for x in ranks
            if not x["excluded"]
        ],
    )
    table(
        wb,
        "Tàn cuộc",
        ["Số lượt tới hết nước", "Thế KR-k", "Căn cứ"],
        [
            [int(i), n, "Giải ngược cục bộ"]
            for i, n in read("krk-summary.json", {}).get("distances", {}).items()
        ],
    )
    table(
        wb,
        "Biến",
        ["Cảnh", "Sau lượt", "ICCS", "FEN gốc", "Chứng cứ"],
        [
            [i, c["ply"], c["move"], c["root"], c["proof"]]
            for i, c in enumerate(main("PV01"), 1)
            if c["kind"] == "variation"
        ],
    )
    table(
        wb,
        "Lời bình",
        ["Cảnh", "Lượt", "Loại", "Từ giây", "Đến giây", "Lời"],
        [
            [
                i,
                c["ply"],
                c["kind"],
                round(c["from_frame"] / 30, 2),
                round(c["to_frame"] / 30, 2),
                c["text"],
            ]
            for i, c in enumerate(main("PV01"), 1)
            if c["text"]
        ],
    )
    table(
        wb,
        "QA",
        ["Mã", "Khung", "Giây", "Mẫu bàn cờ", "Lệch ms", "SHA-256"],
        [
            [k]
            + [
                r.get(n)
                for n in [
                    "frames",
                    "seconds",
                    "board_samples",
                    "duration_or_start_delta_ms",
                    "sha256",
                ]
            ]
            for k, r in qa.items()
        ],
    )
    table(
        wb,
        "Duyệt tay",
        ["Mã", "Ảnh", "Giọng", "Phân tích", "Trọng tài", "Điện thoại", "Kỹ thuật", "Ký duyệt"],
        [[k] + ["Chờ"] * 5 + ["Đã giải mã" if qa[k] else "Chờ", None] for k in qa],
        True,
    )
    table(
        wb,
        "SEO",
        ["Mã", "Tiêu đề", "Mô tả", "Hashtag"],
        [
            [k, s.get("title"), s.get("description"), " ".join(s.get("tags", []))]
            for k in qa
            for s in [read(k + ".seo.json", {})]
        ],
    )
    tmp = path.with_suffix(".new.xlsx")
    wb.save(tmp)
    test = load_workbook(tmp)
    if len(test.sheetnames) != 21 or any(old[k] != list(test[k].values) for k in old):
        raise ValueError("Mất sheet gốc")
    os.replace(tmp, path)
    print(len(test.sheetnames), test.worksheets[4].max_row - 1, test.worksheets[5].max_row - 1)


if __name__ == "__main__":
    export()
