"""V6 âm thanh chiến trường: hiệu ứng nguyên bản tổng hợp bằng toán (numpy, có hạt giống cố định),
đặt đúng theo sự kiện của Master Timeline, nén dưới giọng MC (ducking theo khoảng lời có thật trong
timeline V5), giữ nguyên lời và nhạc V5, rồi master −14 LUFS, true peak ≤ −1 dBTP (klib.master).

Không dùng mẫu thu âm hay thư viện ngoài. Thư viện: trống trận, vó ngựa, bánh xe chiến xa, giáp,
kiếm chạm, nỏ, máy bắn đá (bật và nổ), gió và cờ, đạo quân xa, tiếng voi, nước sông.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parent.parent
SR = 48000


def _rng(seed):
    return np.random.default_rng(seed)


def env(n, a=0.005, d=0.3, curve=4.0):
    t = np.arange(n) / SR
    att = np.clip(t / max(a, 1e-4), 0, 1)
    return att * np.exp(-curve * np.maximum(0, t - a) / max(d, 1e-4))


def bp(x, lo, hi, order=2):
    sos = butter(order, [lo / (SR / 2), min(hi / (SR / 2), 0.99)], btype="band", output="sos")
    return sosfilt(sos, x)


def lp(x, hi, order=2):
    return sosfilt(butter(order, hi / (SR / 2), btype="low", output="sos"), x)


def hp(x, lo, order=2):
    return sosfilt(butter(order, lo / (SR / 2), btype="high", output="sos"), x)


# ---------------------------------------------------------------- library
def war_drum(seed=1, big=1.0):
    n = int(1.4 * SR); t = np.arange(n) / SR
    f = 52 + 48 * np.exp(-t * 18)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.55)
    skin = bp(_rng(seed).normal(size=n), 120, 900) * env(n, 0.001, 0.05) * 0.6
    return big * (body + skin)


def hooves(seconds, seed=2, gallop=True):
    n = int(seconds * SR); out = np.zeros(n); r = _rng(seed)
    beat = 0.36 if gallop else 0.5
    pattern = (0, 0.07, 0.15, 0.24) if gallop else (0, 0.25)
    k = 0.0
    while k < seconds:
        for p in pattern:
            i = int((k + p) * SR)
            if i >= n: break
            m = int(0.06 * SR)
            hit = bp(r.normal(size=m), 180, 2500) * env(m, 0.001, 0.03) + 0.6 * np.sin(2 * np.pi * 95 * np.arange(m) / SR) * env(m, 0.001, 0.05)
            out[i:i + m] += hit[: n - i] * (0.7 + 0.3 * r.random())
        k += beat
    return out


def footsteps(seconds, seed=3, rate=3.2):
    n = int(seconds * SR); out = np.zeros(n); r = _rng(seed)
    for k in np.arange(0, seconds, 1 / rate):
        i = int(k * SR); m = int(0.08 * SR)
        if i + 10 >= n: break
        step = lp(r.normal(size=m), 1200) * env(m, 0.002, 0.04) + 0.25 * bp(r.normal(size=m), 3000, 7000) * env(m, 0.001, 0.02)
        out[i:i + m] += step[: n - i]
    return out * 0.8


def chariot(seconds, seed=4):
    n = int(seconds * SR); t = np.arange(n) / SR; r = _rng(seed)
    rumble = lp(r.normal(size=n), 160, 3) * 3.0
    clack = np.zeros(n)
    for k in np.arange(0, seconds, 0.21):
        i = int(k * SR); m = int(0.03 * SR)
        if i + m < n: clack[i:i + m] += bp(r.normal(size=m), 600, 3000) * env(m, 0.001, 0.015)
    fade = np.minimum(1, t / 0.12) * np.minimum(1, (seconds - t) / 0.2)
    return (rumble + 0.5 * clack) * fade + hooves(seconds, seed + 1) * 0.8


def armor(seed=5):
    n = int(0.5 * SR); t = np.arange(n) / SR; r = _rng(seed)
    parts = sum(np.sin(2 * np.pi * f * t + r.random() * 6) * a for f, a in ((1830, 0.5), (2710, 0.35), (4120, 0.25), (5960, 0.15)))
    return (parts * env(n, 0.001, 0.09) + bp(r.normal(size=n), 2000, 9000) * env(n, 0.001, 0.03)) * 0.6


def sword_clash(seed=6):
    n = int(1.2 * SR); t = np.arange(n) / SR; r = _rng(seed)
    ring = sum(np.sin(2 * np.pi * f * t) * a * np.exp(-t * dcy) for f, a, dcy in ((2350, 0.6, 3.5), (3610, 0.45, 4.5), (5230, 0.3, 6), (7400, 0.2, 9)))
    hit = bp(r.normal(size=n), 1500, 12000) * env(n, 0.0005, 0.02) * 1.5
    return (ring * 0.7 + hit) * np.minimum(1, t / 0.0008)


def crossbow(seed=7):
    n = int(0.6 * SR); r = _rng(seed)
    period = int(SR / 180); buf = r.uniform(-1, 1, period); out = np.zeros(n)
    for i in range(n):            # Karplus-Strong pluck
        out[i] = buf[i % period]; buf[i % period] = 0.5 * (buf[i % period] + buf[(i + 1) % period]) * 0.996
    return (out * env(n, 0.001, 0.25) + 0.5 * hp(r.normal(size=n), 3000) * env(n, 0.0005, 0.03)) * 0.7


def trebuchet_launch(seed=8):
    n = int(1.3 * SR); t = np.arange(n) / SR; r = _rng(seed)
    creak = bp(r.normal(size=n), 300, 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t)) * env(n, 0.05, 0.35) * 0.6
    thud = np.sin(2 * np.pi * (70 + 40 * np.exp(-t * 20)) * t) * env(n, 0.002, 0.2)
    whoosh = bp(r.normal(size=n), 400, 2400) * np.exp(-((t - 0.35) / 0.18) ** 2) * 0.9
    return creak + thud + whoosh


def impact_boom(seed=9):
    n = int(2.0 * SR); t = np.arange(n) / SR; r = _rng(seed)
    low = np.sin(2 * np.pi * (45 + 70 * np.exp(-t * 12)) * t) * env(n, 0.002, 0.6) * 1.3
    crack = hp(r.normal(size=n), 800) * env(n, 0.0005, 0.06) * 0.9
    debris = np.zeros(n)
    for k in r.uniform(0.05, 0.9, 14):
        i = int(k * SR); m = int(0.04 * SR)
        debris[i:i + m] += bp(r.normal(size=m), 1200, 6000) * env(m, 0.001, 0.02) * r.uniform(0.15, 0.4)
    return low + crack + debris


def wind_flags(seconds, seed=10):
    n = int(seconds * SR); t = np.arange(n) / SR; r = _rng(seed)
    wind = bp(r.normal(size=n), 120, 700, 1) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.11 * t + 1.3)) * 0.5
    flap = bp(r.normal(size=n), 600, 2600) * np.clip(np.sin(2 * np.pi * 6.5 * t) * np.sin(2 * np.pi * 0.17 * t), 0, 1) * 0.18
    return wind + flap


def distant_army(seconds, seed=11):
    n = int(seconds * SR); t = np.arange(n) / SR; r = _rng(seed)
    murmur = bp(r.normal(size=n), 180, 650, 2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t)) * 0.7
    return lp(murmur, 900)


def elephant_trumpet(seed=12):
    n = int(1.4 * SR); t = np.arange(n) / SR
    f = 420 + 160 * np.sin(2 * np.pi * 1.4 * t) * np.exp(-t)
    mod = np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) * 2.5
    return np.sin(2 * np.pi * np.cumsum(f) / SR + mod) * env(n, 0.08, 0.9) * 0.6


def splash(seed=13):
    n = int(0.9 * SR); r = _rng(seed)
    body = bp(r.normal(size=n), 400, 5000) * env(n, 0.002, 0.18)
    drops = np.zeros(n)
    for k in r.uniform(0.05, 0.7, 10):
        i = int(k * SR); m = int(0.03 * SR); tt = np.arange(m) / SR
        drops[i:i + m] += np.sin(2 * np.pi * r.uniform(900, 2200) * tt * (1 + 3 * tt)) * env(m, 0.001, 0.02) * 0.3
    return body + drops


def chime(seed=14):
    n = int(2.2 * SR); t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * t) * a * np.exp(-t * 2.2) for f, a in ((659, 0.4), (988, 0.3), (1318, 0.2))) * np.minimum(1, t / 0.02)


LIBRARY = ["war_drum", "hooves", "footsteps", "chariot", "armor", "sword_clash", "crossbow", "trebuchet_launch", "impact_boom",
           "wind_flags", "distant_army", "elephant_trumpet", "splash", "chime"]


# ---------------------------------------------------------------- placement
def place(bus, clip, t, gain=1.0):
    i = int(round(t * SR))
    if i >= len(bus) or i + len(clip) <= 0:
        return
    a = max(0, i); b = min(len(bus), i + len(clip))
    bus[a:b] += clip[a - i:b - i] * gain


def sfx_bus(ep):
    n = int(round(ep["duration"] * SR))
    bus = np.zeros(n)
    bed = np.zeros(n)
    bed += wind_flags(ep["duration"] + 0.1)[:n] * 0.5 + distant_army(ep["duration"] + 0.1, 21)[:n] * 0.35
    cues = []
    for k, e in enumerate(ep["events"]):
        if e["kind"] == "restore":
            place(bus, chime(40 + k)[::-1].copy(), e["t0"], 0.25)
            cues.append((e["t0"], "restore"))
            continue
        t0, tH = e["t0"], e["tHit"]
        span = max(0.2, tH - t0)
        loco = {"n": lambda: hooves(span + 0.3, 50 + k), "r": lambda: chariot(span + 0.4, 60 + k), "b": lambda: footsteps(span + 0.3, 70 + k, 1.6) * 1.6,
                "c": lambda: chariot(span + 0.3, 80 + k) * 0.6}.get(e["type"], lambda: footsteps(span + 0.2, 90 + k))()
        if not (e["type"] == "c" and e.get("victim")):
            place(bus, loco, t0, 0.55)
        place(bus, armor(100 + k), t0 + 0.02, 0.35)
        if e["type"] == "b":
            place(bus, elephant_trumpet(110 + k), t0 + 0.05, 0.4)
        if e.get("victim"):
            if e["type"] == "c":
                place(bus, trebuchet_launch(120 + k), t0, 0.9)
                place(bus, impact_boom(130 + k), tH, 1.0)
            else:
                place(bus, sword_clash(140 + k), tH, 0.85)
                place(bus, impact_boom(150 + k) * 0.5, tH, 0.6)
            cues.append((tH, "impact"))
        else:
            place(bus, war_drum(160 + k, 0.6), tH, 0.45)
        if e.get("river"):
            place(bus, splash(170 + k), t0 + span * 0.5, 0.8)
        if e.get("variation"):
            place(bus, chime(180 + k), t0, 0.22)
        if e.get("check"):
            for j in range(3):
                place(bus, war_drum(190 + k + j, 1.0), tH + 0.35 + 0.42 * j, 0.8)
            cues.append((tH, "check"))
        if e.get("mate"):
            for j in range(6):
                place(bus, war_drum(200 + k + j, 1.2), tH + 0.6 + 0.3 * j, 0.9)
    return bus, bed, cues


def voice_mask(ep, n):
    """1 khi MC đang nói (theo voice_start/voice_samples của timeline V5), mượt 80 ms."""
    tl = json.loads((ROOT / "out/v5" / f"{ep['code']}.timeline.json").read_text())
    s0 = ep["f0"] * (SR // 30)
    mask = np.zeros(n)
    for s in tl["scenes"]:
        a, b = s.get("voice_start"), s.get("voice_samples")
        if a is None or not b:
            continue
        i, j = a - s0, a + b - s0
        if j <= 0 or i >= n:
            continue
        mask[max(0, i):min(n, j)] = 1
    k = int(0.08 * SR)
    ker = np.ones(k) / k
    return np.clip(np.convolve(mask, ker, mode="same"), 0, 1)


def mix(ep, out_wav):
    sr, base = wavfile.read(ROOT / "cache/v5" / f"{ep['code']}.wav")
    assert sr == SR
    s0, s1 = ep["f0"] * (SR // 30), ep["f1"] * (SR // 30)
    voice_music = base[s0:s1].astype(np.float64) / 32768.0
    n = len(voice_music)
    bus, bed, cues = sfx_bus(ep)
    bus, bed = bus[:n], bed[:n]
    m = voice_mask(ep, n)
    duck = 1.0 - 0.72 * m                     # about −11 dB under the voice
    sfx = (bus * 0.28 + bed * 0.10) * duck
    # CP08 V5/CP09 đã có Foley stereo; giữ hai kênh và tránh đè tiếng chạm cũ.
    out = voice_music + (sfx[:, None] * .25 if voice_music.ndim == 2 else sfx)
    peak = np.max(np.abs(out)) or 1.0
    if peak > 0.98:
        out *= 0.98 / peak
    wavfile.write(out_wav, SR, (out * 32767).astype(np.int16))
    return {"samples": n, "cues": cues, "voice_ratio": float(m.mean())}


if __name__ == "__main__":
    import sys

    ep = json.loads(Path(sys.argv[1]).read_text())
    print(mix(ep, sys.argv[2]))
