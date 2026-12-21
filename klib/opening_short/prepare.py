"""Kiểm nước đi và lập kế hoạch TTS trước khi dựng."""
import argparse
import json
from pathlib import Path

from engine import START, step, board, ff, V, up
from klib.namegate import pre

ROOT = Path('out/opening')
SRC = Path(__file__).with_name('plans.json')
SHORT = Path(__file__).with_name('matrix57.json')


def compile_plan(plan):
    p = dict(plan)
    f = p.get('fen', START)
    if ff.validate_fen(f, V) != 1:
        raise ValueError(f"FEN sai: {p['id']}")
    if p.get('series') == 'matrix57' and not 50 <= p['duration'] <= 55:
        raise ValueError(f"Thời lượng sai: {p['id']}")
    hist, scenes = [f], []
    for row in p['scenes']:
        action, tag, marks, text = row[:4]
        before, m = f, None
        if action.startswith('@'):
            f = hist[int(action[1:])]
        elif action not in ('', '?'):
            m = action
            f = step(before, m)  # Fairy-Stockfish kiểm hợp lệ; nước sai dừng hẳn.
            hist.append(f)
        check = bool(m and ff.gives_check(V, before, [up(m)]))
        if len(row) == 5 and check != row[4]:
            raise ValueError(f"Chú giải chiếu sai: {p['id']} {action}")
        scenes.append(dict(before=before, after=f, move=m,
                           kind='variation' if m else 'return' if action.startswith('@') else 'pause',
                           marks=marks.split(), text=text, label=tag,
                           capture=board(before).get(m[2:]) if m else None, check=check))
    p['scenes'] = scenes
    p['episode'] = p['id']
    return p


def prepare(episode=None):
    plans = json.loads(SRC.read_text()) if episode is None else json.loads(SHORT.read_text())
    if episode is not None:
        plans = [p for p in plans if p['id'] == episode]
        if len(plans) != 1:
            raise ValueError(f"Không có mã duy nhất: {episode}")
    ROOT.mkdir(parents=True, exist_ok=True)
    for plan in plans:
        p = compile_plan(plan)
        path = ROOT / (p['id'] + '.plan.json')
        path.write_text(json.dumps(p, ensure_ascii=False, indent=2) + '\n')
        print(p['id'], pre(path), sum(bool(c['move']) for c in p['scenes']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--episode', help='chỉ chuẩn bị một mã mới, không ghi ba pilot')
    prepare(parser.parse_args().episode)
