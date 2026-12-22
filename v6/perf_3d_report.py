"""Tổng hợp phép đo hai backend từ JSONL từng khung, cgroup v2 và các biên bản QA."""
import json
import statistics

from klib import digest, save
from klib.audit import require
from klib.namegate import passed
from klib.render_cache import check_video
from .compare_cpu import similarity, aac_digest
from .perf_report import ROOT, EVIDENCE, read


def load_lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def profile(samples, start, end):
    span = [x for x in samples if start <= x["t"] <= end]
    if len(span) < 2:
        return None
    lo, hi = span[0], span[-1]
    elapsed = hi["t"] - lo["t"]
    changes = {k: hi["group"][k] - lo["group"][k] for k in ("cpu_s", "throttled", "rbytes", "wbytes")}
    return dict(wall_s=round(elapsed, 2), average_cores=round(changes["cpu_s"] / elapsed, 3),
                peak_anon_mib=round(max(t["group"]["anon"] for t in span) / 2**20, 1),
                cpu_by_process_s={k: round(sum(r["cpu"].get(k, 0) for r in span[1:]), 2)
                                  for k in ("chromium", "ffmpeg", "python", "MainThread", "Xvfb")},
                **changes)


def layer(label, seconds, samples):
    folder = ROOT / label
    src = folder / f"{seconds}.ep.json"
    ep = read(src)
    video = folder / f"{seconds}.battle.mp4"
    book = video.with_suffix(".bench.json")
    bench = read(book if label == "base" else folder / f"{seconds}.cold.json")
    total = bench["frames"]
    require(total == int(seconds) * 30 == ep["f1"] - ep["f0"], "Sai độ dài")
    check_video(video, total, [ep["width"], ep["height"]], battle=True)
    rows = []
    work = folder / f"{seconds}.segs"
    for log in sorted(work.glob("*.jsonl")):
        rows.extend(load_lines(log))
    require([r["f"] for r in rows] == list(range(total)), "Thiếu thống kê khung")
    bench.update(episode_sha256=digest(src), size=[ep["width"], ep["height"]],
                 peak_triangles=max(r["triangles"] for r in rows),
                 median_ms=statistics.median(r["ms"] for r in rows),
                 p95_ms=statistics.quantiles([r["ms"] for r in rows], n=100)[94])
    if label == "base":
        bench.pop("triangles", None)  # CP13 lấy số tam giác từ setup trước khi vẽ
        bench.update(sha256=digest(video), backend="SwiftShader")
        require(all(read(p)["frames"] > 0 for p in work.glob("*.done")), "Đoạn nền rỗng")
        end = book.stat().st_mtime
    else:
        warm = read(book)
        require(bench["rendered"] == bench["segments"] == warm["reused"] and not warm["rendered"], "Sai cache")
        require(digest(video) == bench["sha256"] == warm["sha256"], "Sai SHA bản ghép lại")
        require("llvmpipe" in bench["backend"].lower() and bench["samples"] > 0, "Mesa/MSAA")
        bench["resume_s"] = warm["wall_s"]
        end = (folder / f"{seconds}.cold.json").stat().st_mtime
    bench["resources"] = profile(samples, end - bench["wall_s"], end)
    return video, rows, bench


def assembly(label, expected):
    folder = ROOT / label
    video = folder / "part.mp4"
    stats = read(folder / "measure.json")
    qa = read(video.with_suffix(".ui.qa.json"))
    gate = read(video.with_suffix(".namegate.json"))
    seal = read(video.with_suffix(".copyright.json"))
    require(digest(video) == stats["sha256"] == qa["sha256"] == seal["sha256"], "Sai SHA MP4")
    require(expected["sha256"] == stats["battle"] and digest(folder / "part.ep.json") ==
            expected["episode_sha256"], "Sai lớp 3D")
    require(stats["frames"] == 2250 and stats["sealed"] and seal["watermark"] == "XQW1"
            and len(seal["frame_dhash"]) == 12, "XQW1")
    require(abs(stats["lufs"] + 14) <= 0.5 and stats["peak"] <= -1, "Mức âm master")
    require(qa["sync"]["pass"] and passed(video), "Chưa qua cổng đồng bộ hoặc tên")
    stats.update(qa=qa, lufs=float(stats["lufs"]), peak=float(stats["peak"]), aac_sha256=aac_digest(video),
                 namegate={k: gate[k] for k in ("status", "layers", "seconds")})
    return video, stats


def report():
    samples = load_lines(ROOT / "cgroup3d.jsonl")
    result = dict(base="8511c8c", cpu_quota=4, memory_gib=16, fixture=True, measurements=[], layers={})

    def add(stage, case, a, b, note, comparable=True):
        result["measurements"].append(dict(case=case, stage=stage, frames=b["frames"],
            before_s=a["wall_s"], after_s=b["wall_s"], comparable=comparable,
            resume_s=b.get("resume_s"), sha256=b["sha256"], qa=note,
            ratio=round(a["wall_s"]/b["wall_s"], 4) if comparable else None))

    for seconds in ("15", "75"):
        first, x, a = layer("base", seconds, samples)
        last, y, b = layer("accel", seconds, samples)
        require(a["episode_sha256"] == b["episode_sha256"], "Đầu vào 3D khác")
        diff = {k: sum(p[k] != q[k] for p, q in zip(x, y, strict=True))
                for k in ("cam", "tWorld", "shot", "hidden", "triangles", "calls")}
        quality = similarity(first, last, a["frames"])
        result["layers"][seconds] = dict(before=a, after=b, quality=quality, different_frames=diff)
        add("Chiến trường 3D", seconds + " giây", a, b,
            f'SSIM {quality["ssim"]}, số khung khác camera {diff["cam"]}' +
            (", có tải đồng thời trên bản nền" if seconds == "15" else ""), seconds == "75")

    actual = result["layers"]["75"]
    one, a = assembly("assembleBefore", actual["before"])
    two, b = assembly("assembleAfter", actual["after"])
    require(a["aac_sha256"] == b["aac_sha256"], "AAC thay đổi")
    quality = similarity(one, two, a["frames"])
    result["composite"] = dict(before=a, after=b, quality=quality)
    add("Ghép V6 và niêm phong", "75 giây", a, b, f'SSIM {quality["ssim"]}, XQW1 thử, cùng AAC, MC và đồng bộ')
    add("3D và ghép V6", "75 giây",
        dict(a, wall_s=actual["before"]["wall_s"] + a["wall_s"]),
        dict(b, wall_s=actual["after"]["wall_s"] + b["wall_s"]),
        "Tổng hai bước, chưa tính hậu kiểm. Dấu XQW1 thử nghiệm")
    return result


if __name__ == "__main__":
    record = report()
    save(EVIDENCE / "P05.json", record)
    for row in record["measurements"]:
        print(row["stage"], row["case"], row["before_s"], row["after_s"], row["ratio"], row["qa"])
