"""Nhạc hiệu "Kỳ Đài Phong Vân" 10 giây: tự soạn, giai điệu ngũ cung Rê vũ (D F G A C), 120 nhịp/phút.

Nốt nhạc nằm hết trong tệp này. Nhạc cụ: MuseScore_General SF3 (MIT, một phần CC0/PD) qua FluidSynth, không đưa vào Git.
Trống đại, tù và, chiêng, kiếm, lính hò: tổng hợp bằng mã của kho. 0–2 s tù và và trống; 2–5 s dâng; 5–8 s cao trào;
8–9 s trống dồn và kiếm; 9 s đòn kết rồi ba nốt hiệu. Chạy: python -m v7.brand.theme ra.wav"""
import hashlib
import os
import subprocess
import sys
import tempfile
import warnings
from pathlib import Path

import mido
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

from v6 import sfx
from v6.sfx import bp, hp, lp
from v7 import battle_sound as army
from v7.sound_cp08 import hoof_run, pan_add, unit

SR, BEAT, LENGTH = 48000, .5, 10.0
FONT = Path(os.environ.get("XQ_SOUNDFONT", "/usr/share/sounds/sf3/MuseScore_General_Full.sf3"))
N = int(SR * LENGTH)
CACHE = Path(__file__).resolve().parents[2] / "cache/v7/brand"
NOTE = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)


def m(name):
    """'Bb3' -> số nốt MIDI."""
    return NOTE[name[0]] + name.count("#") - name[1:].count("b") + 12 * (int(name[-1]) + 1)


# ------------------------------------------------------------------ bản nhạc: (phách, nốt, độ dài phách, lực)
CALL = [(4, "D4", .5, 92), (4.5, "A4", 1.4, 104), (6, "C5", .5, 100), (6.5, "A4", .5, 96), (7, "G4", 1, 98),
        (8, "G4", .5, 102), (8.5, "A4", .5, 106), (9, "C5", 1, 116)]
ANSWER = [(5, "D3", .5, 96), (5.5, "F3", .5, 98), (7, "D3", .5, 100), (7.5, "C3", .5, 100), (8, "G2", 1, 104), (9, "A2", 1, 112)]
THEME = [(10, "D5", 1.5, 120), (11.5, "C5", .5, 112), (12, "A4", 1, 116), (13, "G4", .5, 112), (13.5, "A4", .5, 114),
         (14, "C5", 1, 120), (15, "D5", .5, 122), (15.5, "F5", .5, 125), (16, "D5", 1.0, 120)]
CHORDS = [(4, 2, "D3 A3 D4 F4"), (6, 2, "Bb2 F3 Bb3 D4"), (8, 1, "G2 D3 G3 Bb3"), (9, 1, "A2 E3 A3 D4"),
          (10, 2, "D3 A3 D4 F4 A4"), (12, 1, "F3 C4 F4 A4"), (13, 1, "G2 D3 G3 Bb3 D4"), (14, 1, "C3 G3 C4 E4 G4"),
          (15, 1, "Bb2 F3 Bb3 D4 F4"), (16, 2, "D3 A3 D4"), (18, 1.6, "D3 A3 D4 A4 D5")]
BASS = [(0, "D2", 2), (2, "D2", 2), (4, "D2", 2), (6, "Bb1", 2), (8, "G1", 1), (9, "A1", 1), (10, "D2", 2), (12, "F1", 1), (13, "G1", 1),
        (14, "C2", 1), (15, "Bb1", 1), (16, "D2", 2), (18, "D1", 1.8)]
CELL = {"D": "D3 D3 A3 D3 C4 D3 A3 F3", "Bb": "Bb2 Bb2 F3 Bb2 D4 Bb2 F3 D3", "G": "G2 G2 D3 G2 Bb3 G2 D3 G3", "A": "A2 A2 E3 A2 D4 A2 E3 A3",
        "F": "F2 F2 C3 F2 A3 F2 C3 F3", "C": "C3 C3 G3 C3 E4 C3 G3 C3"}
