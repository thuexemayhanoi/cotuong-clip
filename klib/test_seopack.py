"""Gói SEO: chia phụ đề, giới hạn tags, từ khóa chính không trùng, không tên MC trong biên tập."""

import json
from pathlib import Path
from klib.seopack import split, wrap, tags_within, tag_chars, clock, ORDER, LINE, CUE
from klib.namegate import hits, strings

ROOT = Path(__file__).resolve().parent


def test_split_and_wrap_fit_two_lines():
    s = "Bên cạnh kỳ phổ, kênh dùng máy Fairy-Stockfish NNUE để chấm từng thế cờ sau ván, rồi so với nước đã đi trên bàn."
    for chunk in split(s):
        assert len(chunk) <= CUE
        lines = wrap(chunk)
        assert len(lines) <= 2 and all(len(l) <= LINE for l in lines)
    assert " ".join(split(s)) == s


def test_wrap_keeps_names_together():
    assert wrap("Cầm quân Đỏ là Dương Quan Lân của đội Quảng Đông.")[0].endswith("Dương Quan Lân")


def test_tags_limit_counts_like_youtube():
    tags = tags_within(["cờ tướng"] * 3 + [f"từ khóa số {i}" for i in range(80)])
    assert tag_chars(tags) <= 500 and len(set(tags)) == len(tags)
    assert tag_chars(["a b", "c"]) == 3 + 2 + 1 + 1


def test_clock():
    assert clock(0) == "0:00" and clock(3725) == "1:02:05"


def test_editorial_unique_keywords_and_clean():
    ed = json.loads((ROOT / "scripts/seo.json").read_text())
    assert set(ORDER) <= set(ed)
    kws = [ed[c]["keyword"] for c in ORDER]
    assert len(set(kws)) == len(kws)
    assert all(len(ed[c]["title"]) <= 100 for c in ORDER)
    assert not [t for _, t in strings(ed) if hits(t)]
