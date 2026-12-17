"""Đọc XQF cổ điển v10 không mã hóa. Không lấy chú thích, không đọc file chưa duyệt."""

from pathlib import Path
import struct, json, collections
from engine import board, step
from . import CACHE, OUT, digest, save
from .store import canonical, put
from .sources import catalog
from .audit import require


def square(n):
    if not 0 <= n < 90:
        raise ValueError("Tọa độ XQF")
    return chr(97 + n // 10) + str(n % 10)


def fen_for(pieces, side):
    ranks = []
    for y in reversed(range(10)):
        rank = ""
        count = 0
        for x in range(9):
            p = pieces.get(square(10 * x + y))
            if p:
                rank += (str(count) if count else "") + p
                count = 0
            else:
                count += 1
        ranks.append(rank + (str(count) if count else ""))
    return "/".join(ranks) + " " + side + " - - 0 1"


def decode(data):
    if len(data) < 1040 or len(data) > 8 * 1024**2 or data[:3] != b"XQ\x0a":
        raise ValueError("Cần XQF v10 không mã hóa có nước đi")
    g = {}
    for p, n in zip("RNBAKABNRCCPPPPPrnbakabnrccppppp", data[16:48], strict=True):
        if n == 255:
            continue
        require(square(n) not in g, "Hai quân một ô")
        g[square(n)] = p
    offset = 1024

    def read():
        nonlocal offset
        require(offset + 8 <= len(data), "Thiếu nước")
        a, b, flags, _, size = struct.unpack_from("<BBBBI", data, offset)
        offset += 8 + size
        require(offset <= len(data), "Độ dài chú thích")
        return a, b, flags

    read()
    stack = [(None, [])]
    nodes = 0
    games = []
    while stack:
        f, prefix = stack.pop()
        a, b, flag = read()
        m = square(a - 24) + square(b - 32)
        if f is None:
            require(m[:2] in g, "Ô xuất phát trống")
            start = f = canonical(fen_for(g, "w" if g[m[:2]].isupper() else "b"))
        after = step(f, m)
        nodes += 1
        require(nodes <= 20000 and len(prefix) < 600 and len(games) < 2000, "Giới hạn cây")
        if flag & 15:
            stack.append((f, prefix))
        path = prefix + [m]
        if flag & 240:
            stack.append((after, path))
        else:
            games.append(path)
    require(offset == len(data), "Dư dữ liệu")
    return start, games


def approved_import(db, path, source, approved_sha):
    row = db.execute("SELECT status FROM sources WHERE id=?", (source,)).fetchone()
    if row != ("USE",) or source != "local":
        raise PermissionError("Chỉ nhận XQF tự tạo, có SHA đã duyệt")
    require(
        Path(path).stat().st_size <= 8 * 1024**2 and digest(path) == approved_sha, "Tệp thay đổi"
    )
    start, lines = decode(Path(path).read_bytes())
    with db:
        return [
            put(
                db,
                source,
                l,
                start,
                dict(SHA256=approved_sha),
                kind="main" if i == 0 else "variation",
            )
            for i, l in enumerate(lines)
        ]


def inventory():
    t = json.loads((CACHE / "corpus.json").read_text())
    require(
        not t["truncated"] and t["sha"] == "7a9a02f0b52f51511513267de7b9ff31dc05e0c2",
        "Sai cây nguồn",
    )
    groups = collections.Counter()
    result = []
    for src, name, url, status, scope, gid, group, author, sha, n in catalog():
        items = [
            i
            for i in t["tree"]
            if i["path"].startswith(name + "/") and i["path"].lower().endswith(".xqf")
        ]
        require(
            len(items) == n and any(i["path"] == name and i["sha"] == sha for i in t["tree"]), name
        )
        groups[group] += n
        result.extend(
            dict(source=src, path=i["path"], bytes=i["size"], blob=i["sha"], status=status)
            for i in items
        )
    save(OUT / "xqf-index.json", result)
    report = dict(
        groups_DRAFT=groups,
        discovered=len(result),
        distinct_blobs=len({r["blob"] for r in result}),
        bytes=sum(r["bytes"] for r in result),
        licensed=0,
        imported=0,
        qa=0,
        integrated=0,
    )
    save(OUT / "xqf-summary.json", report)
    print(report)


if __name__ == "__main__":
    inventory()
