"""AAC từng mẫu, thời gian phân số, giữ nguyên kết quả mã hóa chung."""
import subprocess
from unittest.mock import patch

import numpy as np
from scipy.io import wavfile

from . import digest
from .audio_mux import encode_audio, mux, soundtrack


def test_aac_resume_and_accurate_last_sample(tmp_path):
    # 37 khung tại 30 fps không có số mili giây nguyên.
    wave = tmp_path / "voice.wav"
    n = 37 * 1600
    samples = np.int16(np.sin(np.arange(n) * 0.18) * 18000)
    wavfile.write(wave, 48000, samples)
    silent = tmp_path / "pic.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=96x64:rate=30",
                    "-frames:v", "37", "-c:v", "libx264", str(silent)], check=True)
    single = tmp_path / "ref.mp4"
    joined = tmp_path / "test.mp4"
    with soundtrack(wave, tmp_path, 1) as task:
        assert task is None
        mux(silent, wave, single, task)
    with patch("klib.audio_mux.workers", return_value=2), soundtrack(wave, tmp_path) as task:
        assert not mux(silent, wave, joined, task)
    assert digest(single) == digest(joined)
    encoded, reused = encode_audio(wave, tmp_path)
    assert reused
    encoded.write_bytes(b"truncated")
    assert not encode_audio(wave, tmp_path)[1]
    wavfile.write(wave, 48000, -samples)
    assert not encode_audio(wave, tmp_path)[1]
