"""Mở đầu phim dài: intro 10 giây → giông 2 giây → giới thiệu ván tối đa 30 giây → nước đầu."""
import json

import numpy as np
import pytest
from scipy.io import wavfile

from . import brand_intro as B
from . import score
from .longform import check_opening, opening_seconds
from .seopack import chapters
from .studio import BLOCK, RATE, subtitles
from v7.plan import game


def scene(rows, ply, slot, move=True, text=""):
    r = rows[ply]
    return dict(before=r["before"], after=r["after"] if move else r["before"], move=r["move"] if move else "",
                capture=r["capture"] if move else None, check=False, kind="main", ply=ply + move, text=text, label="Mở ván" if not move else "Khai cuộc",
                theme="A", tone="A", role="story", slot=slot)


def plan(first=150, **kw):
    rows = game("LD01")[1]
    return dict(dict(format="long", players=["Đỏ", "Đen"], style="A",
                     scenes=[scene(rows, 0, first, move=False), scene(rows, 0, 60), scene(rows, 1, 60)]), **kw)


@pytest.fixture
def mix(tmp_path, monkeypatch):
    keep = score.require
    monkeypatch.setattr(score, "require", lambda ok, why: None if isinstance(why, tuple) and why[0] == "Thời lượng" else keep(ok, why))

    def run(p):
        score.mix(p, tmp_path / "a.wav")
        return wavfile.read(tmp_path / "a.wav")[1]
    return run


def test_file_is_the_approved_one():
    n = sum(1 for _ in B.pictures())
    a = B.samples()
    assert n == 300 and a.shape == (480000, 2) and -15 < B.loudness(a) < -13


def test_whole_timeline_moves_by_ten_seconds(mix):
    p = plan()
    a = mix(p)
    assert [c["from_frame"] for c in p["scenes"]] == [300, 450, 510] and p["frames"] == 570 and len(a) == 570 * BLOCK
    assert p["scenes"][1]["hit_frame"] == 466 and p["scenes"][0]["voice_start"] >= 300 * BLOCK
    head = a[:480000].astype(float).mean(1)
    ref = B.samples().astype(float).mean(1)
    assert np.dot(head, ref) / np.linalg.norm(head) / np.linalg.norm(ref) > .999
    assert abs(B.loudness(a[:480000]) - B.loudness(a[480000:])) < 1.5       # intro không to vọt sau khi master
    got = B.gate(p)
    assert got["thunder_frame"] == 300 and got["game_intro_seconds"] == 5 and got["first_move_second"] == 15


def test_thunder_sounds_right_after_the_intro(mix):
    a = mix(plan()).astype(float) / 32768
    flash = 480000 + 15 * BLOCK
    rms = lambda x: float(np.sqrt(np.mean(x ** 2)))
    assert rms(a[flash:flash + 9600]) > 4 * rms(a[480000 + 4000:flash - 2000])


def test_game_introduction_over_thirty_seconds_is_blocked(mix):
    mix(plan(first=900))
    with pytest.raises(ValueError, match="30 giây"):
        mix(plan(first=901))


def test_gate_refuses_missing_or_changed_opening(mix):
    p = plan()
    mix(p)
    for change in (dict(brand_intro=None), dict(brand_intro=dict(frames=300, sha256="0" * 64)), dict(sound_profile=None)):
        with pytest.raises(ValueError):
            B.gate({**p, **change})
    old = json.loads(json.dumps(p))
    old["scenes"][0]["from_frame"] = 0
    with pytest.raises(ValueError, match="ngay sau intro"):
        B.gate(old)


def test_shorts_and_old_timelines_keep_frame_zero():
    assert not B.applies(dict(format="short", players=["Đỏ", "Đen"]))
    assert B.offset(dict(format="long")) == 0


def test_subtitles_and_chapters_follow(mix):
    p = plan()
    mix(p)
    p["scenes"][0]["text"] = "Mời quý vị vào ván."
    assert subtitles(p["scenes"]).splitlines()[1].startswith("00:00:10")
    assert chapters(p, 60)[0]["time"] == "0:00"


def test_script_estimate_blocks_long_introduction_before_voice(monkeypatch):
    from . import longform
    monkeypatch.setattr(longform, "load_script", lambda code: [(0, "A", "từ " * 18 + "hết.")] * 5 + [(1, "A", "Nước đầu.")])
    assert check_opening("X") <= 30
    monkeypatch.setattr(longform, "load_script", lambda code: [(0, "A", "từ " * 18 + "hết.")] * 9)
    assert opening_seconds("X") > 30
    with pytest.raises(ValueError, match="30 giây"):
        check_opening("X")


def test_intro_is_the_first_encoded_part(mix):
    from .parallel import render_parts
    p = plan(title="Kiểm", source="kiem", result="1-0", brand="Kỳ Đài Phong Vân")
    mix(p)
    parts = list(render_parts(p, 360))
    assert parts[0]["_brand"] and parts[0]["frames"] == 300 and not parts[0]["scenes"]
    assert parts[1]["scenes"][0]["from_frame"] == 300 and sum(x["frames"] for x in parts) == p["frames"]
