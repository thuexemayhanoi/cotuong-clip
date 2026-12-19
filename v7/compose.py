"""Dựng bản xem thử cục bộ. Chỉ seal() mới được tạo bản giao có XQW1."""

import json
import re
import shutil
import subprocess
import sys
import tarfile
import time
from functools import lru_cache
from pathlib import Path

import av
import cv2
import numpy as np
from PIL import ImageDraw

from engine import START, up
from film import cream, gold, label
from klib import copyright_guard as guard
from klib import digest, namegate
from klib.master import master, measure
from klib.studio import HIT, caption, note, table
from klib.uci import NET, parse
from v6.ui import BOARD_XY, HOLE, draw_panel, frame_base, opening_name

from .audio import mix
from .plan import FPS, OUT, game

FACTS = Path("klib/scripts/ldt/ld01_facts.txt")


@lru_cache(None)
def analysis(code):
    """CP17 lưu nguyên log. Kiểm mạng và mọi nước trước khi lấy điểm sau lượt."""
    record, _ = game(code)
    moves = list(map(up, record["moves"]))
    with tarfile.open(f"klib/evidence/CP17/{code}-logs.tar.xz") as tar:
        text = tar.extractfile(f"history/{code}/analysis.uci").read().decode()
    result = []
    for ply, part in enumerate(text.split("> position fen ")[1:]):
        lines = part.splitlines()
        expected = START + (" moves " + " ".join(moves[:ply]) if ply else "")
        if (
            lines[0] != expected
            or "> go nodes 1000000" not in lines
            or f"info string NNUE evaluation using {NET} enabled" not in lines
        ):
            raise ValueError((code, ply, "UCI"))
        stop = next(i for i, l in enumerate(lines) if l.startswith("bestmove "))
        _, pvs = parse(lines[2 : stop + 1])
        pv = pvs[0]
        bound = pv["bound"]
        if bound and ply % 2:
            bound = {"lowerbound": "upperbound", "upperbound": "lowerbound"}[bound]
        result.append((pv["kind"], pv["value"] * (-1 if ply % 2 else 1), bound))
    return result


def panel(s, landed):
    record, history = game(s["code"])
    ply = s["ply"] - int(not landed)
    recent = [
        (h["ply"], note(h["before"], h["move"]), "r" if h["ply"] % 2 else "b", h["ply"] == ply)
        for h in history[max(0, ply - 5) : ply]
    ]
    hist = dict(record, control=record.get("place") or "Kỳ phổ cận đại")
    if s["code"] == "LD01":
        hist["event"] = "Đối cục danh gia cận đại"
        hist["control"] = "Lâm Dịch Tiên · Ván 01"
    image = frame_base()
    d = ImageDraw.Draw(image)
    graph, score, bound = [], None, None
    line = "Trích đoạn kỳ phổ  ·  " + s["code"]
    if s["code"] == "LD01" and ply:
        for i, row in enumerate(FACTS.read_text().splitlines()[1 : ply + 1], 1):
            if (
                not row.startswith(f"{i}|")
                or note(history[i - 1]["before"], history[i - 1]["move"]) not in row
            ):
                raise ValueError(("facts", i))
            matched = re.search(r"sau nước này máy chấm \[([+-]\d+)\] cho Đỏ", row)
            if matched:
                graph.append(int(matched[1]))
                score = ("cp", graph[-1])
            elif "máy thấy chiếu bí, có lợi cho Đỏ" in row:
                score = None
            else:
                raise ValueError(("điểm máy", i))
        line = "Fairy-Stockfish NNUE · 1 triệu nút"
    elif ply:
        entries = analysis(s["code"])[1 : ply + 1]
        if len(entries) != ply:
            raise ValueError((s["code"], ply))
        graph = [v if k == "cp" else (900 if v > 0 else -900) for k, v, _ in entries]
        score, bound = entries[-1][:2], entries[-1][2]
        line = f"{s['code']}  ·  Fairy-Stockfish NNUE  ·  1 triệu nút"
    alert = None
    if ply and history[ply - 1]["check"]:
        from v6.episode import is_mate

        alert = ("CHIẾU BÍ" if is_mate(history[ply - 1]["after"]) else "CHIẾU TƯỚNG", "#912717")
    draw_panel(
        d,
        {
            "history": hist,
            "opening": opening_name(history[0]["move"]),
            "recent": recent,
            "ply": ply,
            "variation": False,
            "move_text": recent[-1][1] if recent else "",
            "eval": score,
            "bound": bound,
            "graph": graph,
            "graph_span": len(graph) + 3,
            "engine_line": line,
            "best_line": "BẢN XEM THỬ  ·  V7",
            "alert": alert,
        },
    )
    if score is None:
        text = "Đỏ có thế sát" if graph else "Kỳ phổ  ·  " + s["code"]
        label(d, 1683, 678, text, 21, gold)
        if not graph:
            d.rectangle((1464, 704, 1890, 774), fill="#0b201b")
            label(d, 1683, 738, "Thực chiến", 26, cream, 1)
    lines, z = caption(s["text"])
    for i, text in enumerate(lines):
        label(d, 960, 1003 + int((i - (len(lines) - 1) / 2) * z * 1.23), text, z, cream)
    return image


