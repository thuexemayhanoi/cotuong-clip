"""Lấy mẫu tài nguyên cgroup v2 và CPU của cây tiến trình dựng, không ghi tham số lệnh."""
import argparse
import collections
import json
import os
from pathlib import Path
import time

CG = Path("/sys/fs/cgroup")
TICKS = os.sysconf("SC_CLK_TCK")


def cgroup():
    cpu = dict(line.split() for line in (CG / "cpu.stat").read_text().splitlines())
    mem = dict(line.split() for line in (CG / "memory.stat").read_text().splitlines())
    block = collections.Counter()
    for line in (CG / "io.stat").read_text().splitlines():
        for pair in line.split()[1:]:
            k, v = pair.split("=")
            if k in ("rbytes", "wbytes"):
                block[k] += int(v)
    return dict(cpu_s=int(cpu["usage_usec"]) / 1e6, throttled=int(cpu["nr_throttled"]),
                anon=int(mem["anon"]), file=int(mem["file"]), **block)


def tasks(pid):
    tree = collections.defaultdict(list)
    stats = {}
    for path in Path("/proc").glob("[0-9]*/stat"):
        try:
            head, t = path.read_text().rsplit(")", 1)
        except (OSError, UnicodeError):
            continue
        v = t.split()
        if v[0] == "Z":
            continue
        n = int(path.parent.name)
        tree[int(v[1])].append(n)
        # Linux proc_pid_stat, các trường utime, stime và starttime.
        stats[n] = (head.partition("(")[2], int(v[19]), int(v[11]) + int(v[12]))
    queue = [pid] if pid in stats else []
    for p in queue:
        queue.extend(tree[p])
    return {p: stats[p] for p in queue}


def monitor(pid, seconds):
    previous = {}
    while current := tasks(pid):
        elapsed = collections.Counter()
        for n, (name, opened, ticks) in current.items():
            old = previous.get(n)
            if old and old[1] == opened:
                elapsed[name] += (ticks - old[2]) / TICKS
        print(json.dumps(dict(t=time.time(), group=cgroup(), cpu=elapsed)), flush=True)
        previous = current
        time.sleep(seconds)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pid", type=int)
    parser.add_argument("--interval", type=float, default=5)
    args = parser.parse_args()
    if args.interval <= 0:
        parser.error("Khoảng đo phải dương")
    monitor(args.pid, args.interval)
