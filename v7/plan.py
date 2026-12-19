"""Trích đúng thế từ đầu kỳ phổ. Không nối hai trích đoạn thành một ván."""

import json
import sys
import wave
from functools import lru_cache
from pathlib import Path

from engine import START, V, board, ff, up
from klib import namegate, save
from klib.speech import voice_file
from klib.studio import FPS, HIT, subtitles
from v6.episode import World, build

ROOT = Path(__file__).parent
OUT = Path("cache/v7")


@lru_cache(None)
def game(code):
    record = json.loads(Path(f"klib/records/{code}.json").read_text())
    world, fen, scenes = World.start(), START, []
    for ply, move in enumerate(record["moves"], 1):
        world.apply(fen, move)
        after = ff.get_fen(V, fen, [up(move)])
        if not world.matches(after):
            raise ValueError((code, ply))
        scenes.append(
            {
                "move": move,
                "before": fen,
                "after": after,
                "kind": "main",
                "ply": ply,
                "check": ff.gives_check(V, fen, [up(move)]),
                "capture": board(fen).get(move[2:]),
                "marks": [],
                "code": code,
            }
        )
        fen = after
    return record, scenes


def script(name):
    lines = (ROOT / f"{name}.txt").read_text().splitlines()
    if name == "ld01":
        return [("LD01", i, s) for i, s in enumerate(lines, 1)]
    return [(code, int(ply), s) for code, ply, s in (line.split(" ", 2) for line in lines)]


def prepare(name, timed=False):
    dest = OUT / name
    dest.mkdir(parents=True, exist_ok=True)
    scenes, events, f = [], [], 0
    for code, ply, text in script(name):
        record, history = game(code)
        s = dict(history[ply - 1], text=text)
        samples = 0
        if timed:
            with wave.open(str(voice_file(text))) as w:
                samples = w.getnframes()
        n = max(180 if s["capture"] else 144, (samples + 1599) // 1600 + 36)
        s.update(from_frame=f, hit_frame=f + HIT, to_frame=f + n, speech_frame=f + 6)
        # Phát lại tiền tố để đối chiếu FEN và định danh cả quân ngòi.
        prefix = [
            dict(
                row,
                from_frame=f - (ply - i) * 60,
                to_frame=f - (ply - i - 1) * 60,
                hit_frame=f - (ply - i) * 60 + HIT,
            )
            for i, row in enumerate(history[: ply - 1])
        ]
        timeline = {"scenes": prefix + [s], "players": [record[k]["name"] for k in ("red", "black")]}
        ep = build(code, f, f + n, timeline=timeline, width=560, height=912)
        (e,) = ep["events"]
        e.update(frames=n, code=code, scene=len(scenes))
        if name == "reel" and not e["victim"]:
            raise ValueError(e)
        if name == "reel":
            save(dest / f"{e['type']}.json", dict(ep, focusMove=True, shadows=False, lods=False))
        events.append(e)
        scenes.append(s)
        f += n
    plan = {"fps": FPS, "frames": f, "scenes": scenes, "events": events}
    save(dest / "plan.json", plan)
    print(name, namegate.pre(dest / "plan.json"), f / FPS)
    (dest / "plan.srt").write_text(subtitles(scenes))


if __name__ == "__main__":
    for title in ["reel", "ld01"]:
        prepare(title, "--timed" in sys.argv)
