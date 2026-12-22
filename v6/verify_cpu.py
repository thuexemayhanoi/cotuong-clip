"""QA riêng cho mẫu đo. Không thay thế cổng giao hàng hoặc cấp mã XQ sản xuất."""
import argparse
import json
from pathlib import Path

from klib import OUT, digest
from klib.audit import require
from klib.preview import source
from klib.videoqa import verify, sequence, _media
from .benchmark_cpu import CASES


def check(case, label):
    code, limit = CASES[case]
    if not label.isalnum():
        raise ValueError("Tên lượt đo")
    root = Path("cache/perf") / label / case
    video = root / f"{code}.mp4"
    data = json.loads((root / "timing.json").read_text())
    seal = json.loads(video.with_suffix(".copyright.json").read_text())
    require(data["fixture"] and data["sha256"] == digest(video) == seal["sha256"] and
            seal["watermark"] == "XQW1" and len(seal["frame_dhash"]) == 12, "Sai hồ sơ đo")
    tl = OUT / f"{code}.timeline.json"
    require(data["timeline"] == digest(tl), "Thay đổi timeline")
    if not limit:
        require(digest(video.with_suffix(".timeline.json")) == data["timeline"], "Sai timeline dựng")
        return verify(video)
    # Kiểm bản đầy đủ rồi so mẫu đúng từng trường, chỉ cắt khung cuối và WAV.
    full = json.loads(tl.read_text())
    game = source(full)
    sequence(full, game)
    full["scenes"] = [c for c in full["scenes"] if c["from_frame"] < limit]
    full["scenes"][-1]["to_frame"] = limit
    full["frames"] = limit
    require(json.loads(video.with_suffix(".timeline.json").read_text()) == full, "Sai đoạn đo")
    _media(video, full, game, dict(sample_only=True), video.with_suffix(".wav"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=CASES)
    parser.add_argument("label")
    args = parser.parse_args()
    check(args.case, args.label)
