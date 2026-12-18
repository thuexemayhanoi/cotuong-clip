"""Đo lại việc ghép video từ các đoạn V5 của benchmark CPU, không cấp mã/sổ mới."""
import argparse
import json
import tempfile
import time
from pathlib import Path

from klib import digest, save
from klib.audit import require
from klib.copyright_guard import packet
from klib.parallel import encode_v5
from .benchmark_cpu import CASES


def measure(case, label):
    code, _ = CASES[case]
    if not label.isalnum():
        raise ValueError("Tên lần đo")
    root = Path("cache/perf") / label / case
    timing = json.loads((root / "timing.json").read_text())
    require(timing["fixture"] and timing["segments"]["rendered"] > 0, "Chỉ dùng cho mẫu nội bộ")
    tl = json.loads((root / f"{code}.timeline.json").read_text())
    raw = packet("Chủ Phim Thử Nghiệm", "0" * 10, 1)
    with tempfile.TemporaryDirectory(dir=root) as work:
        output = Path(work) / "resume.mp4"
        start = time.monotonic()
        stats = encode_v5(tl, output, raw, root / "parts")
        wall = time.monotonic() - start
        require(stats["rendered"] == 0 and digest(output) == digest(root / "picture.mp4"),
                "Dựng lại hoặc SHA khác lần đầu")
        stats.update(wall_s=round(wall, 4), sha256=digest(output))
        save(root / "resume.json", stats)
        print(case, stats)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=CASES)
    parser.add_argument("label")
    args = parser.parse_args()
    measure(args.case, args.label)