def encode(folder, plan, dest, follow=False):
    """Chỉ đổi màu vùng có chuyển động. Bàn V5 giữ nguyên vị trí, kích thước và nhịp."""
    cv2.setNumThreads(1)

    def yuv(rgb):
        h, w = rgb.shape[:2]
        a = cv2.cvtColor(rgb, cv2.COLOR_RGB2YUV_I420).reshape(-1)
        return [a[: w * h].reshape(h, w), *a[w * h :].reshape(2, h // 2, w // 2)]

    def paste(dst, src, pos):
        for i, (d, p) in enumerate(zip(dst, src, strict=True)):
            x, y = [v // (1 if i == 0 else 2) for v in pos]
            h, w = p.shape
            d[y : y + h, x : x + w] = p

    with av.open(str(dest), "w") as out:
        stream = out.add_stream("libx264", rate=FPS)
        stream.codec_context.width, stream.codec_context.height = 1920, 1080
        stream.codec_context.pix_fmt = "yuv420p"
        stream.codec_context.options = {"preset": "veryfast", "crf": "18", "threads": "2"}
        for idx, s in enumerate(plan["scenes"]):
            print("UI", folder.name, idx, flush=True)
            stage = folder / f"full-{idx}"
            manifest = stage / "frames.json"
            if follow:
                deadline = time.monotonic() + 300
                while not manifest.exists() and time.monotonic() < deadline:
                    time.sleep(2)
            frames = json.loads(manifest.read_text())["frames"]
            at = table(s)
            if s["hit_frame"] - s["from_frame"] != HIT or len(frames) != s["to_frame"] - s["from_frame"]:
                raise ValueError("Timeline lệch thời lượng")
            for h, f in enumerate(frames):
                if f["i"] != h or (not f["replay"] and f["age"] != h - HIT):
                    raise ValueError(("Mất đồng bộ", idx, h))
                if h in (0, HIT):
                    planes = yuv(np.asarray(panel(s, h >= HIT)))
                if h <= 28:
                    paste(planes, yuv(np.asarray(at(h))), BOARD_XY)
                path = stage / f"{h}.jpg"
                if f.get("sha") != digest(path):
                    raise ValueError(f"Khung {path} bị thay đổi, chạy lại capture.mjs")
                shot = cv2.imread(str(path))
                if shot is None or shot.shape != (912, 560, 3):
                    raise ValueError((idx, h))
                paste(planes, yuv(cv2.cvtColor(shot, cv2.COLOR_BGR2RGB)), HOLE[:2])
                frame = av.VideoFrame(1920, 1080, "yuv420p")
                for p, src in zip(frame.planes, planes, strict=True):
                    p.update(src)
                frame.pts = s["from_frame"] + h
                out.mux(stream.encode(frame))
        out.mux(stream.encode())


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-xerror", "-y", *map(str, args)], check=True)


def companions(folder, video):
    for ext, source in [(".timeline.json", "plan.json"), (".srt", "plan.srt")]:
        shutil.copyfile(folder / source, video.with_suffix(ext))


def preview(name, follow=False):
    folder = OUT / name
    namegate.pre(folder / "plan.json")
    plan = json.loads((folder / "plan.json").read_text())
    dest = folder / f"{name}-review.mp4"
    encode(folder, plan, folder / "video.mp4", follow)
    soundtrack(folder, name, dest)
    if name == "ld01":
        phone_preview(folder, dest)


def soundtrack(folder, name, dest):
    mix(name)
    ffmpeg(
        "-i",
        folder / "video.mp4",
        "-i",
        folder / "mix.wav",
        "-c:v",
        "copy",
        "-af",
        "highpass=f=42,equalizer=f=2500:t=q:w=1.3:g=1.25,acompressor=threshold=0.18:ratio=2.3:attack=7:release=110",
        "-c:a",
        "aac",
        "-b:a",
        "224k",
        folder / "pre.mp4",
    )
    master(folder / "pre.mp4", dest)
    companions(folder, dest)


def phone_preview(folder, dest):
    phone = folder / "iphone-review.mp4"
    ffmpeg(
        "-i",
        dest,
        "-vf",
        "scale=1280:720:flags=lanczos",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-threads",
        "2",
        "-crf",
        "18",
        "-profile:v",
        "high",
        "-level",
        "3.1",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "copy",
        "-movflags",
        "+faststart",
        phone,
    )
    companions(folder, phone)


def seal(name):
    # Không tạo sổ cấp mã mới.
    if not guard.REGISTRY.is_file() or not guard.REGISTRY.stat().st_size:
        raise FileNotFoundError("Cần registry XQW1 đã sử dụng trước đây")
    guard.load_owner()
    folder = OUT / ("ld01" if name == "iphone" else name)
    source = folder / f"{name}-review.mp4"
    metrics = json.loads(source.with_suffix(".metrics.json").read_text())
    if metrics["sha256"] != digest(source) or metrics["camera_review"] or not metrics["namegate"]:
        raise ValueError("Cần kiểm tra lại bản dựng trước khi cấp mã")
    if not namegate.passed(source):
        raise ValueError("Chưa qua cổng tên")
    dest = Path("out/v7") / f"{name}.mp4"
    guard.mark_file(source, dest)
    companions(folder, dest)
    namegate.post(dest)
    loud, peak = measure(dest)
    if not namegate.passed(dest) or abs(loud + 14) > 0.5 or peak > -1:
        raise ValueError("Chưa đạt QA")
    from .qa import audit

    audit(dest)
    print(dest, digest(dest))


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in (
        ("reel", "ld01", "iphone") if "--seal" in sys.argv else ("reel", "ld01")
    ):
        raise SystemExit("Chọn reel hoặc ld01 để xem thử. Có thể thêm --seal cho reel, ld01, iphone.")
    if "--seal" in sys.argv:
        seal(sys.argv[1])
    else:
        preview(sys.argv[1], "--follow" in sys.argv)
