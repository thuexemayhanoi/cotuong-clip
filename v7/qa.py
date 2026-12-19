"""Đọc lại MP4, đối chiếu JPEG 3D, bàn V5 và cue âm thanh theo khung."""

import json
import subprocess
import sys
from pathlib import Path

import av
import cv2
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate

from engine import board
from klib import digest, namegate, save
from klib.master import measure
from klib.studio import table
from v6.episode import screen_of

from .audio import BLOCK
from .plan import FPS, OUT, game


def require(ok, why):
    if not ok:
        raise ValueError(why)


def verify_scene(s, e, rows, cues):
    src = game(e["code"])[1][e["ply"] - 1]
    for field in ("before", "after", "move", "capture", "check"):
        require(src[field] == s[field], (field, e["ply"]))
    require(s["move"] == e["from"] + e["to"], "Sai ICCS")
    require(bool(e["victim"]) == bool(s["capture"]), "Sai đích")
    if e["victim"] and e["type"] == "c":
        require(
            e["screen"] == screen_of(board(s["before"]), e["from"], e["to"]), "Sai ngòi"
        )
        require(rows[s["hit_frame"] - s["from_frame"]]["ball"] is not None, "Mất đạn")
    hit = [s["from_frame"] + r["i"] for r in rows if not r["replay"] and r["age"] == 0]
    require(hit == [s["hit_frame"]] == [e["hit_frame"]], ("Sai chạm", hit))
    require(len(rows) == e["frames"] == s["to_frame"] - s["from_frame"], "Sai độ dài")
    require([r["i"] for r in rows] == list(range(len(rows))), "Thiếu khung")
    require((hit[0] * BLOCK, "impact" if e["victim"] else "land") in cues, "Lệch cue")
    heads = np.array([r["heads"][0] for r in rows])
    jumps = np.linalg.norm(np.diff(heads, axis=0), axis=1)
    for j, (r, prev) in enumerate(zip(rows[1:], rows)):
        if prev["replay"] != r["replay"]:
            jumps[j] = 0
    margins = [min(x, 560 - x, y - 85, 850 - y) for r in rows for x, y in r["heads"]]
    require(min(margins) > 0, ("Đầu ngoài khung", e["ply"], min(margins)))
    detail = {}
    if rows[0].get("detailed") and e["victim"]:
        # Hai đầu không trùng nhau trên ảnh. Cần soi riêng phần thân, cờ và tay.
        separations = [
            np.linalg.norm(np.subtract(r["heads"][0], r["heads"][1]))
            for r in rows
            if len(r["heads"]) >= 2 and r["age"] < 14
        ]
        require(separations and min(separations) > 45, ("Che đầu", e["ply"]))
        detail["nearest_heads_px"] = round(float(min(separations)), 2)
        hits = [r for r in rows if r["age"] == 0]
        if e["frames"] >= 150:
            require([r["replay"] for r in hits] == [False, True], "Sai số lần phát lại")
            replay = (s["from_frame"] + hits[-1]["i"]) * BLOCK
            require((replay, "replay_du_am") in cues, "Lệch âm phát lại")
            detail["replay_frame"] = hits[-1]["i"]
        if e["type"] in "kapn":
            errors = [r["contactError"] for r in hits]
            require(
                all(v is not None and np.isfinite(v) for v in errors),
                "Thiếu đầu vũ khí",
            )
            detail["anchor_error"] = round(max(errors), 6)
    return {
        **detail,
        "code": e["code"],
        "ply": e["ply"],
        "hit": hit[0],
        "offset": hit[0] - s["hit_frame"],
        "head_margin": round(min(margins), 1),
        "max_jump": round(float(max(jumps)), 1),
    }


def audio_offsets(video, folder, scenes):
    """Đo trễ thực của bộ mã hóa/limiter ở cửa sổ 0,5 s quanh từng hit."""
    rate, mix = wavfile.read(folder / "mix.wav", mmap=True)
    require(rate == 48000, "Sai tần số phối")
    pcm = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(video),
            "-vn",
            "-ac",
            "2",
            "-f",
            "f32le",
            "-",
        ]
    )
    decoded = np.frombuffer(pcm, "<f4").reshape(-1, 2)
    require(abs(len(decoded) - len(mix)) < BLOCK, "Lệch độ dài AAC")
    offsets = []
    for s in scenes:
        start = s["hit_frame"] * BLOCK - 12000
        ref = mix[start : start + 24000].sum(1)
        actual = decoded[start - 2 * BLOCK : start + 24000 + 2 * BLOCK].sum(1)
        c = correlate(actual, ref, mode="valid", method="fft")
        j = int(c.argmax())
        y = actual[j : j + len(ref)]
        norm = float(c[j]) / max(1e-12, float(np.linalg.norm(y) * np.linalg.norm(ref)))
        require(
            abs(j - 2 * BLOCK) <= BLOCK and norm > 0.75,
            ("Không khớp tiếng", s["ply"], j - 2 * BLOCK, norm),
        )
        offsets.append(j - 2 * BLOCK)
    return offsets, stereo(decoded)