RUN = [(4, 2, "D"), (6, 2, "Bb"), (8, 1, "G"), (9, 1, "A"), (10, 2, "D"), (12, 1, "F"), (13, 1, "G"), (14, 1, "C"), (15, 1, "Bb"), (16, 2, "D")]


def chords(lo, hi, scale=1.0, first=0, last=99, cut=.97, up=0):
    out = []
    for at, d, names in CHORDS:
        if lo <= at < hi:
            v = np.interp(at, [4, 9, 10, 18], [58, 100, 112, 124]) * scale
            out += [(at, x, d * cut, v, up) for x in names.split()[first:last]]
    return out


def ostinato(octave=0):
    out = []
    for at, d, key in RUN:
        cell = CELL[key].split()
        step = .5 if at < 6 else .25                       # 2–3 s móc đơn, sau đó móc kép
        for k in range(int(d / step)):
            v = np.interp(at + k * step, [4, 9.9, 10, 16, 18], [56, 98, 104, 110, 122]) + (12 if k % 4 == 0 else 0)
            out.append((at + k * step, cell[k % 8], step * .8, v, octave))
    return out


def drums():
    """Trống đại (taiko GM 116) hai cỡ; số nốt nhỏ là trống lớn."""
    big = [(0, 127), (1.5, 92), (2, 122), (3, 96), (3.5, 104), (3.75, 112)]
    big += [(b, 100 + 2 * i) for i, b in enumerate((4, 5, 6, 7, 8, 8.5, 9, 9.25, 9.5, 9.75))]
    big += [(10 + b, v) for b, v in ((0, 127), (.75, 104), (1.5, 112), (2, 124), (2.75, 104), (3, 112), (3.5, 108), (4, 126), (4.75, 106), (5, 120), (5.5, 112))]
    big += [(16, 127), (16.5, 112), (17, 122), (17.25, 114), (17.5, 124), (17.75, 126), (18, 127)]
    small = [(10 + k * .25, 78 + (18 if k % 4 == 0 else 8 * (k % 2))) for k in range(24)]
    small += [(16 + k * .25, 88 + 3 * k) for k in range(4)] + [(17 + k * .125, 92 + 4 * k) for k in range(8)]
    return big, small


def swell(points):
    return [(b, np.interp(b, *zip(*points))) for b in np.arange(points[0][0], points[-1][0] + .01, .125)]


