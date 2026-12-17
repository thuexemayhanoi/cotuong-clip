"""Cấu hình nhân vật định hướng biên tập. Không thay bestmove."""

ROSTER = [
    ("Xích Long", "Tấn công trung lộ", "b2e2", 5, 2, 1, "Hải Đăng", "đỏ son", "rồng"),
    ("Huyền Cơ", "Phòng thủ phản công", "h0g2", 2, 5, 3, "Minh Đức", "bạc", "mây"),
    ("Kiếm Thánh", "Sát cục", "h2e2", 5, 1, 3, "Thanh Bình", "trắng", "kiếm"),
    ("Thiên Cơ", "Tàn cuộc", "c0e2", 1, 4, 5, "Thái Sơn", "lam", "sao"),
    ("Vô Danh", "Khai cuộc biến hóa", "c3c4", 3, 3, 2, "Xuân Vĩnh", "xám", "sương"),
    ("Bạch Hổ", "Phản công", "b0c2", 4, 5, 1, "Ngọc Linh", "ngà", "hổ"),
    ("Thanh Long", "Kiểm soát thế trận", "g3g4", 2, 4, 4, "Đức Trí", "xanh", "sóng"),
    ("Chu Tước", "Pháo mã phối hợp", "h2f2", 5, 2, 2, "Mai Anh", "cam", "lửa"),
    ("Huyền Vũ", "Phòng thủ bền vững", "g0e2", 1, 5, 5, "Ngọc Huyền", "chàm", "mai rùa"),
    ("Độc Cô", "Thí quân đoạt thế", "b2d2", 5, 3, 1, "Quang Sơn", "tía", "đao"),
    ("Phong Vân", "Tấn công hai cánh", "h0i2", 4, 2, 3, "Thùy Dung", "lục", "gió"),
    ("Vô Cực", "Chuyển hóa ưu thế", "b0a2", 3, 3, 5, "Kim Thanh", "vàng", "nhật"),
    ("Thiên Long", "Khai cuộc cổ điển", "b2e2", 4, 3, 2, "Trúc Ly", "đồng", "long ấn"),
    ("U Minh", "Cạm bẫy chiến thuật", "h2c2", 4, 4, 1, "Đoan Trang", "tím", "dạ nguyệt"),
    ("Thái Cực", "Nhu thắng cương", "c0a2", 2, 5, 4, "Quỳnh Anh", "đen", "lưỡng nghi"),
    ("Kỳ Thần", "Thi đấu toàn diện", "h0g2", 4, 4, 4, "Minh Triết", "ngọc", "bàn cờ"),
]


def profiles():
    for i, (name, theme, move, attack, defence, end, voice, color, sigil) in enumerate(ROSTER, 1):
        yield dict(
            id=f"AI{i:02}",
            name=name,
            theme=theme,
            opening_candidates=[move],
            weights=dict(attack=attack, defence=defence, endgame=end),
            image=[color, sigil],
            voice=voice,
            fallback="bestmove",
            status="chưa kiểm chứng",
        )
