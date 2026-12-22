"""Đo nội bộ V5 trên timeline và WAV đã có. Không phát hành, không dùng sổ XQ thật.

Chạy từ gốc repo, PYTHONPATH trỏ vào bản mã cần đo. Mỗi lệnh chỉ nhận một mẫu.
"""
import argparse
from contextlib import nullcontext
import json
import os
import resource
import subprocess
import time
from pathlib import Path

from scipy.io import wavfile

from klib import CACHE, OUT, digest, save
from klib import copyright_guard as cg, namegate, studio

CASES = {"15": ("PV01", 450), "75": ("PV01", 2250), "short": ("S02", None), "full": ("PV01", None)}


def run(case, label, parallel=False):
    from klib.editorial import line_checks
    from klib.preview import source
    from klib.videoqa import sequence

    if not label.isalnum():
        raise ValueError("Tên lượt đo")
    code, limit = CASES[case]
    root = Path("cache/perf") / label / case
    root.mkdir(parents=True, exist_ok=True)
    # Vùng thử nghiệm tách hoàn toàn, kể cả khi môi trường có cấu hình sản xuất.
    cg.CONFIG = root / "copyright-owner.local.json"
    cg.REGISTRY = root / "test.sqlite3"
    if cg.REGISTRY.exists() or (root / f"{code}.mp4").exists():
        raise FileExistsError("Chọn tên lượt đo mới")
    save(cg.CONFIG, dict(owner="Chủ Phim Thử Nghiệm", phone="0" * 10))
    src = OUT / f"{code}.timeline.json"
    wav = CACHE / f"{code}.wav"
    report = dict(case=case, fixture=True, timeline=digest(src), wav=digest(wav),
                  studio=digest(studio.__file__), cores=len(os.sched_getaffinity(0)))
    start = mark = time.perf_counter()

    def tick(stage):
        nonlocal mark
        now = time.perf_counter()
        report[stage] = round(now - mark, 4)
        mark = now
        print(stage, report[stage], flush=True)
        save(root / "timing.json", report)

    namegate.pre(src)
    namegate.pre(OUT / f"{code}.json")
    tl = json.loads(src.read_text())
    rate, data = wavfile.read(wav, mmap=True)
    if rate != studio.RATE or len(data) != tl["frames"] * studio.BLOCK:
        raise ValueError("WAV sai timeline")
    if limit:
        wav = root / f"{code}.wav"
        wavfile.write(wav, rate, data[:limit * studio.BLOCK])
    startup = audio = nullcontext()
    if parallel:
        from klib.parallel import early_pool
        from klib.audio_mux import mux, soundtrack
        audio = soundtrack(wav, root / "audio")
        startup = early_pool(root / "parts", limit or tl["frames"], len(tl["scenes"]))
    with audio as sound_job, startup as pool:
        game = source(tl)
        report["logic"] = sequence(tl, game)
        report["lines"] = len(line_checks(tl, game, OUT / "first-deep"))
        if limit:
            tl["scenes"] = [s for s in tl["scenes"] if s["from_frame"] < limit]
            tl["scenes"][-1]["to_frame"] = limit
            tl["frames"] = limit
        save(root / src.name, tl)
        (root / f"{code}.srt").write_text(studio.subtitles(tl["scenes"]))
        report["frames"] = tl["frames"]
        report["size"] = studio.image_size(tl)
        tick("proof_s")
        raw = cg.register(f"TEST-{code}")
        picture = root / "picture.mp4"
        if parallel:
            from klib.parallel import encode_v5

            report["segments"] = encode_v5(tl, picture, raw, root / "parts", pool=pool)
        else:
            studio.encode(tl, picture, cg.Watermark(raw, *studio.image_size(tl)))
    tick("encode_s")
    video = root / f"{code}.mp4"
    if parallel:
        report["aac_cached"] = mux(picture, wav, video, sound_job)
    else:
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-n", "-i", str(picture), "-i", str(wav),
                        "-c:v", "copy", "-c:a", "aac", "-ar", "48000", "-b:a", "160k",
                        "-movflags", "+faststart", str(video)], check=True)
    tick("mux_s")
    evidence = cg.seal(video, raw, f"TEST-{code}")
    cg.write_evidence(video, evidence)
    report.update(sha256=evidence["sha256"], dhash_count=len(evidence["frame_dhash"]),
                  xqw1=evidence["watermark"])
    tick("seal_s")
    report["total_s"] = round(time.perf_counter() - start, 4)
    for scope, who in [("parent", resource.RUSAGE_SELF), ("children", resource.RUSAGE_CHILDREN)]:
        r = resource.getrusage(who)
        report[scope] = dict(cpu_s=round(r.ru_utime + r.ru_stime, 3), max_rss_kib=r.ru_maxrss,
                             in_blocks=r.ru_inblock, out_blocks=r.ru_oublock)
    save(root / "timing.json", report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=CASES)
    parser.add_argument("label")
    parser.add_argument("--parallel", action="store_true")
    args = parser.parse_args()
    run(args.case, args.label, args.parallel)
