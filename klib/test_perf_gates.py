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
