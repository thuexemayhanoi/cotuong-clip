"""Kiểm hồi quy tên MC độc lập với engine, TTS và model."""

import unittest
import unicodedata

from klib.public_guard import require_public


class TestPublicGuard(unittest.TestCase):
    def test_different_forms_fail(self):
        for name in ("Hải Đăng", "HẢI-ĐĂNG", "hảiđăng", "Hai Dang",
                     unicodedata.normalize("NFD", "Hải Đăng")):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "QA FAIL"):
                require_public(f"Bình luận: {name} xin chào.")

    def test_preset_is_not_content(self):
        require_public({"scenes": [{"preset": "Hải Đăng", "text": "Xe tiến một."}]},
                       allow_preset=True)

    def test_preset_does_not_exempt_spoken_text(self):
        with self.assertRaisesRegex(ValueError, "scenes"):
            require_public({"scenes": [{"preset": "Hải Đăng", "text": "Hải Đăng xin chào."}]},
                           allow_preset=True)

    def test_hidden_variation_fails(self):
        with self.assertRaisesRegex(ValueError, "branches"):
            require_public({"branches": {"4": {"text": ["Xe tiến một."],
                                                "back": "Hải Đăng nói tiếp."}}})

    def test_title_and_subtitle_fail(self):
        for value in ({"title": "MC Hải Đăng"}, "1\n00:00:01 --> 00:00:02\nHải Đăng\n"):
            with self.assertRaises(ValueError):
                require_public(value)

    def test_normal_text_not_blocked(self):
        require_public("Hai bên đang đấu trí, xe đỏ tiến một.")

    def test_regular_preset_is_not_exempted_in_episode(self):
        with self.assertRaises(ValueError):
            require_public({"preset": "Hải Đăng"})

if __name__ == "__main__":
    unittest.main()
