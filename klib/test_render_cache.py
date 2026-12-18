from fractions import Fraction

import av
import pytest
from PIL import Image

from klib.render_cache import check_video, commit_part, hit, join, key, locked, workers


def make(path, count):
    with av.open(str(path), "w") as out:
        st = out.add_stream("libx264", rate=30)
        st.codec_context.width, st.codec_context.height = 96, 64
        st.codec_context.pix_fmt = "yuv420p"
        for i in range(count):
            f = av.VideoFrame.from_image(Image.new("RGB", (96, 64), (i, 60, 60)))
            f.pts, f.time_base = i, Fraction(1, 30)
            out.mux(st.encode(f))
        out.mux(st.encode())


def test_cache_and_partial_frames(tmp_path):
    parts = []
    for i, n in enumerate([61, 47, 31, 1]):
        p = tmp_path / f"{i}.mp4"
        make(p, n)
        parts.append((p, n))
        assert not hit(p, key(i), n)
        with pytest.raises(ValueError):
            commit_part(p, key(i), n + 1, (96, 64))
        commit_part(p, key(i), n, (96, 64))
        assert hit(p, key(i), n)
        assert not hit(p, key(i, "new voice"), n)
    target = tmp_path / "all.mp4"
    assert join(parts, target) == 140
    check_video(target, 140, (96, 64))
    parts[1][0].write_bytes(b"truncated")
    assert [i for i, (p, n) in enumerate(parts) if not hit(p, key(i), n)] == [1]
    parts[0][0].with_suffix(".done").write_text("{")
    assert not hit(parts[0][0], key(0), 61)


def test_limits_and_lock(tmp_path, monkeypatch):
    monkeypatch.setattr("os.sched_getaffinity", lambda _: set(range(32)))
    (tmp_path / "cpu.max").write_text("400000 100000")
    assert workers(32, cgroup=tmp_path) == 4
    (tmp_path / "memory.max").write_text(str(4096 * 2**20))
    assert workers(cgroup=tmp_path) == 2
    with locked(tmp_path), pytest.raises(BlockingIOError), locked(tmp_path):
        pass


def test_job_identity_is_bound_to_unsealed_row(tmp_path, monkeypatch):
    import json
    from . import copyright_guard as cg
    from .parallel import reserve

    monkeypatch.setattr(cg, "CONFIG", tmp_path / "private.json")
    monkeypatch.setattr(cg, "REGISTRY", tmp_path / "private.sqlite3")
    cg.CONFIG.write_text(json.dumps(dict(owner="QA", phone="0"*10)))
    raw = reserve(tmp_path, "sample")
    assert reserve(tmp_path, "sample") == raw
    with cg.database() as db:
        db.execute("UPDATE videos SET sha256='done'")
    assert reserve(tmp_path, "sample") != raw
    assert reserve(tmp_path, "other") != raw


def test_watermark_exact_for_moving_panel_and_vertical():
    import numpy as np
    from . import copyright_guard as cg
    from v6.composite_parts import marked_panel

    rng = np.random.default_rng(8)
    for w, h in [(1920, 1080), (1080, 1920), (1280, 720)]:
        mark = cg.Watermark(cg.packet("QA", "0"*10, 12), w, h)
        im = Image.fromarray(rng.integers(0, 256, (h, w, 3), dtype=np.uint8))
        coeff = cg.project(im.convert("L"), mark.nx, mark.ny)
        delta = cg.STEP * (2 * np.rint((coeff / cg.STEP - mark.target) / 2) + mark.target) - coeff
        mask = (delta[:, :, None, None] * mark.pattern).transpose(0, 2, 1, 3).reshape(mark.ny*20, mark.nx*20)
        correction = np.asarray(Image.fromarray(mask).resize(im.size, Image.Resampling.BILINEAR))
        rgb = np.asarray(im, dtype=np.int16)
        expected = np.clip(rgb + np.rint(correction).astype(np.int16)[:, :, None], 0, 255).astype(np.uint8)
        previous = mark.apply(im)
        assert np.array_equal(previous, expected)
        if w == 1920:
            for i in range(3):
                im.paste(Image.fromarray(rng.integers(0, 256, (912, 560, 3), dtype=np.uint8)), (8, 10))
                assert np.array_equal(marked_panel(mark, previous, im), mark.apply(im))


def test_v5_part_resumes_only_affected_scenes(tmp_path):
    from .copyright_guard import packet
    from .parallel import encode_v5
    from unittest.mock import patch

    plan = dict(scenes=[dict(from_frame=i, to_frame=i+20) for i in range(0, 60, 20)], frames=60)
    raw = packet("QA", "0"*10, 1)
    parts = tmp_path / "parts"

    def run():
        return encode_v5(plan, tmp_path / "output.mp4", raw, parts, jobs=1, size=20)["rendered"]

    with patch("klib.studio.image_size", return_value=(96, 64)), \
         patch("klib.studio.encode", side_effect=lambda p, out, wm: make(out, p["frames"])):
        assert run() == 3
        assert run() == 0
        (parts / "0000020.mp4").write_bytes(b"error")
        assert run() == 1
        plan["scenes"][0]["text"] = "Đổi phụ đề"
        assert run() == 1
        raw = packet("QA", "0"*10, 2)
        assert run() == 3


def test_move_cache_cannot_be_mutated():
    from engine import START, legal

    moves = legal(START)
    original = moves.copy()
    moves.clear()
    assert legal(START) == original
    assert legal(START.replace(" w ", " b ")) != original


def test_tts_truncated_line_is_not_a_hit(tmp_path):
    import numpy as np
    from scipy.io import wavfile
    from .speech import usable

    wav = tmp_path / "line.wav"
    wavfile.write(wav, 48000, np.full(48000, 2000, dtype=np.int16))
    assert usable(wav, "Xe qua sông")
    wav.write_bytes(wav.read_bytes()[:-10])
    assert not usable(wav, "Xe qua sông")


