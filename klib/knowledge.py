"""Chỉ ghi từ nguồn tự tạo có biên bản đã duyệt kỹ thuật. Mọi gợi ý đều tư vấn."""

import json
from functools import lru_cache
from engine import START, step, legal, ff, V, up
from . import OUT, digest, save
from .uci import key, NET_HASH
from .store import library, put, check, backup
from .profiles import profiles
from .audit import require, audit
from .referee import poskey
from .tablebase import probe


def js(v):
    return json.dumps(v, ensure_ascii=False)


def change(db, op, proof):
    # Dữ liệu đầu vào đã được audit tại add_match. Xác minh lại chuỗi nước.
    require(proof and all(p["token"] and p["move"] == p["bestmove"] for p in proof), "Thiếu căn cứ")
    f = START
    for x in proof:
        require(f == x["before"], "Khai cuộc sai thế")
        f = step(f, x["move"])
    line = " ".join(p["move"] for p in proof)
    prev = db.execute(
        "SELECT id,moves FROM book_versions WHERE opening=? AND active=1", (op,)
    ).fetchone()
    if prev and prev[1] == line:
        return prev[0]
    db.execute("UPDATE book_versions SET active=0 WHERE opening=?", (op,))
    return db.execute(
        "INSERT INTO book_versions(opening,parent,moves,proof) VALUES (?,?,?,?)",
        (op, prev[0] if prev else None, line, js(proof)),
    ).lastrowid


def rollback(db, op):
    row = db.execute(
        "SELECT parent FROM book_versions WHERE opening=? AND active=1", (op,)
    ).fetchone()
    if not row or row[0] is None:
        raise ValueError("Đã ở gốc")
    db.execute("UPDATE book_versions SET active=0 WHERE opening=?", (op,))
    require(
        db.execute(
            "UPDATE book_versions SET active=1 WHERE opening=? AND id=?", (op, row[0])
        ).rowcount
        == 1,
        "Không có phiên bản cha",
    )
    return row[0]


@lru_cache(maxsize=16)
def opening_index(versions):
    # Khóa cả phiên bản và chuỗi để rollback hoặc đổi kho không trả gợi ý cũ.
    index = {}
    for version, line in versions:
        f = START
        moves = line.split()
        for i, m in enumerate(moves):
            index.setdefault(poskey(f), []).append((version, m, tuple(moves[:i])))
            f = step(f, m)
    return index


def hints(db, fen, history, player, table=None, *, book_only=False):
    out = []
    opts = set(legal(fen))
    versions = tuple(db.execute("SELECT id,moves FROM book_versions WHERE active=1 ORDER BY id"))
    for version, m, prefix in opening_index(versions).get(poskey(fen), ()):
        if m in opts:
            out.append(
                dict(
                    source="opening", version=version, move=m, same_history=prefix == tuple(history)
                )
            )
    if book_only:
        return out
    for m, n in db.execute(
        "SELECT q.move,COUNT(*) FROM plies p JOIN plies q ON p.game=q.game AND q.id=p.id+1 WHERE p.position=? GROUP BY q.move",
        (key(fen.split()[:2]),),
    ):
        if m in opts:
            out.append(dict(source="history", move=m, count=n))
    for label, proof in db.execute("SELECT label,proof FROM tactics WHERE fen=?", (fen,)):
        m = json.loads(proof)["bestmove"]
        if m in opts:
            out.append(dict(source="tactic", move=m, label=label))
    if table:
        tb = probe(table, fen, history)
        if tb and tb["move"] in opts:
            out.append(dict(source="tablebase", **tb))
    prof = db.execute("SELECT config FROM profiles WHERE name=?", (player,)).fetchone()
    if prof:
        p = json.loads(prof[0])
        for row in out:
            row["profile"] = p["id"]
            row["style_enabled"] = False
    return out


def init_profiles(db):
    for p in profiles():
        require(set(p["opening_candidates"]) <= set(legal(START)), p["name"])
        db.execute("INSERT OR IGNORE INTO profiles VALUES (?,?,?)", (p["id"], p["name"], js(p)))