def parts():
    big, small = drums()
    P = {}
    #        nhạc cụ GM, nốt, đường to nhỏ (CC11), mức, trái phải, vang
    P["ken_co"] = (60, [(*x, 0) for x in CALL + THEME] + [(b, n, d, v, -1) for b, n, d, v in THEME], None, .66, -.25, .34)
    P["trumpet"] = (56, [(b, n, d, v * .96, 0) for b, n, d, v in THEME] + [(18, "A4", 1.2, 118, 0), (18, "D5", 1.2, 122, 0)], None, 1.05, .18, .30)
    third = [(4, "F4", 2, 90), (6, "D4", 2, 94), (8, "Bb3", 1, 100), (9, "E4", 1, 104), (10, "F4", 2, 116), (12, "C5", 1, 112), (13, "Bb4", 1, 114), (14, "G4", 1, 114), (15, "D5", 1, 118), (16, "F4", 1.9, 116), (18, "F4", 1.4, 118)]
    P["ken_co_2"] = (60, [(*x, 0) for x in third], None, .52, .15, .36)
    P["day_be_ba"] = (48, [(*x, 0) for x in third] + [(*x, 1) for x in third], None, 1.3, .1, .34)
    P["trombone"] = (57, [(*x, 0) for x in ANSWER] + chords(10, 19, .95, 0, 3), None, .46, .28, .28)
    P["tuba"] = (58, [(b, n, d * .95, 104, 0) for b, n, d in BASS if b >= 4], None, .60, .05, .22)
    P["day_keo"] = (48, chords(4, 16, 1, 1) + [(b, n, d, v, 1) for b, n, d, v in THEME] + chords(18, 19), swell([(4, 60), (9.9, 122), (10, 116), (16, 127), (20, 118)]), 1.9, -.05, .34)
    P["day_rung"] = (44, chords(4, 10, .9, 2, None, 1, 1) + [(16, "D5", 2, 110, 0), (16, "A5", 2, 110, 0)], swell([(4, 40), (10, 127), (15.9, 70), (16, 60), (18, 127), (18.5, 60)]), 1.9, .20, .36)
    P["cello_chay"] = (42, ostinato(), None, 2.1, .22, .16)
    P["viola_chay"] = (41, ostinato(1), None, 2.0, -.28, .18)
    P["bass"] = (43, [(b, n, d * .95, 100, 1) for b, n, d in BASS if b >= 2], None, 1.3, .10, .15)
    P["hop_xuong"] = (52, chords(4, 16, 1, 1, None, .98) + [(b, n, d, v, 0) for b, n, d, v in THEME] + chords(18, 19, 1, 1), swell([(4, 46), (9.9, 127), (10, 122), (16, 127), (20, 112)]), 1.9, 0, .46)
    P["hop_xuong_o"] = (53, chords(4, 10, 1, 0, 3), swell([(4, 60), (10, 120)]), 1.0, 0, .46)
    P["timpani"] = (47, [(b, "D2" if n != "A1" else "A1", .5, 112, 0) for b, n, _ in BASS] + [(9 + k * .125, "A1", .125, 70 + 6 * k, 0) for k in range(8)] + [(17 + k * .125, "D2", .125, 80 + 5 * k, 0) for k in range(8)], None, .85, -.12, .30)
    P["trong_dai"] = (116, [(b, k, .8, v, 0) for b, v in big for k in (38, 43)], None, 1.05, 0, .34)
    P["trong_nho"] = (116, [(b, 53 + 2 * (i % 2), .3, v, 0) for i, (b, v) in enumerate(small)], None, .95, .32, .24)
    P["dan_tranh"] = (107, [(4 + k * .25, n, .6, 70 + k, 1) for k, n in enumerate("D4 F4 G4 A4 C5 A4 G4 F4 D4 F4 A4 C5 D5 C5 A4 G4 F4 G4 A4 C5 D5 F5 G5 A5".split())]
                      + [(18.5, "A5", 1.4, 112, 0), (18.75, "C6", 1.3, 114, 0), (19, "D6", 1.0, 122, 0), (19, "D5", 1.0, 108, 0)], None, 1.7, -.38, .30)
    P["so_na"] = (111, [(b, n, d * .96, 104, 0) for b, n, d, _ in THEME], None, .62, .35, .30)     # màu phương Đông chồng lên kèn
    return P


def play(program, notes, cc):
    """Một nhạc cụ -> sóng stereo 10 giây qua FluidSynth, không vang. Lưu đệm theo nốt để chỉnh phối nhanh."""
    keep = CACHE / (hashlib.sha256(repr((program, notes, cc, FONT.stat().st_size)).encode()).hexdigest()[:24] + ".npy")
    if keep.exists():
        return np.load(keep).astype(float)
    ppq = 960
    ev = []
    for at, name, d, v, octave in notes:
        k = (name if isinstance(name, int) else m(name)) + 12 * octave
        ev += [(at, 1, mido.Message("note_on", note=k, velocity=int(np.clip(v, 1, 127)))), (at + max(.05, d), 0, mido.Message("note_off", note=k))]
    ev += [(b, -1, mido.Message("control_change", control=11, value=int(np.clip(v, 0, 127)))) for b, v in cc or []]
    ev.sort(key=lambda e: (e[0], e[1]))
    track = mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=int(BEAT * 1e6)), mido.Message("program_change", program=program)])
    now = 0
    for at, _, msg in ev:
        tick = round(at * ppq)
        track.append(msg.copy(time=tick - now))
        now = tick
    track.append(mido.MetaMessage("end_of_track", time=6 * ppq))
    with tempfile.TemporaryDirectory() as d:
        mid = mido.MidiFile(ticks_per_beat=ppq)
        mid.tracks.append(track)
        mid.save(f"{d}/a.mid")
        subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.5", "-r", str(SR), "-O", "float", "-T", "wav", "-F", f"{d}/a.wav", str(FONT), f"{d}/a.mid"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", wavfile.WavFileWarning)
            x = wavfile.read(f"{d}/a.wav")[1].astype(float)
    out = np.zeros((N, 2))
    out[:min(N, len(x))] = x[:N]
    CACHE.mkdir(parents=True, exist_ok=True)
    np.save(keep, out.astype(np.float32))
    return out