def test_v5_short_sampling_preserves_xqw1_and_dhash_frames(tmp_path):
    from . import copyright_guard as cg

    path = tmp_path / "short.mp4"
    make(path, 37)
    for images, n in zip(cg._short_samples(path), (15, 12), strict=True):
        assert len(images) == n
        for optimized, original in zip(images, cg._samples(path, n), strict=True):
            assert optimized.tobytes() == original.tobytes()
    make(path, 8)
    assert cg._short_samples(path) is None


@pytest.mark.parametrize("count, groups", [(1, 1), (4, 4), (9, 4), (20, 3)])
def test_balance_no_lost_scene(count, groups):
    from .parallel import balanced_parts

    scenes = []
    start = 0
    for i in range(count):
        end = start + 3 + i * i
        scenes.append(dict(from_frame=start, to_frame=end, move=i % 2))
        start = end
    pieces = list(balanced_parts(dict(scenes=scenes), {}, groups))
    assert len(pieces) == groups
    assert sum(chunk["frames"] for chunk in pieces) == start
    assert [s for p in pieces for s in p["scenes"]] == scenes


def test_transition_cache_separates_side_and_counters():
    from engine import START, step, legal, ff, up, V

    move = legal(START)[0]
    for fen in (START, START.rsplit(" ", 1)[0] + " 42"):
        assert step(fen, move) == ff.get_fen(V, fen, [up(move)])
    with pytest.raises(ValueError):
        step(START.replace(" w ", " b "), move)


@pytest.mark.parametrize("size,bounds,xs,y", [
    ((1920, 1080), (510, 565), (13, 1397), 98),
    ((1080, 1920), (256, 204), (42, 782), 79),
])
def test_watermark_static_board_matches_reference(size, bounds, xs, y):
    import numpy as np
    from .copyright_guard import Watermark, packet
    from .studio import marked_actors

    rng = np.random.default_rng(76)
    mark = Watermark(packet("QA", "0"*10, 42), *size)

    def random_image(w, h):
        return Image.fromarray(rng.integers(0, 256, (h, w, 3), dtype=np.uint8))

    image = random_image(*size)
    base = mark.apply(image)
    for _ in range(3):
        for x in xs:
            image.paste(random_image(*bounds), (x, y))
        assert np.array_equal(marked_actors(mark, image, base), mark.apply(image))


@pytest.mark.parametrize("frames", [1, 6, 59, 60, 215, 240, 450, 2250, 33054])
def test_balanced_3d_chunks(frames):
    from v6.render.render import segments, segment_size

    size = segment_size(frames, 4)
    parts = segments(frames, size)
    assert 1 <= size <= 240
    assert [f for a, b in parts for f in range(a, b + 1)] == list(range(frames))
    if frames >= 240:
        assert len(parts) % 4 == 0


def test_historical_panel_and_pip_survive_split(tmp_path, monkeypatch):
    import json
    from engine import START
    from . import studio
    from .parallel import render_parts
    from .render_cache import key

    clip = tmp_path / "clip.mp4"
    make(clip, 6)
    monkeypatch.setattr(studio, "OUT", tmp_path)
    (tmp_path / "LDtest.pip.json").write_text(json.dumps([
        {"file": str(clip), "from": 12, "to": 18}]))
    scenes = [dict(kind=k, ply=1, after=START, from_frame=i*10, to_frame=i*10+10)
              for i, k in enumerate(("main", "variation", "return"))]
    plan = dict(episode="LDtest", frames=30, scenes=scenes,
                _panel=([("cp", 0), ("cp", 70)], 500000, 0, False))
    parts = list(render_parts(plan, 10))
    assert [studio.Engine(p).last for p in parts] == [0, 1, 1]
    assert [len(studio.Pip(p).clips) for p in parts] == [0, 1, 0]
    pip = studio.Pip(parts[1])
    assert pip.frame(pip.covers(14, 1), 14).size == (96, 64)
    make(clip, 7)
    changed = list(render_parts(plan, 10))
    assert [key(a) != key(b) for a, b in zip(changed, parts)] == [False, True, False]


def test_same_ply_keeps_move_in_followup_part():
    from engine import START, legal
    from .studio import played
    from .parallel import render_parts

    first = dict(kind="main", ply=1, before=START, move=legal(START)[0], from_frame=0, to_frame=10)
    second = dict(first, from_frame=10, to_frame=20, move="")
    plan = dict(scenes=[first, second], frames=20)
    a, b = render_parts(plan, 10)
    assert played(plan) == played(a) == played(b) and played(b)[1]


def test_left_3d_cache_tracks_held_frame(tmp_path, monkeypatch):
    import json
    from . import studio
    from .parallel import render_parts

    monkeypatch.setattr(studio, "OUT", tmp_path)
    clips = []
    for i, start in enumerate((10, 30)):
        path = tmp_path / f"{i}.mp4"
        make(path, 10)
        clips.append({"file": str(path), "from": start, "to": start+10, "kind": "move", "ply": i+1})
    (tmp_path / "LDtest.left3d.json").write_text(json.dumps(clips))
    plan = dict(episode="LDtest", scenes=[dict(from_frame=i, to_frame=i+10) for i in range(0, 50, 10)])
    parts = list(render_parts(plan, 10))
    assert [[s["ply"] for s in studio.Left3D(p).clips] for p in parts] == [[1], [1], [1], [2], [2]]
    make(tmp_path / "0.mp4", 11)
    changed = list(render_parts(plan, 10))
    assert [key(a) != key(b) for a, b in zip(changed, parts)] == [True, True, True, False, False]
