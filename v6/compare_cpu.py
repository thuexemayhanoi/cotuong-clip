"""Đối chiếu tất cả khung và toàn bộ AAC của hai lượt đo CPU đã dựng."""
import argparse
import hashlib
import json
import re
import subprocess
import time
from pathlib import Path

from klib import digest, save
from klib.audit import require
from .benchmark_cpu import CASES

ROOT = Path("cache/perf")


def aac_digest(video):
    data = subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(video),
                                    "-map", "0:a:0", "-c", "copy", "-f", "adts", "-"])
    return hashlib.sha256(data).hexdigest()


def inspect(label, case):
    root = ROOT / label / case
    timing = json.loads((root / "timing.json").read_text())
    video = root / f"{CASES[case][0]}.mp4"
    require(timing["fixture"] and digest(video) == timing["sha256"], "Sai SHA-256 hoặc loại bản đo")
    return video, (timing["wav"], timing["timeline"], timing["frames"], timing["size"], aac_digest(video))


def similarity(first, second, frames):
    t0 = time.monotonic()
    result = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-v", "info", "-xerror",
                             "-i", str(first), "-i", str(second), "-filter_complex", "[0:v][1:v]ssim=shortest=1",
                             "-an", "-f", "null", "-"], capture_output=True, text=True, check=True)
    count = int(re.search(r"frame=\s*(\d+)", result.stderr)[1])
    require(count == frames, "SSIM thiếu khung")
    return dict(frames=count, ssim=float(re.search(r"All:([.0-9]+)", result.stderr)[1]),
                scan_s=round(time.monotonic() - t0, 3))


def compare(case, label):
    if not label.isalnum() or label == "before":
        raise ValueError("Tên lượt đo")
    first, a = inspect("before", case)
    second, b = inspect(label, case)
    require(a == b, "Sai nguồn, kích thước, số khung hoặc âm thanh AAC")
    scores = similarity(first, second, a[2])
    scores["aac_sha256"] = a[-1]
    suffix = "" if label == "after" else label + "-"
    save(ROOT / f"quality-{suffix}{case}.json", scores)
    return scores


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=CASES)
    parser.add_argument("label")
    args = parser.parse_args()
    print(args.case, compare(args.case, args.label))
