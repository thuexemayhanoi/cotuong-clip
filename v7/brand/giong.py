"""Tiếng GIÔNG mở trận: ghép ba tiếng sét THẬT (CC0) vào đúng hai khung sét. Chạy một lần, kết quả là assets/brand/giong-3s.flac.

python -m v7.brand.giong <thư mục có 325503.wav, 354023.wav, 242586.wav> [ra.flac]
Ba bản thu lấy từ bộ FSD50K (Freesound), mỗi bản đều ghi giấy phép CC0 1.0; xem LICENSE_REGISTER.md. Bản thu gốc không đưa vào Git.
"""
import hashlib
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, resample_poly, sosfiltfilt

from klib.brand_intro import STORM_FRAMES, STRIKES

SR = 48000
BLOCK = SR // 30
TAIL = 2 * SR                      # sấm rền xa dần dưới lời MC, sau khi hết GIÔNG
OUT = Path(__file__).resolve().parents[2] / "assets/brand/giong-3s.flac"
# mã Freesound: (giây sét đánh trong bản thu, sha256 của tệp trong FSD50K)
CLIPS = {"325503": (.36, "1023d47ca422283c3ba0ad7581ca94cfad03c618239dc043fa308b8a2db52af6"), "354023": (.64, "2bfb05e2cfbb924552738187df3d75cb3a7d42431d6c42df625829c4c15bd5d4"), "242586": (3.47, "46b26edddc1a4fc8f5db7763e107a2842419dc2d62f0c902099c16ae07884202")}


def band(x, lo, hi, order=1):
    kind, f = ("high", lo) if hi is None else ("band", [lo, hi])
    return sosfiltfilt(butter(order, f, kind, fs=SR, output="sos"), x, axis=0)


def strike(folder, name, wide=.45):
    """Bản thu cắt đúng lúc sét đánh, mức đều nhau, trải rộng hai tai."""
    at, sha = CLIPS[name]
    path = Path(folder) / f"{name}.wav"
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"Bản thu {name} không đúng tệp đã duyệt")
    rate, x = wavfile.read(path)
    x = x.astype(float) / 32768
    x = band(resample_poly(x if x.ndim == 1 else x.mean(1), 160, 147) if rate == 44100 else x, 28, None, 2)
    a = int(at * SR)
    m = np.abs(x[max(0, a - 4800):a + 9600])
    s = max(0, a - 4800 + int(np.argmax(m > .30 * m.max())) - 96)
    x = x[s:s + 6 * SR].copy()
    x[:96] *= np.linspace(0, 1, 96)
    x /= np.sqrt(np.mean(band(x, 400, 9000)[:int(.35 * SR)] ** 2))
    # Rộng hai tai kiểu giữa/bên: phần bên cộng vào tai trái, trừ ở tai phải, nên loa điện thoại (gộp một kênh) vẫn nghe đúng bản thu.
    rng = np.random.default_rng(int(name))
    h = np.zeros(1500)
    k = rng.integers(150, 1500, 24)
    h[k] = rng.normal(0, 1, 24) * np.exp(-k / 900)
    side = wide * np.convolve(x, h / np.sqrt(np.sum(h * h)))[:len(x)]
    return np.stack([x + side, x - side], 1)


def build(folder, near=.72, crack=.50, lift=4.0, wide=.45, hold=.70, dip=.65, low=.35):
    n = STORM_FRAMES * BLOCK
    out = np.zeros((n + TAIL, 2))
    a, b = (f * BLOCK for f in STRIKES)

    def put(x, at, gain):
        m = min(len(x), len(out) - at)
        out[at:at + m] += gain * x[:m]

    first = strike(folder, "325503", wide)
    t = np.arange(len(first)) / SR
    first = first - (1 - np.interp(t, [0, .25, .80], [1, 1, low]))[:, None] * band(first, 30, 220)      # trầm lắng trước
    first *= np.interp(t, [0, hold, .95, 1.03, 1.5], [1, .85, dip, .8 * dip, 0])[:, None]               # lấy đà cho tia thứ hai
    put(first, a, near)
    put(strike(folder, "354023", wide), b, 1.0)                                        # tia thứ hai, đánh rất gần
    put(strike(folder, "242586", wide) * np.exp(-t / .30)[:, None], b, crack)           # tiếng xé chồng lên
    out += (10 ** (lift / 20) - 1) * band(out, 500, 3500)                         # nghe rõ trên loa điện thoại
    out *= .80 / np.percentile(np.abs(out).max(1), 99.6)
    g = np.minimum(1, .80 / np.maximum(maximum_filter1d(np.abs(out).max(1), 289), 1e-9))
    out = np.clip(out * uniform_filter1d(g, 289)[:, None], -.80, .80)
    t = np.arange(len(out)) / SR
    end = n / SR
    out *= np.interp(t, [0, end - .4, end, end + .7, end + TAIL / SR], [1, 1, .50, .22, 0])[:, None]
    rng = np.random.default_rng(8173)                                            # gió nổi trước tia đầu tiên
    wind = band(rng.standard_normal((a + SR // 5, 2)), 150, 1200)
    w = np.sin(np.pi * np.linspace(0, 1, len(wind))) ** 1.5
    out[:len(wind)] += .05 * (wind / np.abs(wind).max()) * w[:, None]
    return out


def main(folder, dest=OUT):
    pcm = np.round(build(folder) * 32767).astype("<i2")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", "-map_metadata", "-1",
                    "-fflags", "+bitexact", "-flags:a", "+bitexact", "-c:a", "flac", "-compression_level", "12", str(dest)], input=pcm.tobytes(), check=True)
    print(dest, len(pcm) / SR, "giây", hashlib.sha256(Path(dest).read_bytes()).hexdigest())


if __name__ == "__main__":
    main(*sys.argv[1:3])