def add_match(db, folder):
    game = audit(folder)
    if not game["rankable"] or any(e["network"] != NET_HASH for e in game["engines"]):
        raise PermissionError("Kết quả hoặc mạng chưa được duyệt")
    seal = digest(folder / "seal.json")
    if db.execute("SELECT 1 FROM matches WHERE seal=?", (seal,)).fetchone():
        return
    rows = game["rows"]
    gid = put(
        db,
        "local",
        [x["move"] for x in rows],
        game["start"],
        dict(Red=game["players"][0], Black=game["players"][1], Result=game["result"]),
        "AI đấu AI",
    )
    ids = [
        db.execute("SELECT id FROM profiles WHERE name=?", (name,)).fetchone()[0]
        for name in game["players"]
    ]
    db.execute("INSERT INTO matches VALUES (?,?,?,?,?)", (gid, *ids, game["result"], seal))
    db.execute("INSERT INTO rulings VALUES (?,?,1)", (seal, game["reason"]))
    for side, id_ in zip("wb", ids):
        db.execute(
            "INSERT INTO learning(seal,profile,insight) VALUES(?,?,?)",
            (
                seal,
                id_,
                js(
                    dict(
                        checks=[r["ply"] for r in rows if r["check"] and r["side"] == side],
                        result=game["result"],
                    )
                ),
            ),
        )
    proof = []
    for r in rows:
        s = r["search"]
        uid = key([seal, r["ply"]])
        db.execute(
            "INSERT INTO searches VALUES(?,?,?,?,?)", (uid, gid, r["ply"], s["bestmove"], js(s))
        )
        for v in s["pv"]:
            db.execute(
                "INSERT INTO variations VALUES(?,?,?)", (uid, v["multipv"], " ".join(v["line"]))
            )
        if r["ply"] <= 16:
            proof.append(
                dict(
                    token=s["cache_key"],
                    before=r["before"],
                    move=r["move"],
                    bestmove=s["bestmove"],
                    seal=seal,
                )
            )
    if game["start"] == START and len(proof) == 16:
        op = db.execute("INSERT INTO openings(name) VALUES(?)", ("Tự đấu " + gid[:10],)).lastrowid
        v1 = change(db, op, proof[:8])
        change(db, op, proof)
        require(rollback(db, op) == v1, "Phục hồi phiên bản")
        change(db, op, proof)
        for i in ids:
            db.execute("INSERT INTO repertoires VALUES(?,?,1)", (i, op))
    if folder == OUT / "rapid/first" and (OUT / "PV01.json").exists():
        from .story import episode

        plan = episode()
        require(
            json.loads(js(plan)) == json.loads((OUT / "PV01.json").read_text())
            and plan["source"] == str(folder.relative_to(OUT)),
            "Kịch bản lệch",
        )
        for c in plan["scenes"]:
            if c["text"]:
                db.execute(
                    "INSERT INTO commentary VALUES(?,?,?,?)", (gid, c["ply"], js(c), "local")
                )
            if c["kind"] == "return":
                n = c["ply"] + 1
                sr = json.loads((OUT / "first-deep" / f"{n:03}.json").read_text())
                db.execute(
                    "INSERT INTO tactics(fen,label,proof,source) VALUES(?,?,?,?)",
                    (
                        c["before"],
                        rows[n - 1]["move"]
                        + " • "
                        + (
                            "chiếu"
                            if rows[n - 1]["check"]
                            else "ăn quân"
                            if rows[n - 1]["capture"]
                            else "đi quân"
                        ),
                        js(sr),
                        "local",
                    ),
                )
    return gid


def build(dest, names):
    if dest.exists():
        raise FileExistsError(dest)
    with library(dest) as db:
        init_profiles(db)
        for name in names:
            add_match(db, OUT / name)
        if (OUT / "krk.json").exists():
            tb = json.loads((OUT / "krk.json").read_text())
            for k, (d, m) in tb["wins"].items():
                f = k + " - - 0 1"
                if d in (1, 3, 5, 7):
                    db.execute(
                        "INSERT INTO endings(fen,label,proof,source) VALUES(?,?,?,?)",
                        (f, "KR-k", js(probe(tb, f)), "local"),
                    )
                    if d == 1 and ff.gives_check(V, f, [up(m)]):
                        db.execute(
                            "INSERT INTO mates(fen,label,proof,source) VALUES(?,?,?,?)",
                            (f, "Chiếu bí 1 lượt", js(probe(tb, f)), "local"),
                        )
        for r in json.loads((OUT / "cpu/measurements.json").read_text())["rows"]:
            if r["engine"] == "fairy":
                db.execute("INSERT INTO benchmarks(mode,metrics) VALUES(?,?)", ("fairy", js(r)))
        db.execute("INSERT INTO qa(stage,outcome) VALUES ('audit','PASS')")
        check(db)
        print(hints(db, START, [], "Xích Long"))
        backup(db, dest.with_suffix(".backup.sqlite"))
        counts = {
            x[0]: db.execute("SELECT COUNT(*) FROM " + x[0]).fetchone()[0]
            for x in db.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
        save(dest.with_suffix(".counts.json"), counts)
        print(counts)


if __name__ == "__main__":
    import sys

    build(OUT / "knowledge.sqlite", sys.argv[1:])
