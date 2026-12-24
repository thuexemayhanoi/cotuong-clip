"""Mở đầu Shorts: mọi Short dựng mới mở bằng INTRO SHORTS 10 giây khổ dọc, nhạc hiệu trùng intro video dài."""
import subprocess

import av
import numpy as np
import pytest

from . import brand_intro as B
from . import digest, score
from .copyright_guard import Watermark, layout
from .parallel import render_parts
from .studio import BLOCK, encode, subtitles
from .test_brand_intro import scene
from v7.plan import game


def short_plan(n=10, style="A"):
    rows = game("LD01")[1]
    return dict(format="short", players=["Đỏ", "Đen"], style=style,
                scenes=[scene(rows, 0, 141, move=False)] + [scene(rows, k, 141) for k in range(n - 1)])


def test_asset_is_locked_and_music_is_the_channel_theme():
    assert digest(B.SHORT_FILE) == B.SHORT_SHA256
    frames = list(B.pictures(dict(format="short")))
    assert len(frames) == B.FRAMES and frames[0].shape == (1920, 1080, 3)
    pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(B.SHORT_FILE), "-map", "0:a", "-ac", "2", "-ar", "48000", "-f", "s16le", "-"])
    assert np.array_equal(np.frombuffer(pcm, "<i2").reshape(-1, 2)[:len(B.samples())], B.samples())   # cùng nhạc hiệu từng mẫu


def test_record_and_overhead_short_vs_long():
    short = B.record(dict(format="short"))
    assert short == dict(frames=300, sha256=B.SHORT_SHA256, storm_frames=0, format="short")
    assert B.overhead(dict(brand_intro=short)) == 300 and B.overhead(dict(brand_intro=B.record())) == 390
    assert B.record() == dict(frames=300, sha256=B.SHA256, storm_frames=90)   # phim dài giữ nguyên chuẩn đã duyệt


def test_short_timeline_starts_after_intro_without_storm(tmp_path):
    p = short_plan()
    score.mix(p, tmp_path / "a.wav")
    assert p["brand_intro"] == B.record(p) and p["scenes"][0]["from_frame"] == 300
    assert all(c.get("caption_frame") is None for c in p["scenes"])            # không giông, không chờ phụ đề
    assert 40 * 30 <= p["frames"] - B.overhead(p) <= 60 * 30
    assert B.gate_short(p)["content_from"] == 300
    p["scenes"][0]["text"] = "Mời quý vị."
    assert subtitles(p["scenes"]).splitlines()[1].startswith("00:00:10,000")
    from scipy.io import wavfile
    a = wavfile.read(tmp_path / "a.wav")[1]
    first, ref = a[:480000].astype(float), B.samples().astype(float).mean(1)
    first = first.mean(1) if first.ndim == 2 else first                       # Short phối mono
    assert np.dot(first, ref) / np.linalg.norm(first) / np.linalg.norm(ref) > .999


