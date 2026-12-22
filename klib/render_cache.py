"""Đoạn H.264 độc lập, chỉ tái dùng sau khi đã giải mã và khớp SHA-256."""
from __future__ import annotations

import fcntl
import hashlib
import json
import os
import tempfile
from contextlib import contextmanager
from fractions import Fraction
from pathlib import Path

import av

from . import digest


def workers(requested=None, *, memory_mb=1400, cgroup=Path("/sys/fs/cgroup")):
    """Giới hạn bởi affinity, quota CPU và RAM cgroup v2, kể cả khi chỉ định jobs."""
    if requested is not None and requested < 1:
        raise ValueError("jobs phải dương")
    cpu = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 1
    limits = [cpu, requested or cpu]
    if (cgroup / "cpu.max").is_file():
        quota, period = (cgroup / "cpu.max").read_text().split()
        if quota != "max":
            limits.append(int(quota) // int(period))
    if (cgroup / "memory.max").is_file():
        ram = (cgroup / "memory.max").read_text().strip()
        if ram != "max":
            limits.append((int(ram) // 2**20 - 768) // memory_mb)
    return max(1, min(limits))


def key(*data):
    return hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()


@contextmanager
def locked(directory):
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def write_json(path, data):
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as tmp:
        json.dump(data, tmp, ensure_ascii=False, indent=1)
    os.replace(tmp.name, path)


def check_video(path, frames, size, fps=30, *, battle=False):
    with av.open(str(path)) as reader:
        stream = reader.streams.video[0]
        ctx = stream.codec_context
        ctx.thread_count = 1
        # MJPEG từ canvas mang full range. FFmpeg có thể báo yuvj420p cho
        # lớp chiến trường. Đầu ra ghép cuối vẫn bắt buộc yuv420p.
        formats = ("yuv420p", "yuvj420p") if battle else ("yuv420p",)
        if (len(reader.streams) != 1 or ctx.name != "h264" or (ctx.width, ctx.height) != tuple(size)
                or ctx.pix_fmt not in formats or stream.average_rate != fps):
            raise ValueError(f"Sai định dạng {path.name}")
        count = 0
        for frame in reader.decode(stream):
            if frame.is_corrupt or frame.pts is None or frame.pts * frame.time_base != Fraction(count, fps):
                raise ValueError(f"Khung hỏng hoặc sai PTS {path.name} {count}")
            count += 1
        if count != frames or not count:
            raise ValueError(f"Sai số khung {path.name} {count}/{frames}")


def hit(path, identity, frames):
    """Băm lại nội dung. Giải mã một lần trước khi lập biên bản, không tin tệp đánh dấu rỗng."""
    try:
        record = json.loads(path.with_suffix(".done").read_text())
        if (record["key"] == identity and record["frames"] == frames
                and record["sha256"] == digest(path)):
            return record
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return None


def commit_part(path, identity, frames, size, fps=30, *, battle=False, **stats):
    check_video(path, frames, size, fps, battle=battle)
    record = dict(stats, key=identity, frames=frames, sha256=digest(path))
    write_json(path.with_suffix(".done"), record)
    return record


def join(parts, output, fps=30):
    """Ghép bằng tick nguyên, tránh tích lũy sai số duration theo mili giây của MP4."""
    with tempfile.TemporaryDirectory(dir=output.parent) as work:
        tmp = Path(work) / "join.mp4"
        with av.open(str(tmp), "w") as out:
            base = 0
            delay = 0
            target = None
            for path, n in parts:
                with av.open(str(path)) as src:
                    stream = src.streams.video[0]
                    if target is None:
                        target = out.add_stream_from_template(stream)
                        params = stream.codec_context.extradata
                    elif params != stream.codec_context.extradata:
                        raise ValueError("Thông số H.264 khác nhau")
                    shift = Fraction(base, fps) / stream.time_base
                    if shift.denominator != 1:
                        raise ValueError("Time base không biểu diễn chính xác PTS")
                    count = 0
                    for pkt in src.demux(stream):
                        if not pkt.size:
                            continue
                        if pkt.pts is None or pkt.dts is None or (not count and not pkt.is_keyframe):
                            raise ValueError("Đoạn không giải mã độc lập")
                        pkt.pts += int(shift)
                        if not base and not count:
                            delay = pkt.dts * stream.time_base
                        # Đoạn cuối 1–2 khung có thể không dùng B-frame. Giữ trễ
                        # giải mã ban đầu để tránh lỗ DTS và sai avg_frame_rate.
                        dts = (Fraction(base + count, fps) + delay) / stream.time_base
                        if dts.denominator != 1 or dts > pkt.pts:
                            raise ValueError("Độ trễ B-frame không tương thích")
                        pkt.dts = int(dts)
                        pkt.stream = target
                        out.mux(pkt)
                        count += 1
                    if count != n:
                        raise ValueError(f"Thiếu gói H.264 {path}")
                    base += count
        if not base:
            raise ValueError("Không có đoạn")
        os.replace(tmp, output)
    return base
