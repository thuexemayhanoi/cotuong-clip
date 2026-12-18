"""Cập nhật riêng sheet hiệu năng V6 từ các phép đo đã lọc thông tin riêng."""
import json
import os
import tempfile
from pathlib import Path

from openpyxl import load_workbook

from .matrix import ROOT, sheet

EVIDENCE = ROOT / "v6/evidence/performance"
TITLE = "Hiệu năng CPU"


def add_measurements(wb):
    rows = []
    for f in sorted(EVIDENCE.glob("*.json")):
        for m in json.loads(f.read_text()).get("measurements", []):
            a, b = m.get("before_s"), m.get("after_s")
            ratio = round(a / b, 3) if a and b and m.get("comparable") else None
            rows.append([f.stem, m["stage"], m["case"], m.get("frames"), a, b, ratio,
                         m.get("resume_s"), m["qa"], m.get("sha256")])
    if not rows:
        return
    if TITLE in wb:
        del wb[TITLE]
    sheet(wb, TITLE, ["Mốc", "Công đoạn", "Mẫu", "Khung", "Trước (s)", "Sau (s)", "Hệ số",
                      "Dùng lại (s)", "QA và phạm vi", "SHA-256"],
          rows, [18, 26, 28, 11, 14, 14, 12, 14, 65, 75])


def update(path):
    wb = load_workbook(path)
    old = {s.title: list(s.values) for s in wb if s.title != TITLE}
    add_measurements(wb)
    with tempfile.TemporaryDirectory(dir=path.parent) as work:
        temp = Path(work) / path.name
        wb.save(temp)
        check = load_workbook(temp)
        if {s.title: list(s.values) for s in check if s.title != TITLE} != old:
            raise ValueError("Dữ liệu sổ cũ thay đổi")
        os.replace(temp, path)


if __name__ == "__main__":
    update(ROOT / "V6_MASTER_MATRIX.xlsx")
