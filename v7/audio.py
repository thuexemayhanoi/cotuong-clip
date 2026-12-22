"""Phối stereo ngoại tuyến theo mẫu 48 kHz. Âm gốc V6 và lớp mô phỏng V7."""

import json
import sys

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import resample_poly

from klib.speech import voice_file
from v6 import sfx
from v6.sfx import SR, bp, env

from .foley import earth, field_echo
from .foley import trumpet as wild_call
from .plan import FPS, OUT

BLOCK = SR // FPS


def horn(seed, pitch):
    t = np.arange(int(1.68 * SR)) / SR
    hz = pitch * (1 - 0.137 * np.exp(-t * 15) + 0.008 * np.sin(31 * t + seed))
    phase = 2 * np.pi * np.cumsum(hz) / SR
    breath = bp(np.random.default_rng(seed).normal(size=len(t)), 160, 1200)
    return (
        np.sin(phase)
        + 0.37 * np.sin(phase * 2 + 0.12 * np.sin(6 * t))
        + 0.18 * np.sin(phase * 3)
        + 0.07 * np.sin(phase * 5)
        + 0.38 * breath
    ) * ((1 - np.exp(-t * 6)) * np.clip((1.62 - t) * 1.6, 0, 1) ** 2)


def strings(seed, pitch):
    """Dây gảy, hai dây lệch vài cent, có độ cứng và cộng hưởng thân đàn."""
    t = np.arange(SR * 2) / SR
    out = np.zeros_like(t)
    for k in range(1, 12):
        f = pitch * k * np.sqrt(1 + 0.00014 * k * k)
        phase = 2 * np.pi * f * t
        out += (np.sin(phase) + 0.53 * np.sin(phase * 1.0027)) * (
            np.sin(0.31 * np.pi * k) / k * np.exp(-t * (2.5 + k * 0.77))
        )
    out += bp(np.random.default_rng(seed).normal(size=len(t)), 350, 5400) * env(
        len(t), 0.002, 0.036
    )
    return out * np.clip(t * 340, 0, 1)


def strike(seed, wood):
    rng = np.random.default_rng(seed)
    n = int(SR * 0.54)
    t = np.arange(n) / SR
    partials = (136, 219, 427, 717) if wood else (450, 944, 1567, 2320)
    grain = bp(rng.normal(size=n), 320, 7600) * env(n, 0.001, 0.057)
    return grain + sum(
        np.sin(2 * np.pi * f * t) * np.exp(-t * (20 + 6 * i)) / (i + 1)
        for i, f in enumerate(partials)
    )


def hoofbeat(seed, gait):
    intervals = {
        "walk": (0, 0.24, 0.46, 0.70),
        "run": (0, 0.06, 0.29, 0.35),
        "gallop": (0, 0.078, 0.15, 0.245, 0.38, 0.46),
    }
    y = np.zeros(SR)
    for j, at in enumerate(intervals[gait]):
        a = int(SR * at)
        x = strike(seed + j, True)[: SR - a]
        y[a : a + len(x)] += x * (0.74 if j % 2 else 1)
    return y


