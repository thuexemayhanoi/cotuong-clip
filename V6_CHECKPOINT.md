# V6 · Hán Sở Tranh Hùng · Cinematic Battle Studio — Checkpoint

Nhánh: `claude/v6-han-so-tranh-hung` · Điểm quay lại V5: `claude/charming-thompson-ggiotd` @ e43981e.
Ngân sách API V6: 30 USD riêng, sổ `v6/evidence/api_cost_ledger.jsonl`, nền trước V6 39,03 USD (`v6/evidence/api_baseline.json`).

## CP01 · Kiểm kê (2026-12-17)

**Đã thực hiện**
- Tạo nhánh V6 từ e43981e, gộp `origin/codex/copyright-guard-xqw1` (XQW1: thủy vân ẩn, SHA-256, sổ đăng ký, giải mã kiểm tra). Giữ cả hai mục AGENTS.md (cấm tên MC và bản quyền video).
- Cấu hình chủ sở hữu riêng `copyright-owner.local.json` (gitignore, chmod 600). Số điện thoại chỉ nằm ở đó.
- `v6/claude_api.py`: khách API có trần. Ước tính tối đa trước mỗi lệnh, giữ chỗ dưới khóa file, ghi sổ từng lệnh, đệm đĩa theo SHA-256 của yêu cầu. Chọn mô hình theo độ khó (Opus 5.5 cho kiến trúc, mã và Vision QA; Sonnet 5.5 cho rà soát; Haiku 5.5 cho việc đơn giản).
- Thử thật: 1 lệnh Haiku, 0,000013 USD.

**Đã xác minh**
- `klib.test_copyright_guard`: 2/2 OK. `test_namegate` + `test_seopack`: 26/26 OK. `load_owner()` đọc được cấu hình riêng.
- Dữ liệu máy thật có sẵn cho bảng phải: `klib.history.audit(code)["rows"][k]["search"]` gồm độ sâu, điểm (cp/mate), nước máy chọn, Fairy-Stockfish NNUE, 1 triệu nút mỗi lượt.
- Dòng thời gian V5 (`out/v5/<code>.timeline.json`): mỗi cảnh có from_frame, to_frame, hit_frame, move ICCS, FEN trước và sau, kind (main/variation/return), capture, check, marks. Dùng làm Master Timeline duy nhất.

**Tái dùng từ covua-clip V3.1 (chỉ đọc, không sửa repo cờ vua)**
- Trang three.js r187 tất định: `setup(ep)` và `renderAt(t)`, không rAF, không Math.random.
- Chụp bằng Playwright + SwiftShader, chia đoạn 240 khung, chạy song song, tiếp tục bằng tệp `.done`.
- Lớp tách rời: 3D ở độ phân giải ô, UI 1920×1080 có lỗ, ghép bằng ffmpeg. Đo V3: 3D 0,354 s/khung/tiến trình; 4 tiến trình đạt 10,4 khung/s.
- Điểm yếu V3 cần tránh: nhân vật giống ma-nơ-canh (6,5), giao chiến 6,3, ô hẹp khó khung hai người.

**Đoạn mẫu đã chọn**: TH01 (1960, Dương Quan Lân – Hồ Vinh Hoa), lượt 11–16. Có Pháo bắn qua ngòi ăn Mã chiếu tướng (b2b9), Xe ăn lại Pháo, rồi nhánh biến và trở về ván chính. Khoảng 60 giây.

**Rủi ro ghi nhận**
- Sổ đăng ký bản quyền `out/copyright/registry.sqlite3` nằm trong container tạm. Cần chủ sở hữu sao lưu ra nơi bền.
