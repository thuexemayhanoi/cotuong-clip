"""V6 Master Timeline → tập 3D cho trang three.js.

Nguồn sự thật duy nhất là dòng thời gian V5 (`out/v5/<mã>.timeline.json`): mỗi cảnh có from_frame, to_frame,
hit_frame, nước ICCS, FEN trước/sau, kind (main/variation/return), capture, check. Mô-đun này:
- gán mã định danh cố định cho 32 quân từ thế xuất phát và lần theo từng nước (kể cả nhánh biến);
- kiểm tra từng nước hợp lệ bằng pyffish và đối chiếu bàn cờ với FEN của cảnh (sai là dừng);
- sinh sự kiện cho biên đạo 3D (đi, ăn, chiếu, chiếu bí, qua sông, Pháo bắn qua ngòi, trở về ván chính);
- lập kế hoạch máy quay theo cảnh, không bao giờ cho thấy nước đi trước from_frame của cảnh đó.
Thời gian trong tập 3D tính từ khung đầu của đoạn (t = (frame - f0) / fps).
"""
from __future__ import annotations

import json
from pathlib import Path

from engine import START, board, legal

ROOT = Path(__file__).resolve().parent.parent
FPS = 30


def fen_board(fen):
    return board(fen)


def piece_side(p):
    return "r" if p.isupper() else "b"


def unit_type(p):
    return p.lower()   # k a b n r c p (pyffish xiangqi letters)


def start_ids():
    """Mã quân theo ô xuất phát: 'rc_b2' = Pháo Đỏ xuất phát ở b2."""
    return {sq: f"{piece_side(p)}{unit_type(p)}_{sq}" for sq, p in board(START).items()}


def file_rank(sq):
    return "abcdefghi".index(sq[0]), int(sq[1:])


def sq_of(f, r):
    return "abcdefghi"[f] + str(r)


