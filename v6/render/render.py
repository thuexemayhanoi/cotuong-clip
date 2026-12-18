"""V6 dựng lớp 3D theo đoạn song song, tiếp tục được (tệp .done), rồi nối không nén lại.

python -m v6.render.render out/v6/TH01_s1.ep.json --jobs 4 [--seg 240] [--width 560 --height 912]
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

V6 = Path(__file__).resolve().parent.parent
NODE = os.environ.get("NODE") or shutil.which("node") or "/opt/node22/bin/node"


def segments(n, size):
    return [(a, min(n, a + size) - 1) for a in range(0, n, size)]


def render(ep_path, jobs=4, seg=240, crf="14"):
    ep_path = Path(ep_path)
    ep = json.loads(ep_path.read_text())
    n = round(ep["duration"] * ep.get("fps", 30))
    work = ep_path.with_suffix("").with_suffix(".segs")
    work.mkdir(parents=True, exist_ok=True)
    plan = segments(n, seg)
    env = dict(os.environ, PATH=os.path.dirname(NODE) + ":" + os.environ.get("PATH", ""))

    def one(ab):
        a, b = ab
        out = work / f"{a:06d}.mp4"
        done = out.with_suffix(".done")
        if done.exists() and out.exists():
            return json.loads(done.read_text())
        t0 = time.time()
        r = subprocess.run([NODE, str(V6 / "render/capture.mjs"), "frames", "--episode", str(ep_path), "--start", str(a), "--end", str(b),
                            "--out", str(out), "--crf", crf, "--stats", str(out.with_suffix(".jsonl"))],
                           capture_output=True, text=True, env=env)
        if r.returncode != 0:
            raise RuntimeError(f"đoạn {a}-{b} lỗi:\n{r.stderr[-2000:]}")
        info = json.loads(r.stdout.strip().splitlines()[-1])
        info["wall_s"] = time.time() - t0
        done.write_text(json.dumps(info))
        return info

    t0 = time.time()
    with ThreadPoolExecutor(jobs) as pool:
        infos = list(pool.map(one, plan))
    wall = time.time() - t0
    lst = work / "list.txt"
    lst.write_text("".join(f"file '{work / f'{a:06d}.mp4'}'\n" for a, _ in plan))
    battle = ep_path.with_suffix("").with_suffix(".battle.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(battle)], check=True)
    frames = sum(i["frames"] for i in infos)
    bench = {"frames": frames, "segments": len(plan), "jobs": jobs, "wall_s": round(wall, 1),
             "fps_wall": round(frames / max(wall, 1e-6), 2) if wall > 1 else None,
             "s_per_frame_process": round(sum(i["render_s"] for i in infos) / max(1, frames), 3),
             "setup_s_mean": round(sum(i["setup_s"] for i in infos) / len(infos), 1),
             "triangles": infos[0].get("triangles")}
    battle.with_suffix(".bench.json").write_text(json.dumps(bench, indent=1))
    return battle, bench


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--seg", type=int, default=240)
    ap.add_argument("--crf", default="14")
    a = ap.parse_args()
    print(render(a.episode, a.jobs, a.seg, a.crf))
