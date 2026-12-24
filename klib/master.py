"""Master âm thanh trước khi giao: −14 LUFS tích hợp (±0,5), true peak ≤ −1 dBFS, giữ nguyên hình.

Bản dựng gốc (đã qua videoqa) giữ nguyên; bản giao là <tên>_master.mp4. Tăng mức bằng volume rồi
alimiter ở 192 kHz để chặn đỉnh liên mẫu, đo lại bằng ebur128 và chỉnh gain tối đa sáu lần.

    python -m klib.master out/v5/C01.mp4 [tệp ra, mặc định out/v5/C01_master.mp4]
"""

from pathlib import Path
import re
import subprocess
import sys
from .audit import require

TARGET, TOLERANCE, CEILING = -14.0, 0.5, -1.0


def measure(path):
    out = subprocess.run(
        ["ffmpeg", "-nostats", "-hide_banner", "-i", str(path), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
        check=True,
        capture_output=True,
        text=True,
    ).stderr
    summary = out[out.rindex("Summary:") :]
    loud = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary)[1])
    peak = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summary)[1])
    return loud, peak


def master(src, dest=None):
    src = Path(src)
    dest = Path(dest or src.with_name(src.stem + "_master.mp4"))
    loud, peak = measure(src)
    gain, limit = TARGET - loud + 1.0, 0.80
    for _ in range(6):
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(src), "-map", "0", "-c:v", "copy",
                "-af", f"aresample=192000,volume={gain:.2f}dB,alimiter=limit={limit}:attack=1:release=80:level=false,aresample=48000",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(dest),
            ],
            check=True,
        )
        got, top = measure(dest)
        print(f"gain {gain:+.2f} dB → {got} LUFS, true peak {top} dBFS", flush=True)
        if abs(got - TARGET) <= TOLERANCE and top <= CEILING:
            return dict(source_lufs=loud, source_peak=peak, lufs=got, true_peak=top, gain_db=round(gain, 2), file=dest.name)
        if top > CEILING:
            limit = round(limit - 0.04, 2)
        gain += TARGET - got
    require(False, ("Không đạt master", got, top))


if __name__ == "__main__":
    import json

    print(json.dumps(master(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None), ensure_ascii=False))
