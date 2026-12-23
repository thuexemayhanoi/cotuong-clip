"""Mở đầu phim dài: INTRO KÊNH 10 giây → GIÔNG 3 giây → GIỚI THIỆU VÁN tối đa 30 giây → nước đầu."""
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


def plan(first=240, **kw):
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


def test_order_is_brand_then_storm_then_summary(mix):
    p = plan()
    a = mix(p)
    head = p["scenes"][0]
    assert [c["from_frame"] for c in p["scenes"]] == [300, 540, 600] and p["frames"] == 660 and len(a) == 660 * BLOCK
    assert p["scenes"][1]["hit_frame"] == 556
    assert head["caption_frame"] == 390 and head["voice_start"] >= 390 * BLOCK       # MC và phụ đề chờ hết giông
    first = a[:480000].astype(float).mean(1)
    ref = B.samples().astype(float).mean(1)
    assert np.dot(first, ref) / np.linalg.norm(first) / np.linalg.norm(ref) > .999
    assert B.gate(p) == dict(intro_seconds=10, intro_sha256=B.SHA256, storm_from=300, storm_to=390, storm_seconds=3,
                             summary_seconds=5, summary_max=30, first_move_second=18)


def test_thunder_is_louder_than_the_music_around_it(mix):
    a = mix(plan()).astype(float) / 32768
    rms = lambda x: float(np.sqrt(np.mean(x ** 2)))
    for strike in B.STRIKES:
        at = 480000 + strike * BLOCK
        assert rms(a[at:at + 9600]) > 2 * rms(a[at - 6400:at - 800])


def test_summary_over_thirty_seconds_is_blocked(mix):
    mix(plan(first=990))
    with pytest.raises(ValueError, match="30 giây"):
        mix(plan(first=991))


def test_gate_refuses_missing_or_changed_opening(mix):
    p = plan()
    mix(p)
    for change in (dict(brand_intro=None), dict(brand_intro=dict(frames=300, sha256="0" * 64)),
                   dict(brand_intro=dict(frames=300, sha256=B.SHA256)), dict(sound_profile=None)):
        with pytest.raises(ValueError):
            B.gate({**p, **change})
    old = json.loads(json.dumps(p))
    old["scenes"][0]["from_frame"] = 0
    with pytest.raises(ValueError, match="ngay sau intro"):
        B.gate(old)
    early = json.loads(json.dumps(p))
    early["scenes"][0]["voice_start"] = 330 * BLOCK
    with pytest.raises(ValueError, match="đang giông"):
        B.gate(early)


def test_shorts_have_no_storm_and_old_timelines_keep_frame_zero():
    short = dict(format="short", players=["Đỏ", "Đen"])
    assert not B.applies(short) and B.applies_short(short)        # Short: chỉ INTRO SHORTS, không giông, không giới thiệu ván
    assert B.offset(dict(format="long")) == 0


def test_subtitles_and_chapters_follow(mix):
    p = plan()
    mix(p)
    p["scenes"][0]["text"] = "Mời quý vị vào ván."
    assert subtitles(p["scenes"]).splitlines()[1].startswith("00:00:13,000")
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


def test_caption_is_drawn_only_after_the_storm(mix):
    from . import studio
    p = plan(title="Kiểm", source="kiem", result="1-0", brand="Kỳ Đài Phong Vân")
    mix(p)
    c = p["scenes"][0]
    c.update(text="Mời quý vị vào ván.", marks=[])
    strip, f = {}, c["from_frame"]
    for im, n in studio.frames(p, c):
        strip[f] = np.asarray(im)[945:1070].max() > 200
        f += n
    assert f == c["to_frame"] and not any(v for k, v in strip.items() if k < 390) and all(v for k, v in strip.items() if k >= 390)


def test_documents_and_prompts_say_the_same_as_the_code():
    """Tài liệu lệch mã là AI sau hiểu lầm: sửa số ở brand_intro.py rồi chép lại bảng `python -m klib.brand_intro`."""
    from . import ldt
    for name in ("AGENTS.md", "v7/QA-MO-DAU.md"):
        assert B.table() in (ldt.ROOT / name).read_text(), name
    assert ldt.INTRO_WORDS == B.SUMMARY_WORDS
    prompt = (ldt.WORK / "system.txt").read_text()
    assert f"tối đa {B.SUMMARY_SECONDS} giây" in prompt and f"không quá {B.SUMMARY_WORDS} từ" in prompt
    old = ("giông mở màn đúng 60 khung", "giông sấm 2 giây", "mở bằng 2 giây", "khung 300–359", "Chậm nhất giây 40")
    for name in ("AGENTS.md", "README.md", "SERIES_LAMDICHTIEN.md", "v7/QA-MO-DAU.md"):
        text = (ldt.ROOT / name).read_text().lower()
        assert not [x for x in old if x.lower() in text], name
