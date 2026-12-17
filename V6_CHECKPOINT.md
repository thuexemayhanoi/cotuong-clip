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

## CP02–CP05 · Kiến trúc, bố cục, chiến trường, 14 nguyên mẫu, 32 quân (2026-12-17)

**Đã thực hiện**
- Bố cục 1920×1080: 3D trái 560×912 (29,2 %), bàn 2D V5 giữ nguyên 840×928 (43,8 %), bảng phải 480 (25 %), phụ đề dưới. Sai lệch so với 30/45/25 dưới ±5 %.
- Chiến trường Hán Sở (`battlefield.js`): bầu trời, môi trường PMREM, nền ô 9×10, sông 楚河漢界 có bia, trại hai phe, cờ vải động, hàng rào, quân nền instanced, cây, núi, lò lửa có khói, bụi, 48 dấu chỉ ô dùng chung (from/to/path/check/threat/ghost/mate).
- Quân (`units.js`, viết tay sau khi sinh mã bằng API bị cắt cụt): 7 loại × 2 phe = 14 nguyên mẫu, 32 ID riêng. Hình học gộp theo loại/phe/LOD, mỗi quân có bộ xương và vật liệu riêng.
- Phe Đỏ đổi áo sang đỏ son (0xc4402a) để tách phe rõ ở 480p; phe Đen giữ thép đen + chàm.
- Nhãn "Minh họa nghệ thuật · không phải sử liệu" cố định trên khung 3D.

**Đã xác minh (đo trên ảnh render thật)**
- Tam giác LOD0: Tướng 14,2k, Sĩ 13,3–14k, Tượng 15,3k, Mã 18,1k, Xe 30k, Pháo 17,5–17,8k, Tốt 10,7–11,2k. Đều dưới trần (người 22k, ngựa 30k, khối lớn 40k).
- Mặt đế: người 0,42–0,49; Mã 0,53×0,99; Tượng 0,64×1,23; Xe 0,77×1,29; Pháo 0,85×0,91. Tượng và Xe dài hơn mục tiêu 1,12 theo trục cột, không chạm quân bên cạnh theo hàng.
- Chân dung 14 nguyên mẫu và ảnh dàn quân: nhận diện được cả 7 loại, hai phe tách màu.

## CP06–CP09 · Động tác, máy quay, đồng bộ, bảng phải, âm thanh (2026-12-17)

**Đã thực hiện**
- `clips6.js`: 12 clip chung cho mọi loại + 3–4 đòn đánh riêng mỗi loại, nội suy Catmull-Rom. Kiểm 7 loại × 21 mẫu/clip: 0 NaN.
- Máy quay: tính lại ma trận trước khi chiếu (lookAt không tự cập nhật matrixWorldInverse). Quân tiền cảnh lọt khung và nằm trước chủ thể ≥0,5 bị ẩn riêng khung đó, kiểm theo 8 góc hộp, không cắt đôi bởi ống kính. Điểm nhìn của máy quay cũng tính là chủ thể.
- `capture.mjs --js`: chạy biểu thức trên trang để dò lỗi.

**Đã xác minh**
- Đồng bộ trên trang `battle` thật, TH01 khung 5989–8095: 13/13 sự kiện (gồm 2 nhánh biến) lệch **0 khung** giữa va chạm 3D và hit_frame của Master Timeline.
- Mẫu 15 s (`out/v6/TH01_s15.mp4`, bản nháp không thủy vân): 1920×1080, 30 fps, H.264 yuv420p, gắn BT.709; −14,3 LUFS, true peak −1,3 dBTP; giọng chiếm 91 % thời lượng có tiếng. Dựng 450 khung trong 152 s (3,84 khung/s trên 4 vCPU).
- Bảng phải: người chơi, giải, năm, khai cuộc, hiệp, lượt, nước hiện tại, 5 nước gần nhất, thanh điểm, đồ thị, độ sâu, nước máy chọn, cảnh báo CHIẾU TƯỚNG đúng thế cờ (Pháo b9 có đúng một ngòi Sĩ d9 trước Tướng e9).

**Còn lại**: mẫu 60–90 s có thủy vân + niêm phong, Vision QA, benchmark, tài liệu tổng (CP10–CP13).

## CP10–CP13 · Mẫu, Vision QA, benchmark, tài liệu (2026-12-17)

**Đã thực hiện**
- 3 mẫu có thủy vân: `TH01_v6_mau70` (XQ-00000001, khung 5989–8095), `TH01_v6_mau75` (XQ-00000002), `TH01_v6_mau75b` (XQ-00000003, khung 5855–8095, **bản giao**). Mỗi mẫu có bản 720p.
- Phát lại chậm ×0,3 cho pha Pháo bắn qua ngòi (`episode.plan_replays`, `main.js worldTime`, nhãn "PHÁT LẠI · CHẬM").
- Máy quay: shot Pháo mới, shot va chạm 3/4 có rung, máy giữ trong sân, tự lùi để không cắt đầu.
- Phe Đỏ đỏ son, vòng đế son/bạc dày gấp đôi, áo chàm phe Đen sáng hơn; chân ngựa dày hơn; mắt và mày đậm hơn.
- Bảng phải: số điểm có nền, đồ thị co giãn có vạch 0 và nhãn phe, chữ máy to hơn.
- `v6.make` tự chạy cổng đồng bộ và cổng tên MC sau khi dựng; `v6.matrix` sinh `V6_MASTER_MATRIX.xlsx` từ dữ liệu đo.
- Tài liệu: V6_QA_REPORT.md, V6_BENCHMARK.md, API_COST.md, SKILL.md và AGENTS.md (mục V6).

**Đã xác minh**
- Bản giao: 2.240 khung, 74,7 s, 1920×1080, 30 fps, BT.709; −14,5 LUFS, −1,6 dBTP; 14/14 sự kiện lệch 0 khung; cổng tên MC PASS (OCR 38 khung, ASR 17 đoạn); thủy vân giải mã khớp cả 1080p và 720p, SHA-256 khớp sổ.
- Vision QA 3/3 vòng: thị giác TB 5,73 → 5,64 → 5,73; logic 10, đồng bộ 10, âm thanh 9, bản quyền 10.

**Chưa đạt (OWNER_REVIEW)**
- BASIC thị giác ≥6 mọi mục chưa đạt. Thiết kế quân 5, động tác 5, giao chiến 4, máy quay 5, điện ảnh 5. Đã dùng hết 3 vòng.
- Đề xuất vòng sau ở V6_QA_REPORT.md, chờ chủ sở hữu xem mẫu và quyết định. Chưa mở rộng Tam Quốc, Chiến Quốc.

**Chi phí API V6**: 10,98 / 30 USD (sổ `v6/evidence/api_cost_ledger.jsonl`).

**Phiên sau bắt đầu từ đây**: đọc V6_QA_REPORT.md, mục "Đề xuất vòng sau". Dựng lại bằng `python -m v6.make TH01 --from 5855 --to 8095 --tag TH01_v6_mau75c`, rồi chạy `python -m v6.qa … --round 1` của chu kỳ mới.
