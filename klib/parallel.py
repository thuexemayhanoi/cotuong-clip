"""Dựng V5 theo nhóm cảnh. Ảnh và tiếng chỉ dùng lại trong cache nội bộ."""
from __future__ import annotations

import hashlib
import json
import multiprocessing
import os
import secrets
import subprocess
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from contextlib import closing, contextmanager
from pathlib import Path

import av
import numpy as np
import PIL
import scipy

from . import digest
from . import copyright_guard as cg
from .render_cache import commit_part, hit, join, key, locked, workers, write_json

ROOT = Path(__file__).resolve().parents[1]


def reserve(work, episode):
    """Tiếp tục đúng mã chưa niêm phong của lần dựng này. Caller giữ khóa work."""
    owner, phone = cg.load_owner()
    marker = work / "resume.json"
    if not marker.exists():
        write_json(marker, dict(token=secrets.token_hex(32)))
    token = json.loads(marker.read_text())["token"]
    with closing(cg.database()) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS render_jobs(token TEXT PRIMARY KEY, number INTEGER REFERENCES videos)")
        row = db.execute("""SELECT number FROM videos JOIN render_jobs USING(number)
                            WHERE token=? AND episode=? AND owner=? AND phone=? AND sha256 IS NULL""",
                         (token, episode, owner, phone)).fetchone()
        if row:
            return cg.packet(owner, phone, row[0])
        cur = db.execute("INSERT INTO videos(episode,registered_utc,owner,phone) VALUES(?,?,?,?)",
                         (episode, cg.utc(), owner, phone))
        db.execute("INSERT OR REPLACE INTO render_jobs VALUES(?,?)", (token, cur.lastrowid))
        return cg.packet(owner, phone, cur.lastrowid)


def visual_key(raw, extra=()):
    from film import font

    files = ["klib/parallel.py", "klib/studio.py", "klib/stage.py", "klib/copyright_guard.py",
             "klib/move_cue.py", "klib/render_cache.py", "klib/text_cache.py", "klib/storm_intro.py", "klib/brand_intro.py", "v7/sound_cp08.py",
             "film.py", "engine.py", "jade.py", "assets/rig.webp", "assets/hall.jpg"]
    return key({f: digest(ROOT / f) for f in [*files, *extra]},
               [digest(font(24, i).path) for i in range(3)], PIL.__version__, np.__version__,
               av.__version__, av.library_versions, hashlib.sha256(raw).hexdigest() if raw else None)


def cached_sound(plan, path, work):
    """Chỉ lấy lại timeline cùng bản phối nếu mọi WAV nguồn vẫn khớp."""
    from .studio import sound, voice_file
    from .vo import raw

    style = plan.get("style")
    sources = [raw(style, c["role"], c["text"]) if style else voice_file(c["text"])
               for c in plan["scenes"] if c["text"]]
    signature = key(plan, [digest(p) for p in sources],
                    [digest(ROOT / p) for p in ("klib/score.py", "klib/vo.py", "klib/studio.py", "klib/speech.py", "klib/storm_intro.py", "klib/brand_intro.py", "assets/brand/mo-man-10s.mp4", "assets/brand/mo-man-short-10s.mp4", "v7/sound_cp08.py", "v7/battle_sound.py", "v7/foley.py", "v6/sfx.py")],
                    scipy.__version__, np.__version__, subprocess.check_output(["ffmpeg", "-version"]).decode())
    meta = work / "sound.json"
    timeline = work / "sound.timeline.json"
    try:
        rec = json.loads(meta.read_text())
        if (signature == rec["key"] and digest(path) == rec["wav"] and digest(timeline) == rec["timeline"]):
            plan.update(json.loads(timeline.read_text()))
            return True
    except (OSError, KeyError, TypeError, ValueError):
        pass
    with tempfile.TemporaryDirectory(dir=work) as d:
        wav = Path(d) / "mix.wav"
        sound(plan, wav)
        os.replace(wav, path)
    write_json(timeline, plan)
    write_json(meta, dict(key=signature, timeline=digest(timeline), wav=digest(path)))
    return False


def _prepare_worker():
    from . import studio
    return studio.FPS


@contextmanager
def early_pool(work, frames, scene_count, jobs=None):
    """Trên đoạn ngắn, nạp thư viện trong khi thẩm tra ván. Chưa gửi cảnh cho thợ."""
    n = min(workers(jobs), scene_count)
    if frames > 2400 or n < 2 or any(work.glob("*.done")):
        yield None
        return
    with ProcessPoolExecutor(n, mp_context=multiprocessing.get_context("spawn")) as pool:
        ready = [pool.submit(_prepare_worker) for _ in range(n)]
        yield pool
        for f in ready:
            f.result()


def balanced_parts(plan, head, groups):
    """Trọng số ước từ số lần tạo ảnh riêng, gồm 22 khung hoạt họa khi có nước."""
    scenes = plan["scenes"]
    costs = []
    for s in scenes:
        n = s["to_frame"] - s["from_frame"]
        motion = min(n, 22) if s.get("move") else 0
        costs.append(motion + (n - motion) / (5 if plan.get("format") == "short" else 6) + n / 9)
    start, total = 0, sum(costs)
    for k in range(groups, 0, -1):
        end = start + 1
        current = costs[start]
        while end < len(scenes) - k + 1 and (k == 1 or current + costs[end] / 2 <= total / k):
            current += costs[end]
            end += 1
        chunk = scenes[start:end]
        yield dict(head, scenes=chunk, frames=chunk[-1]["to_frame"] - chunk[0]["from_frame"])
        total -= current
        start = end


