"""V6 ghép cuối: lớp UI 2D (bàn V5 nguyên bản + bảng phải + phụ đề) + lớp chiến trường 3D (560x912 tại (8,10)),
thủy vân ẩn XQW1 trên từng khung, âm thanh V5 + hiệu ứng chiến trường, master −14 LUFS / −1 dBTP,
rồi giải mã lại thủy vân và niêm phong bằng chứng (SHA-256, dHash, UTC, sổ đăng ký bền).

python -m v6.compose out/v6/TH01_s1.ep.json [--preview720]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

import av
import numpy as np
from PIL import Image

from klib.copyright_guard import Watermark, load_owner, register, seal, write_evidence
from klib.master import master
from klib.namegate import pre as namegate_pre
from . import sfx
from .ui import UI, HOLE, art_tag, replay_tag

FPS = 30


def battle_frames(path):
    with av.open(str(path)) as c:
        for fr in c.decode(video=0):
            yield fr.to_image()


def compose(ep_path, *, watermark=True, preview720=True):
    ep_path = Path(ep_path)
    ep = json.loads(ep_path.read_text())
    stem = ep_path.with_suffix("").with_suffix("")
    battle = stem.with_suffix(".battle.mp4")
    final = stem.with_suffix(".mp4")
    if watermark:
        load_owner()                                          # cấu hình chủ sở hữu riêng phải có trước khi dựng
        if final.exists() or final.with_suffix(".copyright.json").exists():
            raise SystemExit(f"{final} đã tồn tại: không ghi đè bản đã niêm phong")
    # cổng tên MC trên kịch bản gốc (lời và chữ của các cảnh trong đoạn)
    tl_path = Path("out/v5") / f"{ep['code']}.json"
    namegate_pre(tl_path)
    namegate_pre(tl_path.with_suffix(".timeline.json"))
    t0 = time.time()
    ui = UI(ep)
    raw = register(f"V6-{ep['code']}-{ep['f0']}-{ep['f1']}") if watermark else None
    wm = Watermark(raw, 1920, 1080) if raw else None
    tmp_dir = Path(tempfile.mkdtemp(dir=stem.parent))
    video = tmp_dir / "video.mp4"
    count = 0
    x0, y0 = HOLE[0], HOLE[1]
    tag, tag_xy = art_tag()
    rtag, rtag_xy = replay_tag()
    replays = [(round(r["t0"] * FPS), round(r["t1"] * FPS)) for r in ep.get("replays", [])]
    with av.open(str(video), "w") as out:
        st = out.add_stream("libx264", rate=FPS)
        st.codec_context.width, st.codec_context.height = 1920, 1080
        st.codec_context.pix_fmt = "yuv420p"
        st.codec_context.options = {"preset": "medium", "crf": "17", "threads": "4", "g": "120",
                                    "x264-params": "colorprim=bt709:transfer=bt709:colormatrix=bt709"}
        bf = battle_frames(battle)
        for im, n in ui.frames():
            for _ in range(n):
                b = next(bf)
                fr = im.copy()
                fr.paste(b, (x0, y0))
                fr.paste(tag, tag_xy, tag)
                if any(a <= count < b for a, b in replays):
                    fr.paste(rtag, rtag_xy, rtag)
                if wm is not None:
                    fr = wm.apply(fr)
                v = av.VideoFrame.from_ndarray(np.asarray(fr), format="rgb24").reformat(format="yuv420p", dst_colorspace="ITU709")
                v.pts = count
                count += 1
                for p in st.encode(v):
                    out.mux(p)
        for p in st.encode():
            out.mux(p)
    expected = ep["f1"] - ep["f0"]
    if count != expected:
        raise RuntimeError(f"số khung {count} khác {expected}")
    t_video = time.time() - t0
    wav = tmp_dir / "mix.wav"
    audio_info = sfx.mix(ep, wav)
    muxed = tmp_dir / "muxed.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(wav), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-shortest", "-movflags", "+faststart", str(muxed)], check=True)
    mastered = tmp_dir / "master.mp4"
    loud = master(muxed, mastered)
    evidence = None
    if wm is not None:
        evidence = seal(mastered, raw, f"V6-{ep['code']}-{ep['f0']}-{ep['f1']}")
    os.link(mastered, final)
    if evidence is not None:
        write_evidence(final, evidence)
    result = {"file": str(final), "frames": count, "video_s": round(t_video, 1), "loudness": loud, "audio": {k: v for k, v in audio_info.items() if k != "cues"},
              "sealed": evidence is not None}
    if evidence is not None:
        # tóm tắt công khai: chỉ mã XQ và SHA-256 (hồ sơ đầy đủ nằm ở tệp .copyright.json bị gitignore)
        result["seal"] = {"xq_id": evidence["video_id"], "sha256": evidence["sha256"], "decoded": True,
                          "verified_utc": evidence["verified_utc"], "watermark": evidence["watermark"]}
    if preview720:
        p720 = stem.with_name(stem.name + "_720p.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(final), "-vf", "scale=1280:720:flags=lanczos", "-c:v", "libx264", "-preset", "medium",
                        "-crf", "21", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "copy", "-movflags", "+faststart", str(p720)], check=True)
        result["preview720"] = str(p720)
    stem.with_suffix(".compose.json").write_text(json.dumps(result, ensure_ascii=False, indent=1))
    for f in tmp_dir.iterdir():
        f.unlink()
    tmp_dir.rmdir()
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--no-watermark", action="store_true")
    a = ap.parse_args()
    print(json.dumps(compose(a.episode, watermark=not a.no_watermark), ensure_ascii=False))