# ------------------------------------------------------------------ tiếng chiến trận tổng hợp
def war_horn(f0, f1, seconds, seed):
    """Tù và: hơi vào chậm, gằn, trượt lên nốt, bè lệch nhẹ như nhiều người cùng thổi."""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    r = np.random.default_rng(seed)
    for k in range(5):
        f = np.interp(t, [0, .16, seconds * .8, seconds], [f0 * .93, f1, f1, f1 * .95]) * (1 + r.uniform(-.006, .006)) * (1 + .004 * np.sin(2 * np.pi * r.uniform(4, 6) * t + k))
        ph = 2 * np.pi * np.cumsum(f) / SR + r.uniform(0, 6)
        bright = np.interp(t, [0, .25, seconds * .75, seconds], [.5, 1.0, .9, .4])
        out += sum(np.sin(h * ph) * np.exp(-h * .34 / bright) for h in range(1, 14))
    growl = 1 + .12 * np.sin(2 * np.pi * 31 * t)
    x = np.tanh(.55 * out * growl) + .10 * unit(bp(r.normal(size=n), 200, 1800))
    return unit(x) * np.interp(t, [0, .14, .4, seconds * .82, seconds], [0, .75, 1, .85, 0])


def gong(seconds, seed):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    x = sum(np.sin(2 * np.pi * f * t * (1 + .004 * np.exp(-t * 3)) + r.uniform(0, 6)) * a * np.exp(-t * d) * (1 - np.exp(-t * g))
            for f, a, d, g in ((73.4, 1, .7, 60), (110.6, .7, .9, 40), (163, .6, 1.1, 20), (221, .55, 1.3, 12), (317, .5, 1.5, 8), (463, .4, 1.8, 6), (689, .32, 2.2, 5), (1040, .22, 2.8, 5), (1610, .14, 3.4, 6)))
    return unit(x + .5 * unit(bp(r.normal(size=n), 900, 6000)) * (1 - np.exp(-t * 7)) * np.exp(-t * 2.6))


def drum(big, seed):
    return unit(sfx.war_drum(seed, big)) + 0


def riser(seconds, seed):
    n = int(seconds * SR)
    u = np.linspace(0, 1, n)
    x = hp(np.random.default_rng(seed).normal(size=n), 1500)
    return unit(x) * u ** 3


def crash(seed, seconds=2.2):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    x = hp(np.random.default_rng(seed).normal(size=n), 3200)
    return unit(x) * np.exp(-t * 2.4) * np.minimum(1, t * 900)


def battlefield():
    """Lớp âm thanh trận: trả về bus khô (kiếm, trống) và bus vang (tù và, hò)."""
    dry, wet = np.zeros((N, 2)), np.zeros((N, 2))
    at = lambda s: int(s * SR)
    pan_add(wet, war_horn(98, 146.83, 1.05, 3), at(.04), .62, -.30)                 # Đỏ thổi: Rê
    pan_add(wet, war_horn(130, 220, 1.35, 8), at(.98), .66, .30)                     # Đen đáp: La
    pan_add(wet, war_horn(73.4, 73.42, 2.1, 5), at(0), .34, 0)
    for s, g in ((0, 1), (1.0, .85), (2.0, .7), (5.0, 1), (6.0, .7), (7.0, .8), (8.0, .85), (8.5, .8), (8.75, .85), (9.0, 1.1)):
        pan_add(dry, drum(1.2, int(100 + 10 * s)), at(s), .52 * g, 0)
    wind = np.stack([sfx.wind_flags(2.4, 21)[:at(2.4)], sfx.wind_flags(2.4, 22)[:at(2.4)]], 1) * np.interp(np.arange(at(2.4)), [0, at(.3), at(1.6), at(2.4)], [0, 1, .8, 0])[:, None]
    dry[:len(wind)] += .16 * wind
    for k in range(3):
        pan_add(dry, hoof_run(40 + k, "gallop"), at(5.0 + k * .92), .13, (-.6 + .5 * k, .1 + .3 * k))
    cry = army.war_cry(77, 60, 1.5)
    for s, g in ((5.0, .30), (8.02, .26)):
        a = at(s)
        wet[a:a + len(cry)] += g * cry[:N - a]
    for k, (s, g, p) in enumerate(((8.12, .30, -.45), (8.42, .30, .40), (8.68, .34, -.2), (8.86, .30, .3), (9.0, .46, 0))):
        pan_add(dry, unit(sfx.sword_clash(300 + k)), at(s), g, p)
    pan_add(wet, crash(5), at(5.0), .26, .2)
    pan_add(wet, crash(6), at(9.0), .34, -.1)
    pan_add(wet, gong(4.0, 4), at(0), .30, 0)
    pan_add(wet, gong(4.0, 9), at(9.0), .55, 0)
    pan_add(dry, riser(1.0, 12), at(4.0), .10, (-.4, .4))
    pan_add(dry, riser(.9, 13), at(8.1), .13, (.4, -.4))
    return dry, wet