def scene_parts(plan, size):
    if size <= 0:
        raise ValueError("Độ dài đoạn")
    head = {k: v for k, v in plan.items() if k not in ("scenes", "frames")}
    if size == 360 and plan["frames"] <= 2400 and plan["scenes"]:
        yield from balanced_parts(plan, head, min(workers(), len(plan["scenes"])))
        return
    frames, scenes = 0, []
    for scene in plan["scenes"]:
        scenes.append(scene)
        frames += scene["to_frame"] - scene["from_frame"]
        if frames >= size:
            yield dict(head, scenes=scenes, frames=frames)
            frames, scenes = 0, []
    if scenes:
        yield dict(head, scenes=scenes, frames=frames)


def render_parts(plan, size):
    """Mang trạng thái bảng điểm qua biên đoạn và khóa theo nội dung clip 3D."""
    from .brand_intro import offset
    from .studio import Engine, Left3D, Pip, played
    from engine import legal

    if offset(plan):  # khóa đoạn chỉ gồm tệp intro, nên đổi ván không phải mã hóa lại
        yield dict(format=plan.get("format", "long"), scenes=[], frames=offset(plan), brand_intro=plan["brand_intro"], _brand=True)
    engine = Engine(plan)
    names = played(plan)
    left = [dict(file=str(x["file"]), sha256=digest(ROOT / x["file"]), **{
        k: x[k] for k in ("from", "to", "kind", "ply")}) for x in Left3D(plan).clips]
    clips = [] if left else [{"file": str(x["file"]), "from": x["from"], "to": x["to"], "sha256": digest(x["file"])}
             for x in Pip(plan).clips]
    for part in scene_parts(plan, size):
        scenes = part["scenes"]
        a, b = scenes[0]["from_frame"], scenes[-1]["to_frame"]
        part["_played"] = {c["ply"]: names[c["ply"]] for c in scenes if c.get("ply") in names}
        part["_clips"] = [x for x in clips if x["from"] < b and a < x["to"]]
        # Ngoài khoảng động vẫn phải giữ thế cuối của đoạn trước. Trước
        # nước đầu lấy khung mở màn, tuyệt đối không lấy thế cuối của nước sau.
        part["_left"] = [x for x in left if x["from"] < b and a < x["to"]]
        if left and (not part["_left"] or part["_left"][0]["from"] > a):
            prev = next((x for x in reversed(left) if x["to"] <= a), left[0])
            if prev not in part["_left"]:
                part["_left"].insert(0, prev)
        if engine.evals is not None:
            part["_panel"] = (engine.evals, engine.nodes, engine.last, engine.over)
            for c in reversed(scenes):
                if c["kind"] in ("main", "pause"):
                    engine.last = min(c["ply"], len(engine.evals) - 1)
                    engine.over = c["kind"] == "main" and not legal(c["after"])
                    break
        yield part


def encode_part(task):
    import cv2

    from .studio import encode, image_size

    cv2.setNumThreads(1)  # mỗi tiến trình một phần phim, không giành lõi của nhau
    plan, raw, path, identity = task
    started = time.monotonic()
    size = image_size(plan)
    with tempfile.TemporaryDirectory(dir=path.parent) as d:
        tmp = Path(d) / "part.mp4"
        encode(plan, tmp, cg.Watermark(raw, *size))
        os.replace(tmp, path)
    return commit_part(path, identity, plan["frames"], size, wall_s=round(time.monotonic() - started, 3))


def run_pool(fn, tasks, jobs):
    if not tasks:
        return []
    if jobs == 1 or len(tasks) == 1:
        return [fn(t) for t in tasks]
    with ProcessPoolExecutor(min(len(tasks), jobs), mp_context=multiprocessing.get_context("spawn")) as pool:
        return list(pool.map(fn, tasks))


def encode_v5(plan, output, raw, work, jobs=None, size=360, pool=None):
    if not raw:
        raise ValueError("Thiếu XQW1")
    count = workers(jobs)
    with locked(work):
        version = visual_key(raw)
        parts, pending = [], []
        for part in render_parts(plan, size):
            start = part["scenes"][0]["from_frame"] if part["scenes"] else 0
            path = work / f"{start:07d}.mp4"
            identity = key(version, part)
            if not hit(path, identity, part["frames"]):
                pending.append((part, raw, path, identity))
            parts.append((path, part["frames"]))
        stats = list(pool.map(encode_part, pending)) if pool else run_pool(encode_part, pending, count)
        if join(parts, output) != plan["frames"]:
            raise ValueError("Thiếu khung sau ghép")
        return dict(jobs=min(count, len(pending)), parts=len(parts), rendered=len(stats),
                    reused=len(parts) - len(stats), worker_s=round(sum(s["wall_s"] for s in stats), 3))
