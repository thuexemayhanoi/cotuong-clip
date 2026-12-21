"""Cầu nối sang Left3D của V5/CP09. Không thay timeline hay tệp đã duyệt."""

import argparse
import json
import math
import os
import re
import subprocess
from pathlib import Path

import av
import cv2
import numpy as np

from klib import digest, namegate, save
from klib.ldt import LEFT3D, left_segments, sync_of
from klib.render_cache import locked
from v6 import episode
from v6.render.render import NODE, render

from .plan import FPS, HIT, OUT

V5 = Path("out/v5")


def extract(timeline, code, segments):
    shots = []
    for kind, ply, a, b in segments:
        if kind != "main":
            continue
        ep = episode.build(code, a, b, timeline=timeline)
        (e,) = ep["events"]
        if (
            e["variation"]
            or e["ply"] != ply
            or e["from_frame"] != a
            or e["hit_frame"] != a + HIT
            or e["hit_frame"] >= b
        ):
            raise ValueError(("Sai mốc", ply))
        shots.append(dict(e, scene=len(shots), frames=b - a, code=code))
    return shots


def crop_bounds(rows, wanted):
    """Giữ toàn bộ neo vũ khí/chân/đuôi đã kiểm khi thu lớp trái sang CP09."""
    top = max(95, int(min(y for r in rows for _, y in r["heads"])) - 84)
    top = min(top, *([int(r["ball"][1]) - 20 for r in rows if r["ball"]] or [top]))
    low = min(839, int(max(y for r in rows for _, y in r["feet"])) + 30)
    ys = [y for r in rows for _, y in r.get("silhouette", [])]
    if ys:
        top = min(top, math.floor(min(ys)) - 8)
        low = max(low, math.ceil(max(ys)) + 8)
    top, low = max(0, top), min(912, low)
    # Chỉ mở rộng khung khi còn thiếu chiều cao, không thu lại đến mức mất neo.
    if low - top < wanted:
        top = max(0, min(912 - wanted, (top + low - wanted) // 2))
        low = top + wanted
    if top >= low or any(not top <= y <= low for y in ys):
        raise ValueError(("Mất neo khi thu lớp trái", top, low))
    return top, low


def fit(folder, e, dest):
    """Cùng tỉ lệ trục x,y. Khóa khung cho cả cảnh để tránh thở theo từng tư thế."""
    rows = json.loads((folder / "frames.json").read_text())["frames"]
    hits = [r for r in rows if r["age"] == 0 and not r["replay"]]
    if len(hits) != 1 or len(rows) != e["frames"]:
        raise ValueError(e["ply"])
    hit = hits[0]
    subjects = 1 + int(bool(e["victim"]))
    offset = abs(hit["i"] + e["from_frame"] - e["hit_frame"])
    if offset or len(hit["heads"]) < subjects or (e.get("screenId") and not hit["ball"]):
        raise ValueError(("Lệch chạm", e["ply"]))
    w, h = LEFT3D["width"], LEFT3D["height"]
    # Giữ dáng quân và đỉnh vũ khí khi cắt ảnh dọc sang lớp trái của phim dài.
    wanted = round((h - 78) * 560 / w)
    top, low = crop_bounds(rows, wanted)
    # Nếu mũi vũ khí tiến vào dải nhãn nguồn, giữ cả nhãn trong cùng khung,
    # tránh lặp hai lần viền nhãn và không cắt vũ khí.
    embedded_header = top < 91
    header_h = 0 if embedded_header else 78
    if embedded_header:
        top = 0
    # Dải kết quả chỉ chèn khi vùng ảnh không bao gồm nó.
    separate_result = low < 808
    footer_h = 36 if separate_result else 0
    available = h - header_h - footer_h
    scale = min(w / 560, available / (low - top))
    width, height = round(560 * scale), round((low - top) * scale)
    x, y = (w - width) // 2, header_h + (available - height) // 2
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part.mp4")
    with av.open(str(tmp), "w") as container:
        video = container.add_stream("libx264", rate=FPS)
        ctx = video.codec_context
        ctx.width, ctx.height, ctx.pix_fmt = w, h, "yuv420p"
        ctx.options = {"crf": "16", "preset": "veryfast", "threads": "2"}
        for i, row in enumerate(rows):
            path = folder / f"{i}.jpg"
            if row["i"] != i or row["sha"] != digest(path):
                raise ValueError(("Dữ liệu ảnh", path))
            im = cv2.imread(str(path))
            # Chừa dải cho nhãn phát lại và bù tăng sáng 1,28 của Left3D.paste.
            canvas = np.full((h, w, 3), (19, 26, 28), np.uint8)
            if header_h:
                canvas[:header_h] = cv2.resize(im[:91], (w, header_h), interpolation=cv2.INTER_AREA)
            # Nền bù hai bên làm mờ và tối, không kéo căng một cột pixel
            # thành sọc. Phần chứa quân cờ luôn dùng đúng tỷ lệ x/y.
            source = im[top:low]
            if width < w:
                matte = cv2.resize(source, (84, max(32, available // 6)), interpolation=cv2.INTER_AREA)
                matte = cv2.GaussianBlur(matte, (0, 0), sigmaX=3, sigmaY=3)
                matte = cv2.resize(matte, (w, available), interpolation=cv2.INTER_LINEAR)
                canvas[header_h : header_h + available] = cv2.convertScaleAbs(matte, alpha=0.48, beta=5)
            canvas[y : y + height, x : x + width] = cv2.resize(
                source, (width, height), interpolation=cv2.INTER_AREA
            )
            if separate_result:
                canvas[-36:, w // 2 - 112 : w // 2 + 112] = cv2.resize(im[772:828, 110:450], (224, 36))
            frame = av.VideoFrame.from_ndarray(cv2.convertScaleAbs(canvas, alpha=0.78), format="bgr24")
            frame.pts = i
            container.mux(video.encode(frame))
        container.mux(video.encode())
    with av.open(str(tmp)) as container:
        if container.streams.video[0].frames != len(rows):
            raise ValueError("Mất khung đầu ra")
    tmp.replace(dest)
    return {"events": subjects, "expected": subjects, "max_offset_frames": offset, "pass": True}


def stage(code, install=False):
    if not re.fullmatch("[A-Za-z0-9_]+", code):
        raise ValueError(code)
    folder = OUT / f"ldt-{code}"
    folder.mkdir(parents=True, exist_ok=True)
    src = V5 / f"{code}.timeline.json"
    namegate.pre(V5 / f"{code}.json")
    namegate.pre(src)
    timeline = json.loads(src.read_text())
    segments = left_segments(code)
    events = extract(timeline, code, segments)
    with locked(folder / "work"):
        save(folder / "plan.json", {"events": events})
        subprocess.run([NODE, "v7/capture.mjs", folder.name, "full"], check=True)
        by_ply = {e["ply"]: e for e in events}
        result = []
        for kind, ply, a, b in segments:
            if kind == "intro":
                ep = episode.build(code, a, b, timeline=timeline, **LEFT3D)
                file = folder / "intro.ep.json"
                save(file, ep)
                dest, _ = render(file, jobs=1, seg=b - a)
                dest = Path(dest).relative_to(Path.cwd())
                sync = sync_of(file, ep)
            else:
                e = by_ply[ply]
                shot = folder / f"full-{e['scene']}"
                dest = folder / (
                    digest(shot / "frames.json") + "-" + digest(__file__)[:12] + ".battle.mp4"
                )
                sync = fit(shot, e, dest)
            if not sync["pass"]:
                raise ValueError((code, ply))
            result.append(
                {"file": str(dest), "from": a, "to": b, "ply": ply, "kind": kind, "sync": sync}
            )
        if timeline != json.loads(src.read_text()):
            raise ValueError("Timeline đã thay đổi")
        manifest = folder / f"{code}.left3d.json"
        save(manifest, result)
        if install:
            os.link(manifest, V5 / manifest.name)
        return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("code")
    parser.add_argument("--install", action="store_true")
    args = parser.parse_args()
    print(stage(args.code, args.install))