def path_of(t, a, b):
    """Đường đi hiển thị: Mã đi một bước thẳng rồi một bước chéo; Tượng đi qua mắt tượng."""
    (fa, ra), (fb, rb) = file_rank(a), file_rank(b)
    df, dr = fb - fa, rb - ra
    if t == "n":
        leg = sq_of(fa, ra + (1 if dr > 0 else -1)) if abs(dr) == 2 else sq_of(fa + (1 if df > 0 else -1), ra)
        return [a, leg, b]
    if t == "b":
        return [a, sq_of(fa + df // 2, ra + dr // 2), b]
    return [a, b]


def screen_of(bd, a, b):
    """Quân ngòi của Pháo: quân duy nhất nằm giữa a và b trên cùng hàng/cột."""
    (fa, ra), (fb, rb) = file_rank(a), file_rank(b)
    between = []
    if fa == fb:
        step = 1 if rb > ra else -1
        between = [sq_of(fa, r) for r in range(ra + step, rb, step)]
    elif ra == rb:
        step = 1 if fb > fa else -1
        between = [sq_of(f, ra) for f in range(fa + step, fb, step)]
    occ = [s for s in between if s in bd]
    return occ[0] if len(occ) == 1 else None


def crosses_river(side, a, b):
    ra, rb = file_rank(a)[1], file_rank(b)[1]
    return (ra <= 4 < rb) if side == "r" else (ra >= 5 > rb)


class World:
    """Trạng thái 3D: ô → mã quân, cùng loại quân để đối chiếu FEN."""

    def __init__(self, ids, pieces):
        self.ids = dict(ids)        # sq -> id
        self.pieces = dict(pieces)  # sq -> FEN letter

    @classmethod
    def start(cls):
        return cls(start_ids(), board(START))

    def copy(self):
        return World(self.ids, self.pieces)

    def matches(self, fen):
        return self.pieces == fen_board(fen)

    def apply(self, fen, move):
        if move not in legal(fen):
            raise ValueError(f"nước không hợp lệ {move} ở {fen}")
        a, b = move[:2], move[2:]
        victim = self.ids.get(b)
        uid = self.ids.pop(a)
        p = self.pieces.pop(a)
        self.ids[b], self.pieces[b] = uid, p
        return uid, p, victim


def replay_main(scenes):
    """Các trạng thái dọc ván chính: list (fen_before_board, World trước nước) theo thứ tự cảnh main."""
    w = World.start()
    states = [w.copy()]
    for s in scenes:
        if s["kind"] == "main" and s.get("move"):
            if not w.matches(s["before"]):
                raise ValueError(f"lệch bàn cờ trước ply {s['ply']}")
            w.apply(s["before"], s["move"])
            states.append(w.copy())
    return states


def find_state(states, fen):
    target = fen_board(fen)
    for w in reversed(states):
        if w.pieces == target:
            return w.copy()
    raise ValueError("không tìm được thế ván chính tương ứng " + fen)


def is_mate(fen):
    return not legal(fen)


def build(code, f0, f1, *, width=576, height=928, theme="hanso", spawn=False, timeline=None):
    tl = timeline if timeline is not None else json.loads((ROOT / "out/v5" / f"{code}.timeline.json").read_text())
    scenes = tl["scenes"]
    main_states = replay_main(scenes)
    world = World.start()
    events, shots, segments = [], [], []
    in_variation = False
    for idx, s in enumerate(scenes):
        a, b = s["from_frame"], s["to_frame"]
        # thế đầu cảnh phải khớp FEN 'before'; nhánh biến/ trở về: dựng lại từ ván chính
        if not world.matches(s["before"]):
            world = find_state(main_states, s["before"])   # gốc nhánh biến hoặc trở về: luôn là một thế ván chính
        visible = b > f0 and a < f1
        ev = None
        if s.get("move"):
            before_ids = dict(world.ids)
            uid, p, victim = world.apply(s["before"], s["move"])
            if fen_board(s["after"]) != world.pieces:
                raise ValueError(f"cảnh {idx}: FEN sau nước không khớp")
            side, t = piece_side(p), unit_type(p)
            mv_from, mv_to = s["move"][:2], s["move"][2:]
            ev = {
                "kind": "move", "scene": idx, "ply": s["ply"], "id": uid, "type": t, "side": side,
                "from": mv_from, "to": mv_to, "path": path_of(t, mv_from, mv_to),
                "victim": victim, "check": bool(s.get("check")), "mate": bool(s.get("check")) and is_mate(s["after"]),
                "variation": s["kind"] == "variation", "river": t == "p" and crosses_river(side, mv_from, mv_to),
                "t0": (a - f0) / FPS, "tHit": ((s.get("hit_frame") or a + 16) - f0) / FPS, "t1": (b - f0) / FPS,
                "hit_frame": s.get("hit_frame"), "from_frame": a,
            }
            if t == "c" and victim:
                bd = fen_board(s["before"])
                scr = screen_of(bd, mv_from, mv_to)
                if not scr:
                    raise ValueError(f"cảnh {idx}: Pháo ăn quân mà không có đúng một ngòi")
                ev["screen"] = scr
                ev["screenId"] = before_ids[scr]
            if s["kind"] == "variation":
                in_variation = True
        if s["kind"] == "return":
            ev = {"kind": "restore", "scene": idx, "t0": (a - f0) / FPS, "t1": (b - f0) / FPS,
                  "positions": {uid: sq for sq, uid in world.ids.items()}}
            in_variation = False
        if visible:
            if ev:
                events.append(ev)
            segments.append({"scene": idx, "t0": (a - f0) / FPS, "t1": (b - f0) / FPS, "kind": s["kind"],
                             "ply": s["ply"], "move": s.get("move") or "", "variation": in_variation and s["kind"] == "variation"})
    # thế 3D ở khung đầu đoạn: cảnh đầu tiên chạm f0
    first = next(i for i, s in enumerate(scenes) if s["to_frame"] > f0)
    w0 = state_at(scenes, first)
    units = [{"id": uid, "type": unit_type(w0.pieces[sq]), "side": piece_side(w0.pieces[sq]), "square": sq}
             for sq, uid in sorted(w0.ids.items())]
    # quân đã mất trước đoạn vẫn được dựng (ẩn) để nhánh biến/ trở về có thể hiện lại
    every = {uid for uid in start_ids().values()}
    alive = {u["id"] for u in units}
    for uid in sorted(every - alive):
        side, t = uid[0], uid[1]
        units.append({"id": uid, "type": t, "side": side, "square": None})
    ep = {
        "code": code, "f0": f0, "f1": f1, "fps": FPS, "width": width, "height": height,
        "duration": (f1 - f0) / FPS, "theme": theme, "spawn": spawn,
        "units": units, "events": events, "segments": segments, "players": tl["players"],
    }
    ep["shots"] = plan_shots(ep)
    ep["replays"] = plan_replays(ep)
    return ep


def plan_replays(ep, speed=0.3):
    """Phát lại chậm pha Pháo bắn qua ngòi. Trên bàn 2D quân chạm 16 khung sau đầu cảnh, nên 3D phải nén
    pha ném và đường bay vào ~0,5 s để giữ đồng bộ. Ngay sau cú trúng, chiếu lại đoạn đó chậm ×0,3 (nước đã đi,
    không lộ nước sau). Chỉ đặt khi khoảng trống tới nước kế tiếp đủ dài."""
    out = []
    moves = sorted((e for e in ep["events"] if e["kind"] == "move"), key=lambda e: e["t0"])
    for i, e in enumerate(moves):
        if e["type"] != "c" or not e.get("victim"):
            continue
        s0, s1 = e["t0"] + 0.001, e["tHit"] + 0.45
        r0 = e["tHit"] + 2.4
        r1 = r0 + (s1 - s0) / speed
        nxt = min((m["t0"] for m in moves[i + 1:]), default=ep["duration"])
        if r1 + 0.3 <= nxt and r1 <= ep["duration"] - 0.5:
            out.append({"t0": round(r0, 4), "t1": round(r1, 4), "s0": round(s0, 4), "s1": round(s1, 4), "id": e["id"], "ply": e["ply"]})
    return out


def state_at(scenes, idx):
    """World ở đầu cảnh idx (theo FEN 'before' của cảnh), dò lại từ đầu ván với cả nhánh biến."""
    main_states = replay_main(scenes)
    world = World.start()
    for s in scenes[:idx]:
        if not world.matches(s["before"]):
            world = find_state(main_states, s["before"])
        if s.get("move"):
            world.apply(s["before"], s["move"])
    if not world.matches(scenes[idx]["before"]):
        world = find_state(main_states, scenes[idx]["before"])
    return world


# ---------------------------------------------------------------- camera plan
MIN_SHOT = 1.1


def plan_shots(ep):
    """Kế hoạch máy quay theo cảnh. Không cảnh quay nào bắt đầu trước from_frame của nước nó cho thấy."""
    shots = []
    moves = {e["scene"]: e for e in ep["events"] if e["kind"] == "move"}
    restores = {e["scene"]: e for e in ep["events"] if e["kind"] == "restore"}
    last = None   # last move event shown
    dur = ep["duration"]

    def add(t0, t1, shot, **params):
        t0, t1 = max(0.0, t0), min(dur, t1)
        if t1 - t0 < 0.05:
            return
        if shots and t0 - shots[-1]["t1"] > 1e-6:          # no gaps: stretch the previous shot
            shots[-1]["t1"] = t0
        shots.append({"t0": round(t0, 4), "t1": round(t1, 4), "shot": shot, "params": params})

    for k, sgm in enumerate(ep["segments"]):
        a, b = sgm["t0"], sgm["t1"]
        e = moves.get(sgm["scene"])
        flip = bool(k % 2)
        if e:
            tH = e["tHit"]
            if e["type"] == "c" and e.get("victim"):
                add(a, tH + 0.55, "cannon", id=e["id"], **{"from": e["from"], "to": e["to"], "screen": e["screen"]})
                add(tH + 0.55, tH + 2.4, "impact", id=e["id"], victim=e["victim"], to=e["to"], flip=flip)
                rest = tH + 2.4
            elif e.get("victim"):
                add(a, tH - 0.12, "track", id=e["id"], **{"from": e["from"], "to": e["to"]}, flip=flip)
                add(tH - 0.12, tH + 2.0, "impact", id=e["id"], victim=e["victim"], to=e["to"], flip=flip)
                rest = tH + 2.0
            elif e.get("river"):
                add(a, tH + 1.6, "river", id=e["id"], flip=flip)
                rest = tH + 1.6
            else:
                add(a, tH + 0.7, "track", id=e["id"], **{"from": e["from"], "to": e["to"]}, flip=flip)
                rest = tH + 0.7
            if e.get("check"):
                king = next(u["id"] for u in ep["units"] if u["type"] == "k" and u["side"] != e["side"])
                add(rest, b, "dolly", id=king, d0=3.6, d1=1.8, yaw=0.35)
            elif b - rest >= MIN_SHOT:
                kind = ("low", "orbit", "close", "ots")[sgm["scene"] % 4]
                if kind == "orbit":
                    add(rest, b, "orbit", id=e["id"], a0=0.3 if flip else -0.3, a1=1.2 if flip else -1.2, r=2.7, h=1.6)
                elif kind == "ots":
                    king = next(u["id"] for u in ep["units"] if u["type"] == "k" and u["side"] != e["side"])
                    add(rest, b, "ots", id=e["id"], look=king, flip=flip)
                else:
                    add(rest, b, kind, id=e["id"], yaw=0.5 if flip else -0.5)
            else:
                shots[-1]["t1"] = round(min(dur, b), 4)
            last = e
        elif sgm["scene"] in restores:
            add(a, b, "establish", side="r", a0=-0.12, a1=0.12)
        else:
            # commentary between moves: wide field or a slow orbit on the last mover, alternating
            if last and (b - a) < 6.0 and sgm["scene"] % 2 == 0:
                add(a, b, "orbit", id=last["id"], a0=-0.6, a1=0.5, r=3.0, h=1.9)
            elif last and sgm["scene"] % 3 == 1:
                add(a, b, "low", id=last["id"], yaw=0.6 if flip else -0.6)
            else:
                add(a, b, "establish", side="r" if sgm["scene"] % 2 == 0 else "b")
    if shots:
        shots[-1]["t1"] = dur
    return shots


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("code")
    ap.add_argument("f0", type=int)
    ap.add_argument("f1", type=int)
    ap.add_argument("--out")
    a = ap.parse_args()
    ep = build(a.code, a.f0, a.f1)
    text = json.dumps(ep, ensure_ascii=False, indent=1)
    if a.out:
        Path(a.out).write_text(text)
    print(len(ep["units"]), "units", len(ep["events"]), "events", len(ep["segments"]), "segments", ep["duration"], "s")
