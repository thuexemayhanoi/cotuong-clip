"""Bước cuối song song (klib/finish.py): master và bản 720p chỉ mang tên thật khi cổng trước nó đạt."""
from pathlib import Path

import pytest

from klib import finish as F


def fake(tmp_path, monkeypatch, fail=None):
    """Thay các lệnh nặng bằng lệnh Python giả; fail = videoqa | master | namegate | preview."""
    calls = []

    def together(jobs):
        codes = []
        for cmd, log in jobs:
            name = "preview" if cmd[0] == "ffmpeg" else cmd[2].split(".")[-1]  # [python, -m, klib.<bước>, ...]
            calls.append(name)
            if name == "master":
                Path(F.ROOT / cmd[-1]).write_bytes(b"master")
            if name == "preview":
                Path(cmd[-1]).write_bytes(b"preview")
            codes.append(1 if name == fail else 0)
        return codes

    monkeypatch.setattr(F, "together", together)
    out = tmp_path / "out"
    out.mkdir()
    monkeypatch.setattr(F, "ROOT", tmp_path)
    (out / "X.mp4").write_bytes(b"video")
    return out, calls


def test_order_and_names(tmp_path, monkeypatch):
    out, calls = fake(tmp_path, monkeypatch)
    F.finish("X", tmp_path, out=out)
    assert calls == ["videoqa", "master", "namegate", "preview"]
    assert (out / "X_master.mp4").read_bytes() == b"master"
    assert (out / "X_preview720.mp4").read_bytes() == b"preview"
    assert not list(out.glob("*.part.mp4"))


@pytest.mark.parametrize("fail", ["videoqa", "master"])
def test_no_master_when_first_wave_fails(tmp_path, monkeypatch, fail):
    out, calls = fake(tmp_path, monkeypatch, fail)
    with pytest.raises(ValueError):
        F.finish("X", tmp_path, out=out)
    # `klib.ldt run` bỏ qua bước dựng khi đã có <mã>_master.mp4: không được để lại tệp này khi videoqa hỏng.
    assert not (out / "X_master.mp4").exists()
    assert "namegate" not in calls
    assert not list(out.glob("*.part.mp4"))


@pytest.mark.parametrize("fail", ["namegate", "preview"])
def test_no_preview_when_gate_fails(tmp_path, monkeypatch, fail):
    out, calls = fake(tmp_path, monkeypatch, fail)
    with pytest.raises(ValueError):
        F.finish("X", tmp_path, out=out)
    assert not (out / "X_preview720.mp4").exists()
    assert not list(out.glob("*.part.mp4"))


def test_commands_match_the_old_chain():
    cmd = F.preview_cmd("out/v5/X_master.mp4", "out/v5/X_preview720.part.mp4")
    old = ("ffmpeg -v error -y -i out/v5/X_master.mp4 -vf scale=1280:720:flags=lanczos -c:v libx264 -preset veryfast "
           "-crf 30 -tune stillimage -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 128k "
           "-movflags +faststart out/v5/X_preview720.part.mp4")
    assert " ".join(cmd) == old
