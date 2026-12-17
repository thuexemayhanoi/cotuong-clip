"""Chặn tên người dẫn trong nội dung công khai, không đổi preset giọng nội bộ."""

import re
import unicodedata

NAME = re.compile(r"(?<!\w)(?:hải[\W_]*đăng|hai[\W_]*dang)(?!\w)", re.IGNORECASE)


def require_public(value, where="nội dung", *, allow_preset=False):
    """Từ chối render nếu tên MC lọt vào lời, nhánh, tiêu đề hoặc phụ đề.

    Chỉ trường metadata "preset" trong plan/timeline được miễn kiểm; giá trị
    này là tên giọng của VieNeu, không phải lời đọc hay chữ trên màn hình.
    """
    if isinstance(value, str):
        if NAME.search(unicodedata.normalize("NFC", value)):
            raise ValueError(f"QA FAIL: tên MC trong {where}")
    elif isinstance(value, dict):
        for k, v in value.items():
            if allow_preset and k == "preset" and isinstance(v, str):
                continue
            require_public(v, f"{where}.{k}", allow_preset=allow_preset)
    elif isinstance(value, (list, tuple)):
        for i, v in enumerate(value):
            require_public(v, f"{where}[{i}]", allow_preset=allow_preset)
