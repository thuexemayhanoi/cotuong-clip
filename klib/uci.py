"""UCI thật, tìm kiếm theo lịch sử, ngân sách và đồng hồ monotonic."""

import json, time, re, os, select, subprocess, hashlib
from pathlib import Path
from engine import V, START, up, down, ff, legal
from . import CACHE, digest, save

NET = "xiangqi-c07e94a5c7cb.nnue"
NET_HASH = "c07e94a5c7cbeae443ed79a8fa412875d833a7f8e04333815e39729c59d52e11"
CLOCKS = {"classical": (3600, 30), "standard": (2400, 15), "rapid": (600, 5)}


def wire(s):
    if not re.fullmatch(r"[a-i](10|[1-9])[a-i](10|[1-9])", s):
        raise ValueError(s)
    return down(s)


PIKA = "Pikafish-Linux-x86-64-universal"
PIKA_SHA = "727828293830de8082a80b224bf47b32700c2d1a441908ea11b3c9197178c20c"
PIKA_NET = "7d13d73569a9b571ba0eb20cf1596247bc2a42738967e61afef6482b231e900e"


def iccs(m):
    if not re.fullmatch("[a-i][0-9][a-i][0-9]", m):
        raise ValueError(m)
    return m


def confirmation(info):
    if info["network"] == PIKA_NET:
        return "NNUE evaluation using pikafish.nnue ("
    if info["network"] == NET_HASH:
        return "NNUE evaluation using " + NET + " enabled"
    if info["network"] is None:
        return "classical evaluation enabled"
    raise ValueError("Mạng ngoài danh mục")


def parse(lines, pika=False):
    decode = iccs if pika else wire
    if not lines or not lines[-1].startswith("bestmove "):
        raise ValueError("Thiếu bestmove")
    best = decode(lines[-1].split()[1])
    variants = {}
    for l in lines:
        if " pv " not in l or " score " not in l:
            continue
        a = l.split()
        fields = {
            k: int(a[a.index(k) + 1])
            for k in ("depth", "seldepth", "multipv", "nodes", "time", "nps")
        }
        j = a.index("score")
        variants[fields["multipv"]] = dict(
            **fields,
            kind=a[j + 1],
            value=int(a[j + 2]),
            bound=next((k for k in ["upperbound", "lowerbound"] if k in a), None),
            line=[decode(x) for x in a[a.index("pv") + 1 :]],
        )
    if not variants:
        raise RuntimeError("UCI thiếu PV")
    return best, [variants[k] for k in sorted(variants)]


