"""Bước cuối của một tập dài: kiểm video, master −14 LUFS, cổng tên MC, bản xem trước 720p.

Lệnh và chuẩn của từng bước giữ nguyên; chỉ chạy song song những bước không phụ thuộc nhau. Đo trên TH21
(phim 21 phút, 4 nhân): chạy lần lượt mất 17,2 phút trong khi máy còn rảnh, vì videoqa và master gần như
chỉ dùng một nhân, cổng tên MC dùng hai.

  Đợt 1: videoqa trên bản dựng  ∥  master ra tệp tạm.
  Đợt 2: cổng tên MC trên bản master  ∥  bản xem trước 720p ra tệp tạm.

Bản master chỉ mang tên <mã>_master.mp4 khi videoqa đạt: `klib.ldt run` thấy tệp này thì bỏ qua cả bước
dựng, nên không được để nó xuất hiện trước khi videoqa qua. Bản xem trước chỉ mang tên thật khi cổng tên MC
PASS, như khi chạy lần lượt (trước đây cổng hỏng thì không có bản xem trước).
"""
import os
import subprocess
import sys
from pathlib import Path

from .audit import require

ROOT = Path(__file__).resolve().parents[1]


def preview_cmd(src, dest):
    return ["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", "scale=1280:720:flags=lanczos", "-c:v", "libx264",
            "-preset", "veryfast", "-crf", "30", "-tune", "stillimage", "-colorspace", "bt709", "-color_primaries",
            "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
            str(dest)]


def together(jobs):
    """Chạy các lệnh cùng lúc, chờ đủ, trả mã thoát theo thứ tự. jobs: [(lệnh, tệp log hoặc None)]."""
    procs = []
    for cmd, log in jobs:
        f = open(log, "w") if log else open(os.devnull, "w")
        procs.append((subprocess.Popen(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT), f))
    codes = []
    for p, f in procs:
        codes.append(p.wait())
        f.close()
    return codes


def finish(code, logs, out=ROOT / "out/v5", threads=4):
    py = sys.executable
    src = out / f"{code}.mp4"
    master, master_tmp = out / f"{code}_master.mp4", out / f"{code}_master.part.mp4"
    preview, preview_tmp = out / f"{code}_preview720.mp4", out / f"{code}_preview720.part.mp4"
    for p in (master, master_tmp, preview, preview_tmp):
        p.unlink(missing_ok=True)
    try:
        qa, mastered = together([
            ([py, "-m", "klib.videoqa", str(src.relative_to(ROOT))], logs / f"qa_{code}.log"),
            ([py, "-m", "klib.master", str(src.relative_to(ROOT)), str(master_tmp.relative_to(ROOT))],
             logs / f"master_{code}.log"),
        ])
        require(qa == 0, ("Lỗi videoqa", str(logs / f"qa_{code}.log")))
        require(mastered == 0, ("Lỗi master", str(logs / f"master_{code}.log")))
        os.replace(master_tmp, master)
        gate, small = together([
            ([py, "-m", "klib.namegate", "post", str(master.relative_to(ROOT)), f"--threads={threads}"],
             logs / f"namegate_{code}.log"),
            (preview_cmd(master, preview_tmp), None),
        ])
        require(gate == 0, ("Cổng tên MC chưa PASS", str(logs / f"namegate_{code}.log")))
        require(small == 0, ("Lỗi bản xem trước 720p", code))
        os.replace(preview_tmp, preview)
    finally:
        for p in (master_tmp, preview_tmp):
            p.unlink(missing_ok=True)
