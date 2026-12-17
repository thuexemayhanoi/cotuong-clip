"""WXF 2018 • không tự xử thắng khi còn nghi vấn về đuổi quân."""

from engine import legal, step, V, ff


def poskey(f):
    return " ".join(f.split()[:2])


def root(fen, capture):
    after = step(fen, capture)
    return [x for x in legal(after) if x[2:] == capture[2:]]


def chase(attacker, victim, protected, crossed=True, pinned=False, blocked=False):
    if attacker in "kp" or (victim == "p" and not crossed):
        return "allowed"
    if attacker == victim:
        return "change" if pinned or (victim == "n" and blocked) else "allowed"
    if victim == "r" and attacker in "nc":
        return "change"
    if protected:
        return "allowed"
    return "change"


def repetition(rows):
    last = poskey(rows[-1]["after"])
    found = [i for i, r in enumerate(rows) if poskey(r["before"]) == last]
    if len(found) < 2:
        return None
    loop = rows[found[-2] :]
    checkers = [side for side in "wb" if all(r["check"] for r in loop if r["side"] == side)]
    if len(checkers) == 2:
        return ("1/2-1/2", "WXF 20.1 hai bên chiếu dai")
    if checkers:
        return ("*", "WXF 19.8 / 20.1 cần đổi nước " + checkers[0])
    if len(found) == 2:
        # Ba lần cùng bố trí và bên đi. Chỉ cảnh báo khi theo cùng một quân
        # suốt chuỗi. Không suy ra thua trước khi trọng tài xác nhận nghĩa vụ.
        from .rules import explain

        suspects = explain(rows)["chase_targets"]
        if suspects:
            return ("*", "WXF 20.3–7 cần xét đuổi " + ",".join(sorted(suspects)))
    if len(found) >= 3:
        return ("*", "WXF 3.2B / 19–20 cần xét chuỗi đuổi")
    return None


def finish(fen, rows):
    if not legal(fen):
        return ("0-1" if fen.split()[1] == "w" else "1-0", "WXF 3.1A hết nước")
    if not rows:
        return None
    cycle = repetition(rows)
    if cycle:
        return cycle
    # 3.2D, 8. Một nước mỗi bên là hai lượt. Chỉ tính tối đa 10 lần chiếu cho mỗi bên.
    checks = dict(w=0, b=0)
    count = 0
    for r in reversed(rows):
        if r["capture"]:
            break
        if r["check"]:
            checks[r["side"]] += 1
            if checks[r["side"]] > 10:
                continue
        count += 1
    if count >= 100:
        return ("1/2-1/2", "WXF 3.2D / 8 đếm tự nhiên")
    if all(ff.has_insufficient_material(V, fen, [])):
        return ("1/2-1/2", "WXF 3.2A thiếu quân")
