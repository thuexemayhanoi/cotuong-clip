"""Dựng 3D theo nhóm đoạn, tiếp tục tại đoạn hỏng, không nén lại khi ghép.

python -m v6.render.render out/v6/TH01_s1.ep.json [--jobs 4] [--seg 240]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from klib import digest
from klib.render_cache import commit_part, hit, join, key, locked, workers, write_json

V6 = Path(__file__).resolve().parent.parent
NODE = os.environ.get("NODE") or shutil.which("node") or "/opt/node22/bin/node"
CAPTURE = V6 / "render/capture.mjs"


def segments(n, size):
    if n < 1 or size < 1:
        raise ValueError("Số khung và độ dài đoạn phải dương")
    return [(a, min(n, a + size) - 1) for a in range(0, n, size)]


def segment_size(n, capacity):
    """Cân bằng đợt cuối, lấy hạn mức máy để đổi --jobs vẫn dùng lại được đoạn."""
    slots = min(capacity, max(1, n // 60))
    waves = max(1, math.ceil(n / (240 * slots)))
    return math.ceil(n / (slots * waves))


def signature(ep, crf):
    web = V6 / "web"
    paths = [CAPTURE, web / "package-lock.json", *sorted((web / "battle").rglob("*.js")),
             web / "battle/index.html", *sorted((web / "node_modules/three/build").glob("*.js"))]
    backend = os.environ.get("XQ_CPU_RENDERER", "swiftshader")
    if backend not in ("swiftshader", "llvmpipe"):
        raise ValueError("Chỉ dùng trình dựng CPU")
    tools = subprocess.check_output([NODE, str(CAPTURE), "versions"], text=True)
    drivers = {}
    if backend == "llvmpipe":
        for glob in ("libgallium*.so*", "dri/swrast_dri.so", "libLLVM*.so*"):
            for path in Path("/usr/lib").glob("*/" + glob):
                if path.is_file():
                    resolved = str(path.resolve())
                    if resolved not in drivers:
                        drivers[resolved] = digest(path)
    return key(ep, crf, backend, tools, drivers, {str(p.relative_to(V6)): digest(p) for p in paths},
               subprocess.check_output(["ffmpeg", "-version"], text=True))


def capture(ep_path, batch, crf, size, fps):
    """Ghi .done sau từng dòng xác nhận từ Node, kể cả khi đoạn sau thất bại."""
    folder = batch[0][2].parent
    tasks = [dict(start=a, end=b, out=str(path), stats=str(path.with_suffix(".jsonl")), crf=str(crf))
             for a, b, path, _ in batch]
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        plan = Path(tmp) / "tasks.json"
        write_json(plan, tasks)
        start = time.monotonic()
        with tempfile.TemporaryFile(mode="w+") as log, subprocess.Popen(
            [NODE, str(CAPTURE), "frames", "--episode", str(ep_path), "--tasks", str(plan)],
            text=True, stdout=subprocess.PIPE, stderr=log,
        ) as proc:
            try:
                for a, b, path, identity in batch:
                    line = proc.stdout.readline()
                    if not line:
                        log.seek(0)
                        raise RuntimeError(f"Lỗi đoạn {a}–{b}: {log.read()[-1500:]}")
                    data = json.loads(line)
                    if data.pop("frames") != b - a + 1 or data.pop("out") != str(path):
                        raise RuntimeError("Báo cáo Chromium sai đoạn")
                    commit_part(path, identity, b - a + 1, size, fps, battle=True, **data,
                                wall_s=round(time.monotonic() - start, 3))
                    start = time.monotonic()
                if proc.wait():
                    log.seek(0)
                    raise RuntimeError(log.read()[-1500:])
            except BaseException:
                if proc.poll() is None:
                    proc.terminate()
                raise


def render(ep_path, jobs=None, seg=None, crf="14"):
    start = time.monotonic()
    ep_path = Path(ep_path).resolve()
    ep = json.loads(ep_path.read_text())
    fps = ep.get("fps", 30)
    n = round(ep["duration"] * fps)
    size = (ep["width"], ep["height"])
    stem = ep_path.with_suffix("")
    work = stem.with_suffix(".segs")
    battle = stem.with_suffix(".battle.mp4")
    if seg is None:
        seg = segment_size(n, workers())
    version = signature(ep, str(crf))
    plan = [(a, b, work / f"{a:06d}.mp4", key(version, a, b)) for a, b in segments(n, seg)]
    with locked(work):
        missing = [(a, b, p, k) for a, b, p, k in plan if not hit(p, k, b - a + 1)]
        count = min(workers(jobs), len(missing))
        if count:
            # Lịch xen kẽ để phân bố cảnh nặng giữa các trình duyệt.
            with ThreadPoolExecutor(count) as pool:
                futures = [pool.submit(capture, ep_path, missing[i::count], crf, size, fps) for i in range(count)]
                for future in futures:
                    future.result()
        infos = [hit(p, k, b - a + 1) for a, b, p, k in plan]
        if not all(infos) or json.loads(ep_path.read_text()) != ep:
            raise RuntimeError("Đoạn hoặc tập thay đổi trong khi dựng")
        t_join = time.monotonic()
        joined = key([i["sha256"] for i in infos])
        if not hit(battle, joined, n):
            join([(p, b - a + 1) for a, b, p, _ in plan], battle, fps)
            commit_part(battle, joined, n, size, fps, battle=True)
        wall = time.monotonic() - start
        bench = dict(frames=n, segments=len(plan), segment_size=seg, jobs=count, wall_s=round(wall, 3),
                     join_s=round(time.monotonic()-t_join, 3), rendered=len(missing),
                     reused=len(plan)-len(missing), fps_wall=round(n / wall, 2) if missing else None,
                     s_per_frame_process=round(sum(i["render_s"] for i in infos) / n, 4),
                     setup_s_mean=round(sum(i["setup_s"] for i in infos) / len(infos), 3),
                     triangles=max(i["triangles"] for i in infos), backend=infos[0]["backend"],
                     samples=infos[0]["samples"], sha256=digest(battle))
        write_json(battle.with_suffix(".bench.json"), bench)
        return battle, bench


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--jobs", type=int)
    ap.add_argument("--seg", type=int, help="Ép số khung mỗi đoạn, mặc định tự chia tối đa 240")
    ap.add_argument("--crf", default="14")
    a = ap.parse_args()
    print(render(a.episode, a.jobs, a.seg, a.crf))
