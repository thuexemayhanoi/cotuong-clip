"""Tạo AAC độc lập từ chính WAV đã kiểm. Lưu nguyên timestamps và codec khi nối."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import json
import os
from pathlib import Path
import subprocess
import tempfile

from . import digest
from .render_cache import key, workers, write_json

FF = ["ffmpeg", "-nostdin", "-v", "error", "-n", "-xerror"]
AAC = ["-c:a", "aac", "-ar", "48000", "-b:a", "160k"]


def encode_audio(wav, work):
    work.mkdir(parents=True, exist_ok=True)
    output = work / "sound.m4a"
    marker = output.with_suffix(".done")
    source_hash = digest(wav)
    signature = key(source_hash, AAC, digest(__file__), subprocess.check_output(["ffmpeg", "-version"], text=True))
    try:
        state = json.loads(marker.read_text())
        if state["key"] == signature and digest(output) == state["sha256"]:
            return output, True
    except (OSError, ValueError, KeyError, TypeError):
        pass
    with tempfile.TemporaryDirectory(dir=work) as temp:
        tmp = Path(temp) / "audio.m4a"
        # Nếu dùng movie_timescale mặc định 1000, M4A cắt tròn tới mili giây
        # trước khi ghép lần hai. Giữ tick bằng đúng một mẫu âm.
        subprocess.run([*FF, "-i", str(wav), "-map", "0:a:0", *AAC,
                        "-movie_timescale", "48000", str(tmp)], check=True)
        if digest(wav) != source_hash:
            raise ValueError("WAV thay đổi khi mã hóa")
        os.replace(tmp, output)
    write_json(marker, dict(key=signature, sha256=digest(output)))
    return output, False


@contextmanager
def soundtrack(wav, work, jobs=None):
    """Gọi bên trong khóa theo tập. Chỉ chạy sau khi pre đã qua."""
    if workers(jobs) < 2:
        yield None
        return
    with ThreadPoolExecutor(1) as pool:
        yield pool.submit(encode_audio, wav, work)


def mux(picture, wav, output, sound):
    path, cached = sound.result() if sound else (wav, False)
    # Giữ maxBitrate của esds và btrt khi AAC thực tế dùng ít hơn 160 kbps.
    audio = ["-c:a", "copy", "-b:a", "160k"] if sound else AAC
    subprocess.run([*FF, "-i", str(picture), "-i", str(path), "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", *audio, "-movflags", "+faststart", str(output)], check=True)
    return cached