def hall(x, seconds=2.1, seed=31):
    r = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    out = np.zeros_like(x)
    for ch in (0, 1):
        ir = bp(r.normal(size=n), 120, 5200) * np.exp(-t * 3.1) * np.clip((t - .018) * 60, 0, 1)
        ir /= np.linalg.norm(ir)
        out[:, ch] = fftconvolve(x[:, ch], ir)[:len(x)]
    return out


def limit(x, ceiling=.84):
    """Chặn đỉnh nhìn trước 4 ms, nhả 120 ms."""
    peak = np.max(np.abs(x), axis=1)
    w = int(.004 * SR)
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    need = np.minimum(1, ceiling / np.maximum(1e-9, maximum_filter1d(peak, 2 * w + 1)))
    g = np.empty_like(need)
    cur, rel = 1.0, 1 - np.exp(-1 / (.12 * SR))
    for i, v in enumerate(need):
        cur = v if v < cur else cur + (v - cur) * rel
        g[i] = cur
    return x * uniform_filter1d(g, w)[:, None]


def compose(stems=False):
    dry, send, keep = np.zeros((N, 2)), np.zeros((N, 2)), {}
    for name, (program, notes, cc, gain, pan, wet) in parts().items():
        x = play(program, notes, cc)
        mono = x.mean(1, keepdims=True)
        a = (pan + 1) * np.pi / 4
        x = gain * (.45 * x + .55 * mono * np.array([[np.cos(a), np.sin(a)]]) * 1.41)
        if name in ("ken_co", "trumpet", "trombone"):          # kèn đồng gắt hơn khi thổi mạnh
            x = .8 * x + .35 * np.tanh(3.2 * x) / 2
        keep[name] = x
        dry += x * (1 - wet * .5)
        send += x * wet
    d2, w2 = battlefield()
    keep["tran_kho"], keep["tran_vang"] = d2, w2
    music = dry + 1.15 * hall(send)
    music = sosfilt(butter(2, 32 / (SR / 2), "high", output="sos"), music, axis=0)
    shelf = sosfilt(butter(1, 2600 / (SR / 2), "high", output="sos"), music, axis=0)
    music = music + 1.1 * shelf                                             # sáng dây và kèn
    mix = 1.0 * music / np.max(np.abs(music)) + .80 * d2 + .62 * w2 + .55 * hall(w2, 2.6, 33)
    mix *= np.interp(np.arange(N) / SR, [0, 1.9, 2.0, 3.8, 4.9, 5.0, 8, 8.9, 9, 10], [.50, .56, 1.2, 1.25, 1.12, 1.24, 1.2, 1.05, 1.25, 1.2])[:, None]
    mix[-int(.42 * SR):] *= (np.linspace(1, 0, int(.42 * SR)) ** 1.4)[:, None]
    mix = np.tanh(.95 * mix)
    return (mix, keep) if stems else mix


if __name__ == "__main__":
    x = limit(1.5 * compose())
    wavfile.write(sys.argv[1], SR, np.int16(np.clip(x, -1, 1) * 32767))
