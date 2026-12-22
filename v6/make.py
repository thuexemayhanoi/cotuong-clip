"""V6 lệnh tự động: Master Timeline V5 → tập 3D → dựng chiến trường song song → ghép UI + thủy vân → âm thanh → master.

    python -m v6.make TH01                         # trọn ván (mọi cảnh của timeline V5)
    python -m v6.make TH01 --from 5989 --to 8095   # một đoạn (khung hình V5)
    python -m v6.make TH01 --jobs 4 --no-watermark # bản nháp nội bộ

Điều kiện: đã có out/v5/<mã>.timeline.json và cache/v5/<mã>.wav (bản dựng V5 đã duyệt), copyright-owner.local.json.
Không tự đăng, không sản xuất hàng loạt: chỉ dựng tập được chỉ định.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
import subprocess
import time
from pathlib import Path

from . import episode
from klib import digest, namegate, save
from klib.brand_intro import offset
from klib.copyright_guard import load_owner
from klib.move_cue import landing_frame
from klib.studio import HIT, subtitles
from .render.render import render, NODE
from .compose import compose
from klib.render_cache import locked, key, write_json

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out/v6"


def make(code, f0=None, f1=None, jobs=None, watermark=True, tag=None):
    plan = ROOT / "out/v5" / f"{code}.json"
    timeline = plan.with_suffix(".timeline.json")
    namegate.pre(plan)
    namegate.pre(timeline)
    if watermark:
        load_owner()
    tl = json.loads(timeline.read_text())
    if (f0 or 0) < offset(tl):
        raise ValueError("Phim dài có INTRO KÊNH và GIÔNG ở đầu: trọn ván dựng bằng `klib.ldt final` hoặc `klib.studio`; "
                         f"v6.make chỉ dựng đoạn từ khung {offset(tl)}")
    f0 = 0 if f0 is None else f0
    f1 = tl["frames"] if f1 is None else f1
    OUT.mkdir(parents=True, exist_ok=True)
    name = tag or (f"{code}_full" if (f0 == 0 and f1 == tl["frames"]) else f"{code}_{f0}_{f1}")
    if not 0 <= f0 < f1 <= tl["frames"]:
        raise ValueError("Đoạn ngoài timeline V5")
    if Path(name).name != name or "." in name or not name:
        raise ValueError("Tên bản dựng không hợp lệ")
    with locked(ROOT / "cache/v6/make" / key(name)):
        return _make(code, name, f0, f1, jobs, watermark, tl)


def _make(code, name, f0, f1, jobs, watermark, tl):
    ep_path = OUT / f"{name}.ep.json"
    if any((OUT / f"{name}{ext}").exists() for ext in (".mp4", ".copyright.json")):
        raise FileExistsError(name)
    t0 = time.time()
    ep = episode.build(code, f0, f1, width=560, height=912)
    write_json(ep_path, ep)
    battle, bench = render(ep_path, jobs=jobs)
    if tl != json.loads((ROOT / "out/v5" / f"{code}.timeline.json").read_text()):
        raise ValueError("Timeline V5 thay đổi trong khi dựng 3D")
    res = compose(ep_path, watermark=watermark, jobs=jobs)
    res["bench"] = bench
    res["gates"] = gates(name, ep, tl)
    if not watermark:
        res["gates"]["deliverable"] = False
    res["total_s"] = round(time.time() - t0, 1)
    (OUT / f"{name}.make.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    if not res["gates"]["sync"]["pass"] or watermark and not res["gates"]["deliverable"]:
        raise ValueError(f"Cổng nghiệm thu không đạt {name}")
    return res


def check_sync(ep, probes):
    """Đối chiếu chính xác danh sách va chạm, gồm cả quân bị bắt."""
    expected = Counter()
    for event in ep["events"]:
        if event["kind"] == "move":
            for uid in (event["id"], event.get("victim")):
                if uid:
                    expected[uid, event["ply"], event["hit_frame"]] += 1
    actual = Counter((p["id"], p["ply"], p["hit_frame"]) for p in probes)
    offsets = [ep["f0"] + round((p["tImpact"] if p.get("tImpact") is not None else p["tArrive"])
                                 * ep["fps"]) - p["hit_frame"] for p in probes]
    error = max(map(abs, offsets), default=0)
    return {"events": len(probes), "expected": sum(expected.values()), "max_offset_frames": error,
            "pass": actual == expected and error <= 1}


def clip_timeline(tl, ep):
    """Mốc OCR và SRT tính theo đầu clip, kể cả hai cảnh bị cắt."""
    a, b = ep["f0"], ep["f1"]
    scenes = []
    for c in tl["scenes"]:
        if c["from_frame"] >= b or c["to_frame"] <= a:
            continue
        scene = dict(text=c["text"], kind=c["kind"], ply=c["ply"],
                     from_frame=max(a, c["from_frame"]) - a, to_frame=min(b, c["to_frame"]) - a)
        if c.get("move"):
            scene["move"] = c["move"]
            scene["hit_frame"] = max(a, landing_frame(c, HIT)) - a
        elif c.get("caption_frame") is not None:
            scene["caption_frame"] = max(a, c["caption_frame"]) - a
        scenes.append(scene)
    return dict(frames=b - a, scenes=scenes)


def gates(name, ep, tl):
    """Chỉ chấp nhận biên bản mới, kiểm đủ lớp và khớp đúng video niêm phong."""
    video = OUT / f"{name}.mp4"
    clip = clip_timeline(tl, ep)
    save(video.with_suffix(".timeline.json"), clip)
    video.with_suffix(".srt").write_text(subtitles(clip["scenes"]))
    probe = OUT / f"{name}.probe.json"
    subprocess.run([NODE, str(ROOT / "v6/render/capture.mjs"), "probe", "--episode",
                    str(OUT / f"{name}.ep.json"), "--out", str(probe)], check=True, cwd=ROOT)
    from .verify_composite import verify

    if ep != json.loads(video.with_suffix(".ep.json").read_text()):
        raise ValueError("Tập thay đổi trong lúc kiểm")
    qa = verify(video, probe)
    report = namegate.post(video)
    proof = video.with_suffix(".copyright.json")
    seal = json.loads(proof.read_text()) if proof.is_file() else {}
    sealed = (seal.get("sha256") == qa["sha256"] == digest(video)
              and seal.get("watermark") == "XQW1" and len(seal.get("frame_dhash", [])) == 12)
    return {"sync": qa["sync"], "media": qa, "namegate": report["status"],
            "deliverable": bool(qa["sync"]["pass"] and sealed and namegate.passed(video))}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("code")
    ap.add_argument("--from", dest="f0", type=int)
    ap.add_argument("--to", dest="f1", type=int)
    ap.add_argument("--jobs", type=int)
    ap.add_argument("--tag")
    ap.add_argument("--no-watermark", action="store_true")
    a = ap.parse_args()
    print(json.dumps(make(a.code, a.f0, a.f1, a.jobs, not a.no_watermark, a.tag), ensure_ascii=False, indent=1))