def test_studio_renders_the_vertical_intro_as_its_own_part(tmp_path):
    p = short_plan()
    score.mix(p, tmp_path / "a.wav")
    part = next(render_parts(p, 360))
    assert part["_brand"] and part["format"] == "short" and part["frames"] == 300
    nx, ny = layout(1080, 1920)
    wm = Watermark(bytes((i * 37) % 256 for i in range((nx * ny) // 8 + 64)), 1080, 1920)
    encode(part, tmp_path / "p.mp4", wm)
    ref = list(B.pictures(dict(format="short")))
    with av.open(str(tmp_path / "p.mp4")) as box:
        got = [f.reformat(format="rgb24", src_colorspace="ITU709").to_ndarray() for f in box.decode(video=0)]
    assert len(got) == 300 and got[0].shape == (1920, 1080, 3)
    for k in (0, 150, 299):
        B.verify_picture(k, got[k], ref[k])


def test_shift_srt():
    text = "1\n00:00:01,500 --> 00:00:04,250\nA\n\n2\n00:00:59,900 --> 00:01:00,100\nB\n"
    assert B.shift_srt(text) == "1\n00:00:11,500 --> 00:00:14,250\nA\n\n2\n00:01:09,900 --> 00:01:10,100\nB\n"


@pytest.mark.parametrize("mono", [True, False])
def test_prepend_and_verify_a_finished_short(tmp_path, mono):
    body = tmp_path / "body.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=1080x1920:r=30:d=2", "-f", "lavfi", "-i",
                    "sine=frequency=330:duration=2:sample_rate=48000", "-ac", "1" if mono else "2", "-c:v", "libx264", "-preset",
                    "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(body)], check=True)
    out = tmp_path / "short.mp4"
    nx, ny = layout(1080, 1920)
    wm = Watermark(bytes((i * 11) % 256 for i in range((nx * ny) // 8 + 64)), 1080, 1920) if mono else None
    info = B.prepend_short(body, out, watermark=wm)
    assert info["frames"] == 360 and info["intro_frames"] == 300
    check = B.verify_short(out)
    assert check["frames"] == 360 and check["music_correlation"] > .99 and check["picture_error"] < 9
    with pytest.raises(ValueError, match="Không ghi đè"):
        B.prepend_short(body, out)


def test_a_short_without_intro_fails_the_check(tmp_path):
    body = tmp_path / "body.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=1080x1920:r=30:d=12", "-f", "lavfi", "-i",
                    "sine=frequency=330:duration=12:sample_rate=48000", "-c:v", "libx264", "-preset", "ultrafast",
                    "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-c:a", "aac", "-shortest", str(body)], check=True)
    with pytest.raises(ValueError, match="intro"):
        B.verify_short(body)


def test_agents_md_prints_the_shorts_table_from_code():
    from . import ldt
    text = (ldt.ROOT / "AGENTS.md").read_text()
    assert B.short_table() in text
    assert "Shorts không có phần nào trong ba phần này" not in text


def _body(path, seconds=2):
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"testsrc2=s=1080x1920:r=30:d={seconds}", "-f", "lavfi", "-i",
                    f"sine=frequency=330:duration={seconds}:sample_rate=48000", "-c:v", "libx264", "-preset", "ultrafast",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(path)], check=True)


def test_watermark_step_keeps_bt709_so_colors_do_not_shift(tmp_path):
    """Chủ kênh 23/12: màu Short lệch vì bước đóng XQW1 mã hóa lại theo BT.601 và bỏ thẻ màu."""
    from unittest.mock import patch
    from . import copyright_guard as cg
    _body(tmp_path / "body.mp4")
    joined, marked = tmp_path / "joined.mp4", tmp_path / "marked.mp4"
    B.prepend_short(tmp_path / "body.mp4", joined)
    with patch.object(cg, "load_owner", lambda: ("Test Owner", "0" * 10)), patch.object(cg, "REGISTRY", tmp_path / "r.sqlite3"):
        cg.mark_file(joined, marked)
    assert B._tags(marked) == dict(color_space="bt709", color_primaries="bt709", color_transfer="bt709")
    check = B.verify_short(marked)
    assert check["color"] == "bt709" and check["tint"] < 1.5


@pytest.mark.parametrize("tags, why", [("bỏ", "BT.709"), ("giữ", "ngả")])
def test_a_short_encoded_with_the_wrong_matrix_fails(tmp_path, tags, why):
    """Lỗi cũ: mã hóa lại theo BT.601. Bỏ thẻ màu thì máy xem tự đoán; giữ thẻ BT.709 thì màu ngả. Cả hai đều chặn."""
    _body(tmp_path / "body.mp4")
    good, bad = tmp_path / "good.mp4", tmp_path / "bad.mp4"
    B.prepend_short(tmp_path / "body.mp4", good)
    strip = ["-bsf:v", "h264_metadata=colour_primaries=2:transfer_characteristics=2:matrix_coefficients=2"] if tags == "bỏ" else []
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(good), "-vf", "scale=in_color_matrix=bt709:out_color_matrix=bt601",
                    "-c:v", "libx264", "-preset", "ultrafast", "-crf", "16", *strip, "-c:a", "copy", str(bad)], check=True)
    with pytest.raises(ValueError, match=why):
        B.verify_short(bad)
