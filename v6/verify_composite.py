"""Đối chiếu một bản ghép V6 với bàn ngọc và mốc trong Master Timeline, chỉ đọc MP4."""
import argparse
import json
import subprocess
from pathlib import Path

import av
import numpy as np

from klib import digest, save
from klib.audit import require
from klib.studio import HIT, subtitles, table
from klib.brand_intro import offset
from klib.storm_intro import enabled, overlay_board
from .make import check_sync, clip_timeline
from .panel_data import prepare
from .ui import BOARD_XY


def verify(video, probe):
    video = Path(video)
    ep = json.loads(video.with_suffix(".ep.json").read_text())
    tl, _, _ = prepare(ep["code"])
    clip = clip_timeline(tl, ep)
    require(json.loads(video.with_suffix(".timeline.json").read_text()) == clip, "Timeline cắt sai")
    require(video.with_suffix(".srt").read_text() == subtitles(clip["scenes"]), "Sai phụ đề")
    probes = json.loads(Path(probe).read_text())
    sync = check_sync(ep, probes)
    require(sync["pass"], "Va chạm lệch mốc")
    target = {}
    for scene in tl["scenes"]:
        first = max(scene["from_frame"], ep["f0"])
        end = min(scene["to_frame"], ep["f1"])
        if first >= end:
            continue
        for h in ((8, HIT, 28) if scene["move"] else (28,)):
            absolute = min(end - 1, max(first, scene["from_frame"] + h))
            target[absolute - ep["f0"]] = scene, absolute - scene["from_frame"]
    errors = []
    count = 0
    with av.open(str(video)) as src:
        v, a = src.streams.video[0], src.streams.audio[0]
        ctx = v.codec_context
        ctx.thread_count = 2
        require((ctx.width, ctx.height, ctx.name, ctx.pix_fmt, v.average_rate) ==
                (1920, 1080, "h264", "yuv420p", 30), "Video sai quy cách")
        require((ctx.colorspace, ctx.color_primaries, ctx.color_trc) == (1, 1, 1), "BT.709")
        require(a.codec_context.name == "aac" and a.codec_context.sample_rate == 48000, "Âm thanh")
        drift = 1000 * max(abs(float(v.duration*v.time_base - a.duration*a.time_base)),
                           abs(float(v.start_time*v.time_base - a.start_time*a.time_base)))
        require(drift < 80, "Lệch hình tiếng")
        x, y = BOARD_XY
        for frame in src.decode(v):
            require(not frame.is_corrupt and frame.pts * frame.time_base * 30 == count, "PTS")
            if count in target:
                scene, h = target[count]
                board_im = table(scene)(h)
                if enabled(tl,scene,count + ep["f0"]):
                    board_im = overlay_board(board_im,count + ep["f0"] - offset(tl),xy=(0,0),size=board_im.size)
                expected = np.asarray(board_im, dtype=float)
                pixels = frame.reformat(format="rgb24", src_colorspace="ITU709").to_ndarray()
                board = pixels[y:y + expected.shape[0], x:x + expected.shape[1]]
                delta = np.abs(expected - board)[15:915, 15:825]
                maximum = float(delta.reshape(10, 90, 9, 90, 3).mean(axis=(1, 3, 4)).max())
                require(maximum < 14, f"Bàn cờ sai tại khung {count} ({maximum})")
                errors.append(maximum)
            count += 1
    require(count == clip["frames"] and len(errors) == len(target) > 0, "Giải mã thiếu khung")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(video),
                    "-map", "0:a:0", "-f", "null", "-"], check=True)
    result = dict(sync=sync, frames=count, board_samples=len(errors), max_cell_error=max(errors),
                  drift_ms=drift, sha256=digest(video))
    save(video.with_suffix(".ui.qa.json"), result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("video")
    parser.add_argument("probe")
    args = parser.parse_args()
    print(verify(args.video, args.probe))
