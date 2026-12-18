"""Ghép các đoạn theo khung gốc V5. Mỗi thợ chỉ giải mã từ keyframe trước điểm cắt."""
from __future__ import annotations

import os
import tempfile
import time
from fractions import Fraction
from pathlib import Path

import av
import numpy as np

from klib import digest
from klib.copyright_guard import Watermark
from klib.parallel import run_pool, visual_key
from klib.render_cache import commit_part, hit, join, key

from .ui import HOLE, UI, art_tag, replay_tag

FPS = 30
SIZE = (1920, 1080)


def read_range(battle, start, end):
    with av.open(str(battle)) as src:
        stream = src.streams.video[0]
        stream.codec_context.thread_count = 1
        if start:
            src.seek(int(Fraction(start, FPS) / stream.time_base), stream=stream)
        next_index = start
        for frame in src.decode(stream):
            idx = frame.pts * frame.time_base * FPS
            if idx < start:
                continue
            if idx != next_index or frame.is_corrupt or (frame.width, frame.height) != (560, 912):
                raise ValueError(f"Khung chiến trường không hợp lệ {idx}/{next_index}")
            yield frame.to_image()
            next_index += 1
            if next_index == end:
                return
        raise ValueError("Thiếu khung chiến trường")


def marked_panel(mark, base, image):
    """Vùng thay đổi nằm trong 568×922. Ô XQW1 40 px, nội suy có biên đệm."""
    if base is None:
        return mark.apply(image)
    # Ô cuối bị tác động có biên phải/dưới 600/960, cộng hai ô đệm
    # cho hai lần nội suy. Chỉ chép lại tới 610/970 để tránh mép crop.
    patch = mark._apply(image.crop((0, 0, 680, 1040)), mark.target[:26, :17])
    current = base.copy()
    current.paste(patch.crop((0, 0, 610, 970)))
    return current


def encode_range(args):
    ep, prepared, battle, start, end, path, identity, raw = args
    t0 = time.monotonic()
    ui = UI(ep, prepared)
    wm = Watermark(raw, *SIZE) if raw else None
    tag, tag_xy = art_tag()
    replay, replay_xy = replay_tag()
    replays = [(round(r["t0"] * FPS), round(r["t1"] * FPS)) for r in ep.get("replays", [])]
    count = start
    with tempfile.TemporaryDirectory(dir=path.parent) as work:
        tmp = Path(work) / "part.mp4"
        with av.open(str(tmp), "w") as out:
            st = out.add_stream("libx264", rate=FPS)
            st.codec_context.width, st.codec_context.height = SIZE
            st.codec_context.pix_fmt = "yuv420p"
            st.codec_context.options = {"preset": "medium", "crf": "17", "threads": "4", "g": "120",
                                        "x264-params": "colorprim=bt709:transfer=bt709:colormatrix=bt709"}
            frames = read_range(battle, start, end)
            for im, n in ui.frames(start, end):
                base = None
                for _ in range(n):
                    im.paste(next(frames), HOLE[:2])
                    im.paste(tag, tag_xy, tag)
                    if any(a <= count < b for a, b in replays):
                        im.paste(replay, replay_xy, replay)
                    fr = marked_panel(wm, base, im) if wm else im
                    if base is None and wm:
                        base = fr
                    v = av.VideoFrame.from_numpy_buffer(np.asarray(fr), format="rgb24").reformat(
                        format="yuv420p", dst_colorspace="ITU709")
                    v.pts = count - start
                    count += 1
                    out.mux(st.encode(v))
            out.mux(st.encode())
        if count != end:
            raise ValueError("Thiếu khung giao diện")
        os.replace(tmp, path)
    return commit_part(path, identity, end - start, SIZE, wall_s=round(time.monotonic() - t0, 3))


def encode(ep, prepared, battle, work, video, raw, jobs, size=240):
    version = visual_key(raw, ["v6/ui.py", "v6/composite_parts.py", "v6/panel_data.py"])
    n = ep["f1"] - ep["f0"]
    tl, hist, rows = prepared
    common = key(version, ep, digest(battle), hist, rows)
    parts, pending = [], []
    for start in range(0, n, size):
        end = min(n, start + size)
        path = work / f"{start:07d}.mp4"
        scenes = [c for c in tl["scenes"] if c["to_frame"] > ep["f0"] + start
                  and c["from_frame"] < ep["f0"] + end]
        identity = key(common, start, end, scenes)
        if not hit(path, identity, end - start):
            pending.append((ep, prepared, battle, start, end, path, identity, raw))
        parts.append((path, end - start))
    stats = run_pool(encode_range, pending, jobs)
    if join(parts, video) != n:
        raise ValueError("Thiếu khung ghép")
    return dict(jobs=min(jobs, len(pending)), parts=len(parts), rendered=len(stats),
                reused=len(parts) - len(stats), worker_s=round(sum(s["wall_s"] for s in stats), 3))
