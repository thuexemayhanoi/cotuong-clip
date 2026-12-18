"""Các ca lỗi phải chặn bản giao kể cả khi đã từng có báo cáo PASS."""
import json
import subprocess
from unittest.mock import patch

import pytest

from klib import namegate
from v6.make import check_sync, clip_timeline


def test_no_stale_pass_after_ocr_error(tmp_path):
    video = tmp_path / "clip.mp4"
    video.write_bytes(b"test")
    video.with_suffix(".namegate.json").write_text(json.dumps(
        dict(status="PASS", complete=True, sha256=namegate.digest(video))))
    with patch.object(namegate, "ocr_video", side_effect=RuntimeError("OCR")), pytest.raises(RuntimeError):
        namegate.post(video)
    assert not namegate.passed(video)


def test_tesseract_must_succeed(tmp_path):
    with pytest.raises((OSError, subprocess.CalledProcessError)):
        namegate.ocr(tmp_path / "does-not-exist.png")


def test_sync_is_bijective():
    ep = dict(f0=60, fps=30, events=[dict(kind="move", id="a", victim="b", ply=3, hit_frame=90)])
    hits = [dict(id=x, ply=3, hit_frame=90, tImpact=1) for x in "ab"]
    assert check_sync(ep, hits)["pass"]
    assert not check_sync(ep, [])["pass"]
    assert not check_sync(ep, hits[:1] * 2)["pass"]
    assert not check_sync(ep, [hits[0], dict(hits[1], tImpact=1.07)])["pass"]


def test_ocr_timeline_at_cut():
    scenes = [dict(kind="main", text=str(i), ply=i, from_frame=i, to_frame=i+10) for i in (0, 10, 20, 30)]
    clip = clip_timeline(dict(scenes=scenes), dict(f0=15, f1=26))
    assert [(r["text"], r["from_frame"], r["to_frame"]) for r in clip["scenes"]] == [("10", 0, 5), ("20", 5, 11)]


def test_cannot_change_subtitles_after_post(tmp_path):
    video = tmp_path / "clip.mp4"
    video.write_bytes(b"x")
    srt = video.with_suffix(".srt")
    srt.write_text("Cờ tướng")
    with patch.object(namegate, "ocr_video", return_value=([], 9)), \
         patch.object(namegate, "asr_video", return_value=([], [(0, 1, "Thế cờ")])):
        namegate.post(video)
    assert namegate.passed(video)
    srt.write_text("Nội dung khác")
    assert not namegate.passed(video)
    srt.write_text("Cờ tướng")
    video.with_suffix(".jpg").write_bytes(b"new thumbnail")
    assert not namegate.passed(video)


def test_ffmpeg_long_selection(tmp_path):
    # Tái hiện giới hạn độ sâu AVExpr của tập dài 33 054 khung.
    indices = list(range(0, 1500, 3))
    script = tmp_path / "filter.txt"
    script.write_text(f"select='{namegate.select_frames(indices)}'")
    hashes = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=16x16:r=30:d=50",
         "-filter_script:v", str(script), "-fps_mode", "passthrough", "-f", "framemd5", "-"],
        text=True,
    )
    assert [int(l.split(",")[2]) for l in hashes.splitlines() if not l.startswith("#")] == indices


def test_single_edit_matches_full_levenshtein():
    from itertools import product

    words = ["".join(w) for n in range(5) for w in product("aướ", repeat=n)]
    for a in words:
        for b in words:
            assert namegate.within_one(a, b) == (namegate.distance(a, b) <= 1)
