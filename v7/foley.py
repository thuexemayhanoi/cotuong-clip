"""Lớp cận cảnh. Tổng hợp tiếng đất sỏi, luồng hơi và âm phản xạ ngắn ở 48 kHz."""

import numpy as np
from scipy.signal import fftconvolve

from v6.sfx import SR, bp, env, lp


def earth(seed, heavy=False):
    """Chạm đất gồm nền trầm, tiếng giày kéo và những hạt sỏi văng lệch nhịp."""
    rng = np.random.default_rng(seed)
    n = int(0.94 * SR)
    t = np.arange(n) / SR
    gravel = rng.normal(size=n)
    pitch = (68 if heavy else 108) + rng.uniform(48, 75) * np.exp(-t * 28)
    body = np.sin(2 * np.pi * np.cumsum(pitch) / SR) + 1.8 * bp(gravel, 75, 260)
    x = body * env(n, 0.003, 0.56 if heavy else 0.27)
    x += bp(gravel, 400, 4900) * (
        0.53 * env(n, 0.002, 0.104) + 0.19 * env(n, 0.084, 0.43)
    )
    for at in rng.uniform(0.014, 0.75, 39):
        a = int(at * SR)
        size = rng.integers(560, 2400)
        grain = bp(rng.normal(size=size), 480, rng.uniform(1400, 5200))
        x[a : a + size] += grain * env(size, 0.001, size / SR) * 0.52 * (1 - at) ** 2
    return x


def trumpet(seed):
    """Trượt cao độ nhanh, tiếng rung và hơi thở không đồng pha."""
    rng = np.random.default_rng(seed)
    t = np.arange(round(1.84 * SR)) / SR
    n = len(t)
    breath = rng.normal(size=n)
    jitter = lp(breath, 46) * 0.54
    freq = np.interp(
        t,
        [0, 0.16, 0.31, 0.51, 0.85, 1.17, 1.42, 1.84],
        [186, 283, 435, 463, 379, 395, 220, 135],
    ) * rng.uniform(0.91, 1.07)
    hz = freq * (1 + jitter + 0.014 * np.sin(34 * t + 0.7 * np.sin(19 * t)))
    phase = 2 * np.pi * np.cumsum(hz) / SR
    rasp = 1 + 0.18 * np.sin(phase * 0.487) + 0.12 * np.sin(phase * 0.316)
    buzz = sum(
        np.sin(phase * h + 0.04 * h * np.sin(t * 43)) / h**0.85 for h in range(1, 10)
    )
    pressure = np.interp(
        t,
        [0, 0.11, 0.24, 0.47, 0.87, 1.2, 1.53, 1.84],
        [0, 0.12, 0.66, 1, 0.82, 0.71, 0.11, 0],
    )
    voice = np.tanh(buzz * rasp * 1.45)
    return pressure * (
        0.37 * voice + bp(voice, 570, 2350) + 0.68 * bp(breath, 350, 3600)
    ) + 0.45 * bp(breath, 130, 600) * env(n, 0.16, 1.65)


def field_echo(fx, seed):
    """Phản xạ khuếch tán sau 48–92 ms, tắt dần. Không xử lý lời bình."""
    rng = np.random.default_rng(seed)
    for ch in range(2):
        t = np.arange(round(SR * 0.83)) / SR
        noise = bp(rng.normal(size=len(t)), 112, 3200)
        response = noise * np.exp(-6 * t) * np.clip((t - 0.048) * 25, 0, 1)
        response /= np.linalg.norm(response)
        echo = fftconvolve(fx[:, ch], response)[: len(fx)]
        dry = np.linalg.norm(fx[:, ch])
        fx[:, ch] += echo * 0.16 * dry / max(1e-9, np.linalg.norm(echo))
