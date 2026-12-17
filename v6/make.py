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
import os
import subprocess
import time
from pathlib import Path

from . import episode
from .render.render import render
from .compose import compose

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out/v6"


def make(code, f0=None, f1=None, jobs=4, watermark=True, tag=None):
    tl = json.loads((ROOT / "out/v5" / f"{code}.timeline.json").read_text())
    f0 = 0 if f0 is None else f0
    f1 = tl["frames"] if f1 is None else f1
    OUT.mkdir(parents=True, exist_ok=True)
    name = tag or (f"{code}_full" if (f0 == 0 and f1 == tl["frames"]) else f"{code}_{f0}_{f1}")
    ep_path = OUT / f"{name}.ep.json"
    t0 = time.time()
    ep = episode.build(code, f0, f1, width=560, height=912)
    ep_path.write_text(json.dumps(ep, ensure_ascii=False, indent=1))
    battle, bench = render(ep_path, jobs=jobs)
    res = compose(ep_path, watermark=watermark)
    res["bench"] = bench
    res["gates"] = gates(name, ep)
    res["total_s"] = round(time.time() - t0, 1)
    (OUT / f"{name}.make.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    return res


def gates(name, ep):
    """Kiểm tra bắt buộc sau dựng: đồng bộ 3D–2D (≤1 khung) và cổng tên MC trên bản giao."""
    env = dict(os.environ, PATH="/opt/node22/bin:" + os.environ.get("PATH", ""))
    probe = OUT / f"{name}.probe.json"
    subprocess.run(["node", str(ROOT / "v6/render/capture.mjs"), "probe", "--episode", str(OUT / f"{name}.ep.json"), "--out", str(probe)],
                   check=True, env=env, cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pr = json.loads(probe.read_text())
    offs = [ep["f0"] + round((p["tImpact"] if p.get("tImpact") is not None else p["tArrive"]) * ep["fps"]) - p["hit_frame"] for p in pr]
    sync = {"events": len(offs), "max_offset_frames": max(map(abs, offs)) if offs else 0}
    sync["pass"] = sync["max_offset_frames"] <= 1
    subprocess.run(["python3", "-m", "klib.namegate", "post", str(OUT / f"{name}.mp4")], check=False, cwd=ROOT,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ng = OUT / f"{name}.namegate.json"
    status = json.loads(ng.read_text()).get("status") if ng.exists() else "MISSING"
    return {"sync": sync, "namegate": status, "deliverable": sync["pass"] and status == "PASS"}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("code")
    ap.add_argument("--from", dest="f0", type=int)
    ap.add_argument("--to", dest="f1", type=int)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--tag")
    ap.add_argument("--no-watermark", action="store_true")
    a = ap.parse_args()
    print(json.dumps(make(a.code, a.f0, a.f1, a.jobs, not a.no_watermark, a.tag), ensure_ascii=False, indent=1))
