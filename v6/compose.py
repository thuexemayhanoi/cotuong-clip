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

from concurrent.futures import ThreadPoolExecutor

from klib import digest
from klib.parallel import reserve
from klib.render_cache import key, locked, workers, write_json

from klib.copyright_guard import load_owner, seal, write_evidence
from klib.master import master
from klib.namegate import pre as namegate_pre
from . import sfx
from .panel_data import prepare
from .composite_parts import encode

FPS = 30


def mix_audio(ep, work):
    code = ep["code"]
    path = work / "mix.wav"
    meta = work / "mix.json"
    signature = key(ep, digest(sfx.__file__), digest(Path("cache/v5") / f"{code}.wav"),
                    digest(Path("out/v5") / f"{code}.timeline.json"))
    try:
        record = json.loads(meta.read_text())
        if record["key"] == signature and record["sha256"] == digest(path):
            return path, record["info"], True
    except (OSError, KeyError, ValueError, TypeError):
        pass
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        wav = Path(tmp) / "mix.wav"
        info = sfx.mix(ep, wav)
        os.replace(wav, path)
    write_json(meta, dict(info=info, key=signature, sha256=digest(path)))
    return path, info, False


def compose(ep_path, *, watermark=True, preview720=True, jobs=None):
    stem = Path(ep_path).resolve().with_suffix("").with_suffix("")
    work = Path("cache/v6/compose") / key(str(stem))
    with locked(work), tempfile.TemporaryDirectory(dir=stem.parent) as tmp:
        return _compose(ep_path, watermark, preview720, workers(jobs), work, Path(tmp))


def _compose(ep_path, watermark, preview720, jobs, work, tmp_dir):
    ep_path = Path(ep_path)
    ep = json.loads(ep_path.read_text())
    stem = ep_path.with_suffix("").with_suffix("")
    battle = stem.with_suffix(".battle.mp4")
    final = stem.with_suffix(".mp4")
    if watermark:
        load_owner()
    if final.exists() or final.with_suffix(".copyright.json").exists():
        raise FileExistsError(f"{final} đã tồn tại")
    if preview720 and stem.with_name(stem.name + "_720p.mp4").exists():
        raise FileExistsError("Đã có bản xem trước")
    # cổng tên MC trên kịch bản gốc (lời và chữ của các cảnh trong đoạn)
    tl_path = Path("out/v5") / f"{ep['code']}.json"
    namegate_pre(tl_path)
    namegate_pre(tl_path.with_suffix(".timeline.json"))
    t0 = time.time()
    prepared = prepare(ep["code"])
    raw = reserve(work, f"V6-{ep['code']}-{ep['f0']}-{ep['f1']}") if watermark else None
    video = tmp_dir / "video.mp4"
    count = ep["f1"] - ep["f0"]
    # Bản phối độc lập với UI và watermark. Chỉ lập một worker âm thanh.
    with ThreadPoolExecutor(1) as pool:
        audio = pool.submit(mix_audio, ep, work) if jobs > 1 else None
        stats = encode(ep, prepared, battle, work, video, raw, jobs)
        t_video = time.time() - t0
        wav, audio_info, cached = audio.result() if audio else mix_audio(ep, work)
    if audio_info["samples"] != count * (48000 // FPS):
        raise ValueError("Sai thời lượng âm thanh")
    muxed = tmp_dir / "muxed.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(wav), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-shortest", "-movflags", "+faststart", str(muxed)], check=True)
    mastered = tmp_dir / "master.mp4"
    loud = master(muxed, mastered)
    evidence = None
    if raw is not None:
        evidence = seal(mastered, raw, f"V6-{ep['code']}-{ep['f0']}-{ep['f1']}")
    os.link(mastered, final)
    if evidence is not None:
        write_evidence(final, evidence)
    result = {"segments": stats, "audio_cached": cached, "file": str(final), "frames": count, "video_s": round(t_video, 1), "loudness": loud, "audio": {k: v for k, v in audio_info.items() if k != "cues"},
              "sealed": evidence is not None}
    if evidence is not None:
        # tóm tắt công khai: chỉ mã XQ và SHA-256 (hồ sơ đầy đủ nằm ở tệp .copyright.json bị gitignore)
        result["seal"] = {"xq_id": evidence["video_id"], "sha256": evidence["sha256"], "decoded": True,
                          "verified_utc": evidence["verified_utc"], "watermark": evidence["watermark"]}
    if preview720:
        p720 = stem.with_name(stem.name + "_720p.mp4")
        subprocess.run(["ffmpeg", "-n", "-loglevel", "error", "-i", str(final), "-vf", "scale=1280:720:flags=lanczos", "-c:v", "libx264", "-preset", "medium",
                        "-crf", "21", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "copy", "-movflags", "+faststart", str(p720)], check=True)
        result["preview720"] = str(p720)
    stem.with_suffix(".compose.json").write_text(json.dumps(result, ensure_ascii=False, indent=1))
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--no-watermark", action="store_true")
    a = ap.parse_args()
    print(json.dumps(compose(a.episode, watermark=not a.no_watermark), ensure_ascii=False))
