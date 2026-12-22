"""QA Gate tên MC: bắt được mọi dạng tên (kể cả lỗi OCR/ASR), không báo nhầm tên đội hay câu thường."""
import json

import pytest

from klib import namegate
from klib.vo import MC

POSITIVE = [
    f"Xin chào, tôi là {MC}.",
    f"KỲ PHỔ THẬT 1960 • {MC.upper()}",
    "HỔ THẬ ẢI ĐĂNG",  # OCR thật của đầu hình cũ: mất chữ H
    " ".join(MC.upper().replace(" ", "")),  # chữ giãn cách
    "#haidang",
    "HAI DANG",
    "Hải đang trở lại cùng quý vị",  # ASR mất dấu ă
]
NEGATIVE = [
    "đội Thượng Hải đang dẫn trước",
    "Cả hai đang giằng co",
    "THƯỢNG HẢI",
    "Hồ Vinh Hoa đăng quang",
    "tại giải, đăng quang",
    "Hải Phòng",
    "thượng hải đăng ký",
]


@pytest.mark.parametrize("text", POSITIVE)
def test_detects_name_variants(text):
    assert namegate.hits(text)


@pytest.mark.parametrize("text", NEGATIVE)
def test_no_false_alarm(text):
    assert not namegate.hits(text)


def test_preset_is_internal_only(tmp_path):
    plan = {"title": "Ván cờ", "scenes": [{"text": "Mời quý vị theo dõi.", "preset": MC, "voice": MC}]}
    p = tmp_path / "X.json"
    p.write_text(json.dumps(plan, ensure_ascii=False))
    assert namegate.pre(p)["status"] == "PASS"


@pytest.mark.parametrize("where", ["text", "label", "title", "chapter"])
def test_pre_gate_fails_anywhere_visible(tmp_path, where):
    scene = {"text": "Mời quý vị theo dõi.", "label": "Khai màn"}
    plan = {"title": "Ván cờ", "chapters": {"0": "Mở đầu"}, "scenes": [scene]}
    if where in scene:
        scene[where] = f"{MC} chào quý vị"
    elif where == "title":
        plan["title"] = f"{MC} bình cờ"
    else:
        plan["chapters"]["0"] = MC
    p = tmp_path / "X.json"
    p.write_text(json.dumps(plan, ensure_ascii=False))
    with pytest.raises(ValueError, match="QA FAIL"):
        namegate.pre(p)


def test_srt_layer(tmp_path):
    srt = tmp_path / "X.srt"
    srt.write_text(f"1\n00:00:00,000 --> 00:00:02,000\nXin chào, {MC} đây.\n")
    assert namegate.scan(namegate.srt_lines(srt), "srt")


def test_delivery_requires_pass(tmp_path):
    video = tmp_path / "X.mp4"
    video.write_bytes(b"x")
    assert not namegate.passed(video)
    gate = tmp_path / "X.namegate.json"
    gate.write_text(json.dumps({"status": "PASS", "complete": True, "sha256": namegate.digest(video)}))
    assert namegate.passed(video)
    video.write_bytes(b"y")  # video đổi sau khi kiểm → phải kiểm lại
    assert not namegate.passed(video)


def test_script_check_stops_the_name_before_any_voice_is_made():
    from klib.longform import check_name

    clean = [(0, "A", "Mời quý vị theo dõi ván cờ có thật.")]
    check_name("TEST", clean, {"title": "Ván cờ", "branches": {"4": {"text": ["Xe tiến một."], "back": "Trở lại ván."}}})
    with pytest.raises(ValueError, match="QA FAIL"):
        check_name("TEST", clean + [(1, "A", f"{MC} xin chào.")], {})
    with pytest.raises(ValueError, match="QA FAIL"):
        check_name("TEST", clean, {"branches": {"4": {"text": ["Xe tiến một."], "back": f"{MC} nói tiếp."}}})