def key(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


class UCI:
    def __init__(self, log, threads=1, nnue=None, binary=None, *, kind="fairy", hash_mb=128):
        if kind not in ("fairy", "pika") or not 1 <= threads <= 4 or not 16 <= hash_mb <= 2048:
            raise ValueError("Tham số CPU")
        self.pika = kind == "pika"
        if self.pika:
            if (
                binary
                or nnue is False
                or digest(CACHE / PIKA) != PIKA_SHA
                or digest(CACHE / "pikafish.nnue") != PIKA_NET
            ):
                raise ValueError("Sai gói Pikafish")
            nnue = True
            binary = CACHE / PIKA
        if nnue is None:
            nnue = (CACHE / NET).is_file() and digest(CACHE / NET) == NET_HASH
        self.file = Path(log)
        self.out = self.file.open("xb")
        path = (binary or CACHE / "fs5").resolve()
        self.buf = b""
        self.p = subprocess.Popen(
            [str(path)], cwd=CACHE, stdin=-1, stdout=-1, stderr=subprocess.STDOUT, bufsize=0
        )
        try:
            self.send("uci")
            lines = self.read("uciok", 12)
            name = next(s[8:] for s in lines if s.startswith("id name "))
            opts = {s[12:].split(" type ")[0]: s for s in lines if s.startswith("option name ")}
            settings = {
                "UCI_Variant": "xiangqi",
                "Threads": threads,
                "Hash": hash_mb,
                "Ponder": "false",
                "Skill Level": 20,
                "UCI_LimitStrength": "false",
                "Move Overhead": 120,
                "Use NNUE": "true" if nnue else "false",
            }
            if self.pika:
                if name != "Pikafish 2026-09-06":
                    raise ValueError(name)
                for k in ("Skill Level", "UCI_LimitStrength", "Use NNUE", "UCI_Variant"):
                    del settings[k]
                settings["EvalFile"] = "pikafish.nnue"
            elif nnue:
                if digest(CACHE / NET) != NET_HASH:
                    raise ValueError("Sai SHA-256 NNUE")
                settings["EvalFile"] = NET
            if (
                not self.pika and "xiangqi" not in opts.get("UCI_Variant", "").split()
            ) or "MultiPV" not in opts:
                raise RuntimeError("Thiếu tùy chọn biến thể hoặc MultiPV")
            for k, v in settings.items():
                if k not in opts:
                    raise RuntimeError("Thiếu tùy chọn " + k)
                if k == "Skill Level":
                    v = settings[k] = int(opts[k].split(" max ")[1])
                self.set(k, v)
            self.info = dict(
                version=name,
                binary=digest(path),
                network=PIKA_NET if self.pika else NET_HASH if nnue else None,
                options=settings,
            )
            self.new()
        except BaseException:
            self.close()
            raise

    def send(self, text):
        if "\n" in text or "\r" in text:
            raise ValueError(text)
        self.out.write(("> " + text + "\n").encode())
        self.p.stdin.write((text + "\n").encode())

    def read(self, until, timeout):
        end = time.monotonic() + timeout
        result = []
        while True:
            if time.monotonic() > end:
                raise TimeoutError(until)
            if b"\n" not in self.buf:
                if not select.select([self.p.stdout], [], [], max(0, end - time.monotonic()))[0]:
                    raise TimeoutError(until)
                b = os.read(self.p.stdout.fileno(), 65536)
                if not b:
                    raise RuntimeError(("UCI đã dừng", result[-3:]))
                self.buf += b
                continue
            raw, self.buf = self.buf.split(b"\n", 1)
            self.out.write(raw + b"\n")
            s = raw.decode().strip()
            result.append(s)
            if s.startswith(("info string ERROR", "Unknown command", "No such option")):
                raise RuntimeError(s)
            if s.startswith(until):
                self.out.flush()
                return result

    def set(self, k, v):
        self.send(f"setoption name {k} value {v}")

    def new(self):
        self.send("ucinewgame")
        self.send("isready")
        self.read("readyok", 15)

    def search(
        self,
        history,
        *,
        start=START,
        nodes=None,
        clock=None,
        inc=0,
        multi=1,
        restrict=(),
        cache=False,
    ):
        hist = [up(iccs(m)) for m in history]
        if hist:
            ff.get_san_moves(V, start, hist)
        encode = iccs if self.pika else up
        fen = ff.get_fen(V, start, hist) if hist else start
        choices = legal(fen)
        if not choices or not set(restrict) <= set(choices) or not 1 <= multi <= 5:
            raise ValueError("Sai nước hoặc thế")
        multi = min(multi, len(restrict or choices))
        if clock is not None:
            if nodes or cache or restrict or multi != 1:
                raise ValueError("Đồng hồ đấu cần tìm toàn diện")
            budget = f"wtime {clock[0]} btime {clock[1]} winc {inc} binc {inc}"
            timeout = clock[0 if fen.split()[1] == "w" else 1] / 1000
        else:
            if type(nodes) != int or nodes < 1:
                raise ValueError(nodes)
            budget = f"nodes {nodes}"
            timeout = max(60, nodes / 10000)
        spec = dict(
            engine=self.info,
            start=start,
            fen=fen,
            history=history[:],
            budget=budget,
            multi=multi,
            restrict=list(restrict),
        )
        token = key(spec)
        loc = CACHE / "analysis" / f"{token}.json"
        if cache:
            if loc.exists():
                data = json.loads(loc.read_text())
                if key(data["spec"]) != token or data["bestmove"] not in choices:
                    raise ValueError("Cache sai")
                from .audit import search_proof

                if Path(data["log"]).exists():
                    search_proof(data, start, history, fen, Path(data["log"]).parent)
                    return data
            self.new()
        offset = self.out.tell()
        self.set("MultiPV", multi)
        self.send(
            "position fen " + start + (" moves " + " ".join(map(encode, history)) if hist else "")
        )
        self.send("isready")
        self.read("readyok", 10)
        t = time.monotonic()
        self.send(
            "go " + budget + (" searchmoves " + " ".join(map(encode, restrict)) if restrict else "")
        )
        lines = self.read("bestmove ", timeout)
        seconds = time.monotonic() - t
        if clock is not None and seconds >= timeout:
            raise TimeoutError("Hết giờ")
        if not any(confirmation(self.info) in l for l in lines):
            raise RuntimeError("Không xác minh được mạng trong lượt tìm")
        best, pv = parse(lines, self.pika)
        if best not in (restrict or choices):
            raise ValueError(best)
        for v in pv:
            ff.get_san_moves(V, fen, [up(m) for m in v["line"]])
        status = Path(f"/proc/{self.p.pid}/status").read_text()
        rss = int(re.search(r"VmHWM:\s*(\d+)", status)[1])
        final = max(pv, key=lambda x: x["nodes"])
        rec = dict(
            spec=spec,
            cache_key=token,
            bestmove=best,
            pv=pv,
            seconds=seconds,
            nodes=final["nodes"],
            engine_ms=final["time"],
            peak_kib=rss,
            log=str(self.file),
            offset=offset,
            end=self.out.tell(),
            pid=self.p.pid,
        )
        if cache:
            loc.parent.mkdir(parents=True, exist_ok=True)
            save(loc, rec)
        return rec

    def close(self):
        if self.p.poll() is None:
            try:
                self.send("quit")
                self.p.wait(timeout=2)
            except (BrokenPipeError, subprocess.TimeoutExpired):
                self.p.kill()
                self.p.wait()
        self.p.stdin.close()
        self.p.stdout.close()
        self.out.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
