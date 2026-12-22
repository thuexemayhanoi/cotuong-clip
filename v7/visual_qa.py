"""Cổng riêng cho khung giao chiến trái; không thay cổng QA MP4/âm thanh/XQW1."""
import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image

from .plan import OUT, game


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(folder, mode):
    plan = json.loads((folder / 'plan.json').read_text())
    results = []
    for s, e in zip(plan['scenes'], plan['events'], strict=True):
        source = game(e['code'])[1][e['ply'] - 1]
        for key in ('before', 'after', 'move', 'capture', 'check'):
            require(s[key] == source[key], (e['scene'], 'Kỳ phổ', key))
        require(s['move'] == e['from'] + e['to'], (e['scene'], 'ICCS'))
        directory = folder / f"{mode}-{e['scene']}"
        frames = json.loads((directory / 'frames.json').read_text())['frames']
        indices = [r['i'] for r in frames]
        hit = e['hit_frame'] - e['from_frame']
        require(indices == sorted(set(indices)), (e['scene'], 'Trùng hoặc lệch thứ tự khung'))
        if mode == 'full':
            require(indices == list(range(e['frames'])), (e['scene'], 'Thiếu khung'))
        require(all(r['detailed'] for r in frames), (e['scene'], 'Chưa bật cận cảnh'))
        main = [r for r in frames if r['age'] == 0 and not r['replay']]
        require(len(main) == 1 and main[0]['i'] == hit, (e['scene'], 'Lệch chạm'))
        if e['victim'] and e['frames'] >= 150:
            replay = hit + 31 + round(hit / 0.4)
            require([r['i'] for r in frames if r['age'] == 0 and r['replay']] == [replay], (e['scene'], 'Lệch phát lại'))
        else:
            replay = None
        if e.get('screenId'):
            require(main[0]['ball'] is not None and main[0]['ball'][0] > 0, (e['scene'], 'Mất đá pháo'))
        heads, edges, separations, errors = [], [], [], []
        for r in frames:
            f = directory / f"{r['i']}.jpg"
            require(hashlib.sha256(f.read_bytes()).hexdigest() == r['sha'], (e['scene'], 'Sai SHA', r['i']))
            with Image.open(f) as im:
                require(im.size == (560, 912), (e['scene'], 'Sai kích thước', r['i']))
                im.verify()
            heads.extend(min(x, 560 - x, y - 85, 850 - y) for x, y in r['heads'])
            edges.extend(min(x, 560 - x, y, 912 - y) for x, y in r['silhouette'])
            if len(r['heads']) >= 2 and r['age'] < 14:
                separations.append(math.dist(*r['heads'][:2]))
            if e['victim']:
                if r['age'] <= 0:
                    require(r['victimAlpha'] == 1, (e['scene'], 'Mờ quân trước chạm'))
                if r['age'] >= 30:
                    require(r['victimAlpha'] == 0, (e['scene'], 'Không kết thúc phản ứng'))
                if r['age'] == 0 and e['type'] in 'kapn':
                    err = r['contactError']
                    require(err is not None and math.isfinite(err) and err <= 0.025, (e['scene'], 'Sai neo đòn', err))
                    errors.append(err)
        require(heads and min(heads) > 0, (e['scene'], 'Đầu khuất khung', min(heads)))
        require(edges and min(edges) >= 0, (e['scene'], 'Neo dáng ngoài khung', min(edges)))
        if e['victim']:
            require(separations and min(separations) > 45, (e['scene'], 'Che đầu'))
        results.append({
            'scene': e['scene'], 'type': e['type'], 'code': e['code'], 'ply': e['ply'],
            'frames_checked': len(frames), 'hit_offset_frames': main[0]['i'] - hit,
            'replay_frame': replay, 'head_margin_px': round(min(heads), 2),
            'silhouette_anchor_margin_px': round(min(edges), 2),
            'head_separation_px': round(min(separations), 2) if separations else None,
            'max_weapon_anchor_error': round(max(errors), 6) if errors else None,
        })
    return {'status': 'PASS', 'scope': f'{mode} left-layer JPEG; not final MP4, audio or copyright QA',
            'frames_checked': sum(r['frames_checked'] for r in results), 'scenes': results}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=['probe', 'full'], default='probe')
    parser.add_argument('--folder', type=Path, default=OUT / 'reel')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = verify(args.folder, args.mode)
    report = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report + '\n')
    print(report)
