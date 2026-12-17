"""Bằng chứng xét chuỗi theo WXF 19–20. Bảo toàn biên bản đã niêm phong."""

from engine import board, legal
from .referee import root, chase, poskey


def opposite(f):
    fields = f.split()
    fields[1] = "b" if fields[1] == "w" else "w"
    return " ".join(fields)


def threats(fen, ids):
    g = board(fen)
    targets = {}
    for m in legal(fen):
        a, b = m[:2], m[2:]
        if b not in g or g[b].lower() == "k":
            continue
        targets[ids[a], ids[b]] = m
    return targets


def explain(rows):
    if not rows:
        return None
    indices = [i for i, r in enumerate(rows) if poskey(r["before"]) == poskey(rows[-1]["after"])]
    if len(indices) < 2:
        return None
    loop = rows[indices[-2] :]
    ids = {sq: p + sq for sq, p in board(loop[0]["before"]).items()}
    events = []
    for j, r in enumerate(loop):
        m = r["move"]
        attacked = []
        before = threats(r["before"], ids)
        ids[m[2:]] = ids.pop(m[:2])
        if not r["check"]:
            pos = opposite(r["after"])
            g = board(pos)
            next_moves = legal(r["after"])
            for pair, cap in threats(pos, ids).items():
                if pair in before:
                    continue
                a, b = cap[:2], cap[2:]
                victim = g[b].lower()
                crossed = (int(b[1]) >= 5) == g[b].isupper()
                blocked = False
                if victim == "n":
                    x, y = ord(b[0]), int(b[1])
                    leg = (
                        chr((x + ord(a[0])) // 2) + str(y)
                        if abs(x - ord(a[0])) == 2
                        else b[0] + str((y + int(a[1])) // 2)
                    )
                    blocked = leg in g
                replies = root(pos, cap)
                decision = chase(
                    g[a].lower(), victim, bool(replies), crossed, b + a not in next_moves, blocked
                )
                attacked.append(
                    dict(
                        attacker=pair[0], target=pair[1], capture=cap, roots=replies, rule=decision
                    )
                )
        events.append(dict(ply=r["ply"], side=r["side"], check=r["check"], threats=attacked))
    advice = {}
    chase_targets = {}
    for side in "wb":
        own = [e for e in events if e["side"] == side]
        targets = [{x["target"] for x in e["threats"] if x["rule"] == "change"} for e in own]
        same = set.intersection(*targets) if targets else set()
        if own and all(e["check"] for e in own):
            advice[side] = "WXF 20.1 • đổi nước chiếu"
        elif same:
            chase_targets[side] = sorted(same)
            advice[side] = "WXF 20.3–7 • xem xét nghĩa vụ đổi nước đuổi " + ",".join(sorted(same))
        elif any(e["check"] for e in own):
            advice[side] = "WXF 20.2 • kiểm tra chiếu xen kẽ"
        else:
            advice[side] = "Xét lời giải đuổi, sát và đổi quân"
    return dict(
        review=True,
        visits=[i for i in indices] + [len(rows)],
        advice=advice,
        events=events,
        chase_targets=chase_targets,
    )


if __name__ == "__main__":
    import sys
    from pathlib import Path
    from .audit import audit
    from . import save

    path = Path(sys.argv[1])
    save(path / "review.json", explain(audit(path)["rows"]))