def stereo(pcm):
    left, right = pcm.T
    ll, rr, lr = map(float, (left @ left, right @ right, left @ right))
    require(min(ll, rr) > 0, "Mất một kênh")
    phase = lr / np.sqrt(ll * rr)
    require(-0.1 < phase < 0.999999, ("Lỗi pha hoặc hai kênh giống hệt", phase))
    return {
        "lr_correlation": round(float(phase), 5),
        "lr_balance_db": round(float(10 * np.log10(ll / rr)), 3),
        "side_mid_db": round(
            float(10 * np.log10((ll + rr - 2 * lr) / (ll + rr + 2 * lr))), 2
        ),
    }


def audit(video):
    video = Path(video)
    name = video.stem.split("-")[0]
    folder = OUT / ("ld01" if name == "iphone" else name)
    plan = json.loads(video.with_suffix(".timeline.json").read_text())
    cues = {
        (row["sample"], row["name"])
        for row in json.loads((folder / "cues.json").read_text())
    }
    picks = {}
    reports = []
    for i, (s, e) in enumerate(zip(plan["scenes"], plan["events"], strict=True)):
        path = folder / f"full-{i}"
        rows = json.loads((path / "frames.json").read_text())["frames"]
        reports.append(verify_scene(s, e, rows, cues))
        extra = [68, 87, 102] if "replay_frame" in reports[-1] else []
        for h in [0, 15, 16, 24, e["frames"] - 5, *extra]:
            picks[h + s["from_frame"]] = (path, h, s)
    with av.open(str(video)) as container:
        v = container.streams.video[0]
        a = container.streams.audio[0]
        require(
            v.average_rate == FPS and v.frames == plan["frames"],
            "Sai FPS hoặc số khung",
        )
        require(
            a.codec_context.channels == 2
            and a.codec_context.sample_rate == 48000
            and a.start_time == v.start_time == 0,
            "Sai audio",
        )
        require(
            abs(float(a.duration * a.time_base) - plan["frames"] / FPS) < 1 / FPS,
            "Lệch đuôi",
        )
        require(
            (v.codec_context.width, v.codec_context.height)
            == ((1280, 720) if name == "iphone" else (1920, 1080)),
            "Sai độ phân giải",
        )
        v.codec_context.thread_count = 2
        errors = []
        for i, f in enumerate(container.decode(v)):
            require(f.pts * f.time_base * FPS == i, ("PTS", i))
            if i not in picks:
                continue
            path, h, s = picks.pop(i)
            rgb = f.to_ndarray(format="rgb24")
            if h in (16, 87):
                cv2.imwrite(
                    str(folder / f"{name}-{i}.jpg"),
                    cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR),
                )
            if v.codec_context.width == 1280:
                rgb = cv2.resize(rgb, (1920, 1080))
            left = cv2.cvtColor(cv2.imread(str(path / f"{h}.jpg")), cv2.COLOR_BGR2RGB)
            board_im = np.asarray(table(s)(h))
            for image, ref in [
                (rgb[10:922, 8:568], left),
                (rgb[2:932, 588:1428], board_im),
            ]:
                errors.append(float(cv2.absdiff(image, ref).mean()))
        require(not picks and i + 1 == v.frames, "Không giải mã đủ")
        require(max(errors) < 16, ("Sai ảnh nguồn", max(errors)))
    offsets, channels = audio_offsets(video, folder, plan["scenes"])
    for row, delay in zip(reports, offsets, strict=True):
        row["aac_delay_samples"] = delay
    loud, peak = measure(video)
    require(abs(loud + 14) <= 0.5 and peak <= -1, (loud, peak))
    result = {
        "sha256": digest(video),
        "frames": plan["frames"],
        "stereo": channels,
        "scenes": reports,
        "lufs": loud,
        "true_peak": peak,
        "checks": len(errors),
        "max_rgb_mae": round(max(errors), 3),
        "namegate": namegate.passed(video),
        "camera_review": [
            r["ply"]
            for r in reports
            if r["max_jump"] > 40 or r.get("anchor_error", 0) > 0.035
        ],
    }
    save(video.with_suffix(".metrics.json"), result)
    print(name, {k: v for k, v in result.items() if k != "scenes"})
    require(result["namegate"], "Chưa qua cổng tên")


if __name__ == "__main__":
    audit(sys.argv[1])
