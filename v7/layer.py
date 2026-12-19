"""Cầu nối sang Left3D của V5/CP09. Không thay timeline hay tệp đã duyệt."""

import argparse
import json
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
    top = max(95, int(min(y for r in rows for _, y in r["heads"])) - 84)
    top = min(top, *([int(r["ball"][1]) - 20 for r in rows if r["ball"]] or [top]))
    low = min(839, int(max(y for r in rows for _, y in r["feet"])) + 30)
    w, h = LEFT3D["width"], LEFT3D["height"]
    # Nếu hai chân và đỉnh mũ đã vừa, mở rộng vùng lấy từ ảnh gốc cho hết chiều cao ô.
    wanted = round((h - 78) * 560 / w)
    if low - top < wanted:
        top = max(95, min(842 - wanted, (top + low - wanted) // 2))
        low = top + wanted
    scale = min(w / 560, (h - 78) / (low - top))
    width, height = round(560 * scale), round((low - top) * scale)
    x, y = (w - width) // 2, 78 + (h - 78 - height) // 2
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
            canvas[:78] = cv2.resize(im[:91], (w, 78), interpolation=cv2.INTER_AREA)
            canvas[y : y + height, x : x + width] = cv2.resize(
                im[top:low], (width, height), interpolation=cv2.INTER_AREA
            )
            if x > 0:
                canvas[y : y + height, :x] = cv2.resize(im[top:low, :1], (x, height))
                canvas[y : y + height, x + width :] = cv2.resize(
                    im[top:low, -1:], (w - x - width, height)
                )
            if row["replay"]:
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