def render_scene(s, e, meta):
    n = e["frames"] * BLOCK
    seed = 7301 + 137 * e["ply"] + 31 * e["scene"]
    rng = np.random.default_rng(seed)
    fx = np.zeros((n, 2))
    bed = np.zeros_like(fx)
    voice = np.zeros(n)
    cues = []
    detailed = meta[0].get("detailed", False)
    t = e["type"]
    hit = e["hit_frame"] - e["from_frame"]

    def play(name, sound, at, gain, pan=None, rate=1):
        # Biến thiên cao độ, giữ nguyên mẫu bắt đầu.
        start = round(BLOCK * at)
        if start >= n:
            return
        rate *= rng.uniform(0.945, 1.055)
        x = resample_poly(sound, 100, round(100 * rate))[: n - start]
        x = x / max(0.01, np.max(abs(x)))
        x[-min(600, len(x)) :] *= np.linspace(1, 0, min(600, len(x)))
        f = meta[min(len(meta) - 1, round(at))]
        distance = f["distance"]
        if pan is None:
            pan = np.clip((f["feet"][0][0] - 280) / 380, -0.67, 0.67)
        gain *= np.clip((3.25 / distance) ** 0.75, 0.55, 1.24)
        angle = (
            np.linspace(*(pan if isinstance(pan, tuple) else (pan, pan)), len(x))
            * np.pi
            / 4
            + np.pi / 4
        )
        fx[start : start + len(x)] += (
            gain * x[:, None] * np.stack([np.cos(angle), np.sin(angle)], axis=1)
        )
        cues.append(
            {
                "name": name,
                "sample": e["from_frame"] * BLOCK + start,
                "gain": round(gain, 4),
                "distance": round(distance, 3),
                "rate": round(rate, 3),
            }
        )

    length = n / SR
    for ch in range(2):
        bed[:, ch] = (
            0.048 * sfx.wind_flags(length + 0.01, seed + ch)[:n]
            + 0.045 * sfx.distant_army(length + 0.01, seed + 13 + ch)[:n]
            + 0.005 * bp(rng.normal(size=n), 700, 3300)
        )
    # Nhịp kết của từng cảnh nhường chỗ cho lời. Thay đổi âm vực theo cao trào.
    notes = (146.83, 164.81, 196, 220, 293.66, 329.63, 392, 440)
    root = (e["ply"] // 3 + e["scene"]) % 4
    if detailed and e["victim"] and not e["mate"]:
        # Câu nhạc riêng theo quân. Khoảng trống để nghe đuôi âm của vũ khí.
        motifs = {
            "k": ((0, 0), (12, 3), (28, 4)),
            "a": ((6, 6), (11, 5), (18, 4), (34, 2)),
            "b": ((3, 0), (5, 3)),
            "n": ((0, 2), (7, 3), (14, 4), (21, 6), (34, 5)),
            "r": ((2, 3), (26, 1)),
            "c": ((13, 5), (21, 7), (32, 6)),
            "p": ((0, 4), (12, 3), (24, 0), (25, 4)),
        }
        for j, (beat, note_id) in enumerate(motifs[t]):
            play(
                "day_gay",
                strings(seed + 19 * j, notes[note_id]),
                n // BLOCK - 58 + beat,
                (0.084 if t in "br" else 0.109) / (1 + 0.14 * j),
                (-0.32, 0.26)[j % 2],
            )
        for j, beat in enumerate(
            {
                "k": [0, 27],
                "a": [34],
                "b": [0, 20, 35],
                "n": [0, 14],
                "r": [0, 9, 18, 29],
                "c": [24],
                "p": [23],
            }[t]
        ):
            play(
                "trong",
                sfx.war_drum(seed + j),
                n // BLOCK - 58 + beat,
                0.29 / (1 + 0.22 * j),
                (-0.18, 0.21)[j % 2],
                0.93 + 0.08 * j,
            )
    elif not e["mate"]:
        for j, beat in enumerate(
            ([0, 10, 26, 38] if root % 2 else [0, 16, 22])
            if e["victim"]
            else ([0, 14, 25] if root % 2 else [0, 19])
        ):
            play(
                "day_gay",
                strings(seed + j, notes[root + [0, 2, 4, 1][j]]),
                n // BLOCK - 57 + beat,
                0.109 / (1 + 0.27 * j),
                (-0.32, 0.26)[j % 2],
            )
        if e["victim"] or e["ply"] % 3 == 1:
            play("trong", sfx.war_drum(seed), n // BLOCK - 58, 0.25, 0.14)
    if e["scene"] == 0:
        play("tu_va", horn(seed, 110), 0, 0.105, 0.25)
    play("giap", sfx.armor(seed), 0.5, 0.095)
    if t in "nr":
        gait = (
            "gallop" if e["victim"] or e["check"] else ("run" if seed % 3 else "walk")
        )
        play(gait, hoofbeat(seed, gait), 0, 0.36, (-0.55, 0.15))
        if t == "r":
            play("banh_xe", sfx.chariot(0.87, seed), 0, 0.42, (-0.42, 0.2))
    elif t == "b":
        trumpet = sfx.elephant_trumpet(seed)
        trumpet += (
            0.47
            * bp(rng.normal(size=len(trumpet)), 280, 1800)
            * env(len(trumpet), 0.12, 1.4)
        )
        if detailed:
            play("voi", wild_call(seed), 0, 0.142, rate=0.97)
        else:
            play("voi", trumpet, 0, 0.142, rate=0.67)
        for j in (1, 13):
            play(
                "buoc_voi",
                earth(seed + j, True) if detailed else sfx.war_drum(seed + j),
                j,
                0.37,
                rate=0.79,
            )
    elif e.get("screenId"):
        play("len_day", sfx.crossbow(seed), 0, 0.23, -0.58, 0.7)
        play("phong", sfx.trebuchet_launch(seed), hit * 0.375, 0.48, -0.55)
        noise = bp(rng.normal(size=BLOCK * 10), 350, 2500) * np.hanning(BLOCK * 10)
        play("duong_dan", noise, hit * 0.375, 0.28, (-0.63, 0.6))
    elif t == "c":
        play("keo_phao", sfx.chariot(0.67, seed), 0, 0.26, rate=0.72)
    else:
        play("bo_binh", sfx.footsteps(0.64, seed, 3.72), 0, 0.28, (-0.39, 0.12))
    if e["river"]:
        play("qua_song", sfx.splash(seed), hit * 0.64, 0.35)
    if e["victim"]:
        if t in "kapn":
            play(
                "kiem" if t == "k" else "thuong",
                sfx.sword_clash(seed),
                hit,
                0.34,
                0.11,
                0.77,
            )
            play("khien", strike(seed, True), hit, 0.48, 0.24)
        play("impact", sfx.impact_boom(seed), hit, 0.83 if t == "c" else 0.54, 0.29)
        play("phan_ung", sfx.armor(seed + 1), hit + 4, 0.13, 0.5)
        if detailed:
            play("nga", earth(seed + 6, t in "brc"), hit + 8, 0.28, 0.35)
            if t in "kapn":
                play(
                    "vuot",
                    bp(rng.normal(size=BLOCK * 7), 245, 1450) * np.hanning(BLOCK * 7),
                    hit - 7,
                    0.21,
                    (-0.59, 0.31),
                )
        # Phát lại 0,4× sau 31 khung. Không tạo thêm nước trên bàn.
        if e["frames"] >= 150:
            moment = hit + 31 + hit / 0.4
            if t == "c":
                play(
                    "replay_day", sfx.crossbow(seed + 9), moment - 25, 0.19, -0.6, 0.74
                )
                play(
                    "replay_bay",
                    bp(rng.normal(size=BLOCK * 24), 260, 1900) * np.hanning(BLOCK * 24),
                    moment - 24,
                    0.27,
                    (-0.58, 0.55),
                )
                play("replay_da", sfx.impact_boom(seed + 3), moment, 0.57, 0.38, 0.73)
            elif t == "b":
                play("replay_voi", sfx.war_drum(seed + 8), moment, 0.54, 0.21, 0.82)
                if detailed:
                    play("replay_dat", earth(seed, True), moment + 3, 0.37, 0.3, 0.76)
                    play(
                        "replay_hoi",
                        wild_call(seed + 1),
                        moment - 28,
                        0.12,
                        -0.48,
                        0.72,
                    )
                else:
                    play("replay_dat", sfx.splash(seed), moment + 3, 0.12, 0.3, 0.46)
            elif t in "rn":
                play(
                    "replay_vo",
                    hoofbeat(seed + 2, "gallop"),
                    moment - 22,
                    0.28,
                    (-0.5, 0.1),
                    0.76,
                )
                if t == "r":
                    play(
                        "replay_banh",
                        sfx.chariot(0.72, seed + 4),
                        moment - 19,
                        0.18,
                        -0.2,
                        0.68,
                    )
                play("replay_xung_phong", strike(seed, True), moment, 0.43, 0.26, 0.8)
                play("replay_giap", sfx.armor(seed + 6), moment + 3, 0.22, 0.36, 0.58)
            else:
                play(
                    "replay_vut",
                    bp(rng.normal(size=BLOCK * 9), 480, 3200) * np.hanning(BLOCK * 9),
                    moment - 9,
                    0.15,
                    (-0.4, 0.3),
                )
                play("replay_khien", strike(seed, t != "k"), moment, 0.33, 0.11, 0.82)
                play(
                    "replay_kim_loai",
                    sfx.sword_clash(seed + 1),
                    moment,
                    0.25,
                    0.2,
                    {"k": 0.76, "a": 0.62, "p": 0.47}[t],
                )
            if detailed:
                play(
                    "replay_du_am",
                    earth(seed + 34, True),
                    moment,
                    0.37 if t in "rbc" else 0.19,
                    0.13,
                    0.81,
                )
                play(
                    "replay_roi",
                    earth(seed + 31),
                    moment + 9 + seed % 8,
                    0.21 if t in "nr" else 0.14,
                    0.33,
                    0.69,
                )
                if e["victim"][1] == "c":
                    play(
                        "replay_go",
                        strike(seed + 43, True),
                        moment + 7,
                        0.37,
                        0.45,
                        0.71,
                    )
    else:
        play("land", strike(seed, t in "rc"), hit, 0.24, 0.05)
    if e["check"]:
        for j in range(3):
            play(
                "chieu", sfx.war_drum(seed + j), hit + j * 11, 0.41, (-0.3, 0.3)[j % 2]
            )
        play(
            "chieu_bi" if e["mate"] else "bao_hieu",
            horn(seed, 196 if e["mate"] else 130),
            hit + 10,
            0.18,
        )
    if e["mate"]:
        for j, f in enumerate([147, 220, 294]):
            play("thang", horn(seed + j, f), hit + 45 + 9 * j, 0.2, (j - 1) * 0.38)
        play("ket", sfx.chime(seed), hit + 67, 0.24)
    rate, x = wavfile.read(voice_file(s["text"]))
    if rate != SR or x.ndim != 1:
        raise ValueError("Giọng phải là mono 48 kHz")
    v = bp(x.astype(float) / 32768, 85, 14500)
    v = 0.31 * np.tanh(v * 0.36 / max(0.001, np.std(v)))
    offset = (s["speech_frame"] - s["from_frame"]) * BLOCK
    voice[offset : offset + len(v)] = v
    envelope = uniform_filter1d(maximum_filter1d(abs(voice), size=9600), size=4320)
    duck = 1 - 0.54 * np.clip(envelope / 0.13, 0, 1)
    # Phản xạ ngắn khác nhau hai phía, giữ lời bình chính giữa.
    for ch, delay in enumerate((1824, 2688)):
        fx[delay:, ch] += 0.12 * fx[:-delay, 1 - ch]
    if detailed:
        field_echo(fx, seed)
        bed *= 0.82
    mix = voice[:, None] + (fx + bed) * duck[:, None]
    fade = np.linspace(0, 1, 720)[:, None]
    mix[:720] *= fade
    mix[-720:] *= fade[::-1]
    return mix.astype("float32"), cues


def mix(name, draft=False):
    folder = OUT / name
    plan = json.loads((folder / "plan.json").read_text())
    cues = []
    out = np.empty((plan["frames"] * BLOCK, 2), np.float32)
    for s, e in zip(plan["scenes"], plan["events"], strict=True):
        path = folder / f"full-{e['scene']}" / "frames.json"
        if draft and not path.exists():
            meta = [{"feet": [[140, 500]], "distance": 3.6}] * e["frames"]
        else:
            meta = json.loads(path.read_text())["frames"]
        samples, log = render_scene(s, e, meta)
        out[s["from_frame"] * BLOCK : s["to_frame"] * BLOCK] = samples
        cues.extend(log)
    wavfile.write(folder / ("draft.wav" if draft else "mix.wav"), SR, out)
    if not draft:
        (folder / "cues.json").write_text(json.dumps(cues, indent=1))


if __name__ == "__main__":
    mix(sys.argv[1], "--draft" in sys.argv)
