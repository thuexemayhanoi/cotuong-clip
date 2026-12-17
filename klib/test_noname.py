"""Lời bình và đầu hình không nêu tên MC (yêu cầu chủ kênh)."""
import re
from pathlib import Path

from PIL import Image, ImageDraw

from klib import stage, vo

EP = Path(__file__).parent / "scripts" / "ep"
NAME = re.compile(vo.MC.replace(" ", r"\s*"), re.I)


def test_scripts_do_not_say_mc_name():
    bad = [p.name for p in EP.glob("*.txt") if NAME.search(p.read_text())]
    assert not bad, bad


def test_header_does_not_draw_mc_name(monkeypatch):
    seen = []
    real = stage.label
    monkeypatch.setattr(stage, "label", lambda d, x, y, text, *a, **k: seen.append(str(text)) or real(d, x, y, text, *a, **k))
    im = Image.new("RGB", (1920, 1080))
    for style in ("A", "B", "C", "M"):
        stage.header({"style": style, "brand": "Tam Hùng Kỳ Đài"}, ImageDraw.Draw(im), {"tone": "A"})
        stage.header({"style": style, "brand": "Tam Hùng Kỳ Đài", "history": {"year": 1960}}, ImageDraw.Draw(im), {"tone": "B"})
    assert seen and not [t for t in seen if NAME.search(t)]
